"""Frozen public inputs and explicit calculation failures."""

from dataclasses import dataclass

from .rules import load_rules

_DEFAULTS = load_rules("profiles.json")["defaults"]


class CalculationError(ValueError):
    """A request cannot produce a trustworthy calculation."""


class BodyUnavailable(CalculationError):
    """A selected optional body has no ephemeris result, distinct from bad inputs."""

    def __init__(self, body: str, reason: str) -> None:
        self.body = body
        self.reason = reason
        super().__init__(f"Optional body {body} unavailable: {reason}")


@dataclass(frozen=True)
class ChartRequest:
    date: str
    latitude: float
    longitude: float
    timezone: str
    time: str | None = None
    zodiac: str = _DEFAULTS["zodiac"]
    ayanamsa: str = _DEFAULTS["ayanamsa"]
    house_system: str = _DEFAULTS["house_system"]
    node_type: str = _DEFAULTS["node_type"]
    ephemeris_path: str | None = None


@dataclass(frozen=True)
class EphemerisRequest:
    """Explicit frame and data settings for an admitted UT Julian day."""

    julian_day: float
    zodiac: str = _DEFAULTS["zodiac"]
    ayanamsa: str = _DEFAULTS["ayanamsa"]
    ephemeris_path: str | None = None


@dataclass(frozen=True)
class EventWindowRequest:
    start: str
    end: str
    zodiac: str = _DEFAULTS["zodiac"]
    ayanamsa: str = _DEFAULTS["ayanamsa"]
    node_type: str = _DEFAULTS["node_type"]
    ephemeris_path: str | None = None
