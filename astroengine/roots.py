"""Pure, bounded motion isolation and bracketed root refinement."""

import math
from dataclasses import dataclass, replace
from typing import Callable

from .models import CalculationError
from .inputs import finite_number as _finite_number
from .rules import load_rules

_DEFAULTS = load_rules("events.json")["solver"]


@dataclass(frozen=True)
class RootSettings:
    time_tolerance_seconds: float = _DEFAULTS["time_tolerance_seconds"]
    angular_tolerance: float = _DEFAULTS["angular_tolerance"]
    speed_tolerance: float = _DEFAULTS["speed_tolerance"]
    max_iterations: int = _DEFAULTS["max_iterations"]
    maximum_step_days: float = _DEFAULTS["maximum_step_days"]
    max_speed: float = _DEFAULTS["max_speed"]
    max_acceleration: float = _DEFAULTS["max_acceleration"]
    max_jerk: float = _DEFAULTS["max_jerk"]
    motion_slack: float = _DEFAULTS["motion_slack"]
    maximum_arc: float = _DEFAULTS["maximum_arc"]


@dataclass(frozen=True)
class MotionSample:
    longitude: float
    speed: float


@dataclass(frozen=True)
class RootResult:
    time: float
    value: float
    bracket: tuple[float, float]
    iterations: int
    kind: str = "crossing"
    direction: int = 0


def finite_number(value: float, label: str) -> float:
    return _finite_number(value, label)


def validate_settings(settings: RootSettings) -> None:
    for key in _DEFAULTS:
        value = finite_number(getattr(settings, key), key)
        if value <= 0:
            raise CalculationError(f"{key} must be positive")
    if isinstance(settings.max_iterations, bool) or not isinstance(settings.max_iterations, int):
        raise CalculationError("max_iterations must be an integer")
    if settings.maximum_arc >= 180:
        raise CalculationError("maximum_arc must be less than 180 degrees")


def refine_root(function: Callable[[float], float], left: float, right: float,
                value_tolerance: float, settings: RootSettings = RootSettings()) -> RootResult:
    validate_settings(settings)
    left, right = finite_number(left, "Bracket start"), finite_number(right, "Bracket end")
    tolerance = finite_number(value_tolerance, "Residual tolerance")
    if right < left or tolerance <= 0:
        raise CalculationError("Root bracket must be ordered and tolerance positive")
    lower, upper = finite_number(function(left), "Root value"), finite_number(function(right), "Root value")
    for iteration in range(settings.max_iterations + 1):
        if lower == 0 or upper == 0:
            instant = left if lower == 0 else right
            return RootResult(instant, 0.0, (instant, instant), iteration)
        if (lower > 0) == (upper > 0):
            raise CalculationError("Root bracket does not contain a sign change")
        best, value = (left, lower) if abs(lower) < abs(upper) else (right, upper)
        if (right - left) * 86400 <= settings.time_tolerance_seconds and abs(value) <= tolerance:
            return RootResult(best, value, (left, right), iteration)
        middle = left + (right - left) / 2
        if iteration == settings.max_iterations or middle in (left, right):
            raise CalculationError("Root did not converge to the requested residual and time bracket")
        result = finite_number(function(middle), "Root value")
        if (result > 0) == (lower > 0) and result != 0:
            left, lower = middle, result
        else:
            right, upper = middle, result
    raise CalculationError("Root refinement failed")


def _arc(first: float, second: float) -> float:
    return (second - first + 180) % 360 - 180


class _LongitudeScan:
    """Owns only one calculation's sampler/cache and declared motion model."""

    def __init__(self, sampler: Callable[[float], MotionSample], target: float,
                 settings: RootSettings) -> None:
        self.sampler = sampler
        self.target = target % 360
        self.settings = settings
        self.samples: dict[float, MotionSample] = {}
        self.roots: list[RootResult] = []

    def sample(self, instant: float) -> MotionSample:
        if instant not in self.samples:
            raw = self.sampler(instant)
            if not isinstance(raw, MotionSample):
                raise CalculationError("Motion sampler must return MotionSample")
            longitude = finite_number(raw.longitude, "Motion longitude") % 360
            speed = finite_number(raw.speed, "Motion speed")
            if abs(speed) > self.settings.max_speed + self.settings.motion_slack:
                raise CalculationError("Motion exceeds the declared speed envelope")
            self.samples[instant] = MotionSample(longitude, speed)
        return self.samples[instant]

    def offset(self, instant: float, anchor: MotionSample, value: float) -> float:
        return value + _arc(anchor.longitude, self.sample(instant).longitude)

    def observe(self, times: tuple[float, float, float],
                samples: tuple[MotionSample, MotionSample, MotionSample]) -> None:
        settings = self.settings
        for index in (0, 1):
            width = times[index + 1] - times[index]
            speed_delta = abs(samples[index + 1].speed - samples[index].speed)
            travel = abs(_arc(samples[index].longitude, samples[index + 1].longitude))
            if speed_delta > settings.max_acceleration * width + settings.motion_slack:
                raise CalculationError("Motion exceeds the declared acceleration envelope")
            if travel > settings.max_speed * width + settings.angular_tolerance:
                raise CalculationError("Motion travel exceeds the declared speed envelope")
            slope = _arc(samples[index].longitude, samples[index + 1].longitude) / width if width else 0
            margin = settings.max_acceleration * width / 2 + settings.motion_slack
            margin += settings.angular_tolerance / width if width else 0
            if any(abs(slope - sample.speed) > margin for sample in samples[index:index + 2]):
                raise CalculationError("Motion longitude/speed samples are inconsistent with the declared envelope")
        width = times[2] - times[0]
        first = (samples[1].speed - samples[0].speed) / (width / 2)
        second = (samples[2].speed - samples[1].speed) / (width / 2)
        slack = 4 * settings.motion_slack / width
        if abs(second - first) > settings.max_jerk * width / 2 + slack:
            raise CalculationError("Motion exceeds the declared jerk envelope")

    def segment(self, left: float, right: float, anchor: MotionSample,
                value: float) -> bool:
        if right <= left:
            return False
        function = lambda instant: self.offset(instant, anchor, value)
        lower, upper = function(left), function(right)
        if lower != 0 and upper != 0 and (lower > 0) == (upper > 0):
            return False
        root = refine_root(function, left, right, self.settings.angular_tolerance, self.settings)
        speed = self.sample(root.time).speed
        direction = 1 if speed > 0 else (-1 if speed < 0 else 0)
        kind = "crossing"
        if root.bracket[0] == root.bracket[1] and abs(speed) <= self.settings.speed_tolerance:
            kind = "stationary_contact"
            direction = 0
        self.roots.append(replace(root, direction=direction, kind=kind))
        return True

    def station(self, left: float, right: float, anchor: MotionSample,
                value: float) -> None:
        root = refine_root(lambda instant: self.sample(instant).speed, left, right,
                           self.settings.speed_tolerance, self.settings)
        found_left = self.segment(left, root.time, anchor, value)
        found_right = self.segment(root.time, right, anchor, value)
        residual = self.offset(root.time, anchor, value)
        if not (found_left or found_right) and abs(residual) <= self.settings.angular_tolerance:
            self.roots.append(replace(root, value=residual, kind="stationary_contact"))

    def cell(self, left: float, right: float) -> bool:
        """Return False only when a cell still needs subdivision."""
        middle = left + (right - left) / 2
        samples = (self.sample(left), self.sample(middle), self.sample(right))
        self.observe((left, middle, right), samples)
        value = _arc(self.target, samples[0].longitude)
        midpoint = self.offset(middle, samples[0], value)
        half = (right - left) / 2
        radius = abs(samples[1].speed) * half + self.settings.max_acceleration * half ** 2 / 2
        if abs(midpoint) > radius + self.settings.angular_tolerance:
            return True
        if all(sample.speed == 0 and self.offset(t, samples[0], value) == 0
               for t, sample in zip((left, middle, right), samples)):
            raise CalculationError("Longitude target is not an isolated root")
        speeds = [sample.speed for sample in samples]
        margin = self.settings.max_acceleration * (right - left) / 4
        monotonic = min(speeds) > margin or max(speeds) < -margin
        acceleration = (speeds[2] - speeds[0]) / (right - left)
        acceleration_signed = abs(acceleration) > self.settings.max_jerk * (right - left) / 2
        same_motion = (speeds[0] >= 0 and speeds[2] >= 0) or (speeds[0] <= 0 and speeds[2] <= 0)
        if monotonic or (acceleration_signed and same_motion):
            self.segment(left, right, samples[0], value)
            return True
        if acceleration_signed:
            self.station(left, right, samples[0], value)
            return True
        return False

    def interval(self, left: float, right: float) -> None:
        stack = [(left, right)]
        while stack:
            lower, upper = stack.pop()
            if self.cell(lower, upper):
                continue
            middle = lower + (upper - lower) / 2
            if (upper - lower) * 86400 <= self.settings.time_tolerance_seconds or middle in (lower, upper):
                raise CalculationError("Motion cannot be isolated within the declared time resolution")
            stack.extend(((middle, upper), (lower, middle)))


def longitude_roots(sampler: Callable[[float], MotionSample], start: float, end: float,
                    target: float, step: float | None = None,
                    settings: RootSettings = RootSettings()) -> list[RootResult]:
    validate_settings(settings)
    start, end = finite_number(start, "Window start"), finite_number(end, "Window end")
    target = finite_number(target, "Target longitude")
    if end <= start or not math.isfinite(end - start):
        raise CalculationError("Event window end must follow start")
    requested = settings.maximum_step_days if step is None else finite_number(step, "Scan step")
    if requested <= 0:
        raise CalculationError("Scan step must be positive")
    spacing = min(requested, settings.maximum_step_days, settings.maximum_arc / settings.max_speed)
    scan = _LongitudeScan(sampler, target, settings)
    left = start
    while left < end:
        right = min(left + spacing, end)
        if right <= left:
            raise CalculationError("Scan step is below the representable time resolution")
        scan.interval(left, right)
        left = right
    results: list[RootResult] = []
    for root in sorted(scan.roots, key=lambda item: item.time):
        if start <= root.time < end and not any(previous.time == root.time for previous in results):
            results.append(root)
    return results
