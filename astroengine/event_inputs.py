"""Explicit UTC windows and local civil-year boundaries for event requests."""

import re
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta

from .ephemeris import julian_day_utc
from .inputs import parse_civil, resolve_utc
from .models import CalculationError, ChartRequest, EventWindowRequest
from .rules import load_rules


def event_instant(value: str) -> datetime:
    formats = load_rules("profiles.json")["input_formats"]
    if isinstance(value, str) and re.fullmatch(formats["date"], value):
        return parse_civil(value, "00:00").replace(tzinfo=UTC)
    pattern = formats["date"] + "T" + formats["time"] + r"(Z|[+-][0-9]{2}:[0-9]{2})"
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise CalculationError("Event instants require YYYY-MM-DD or ISO time with an explicit offset")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(UTC)
    except (ValueError, OverflowError) as exc:
        raise CalculationError(f"Invalid event instant: {exc}") from exc


def validate_event_profile(request: EventWindowRequest) -> None:
    rules = load_rules("profiles.json")
    for value, choices, label in ((request.zodiac, ("tropical", "sidereal"), "zodiac"),
                                 (request.ayanamsa, rules["ayanamsas"], "ayanamsa"),
                                 (request.node_type, rules["nodes"], "node type")):
        if not isinstance(value, str) or value not in choices:
            raise CalculationError(f"Unknown {label}: {value}")


def event_window(request: EventWindowRequest) -> tuple[datetime, datetime, float, float]:
    validate_event_profile(request)
    start, end = event_instant(request.start), event_instant(request.end)
    if end <= start:
        raise CalculationError("Event window end must follow start")
    return start, end, julian_day_utc(start), julian_day_utc(end)


def local_year_window(request: ChartRequest, year: int) -> EventWindowRequest:
    """Annual Sun search centered on the target-year local birthday."""
    anchor = anniversary_anchor(request, year)
    half = timedelta(days=load_rules("events.json")["return_anniversary_half_window_days"])
    try:
        start, end = anchor - half, anchor + half
    except OverflowError as exc:
        raise CalculationError("Anniversary search window is outside the supported civil calendar") from exc
    return EventWindowRequest(start.isoformat(), end.isoformat(), request.zodiac,
                              request.ayanamsa, request.node_type, request.ephemeris_path)


def anniversary_anchor(request: ChartRequest, year: int) -> datetime:
    if isinstance(year, bool) or not isinstance(year, int) or not 1 <= year <= 9999:
        raise CalculationError("Return year must be an integer from 1 through 9999")
    birth = parse_civil(request.date, request.time)
    try:
        anniversary = date(year, birth.month, birth.day)
    except ValueError:
        anniversary = date(year, 2, 28)  # The only valid-date clamp is February 29.
    return resolve_utc(replace(request, date=anniversary.isoformat(), time="12:00"))
