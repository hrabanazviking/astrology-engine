"""Proven longitude crossings and local-civil-year solar return services."""

from dataclasses import asdict, replace
from typing import Any
from zoneinfo import ZoneInfo

from .ephemeris import positions_at_jd, utc_from_julian_day
from .event_inputs import anniversary_anchor, event_window, local_year_window, validate_event_profile
from .inputs import finite_number
from .models import BodyUnavailable, CalculationError, ChartRequest, EphemerisRequest, EventWindowRequest
from .roots import MotionSample, RootResult, RootSettings, longitude_roots, validate_settings
from .rules import load_rules


def body_catalog() -> list[str]:
    return (list(load_rules("profiles.json")["bodies"])
            + list(load_rules("events.json")["node_offsets"])
            + list(load_rules("legacy_astronomy.json")["optional_bodies"]))


def _body_spec(body: str, node_type: str) -> tuple[str, str, float]:
    rules = load_rules("events.json")
    if not isinstance(body, str):
        raise CalculationError("Event body must be a named body")
    name = rules["aliases"].get(body, body)
    profiles = load_rules("profiles.json")
    if name in rules["node_offsets"]:
        return name, profiles["nodes"][node_type], rules["node_offsets"][name]
    registry = {**profiles["bodies"], **load_rules("legacy_astronomy.json")["optional_bodies"]}
    if name not in registry:
        raise CalculationError(f"Unsupported event body: {body}")
    return name, registry[name], 0


class _BodySeries:
    """One request's cache; every sample goes through the public ephemeris owner."""

    def __init__(self, request: EventWindowRequest, body: str) -> None:
        validate_event_profile(request)
        self.name, self.identifier, self.offset = _body_spec(body, request.node_type)
        self.request = request
        self.cache: dict[float, dict[str, Any]] = {}

    def position(self, jd: float) -> dict[str, Any]:
        if jd not in self.cache:
            profile = EphemerisRequest(jd, self.request.zodiac, self.request.ayanamsa,
                                       self.request.ephemeris_path)
            body = {self.name: self.identifier}
            optional = self.name in load_rules("legacy_astronomy.json")["optional_bodies"]
            snapshot = positions_at_jd(profile, {} if optional else body, body if optional else None)
            if self.name in snapshot["unavailable"]:
                raise BodyUnavailable(self.name, snapshot["unavailable"][self.name])
            position = snapshot["positions"][self.name]
            self.cache[jd] = {**position, "longitude": (position["longitude"] + self.offset) % 360,
                              "provenance": snapshot["provenance"]}
        return self.cache[jd]

    def sample(self, jd: float) -> MotionSample:
        position = self.position(jd)
        return MotionSample(position["longitude"], position["speed"])

    def provenance(self) -> dict[str, Any]:
        positions = list(self.cache.values())
        return {"body": self.name, "sample_count": len(positions),
                "backends": sorted({p["backend"] for p in positions}),
                "returned_flag_sets": sorted({p["returned_flags"] for p in positions}),
                "requested_flags": positions[0]["requested_flags"] if positions else None,
                "swiss_ephemeris_version": positions[0]["provenance"]["swiss_ephemeris_version"] if positions else None}


def _root_record(root: RootResult, series: _BodySeries, target: float) -> dict[str, Any]:
    position = series.position(root.time)
    residual = (position["longitude"] - target + 180) % 360 - 180
    return {"julian_day_ut": root.time, "utc": utc_from_julian_day(root.time).isoformat(),
            "kind": root.kind, "target_longitude": target % 360,
            "longitude": position["longitude"], "speed": position["speed"],
            "angular_residual_degrees": residual, "bracket_jd_ut": list(root.bracket),
            "bracket_width_seconds": (root.bracket[1] - root.bracket[0]) * 86400,
            "iterations": root.iterations, "direction": root.direction,
            "backend": position["backend"], "returned_flags": position["returned_flags"],
            "converged": True}


def _precision(settings: RootSettings, step: float | None = None) -> dict[str, Any]:
    rules = load_rules("events.json")
    spacing = settings.maximum_step_days if step is None else step
    return {"solver": asdict(settings), "requested_step_days": spacing,
            "maximum_effective_step_days": min(spacing, settings.maximum_step_days,
                                                 settings.maximum_arc / settings.max_speed),
            "envelope_status": rules["envelope_status"], "rule_version": rules["version"],
            "coverage": "Conditional on declared smooth motion envelopes; unresolved cells fail",
            "time_scale": "UTC supplied as UT; no external DUT1 correction",
            "accuracy": "Residual and bracket tolerance are numerical evidence, not ephemeris accuracy"}


def compute_events(request: EventWindowRequest, body: str, longitude: float,
                   settings: RootSettings = RootSettings()) -> dict[str, Any]:
    start, end, lower, upper = event_window(request)
    target = finite_number(longitude, "Target longitude") % 360
    series = _BodySeries(request, body)
    roots = longitude_roots(series.sample, lower, upper, target, settings=settings)
    records = [_root_record(root, series, target) for root in roots]
    contacts = [record for record in records if record["kind"] == "stationary_contact"]
    warnings = ["Stationary contacts mean angular closeness within tolerance, not a proven crossing"] if contacts else []
    if "moshier" in series.provenance()["backends"]:
        warnings.append("Actual sample backend includes Moshier; Swiss data unavailable for those samples")
    return {"schema_version": "1.0", "kind": "longitude_events", "request": asdict(request),
            "body": series.name, "longitude": target,
            "window": {"start_utc": start.isoformat(), "end_utc": end.isoformat(),
                       "convention": load_rules("events.json")["window_convention"]},
            "crossings": [record for record in records if record["kind"] == "crossing"],
            "stationary_contacts": contacts, "precision": _precision(settings),
            "provenance": series.provenance(), "warnings": warnings}


def compute_solar_return(request: ChartRequest, year: int,
                         settings: RootSettings = RootSettings()) -> dict[str, Any]:
    from .service import compute_chart
    if request.time is None:
        raise CalculationError("Solar return requires a known birth time")
    natal = compute_chart(request)
    window = local_year_window(request, year)
    events = compute_events(window, "Sun", natal["positions"]["Sun"]["longitude"], settings)
    if not events["crossings"] or events["stationary_contacts"]:
        raise CalculationError("Solar return needs a proven Sun crossing near the birthday anniversary")
    anchor = anniversary_anchor(request, year)
    crossings = sorted(events["crossings"], key=lambda row: abs(
        (utc_from_julian_day(row["julian_day_ut"]) - anchor).total_seconds()))
    root = crossings[0]
    if len(crossings) > 1:
        first = abs((utc_from_julian_day(root["julian_day_ut"]) - anchor).total_seconds())
        second = abs((utc_from_julian_day(crossings[1]["julian_day_ut"]) - anchor).total_seconds())
        if second - first <= settings.time_tolerance_seconds:
            raise CalculationError("Solar return candidates are equidistant within time resolution")
    instant = utc_from_julian_day(root["julian_day_ut"])
    returned = compute_chart(replace(request, date=instant.date().isoformat(),
                                     time=instant.time().isoformat(), timezone="UTC"))
    return {"schema_version": "1.0", "kind": "solar_return", "year": year,
            "year_timezone": request.timezone, "anniversary_anchor_utc": anchor.isoformat(),
            "year_convention": load_rules("events.json")["return_year_convention"],
            "local_instant": instant.astimezone(ZoneInfo(request.timezone)).isoformat(),
            "natal": natal, "return_chart": returned, "root": root,
            "event_search": events, "location_convention": "Natal coordinates; relocated returns are a separate method"}


def _target_names(positions: dict[str, Any], targets: list[str]) -> dict[str, float]:
    rules = load_rules("events.json")
    valid = set(body_catalog()) | set(rules["aliases"]) | set(rules["angle_targets"])
    result = {}
    for name in dict.fromkeys(targets):
        if name not in valid:
            raise CalculationError(f"Unsupported natal target: {name}")
        if name not in positions:
            continue
        result[name] = finite_number(positions[name]["longitude"], f"{name} longitude") % 360
    return result


def _aspect_rows(series: _BodySeries, start: float, end: float, targets: dict[str, float],
                 step: float, settings: RootSettings) -> list[dict[str, Any]]:
    rows = []
    for name, longitude in targets.items():
        for aspect in load_rules("events.json")["aspects"]:
            angles = sorted({(longitude + aspect["angle"]) % 360,
                             (longitude - aspect["angle"]) % 360})
            for target in angles:
                for root in longitude_roots(series.sample, start, end, target, step, settings):
                    rows.append({**_root_record(root, series, target), "transit_body": series.name,
                                 "natal_target": name, "aspect": aspect["name"],
                                 "glyph": aspect["glyph"], "quality": aspect["quality"]})
    return rows


def aspect_crossings(request: EventWindowRequest, positions: dict[str, Any],
                     transit_bodies: list[str], natal_targets: list[str], step: float = 1.0,
                     settings: RootSettings = RootSettings()) -> dict[str, Any]:
    _, _, start, end = event_window(request)
    validate_settings(settings)
    step = finite_number(step, "Scan step")
    if step <= 0:
        raise CalculationError("Scan step must be positive")
    targets = _target_names(positions, natal_targets)
    unavailable = {name: "Natal target unavailable" for name in natal_targets if name not in positions}
    rows, provenance = [], []
    for body in dict.fromkeys(transit_bodies):
        series = _BodySeries(request, body)
        try:
            series.position(start)
            body_rows = _aspect_rows(series, start, end, targets, step, settings)
        except BodyUnavailable as exc:
            unavailable[body] = str(exc)
            continue
        for row in body_rows:
            row["transit_body"] = body
        rows.extend(body_rows)
        provenance.append(series.provenance())
    return {"events": sorted(rows, key=lambda row: (row["julian_day_ut"], row["transit_body"],
                                                   row["natal_target"], row["aspect"])),
            "unavailable": unavailable, "provenance": provenance,
            "precision": _precision(settings, step)}
