"""Versioned JSON transport for domain-owned computation services."""

import argparse
import json
import logging
import sys
from dataclasses import fields
from typing import Any

from .models import CalculationError, ChartRequest, EventWindowRequest
from .rules import load_rules
from .service import capabilities, compute_chart

_LOG = logging.getLogger(__name__)


def add_chart_arguments(parser: argparse.ArgumentParser, suffix: str = '') -> None:
    parser.add_argument(f'--date{suffix}', required=True)
    parser.add_argument(f'--time{suffix}')
    parser.add_argument(f'--lat{suffix}', dest=f'latitude{suffix}', type=float, required=True)
    parser.add_argument(f'--lon{suffix}', dest=f'longitude{suffix}', type=float, required=True)
    parser.add_argument(f'--timezone{suffix}', required=True)
    if not suffix:
        add_profile_arguments(parser)


def add_profile_arguments(parser: argparse.ArgumentParser) -> None:
    rules = load_rules('profiles.json')
    parser.add_argument('--zodiac', choices=('tropical', 'sidereal'), default=rules['defaults']['zodiac'])
    parser.add_argument('--ayanamsa', choices=rules['ayanamsas'], default=rules['defaults']['ayanamsa'])
    parser.add_argument('--house-system', choices=rules['houses'], default=rules['defaults']['house_system'])
    parser.add_argument('--node-type', choices=rules['nodes'], default=rules['defaults']['node_type'])
    parser.add_argument('--ephemeris-path')


def _register_jyotisha(subparsers: Any) -> None:
    from .vedic import compute_vedic
    from .vargas import compute_vargas
    defaults = load_rules('vedic.json')['defaults']
    vedic = subparsers.add_parser('vedic', help='Jyotisha D1, navagraha and nakshatras as JSON')
    _add_save_arguments(vedic)
    add_chart_arguments(vedic)
    vedic.set_defaults(**defaults, modern_handler=lambda args: compute_vedic(request_from_args(args)))
    vargas = subparsers.add_parser('vargas', help='Sixteen named classical divisional charts')
    _add_save_arguments(vargas)
    add_chart_arguments(vargas)
    vargas.add_argument('--divisions', type=int, nargs='+')
    vargas.set_defaults(**defaults, modern_handler=lambda args: compute_vargas(request_from_args(args), args.divisions))


def _register_calendars(subparsers: Any) -> None:
    from .dashas import compute_dashas
    from .panchanga import compute_panchanga
    defaults = load_rules('vedic.json')['defaults']
    dashas = subparsers.add_parser('dashas', help='Vimshottari maha/antar timeline and birth balance')
    _add_save_arguments(dashas)
    add_chart_arguments(dashas)
    dashas.add_argument('--years', type=float)
    dashas.add_argument('--year-model', choices=load_rules('timing.json')['year_models'])
    dashas.add_argument('--as-of', help='ISO timestamp with explicit UTC offset')
    dashas.set_defaults(**defaults, modern_handler=lambda args: compute_dashas(
        request_from_args(args), args.years, args.year_model, args.as_of))
    panchanga = subparsers.add_parser('panchanga', help='Instant panchanga angular elements and civil weekday')
    _add_save_arguments(panchanga)
    add_chart_arguments(panchanga)
    panchanga.set_defaults(**defaults, modern_handler=lambda args: compute_panchanga(request_from_args(args)))


def _register_comparisons(subparsers: Any) -> None:
    from .relationships import compute_relationship
    from .locations import compute_location
    relationship = subparsers.add_parser('relationship', aliases=['synergy-json'],
                                         help='Synastry, overlays, composite and explainable synergy')
    _add_save_arguments(relationship)
    add_chart_arguments(relationship, '1')
    add_chart_arguments(relationship, '2')
    add_profile_arguments(relationship)
    relationship.set_defaults(modern_handler=lambda args: compute_relationship(
        request_from_args(args, '1'), request_from_args(args, '2')))
    location = subparsers.add_parser('location', help='Relocation and geometric angular lines at destination latitude')
    _add_save_arguments(location)
    add_chart_arguments(location)
    location.add_argument('--query-lat', type=float, required=True)
    location.add_argument('--query-lon', type=float, required=True)
    location.set_defaults(modern_handler=lambda args: compute_location(
        request_from_args(args), args.query_lat, args.query_lon))


def _add_save_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--save", default=None, metavar="NAME",
                        help="Save this chart to the chart library under NAME")
    parser.add_argument("--chart-dir", default=None, dest="chart_dir",
                        help="Chart library directory (default ~/.astroengine/charts)")


def _register_events(subparsers: Any) -> None:
    from .events import body_catalog, compute_events, compute_solar_return
    events = subparsers.add_parser('events', help='Bounded longitude crossings and stationary contacts as JSON')
    events.add_argument('--start', required=True, help='UTC date or ISO timestamp with explicit offset')
    events.add_argument('--end', required=True, help='Exclusive UTC date or explicit-offset timestamp')
    events.add_argument('--body', choices=body_catalog(), required=True)
    events.add_argument('--longitude', type=float, required=True, help='Target ecliptic degrees in the selected frame')
    profiles = load_rules('profiles.json')
    events.add_argument('--zodiac', choices=('tropical', 'sidereal'), default=profiles['defaults']['zodiac'])
    events.add_argument('--ayanamsa', choices=profiles['ayanamsas'], default=profiles['defaults']['ayanamsa'])
    events.add_argument('--node-type', choices=profiles['nodes'], default=profiles['defaults']['node_type'])
    events.add_argument('--ephemeris-path')
    events.set_defaults(modern_handler=lambda args: compute_events(
        EventWindowRequest(args.start, args.end, args.zodiac, args.ayanamsa,
                            args.node_type, args.ephemeris_path), args.body, args.longitude))
    returns = subparsers.add_parser('returns', help='Proven birthday-year solar return at natal coordinates as JSON')
    add_chart_arguments(returns)
    returns.add_argument('--year', type=int, required=True)
    returns.set_defaults(modern_handler=lambda args: compute_solar_return(request_from_args(args), args.year))


def register_commands(subparsers: Any) -> None:
    from .western import compute_western
    chart = subparsers.add_parser('chart', help='Reproducible chart as JSON (explicit location/zone)')
    _add_save_arguments(chart)
    add_chart_arguments(chart)
    chart.set_defaults(modern_handler=lambda args: compute_chart(request_from_args(args)))
    discovery = subparsers.add_parser('capabilities', help='Technique availability and scope as JSON')
    _add_save_arguments(discovery)
    discovery.set_defaults(modern_handler=lambda args: capabilities())
    from .agent import tool_catalog
    tools = subparsers.add_parser('tools', help='Agent tool request schemas as JSON')
    _add_save_arguments(tools)
    tools.set_defaults(modern_handler=lambda args: tool_catalog())
    _register_jyotisha(subparsers)
    _register_calendars(subparsers)
    _register_comparisons(subparsers)
    _register_events(subparsers)
    western = subparsers.add_parser('western', help='Annual profection, harmonics and sensitive midpoints')
    _add_save_arguments(western)
    add_chart_arguments(western)
    western.add_argument('--as-of', required=True, help='Civil date YYYY-MM-DD in birth timezone')
    western.add_argument('--harmonic', type=int)
    western.add_argument('--midpoint-orb', type=float)
    western.set_defaults(modern_handler=lambda args: compute_western(
        request_from_args(args), args.as_of, args.harmonic, args.midpoint_orb))


def request_from_args(args: argparse.Namespace, suffix: str = '') -> ChartRequest:
    values = {field.name: getattr(args, field.name + suffix)
              for field in fields(ChartRequest) if hasattr(args, field.name + suffix)}
    if suffix:
        for field in fields(ChartRequest):
            if field.name not in values and hasattr(args, field.name):
                values[field.name] = getattr(args, field.name)
    return ChartRequest(**values)


def run_command(args: argparse.Namespace) -> int:
    try:
        result = args.modern_handler(args)
        save_name = getattr(args, "save", None)
        if save_name:
            from .charts import save_chart
            skip = {"save", "chart_dir", "cmd", "modern_handler"}
            request = {k: v for k, v in vars(args).items() if k not in skip}
            path = save_chart(save_name, getattr(args, "cmd", "chart"),
                              request, result,
                              getattr(args, "chart_dir", None))
            sys.stderr.write(f"Saved chart '{save_name}' -> {path}\n")
        sys.stdout.write(json.dumps(result, ensure_ascii=True, allow_nan=False, sort_keys=True) + '\n')
        return 0
    except (CalculationError, OSError, ValueError) as exc:
        _LOG.debug('Calculation failed', exc_info=True)
        sys.stderr.write(json.dumps({'schema_version': '1.0', 'error': {
            'type': 'calculation_error', 'message': str(exc)}}) + '\n')
        return 2


def main() -> int:
    parser = argparse.ArgumentParser(prog='astroengine')
    register_commands(parser.add_subparsers(dest='cmd', required=True))
    return run_command(parser.parse_args())
