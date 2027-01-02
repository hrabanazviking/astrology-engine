"""Analytic continuous motions verify brackets, wraps, repeated roots and limits."""

from dataclasses import replace

import pytest

from astroengine import CalculationError
from astroengine.roots import MotionSample, RootSettings, longitude_roots, refine_root


def test_scalar_refinement_proves_both_residual_and_time_width():
    root = refine_root(lambda t: t * t - 2, 1, 2, 1e-9)
    assert abs(root.value) <= 1e-9
    assert root.bracket[0] <= 2 ** 0.5 <= root.bracket[1]
    assert (root.bracket[1] - root.bracket[0]) * 86400 <= 0.1


@pytest.mark.parametrize('left,right,expected', [(0, 1, 0), (-1, 0, 0), (0, 0, 0)])
def test_exact_scalar_endpoint_root(left, right, expected):
    root = refine_root(lambda t: t, left, right, 1e-7)
    assert root.time == expected and root.value == 0 and root.bracket == (expected, expected)


@pytest.mark.parametrize('function,left,right', [
    (lambda t: t * t + 1, -1, 1), (lambda t: t, 1, -1),
    (lambda t: float('nan'), 0, 1), (lambda t: float('inf'), 0, 1),
])
def test_invalid_scalar_brackets_fail(function, left, right):
    with pytest.raises(CalculationError):
        refine_root(function, left, right, 1e-7)


def test_nonconvergence_is_never_a_successful_root():
    with pytest.raises(CalculationError, match='did not converge'):
        refine_root(lambda t: t * t - 2, 1, 2, 1e-9, RootSettings(max_iterations=1))


def test_wrap_and_exact_sample_endpoint_have_one_root():
    roots = longitude_roots(lambda t: MotionSample((358 + 2 * t) % 360, 2), 0, 2, 0, step=1)
    assert [root.time for root in roots] == [1]
    assert roots[0].kind == 'crossing'


@pytest.mark.parametrize('start,end,expected', [(1, 2, [1]), (0, 1, []), (0.5, 1.5, [1])])
def test_half_open_window_boundaries(start, end, expected):
    roots = longitude_roots(lambda t: MotionSample((358 + 2 * t) % 360, 2), start, end, 0)
    assert [root.time for root in roots] == expected


def test_opposition_discontinuity_never_becomes_a_target_crossing():
    roots = longitude_roots(lambda t: MotionSample(179 + 2 * t, 2), 0, 1, 0)
    assert roots == []
    opposite = longitude_roots(lambda t: MotionSample(179 + 2 * t, 2), 0, 1, 180)
    assert len(opposite) == 1 and opposite[0].time == 0.5


def test_fast_motion_is_subdivided_even_with_a_coarse_requested_step():
    roots = longitude_roots(lambda t: MotionSample((350 + 20 * t) % 360, 20), 0, 2, 0, step=2)
    assert len(roots) == 1 and roots[0].time == 0.5


def test_close_station_recrossings_are_not_five_day_deduplicated():
    roots = longitude_roots(lambda t: MotionSample((t - .15) * (t - .25), 2 * t - .4), 0, .5, 0)
    assert [root.time for root in roots] == pytest.approx([.15, .25], abs=.1 / 86400)
    assert [root.direction for root in roots] == [-1, 1]
    assert all(root.kind == 'crossing' for root in roots)


def test_three_roots_inside_one_coarse_scan_are_all_preserved():
    def motion(t):
        return MotionSample((t - .1) * (t - .2) * (t - .3), 3 * t * t - 1.2 * t + .11)
    roots = longitude_roots(motion, 0, .5, 0, step=1)
    assert [root.time for root in roots] == pytest.approx([.1, .2, .3], abs=.1 / 86400)
    assert [root.direction for root in roots] == [1, -1, 1]


def test_stationary_touch_is_labeled_separately_and_near_miss_is_excluded():
    roots = longitude_roots(lambda t: MotionSample((t - .5132) ** 2, 2 * (t - .5132)), 0, 1, 0)
    assert len(roots) == 1 and roots[0].kind == 'stationary_contact'
    assert roots[0].time == pytest.approx(.5132, abs=.1 / 86400)
    assert longitude_roots(lambda t: MotionSample((t - .5132) ** 2 + .0001, 2 * (t - .5132)), 0, 1, 0) == []


def test_nonisolated_target_rejects_instead_of_generating_many_events():
    with pytest.raises(CalculationError, match='not an isolated root'):
        longitude_roots(lambda t: MotionSample(0, 0), 0, 1, 0)


@pytest.mark.parametrize('motion,settings,message', [
    (lambda t: MotionSample(t * 100, 100), RootSettings(), 'speed envelope'),
    (lambda t: MotionSample(t * t * 100, 200 * t), RootSettings(max_speed=1000), 'acceleration envelope'),
    (lambda t: MotionSample(t ** 3, 3 * t * t), RootSettings(max_jerk=1), 'jerk envelope'),
    (lambda t: MotionSample(10 * t, 0), RootSettings(), 'inconsistent'),
])
def test_declared_motion_envelope_violations_reject(motion, settings, message):
    with pytest.raises(CalculationError, match=message):
        longitude_roots(motion, 0, 1, 0, settings=settings)


@pytest.mark.parametrize('key,value', [('angular_tolerance', 0), ('max_speed', -1),
                                     ('time_tolerance_seconds', float('nan')),
                                     ('max_iterations', True), ('max_iterations', 1.5),
                                     ('maximum_arc', 180)])
def test_invalid_solver_settings_reject(key, value):
    with pytest.raises(CalculationError):
        longitude_roots(lambda t: MotionSample(t, 1), 0, 1, 0,
                        settings=replace(RootSettings(), **{key: value}))


@pytest.mark.parametrize('start,end,target,step', [
    (0, 0, 0, 1), (1, 0, 0, 1), (float('nan'), 1, 0, 1),
    (0, 1, float('inf'), 1), (0, 1, True, 1), (0, 1, 0, 0), (0, 1, 0, -1),
])
def test_invalid_scan_admission_rejects(start, end, target, step):
    with pytest.raises(CalculationError):
        longitude_roots(lambda t: MotionSample(t, 1), start, end, target, step)


def test_unexpected_sampler_error_propagates():
    def broken(t):
        raise RuntimeError('sampler bug')
    with pytest.raises(RuntimeError, match='sampler bug'):
        longitude_roots(broken, 0, 1, 0)
