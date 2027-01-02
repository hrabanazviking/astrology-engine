"""Real event, birthday-year, availability and CLI/tool transport acceptance."""

import copy
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta

import pytest
import swisseph as swe

from astroengine import CalculationError, ChartRequest, EventWindowRequest
from astroengine.agent import run_tool
from astroengine.ephemeris import julian_day_utc, utc_from_julian_day
from astroengine.event_inputs import anniversary_anchor, event_instant, event_window
from astroengine.events import aspect_crossings, compute_events, compute_solar_return
from astroengine.roots import RootSettings

JD = 2451545.0
WINDOW = EventWindowRequest('2000-01-01', '2000-01-04')
REQUEST = ChartRequest('2000-01-01', 0, 0, 'UTC', '12:00')


def cli(command, *flags):
    return subprocess.run([sys.executable, '-X', 'utf8', '-m', 'astroengine',
                           command, *flags], capture_output=True,
                          text=True, encoding='utf-8')


@pytest.mark.parametrize('value,expected', [
    ('2000-01-01', '2000-01-01T00:00:00+00:00'),
    ('2000-01-01T00:15:00+05:30', '1999-12-31T18:45:00+00:00'),
    ('2000-01-01T23:45:00-05:00', '2000-01-02T04:45:00+00:00'),
    ('2000-01-01T12:00:00.123456Z', '2000-01-01T12:00:00.123456+00:00'),
])
def test_explicit_event_instants(value, expected):
    assert event_instant(value).isoformat() == expected


@pytest.mark.parametrize('value', ['2000-01-01T12:00', '2000-01-01 12:00Z', '2000-02-30',
                                  '2000-01-01T24:00Z', '2000-01-01T12:00+25:00', '', None])
def test_invalid_or_naive_event_instants_reject(value):
    with pytest.raises(CalculationError):
        event_instant(value)


def test_utc_julian_roundtrip_and_exclusive_date_boundary():
    instant = datetime(2000, 1, 1, 12, 0, 0, 123456, tzinfo=UTC)
    assert abs((utc_from_julian_day(julian_day_utc(instant)) - instant).total_seconds()) < .0001
    start, end, lower, upper = event_window(EventWindowRequest('2000-01-01', '2000-01-02'))
    assert end - start == timedelta(days=1) and upper - lower == 1
    with pytest.raises(CalculationError, match='aware'):
        julian_day_utc(instant.replace(tzinfo=None))


@pytest.mark.parametrize('body,target,crossing', [('Sun', 281, swe.solcross_ut), ('Moon', 230, swe.mooncross_ut)])
def test_sun_moon_roots_match_direct_swiss_crossing_and_actual_residual(body, target, crossing):
    result = compute_events(WINDOW, body, target)
    assert len(result['crossings']) == 1
    root = result['crossings'][0]
    swe.set_ephe_path('')
    direct = crossing(target, swe.julday(2000, 1, 1, 0), swe.FLG_SWIEPH)
    assert abs(root['julian_day_ut'] - direct) * 86400 < .1
    values, actual = swe.calc_ut(root['julian_day_ut'], getattr(swe, body.upper()), swe.FLG_SWIEPH | swe.FLG_SPEED)
    residual = (values[0] - target + 180) % 360 - 180
    assert abs(residual) <= 1e-7 and abs(root['angular_residual_degrees']) <= 1e-7
    assert root['returned_flags'] == actual and root['bracket_width_seconds'] <= .1
    assert result['precision']['envelope_status'].startswith('Declared')


def test_window_end_root_is_excluded_and_start_root_is_kept(monkeypatch):
    def motion(jd, body, flags):
        return ((358 + 2 * (jd - JD)) % 360, 0, 1, 2, 0, 0), swe.FLG_SPEED | swe.FLG_MOSEPH
    monkeypatch.setattr(swe, 'calc_ut', motion)
    before = compute_events(EventWindowRequest('2000-01-01T12:00Z', '2000-01-02T12:00Z'), 'Sun', 0)
    after = compute_events(EventWindowRequest('2000-01-02T12:00Z', '2000-01-03T12:00Z'), 'Sun', 0)
    assert before['crossings'] == []
    assert len(after['crossings']) == 1 and after['crossings'][0]['julian_day_ut'] == JD + 1


@pytest.mark.parametrize('year,expected_date', [(2000, '2000-01-01'), (2001, '2000-12-31'), (2002, '2001-12-31')])
def test_january_solar_return_selects_birthday_year_not_calendar_year(year, expected_date):
    result = compute_solar_return(REQUEST, year)
    assert result['root']['utc'].startswith(expected_date)
    assert result['year'] == year and 'Nearest proven' in result['year_convention']
    assert abs(result['root']['angular_residual_degrees']) <= 1e-7
    assert result['return_chart']['request']['timezone'] == 'UTC'


@pytest.mark.parametrize('day,zone,year', [('2000-12-31', 'Pacific/Kiritimati', 2001),
                                        ('2000-02-29', 'America/New_York', 2001)])
def test_december_zone_and_leap_anniversary_returns(day, zone, year):
    request = ChartRequest(day, 0, 0, zone, '12:00')
    result = compute_solar_return(request, year)
    anchor = anniversary_anchor(request, year)
    instant = datetime.fromisoformat(result['root']['utc'])
    assert abs((instant - anchor).total_seconds()) < 2 * 86400
    assert result['year_timezone'] == zone
    assert result['natal']['request']['date'] == day
    if day.endswith('02-29'):
        assert anchor.astimezone(__import__('zoneinfo').ZoneInfo(zone)).date().isoformat() == '2001-02-28'


def test_unknown_time_return_and_unconverged_return_are_errors():
    with pytest.raises(CalculationError, match='known birth time'):
        compute_solar_return(ChartRequest('2000-01-01', 0, 0, 'UTC'), 2001)
    with pytest.raises(CalculationError, match='did not converge'):
        compute_solar_return(REQUEST, 2001, RootSettings(max_iterations=1))


def test_optional_file_failure_is_explicit_and_bad_path_cannot_be_skipped(tmp_path, monkeypatch):
    monkeypatch.delenv('SE_EPHE_PATH', raising=False)
    request = EventWindowRequest('2000-01-01', '2000-01-02', ephemeris_path=str(tmp_path))
    with pytest.raises(CalculationError, match='Optional body Chiron unavailable'):
        compute_events(request, 'Chiron', 0)
    result = aspect_crossings(request, {'Sun': {'longitude': 0}}, ['Sun', 'Chiron'], ['Sun'])
    assert 'Chiron' in result['unavailable'] and result['provenance'][0]['body'] == 'Sun'
    with pytest.raises(CalculationError, match='existing directory'):
        aspect_crossings(EventWindowRequest('2000-01-01', '2000-01-02', ephemeris_path=str(tmp_path / 'absent')),
                          {'Sun': {'longitude': 0}}, ['Chiron'], ['Sun'])


def test_optional_failure_later_in_window_discards_only_that_body_with_diagnostics(monkeypatch):
    original = swe.calc_ut
    def body(jd, identifier, flags):
        if identifier == swe.CHIRON:
            if jd > swe.julday(2000, 1, 1, 0):
                raise swe.Error('later optional coverage missing')
            return (0, 0, 1, 1, 0, 0), swe.FLG_SPEED | swe.FLG_MOSEPH
        return original(jd, identifier, flags)
    monkeypatch.setattr(swe, 'calc_ut', body)
    result = aspect_crossings(WINDOW, {'Sun': {'longitude': 281}}, ['Chiron', 'Sun'], ['Sun'])
    assert 'later optional coverage missing' in result['unavailable']['Chiron']
    assert all(row['transit_body'] == 'Sun' for row in result['events'])


def test_required_failure_mid_search_and_programming_error_propagate(monkeypatch):
    original = swe.calc_ut
    def broken(jd, identifier, flags):
        if jd > swe.julday(2000, 1, 1, 0):
            raise swe.Error('required root sample failed')
        return original(jd, identifier, flags)
    monkeypatch.setattr(swe, 'calc_ut', broken)
    with pytest.raises(CalculationError, match='Required body Sun unavailable'):
        compute_events(WINDOW, 'Sun', 281)
    monkeypatch.setattr(swe, 'calc_ut', lambda *args: (_ for _ in ()).throw(RuntimeError('event bug')))
    with pytest.raises(RuntimeError, match='event bug'):
        compute_events(WINDOW, 'Sun', 281)


def test_event_frames_are_explicit_and_isolated_in_mixed_calls():
    tropical = compute_events(WINDOW, 'Sun', 281)
    swe.set_ephe_path('')
    swe.set_sid_mode(swe.SIDM_LAHIRI)
    target = swe.calc_ut(JD, swe.SUN, swe.FLG_SWIEPH | swe.FLG_SPEED | swe.FLG_SIDEREAL)[0][0] + 1
    sidereal = EventWindowRequest('2000-01-01', '2000-01-04', 'sidereal', 'lahiri')
    expected = compute_events(sidereal, 'Sun', target)['crossings'][0]['julian_day_ut']
    def mixed(index):
        return compute_events(sidereal if index % 2 else WINDOW, 'Sun', target if index % 2 else 281)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(mixed, range(8)))
    for index, result in enumerate(results):
        assert result['crossings'][0]['julian_day_ut'] == (expected if index % 2 else tropical['crossings'][0]['julian_day_ut'])


def test_nodes_are_derived_in_same_selected_frame():
    north = compute_events(EventWindowRequest('2000-01-01', '2000-02-01'), 'North Node', 123.85)
    south = compute_events(EventWindowRequest('2000-01-01', '2000-02-01'), 'South Node', 303.85)
    assert [r['julian_day_ut'] for r in north['crossings']] == [r['julian_day_ut'] for r in south['crossings']]
    assert north['crossings']


def test_events_and_returns_tool_routes_and_parameter_immutability():
    parameters = {'request': {'start': '2000-01-01', 'end': '2000-01-04'}, 'body': 'Sun', 'longitude': 281}
    before = copy.deepcopy(parameters)
    result = run_tool('events', parameters)
    assert result['crossings'] and parameters == before
    result = run_tool('returns', {'request': {'date': '2000-01-01', 'time': '12:00',
                                             'latitude': 0, 'longitude': 0, 'timezone': 'UTC'}, 'year': 2001})
    assert result['kind'] == 'solar_return' and result['root']['utc'].startswith('2000-12-31')


@pytest.mark.parametrize('parameters', [
    {'request': {'start': '2000-01-01', 'end': '2000-01-02'}, 'body': 'invented', 'longitude': 0},
    {'request': {'start': '2000-01-01', 'end': '2000-01-02', 'secret': 1}, 'body': 'Sun', 'longitude': 0},
    {'request': {'start': '2000-01-02', 'end': '2000-01-01'}, 'body': 'Sun', 'longitude': 0},
    {'request': {'start': '2000-01-01', 'end': '2000-01-02'}, 'body': 'Sun', 'longitude': float('nan')},
])
def test_event_tool_invalid_parameters_reject(parameters):
    with pytest.raises(CalculationError):
        run_tool('events', parameters)


def test_json_cli_events_returns_and_unknown_time_errors():
    result = cli('events', '--start', '2000-01-01', '--end', '2000-01-04', '--body', 'Sun', '--longitude', '281')
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['crossings'][0]['converged']
    result = cli('returns', '--date', '2000-01-01', '--time', '12:00', '--lat', '0', '--lon', '0',
                 '--timezone', 'UTC', '--year', '2001')
    assert result.returncode == 0 and json.loads(result.stdout)['root']['utc'].startswith('2000-12-31')
    result = cli('returns', '--date', '2000-01-01', '--lat', '0', '--lon', '0', '--timezone', 'UTC', '--year', '2001')
    assert result.returncode == 2 and result.stdout == ''
    assert 'known birth time' in json.loads(result.stderr)['error']['message']


@pytest.mark.parametrize('flags', [
    ['--start', '2000-01-04', '--end', '2000-01-01', '--longitude', '0'],
    ['--start', '2000-01-01T12:00', '--end', '2000-01-04', '--longitude', '0'],
    ['--start', '2000-01-01', '--end', '2000-01-04', '--longitude', 'nan'],
])
def test_event_cli_error_has_json_stderr_and_no_result(flags):
    result = cli('events', '--body', 'Sun', *flags)
    assert result.returncode == 2 and result.stdout == ''
    assert json.loads(result.stderr)['error']['type'] == 'calculation_error'
