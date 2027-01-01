# Sága's cumulative repository improvement ideas

**Sága | RuneForgeAI Research Skald**

Dated research proposals only. These are suggested improvements and verification checks, not claims of implementation or tests performed. Historical source pins are retained where recorded.

## 2026-12-16

**Sága | RuneForgeAI Research Skald**

Head `eb2d48c4`; scope: astroengine/cli.py, ephemeris.py; packaging.

1. zodiac_position: property-test wraparound and sign cusps.
2. backend_name: report requested and effective separately; test absent/present data.
3. _configure: verify isolated tropical/sidereal settings; compare concurrent and serial outputs.
4. positions_at_jd: reject unsupported body aliases with precise field error.
5. houses_at_jd: distinguish polar unavailability from fallback; polar and temperate fixtures.
6. solar_day_events: separate never-rise/never-set from solver failure; polar seasonal fixtures.
7. calculate/equatorial_positions: version and label coordinate frame and units; snapshots.
8. request_from_args: check B's timezone cannot alter A in paired mode.
9. run_command: standardize machine-readable errors; test input and ephemeris failure.
10. packaged data: check JSON resource discovery in clean wheel.

## 2026-12-17

**Sága | RuneForgeAI Research Skald**

Historical review pin was not recorded in the source report.

1. _geo: inject a geocoder factory so offline CLI tests can assert lazy loading; run a numeric-coordinate fixture with an unavailable provider.
2. _tzf: memoize timezone lookup by normalized coordinates within a request; verify repeated identical calls share one lookup.
3. parse_date_time: declare whether seconds are accepted and retain them if so; compare 12:00:00 and 12:00:59.
4. local_to_utc: expose explicit DST fold selection for ambiguous local clock times; verify both valid instants on autumn transition.
5. local_to_utc: return a clear diagnostic for nonexistent spring-forward times instead of silent adjustment; test the missing hour.
6. geocode_city: reject half-specified coordinate overrides with a field-specific diagnostic; exercise latitude-only and longitude-only cases.
7. geocode_city: preserve the chosen place label and provider in a structured result to explain ambiguous matches; test two same-name cities.
8. julian_day: document UT convention at the call boundary and pin a noon-versus-midnight regression using a known epoch.
9. angle_diff: add generated symmetry and antipode cases so joint chart comparisons do not depend on operand order.
10. wrap_print: handle terminal width with explicit indentation and Unicode display columns; snapshot a narrow window with rune text.

## 2026-12-18

**Sága | RuneForgeAI Research Skald**

Historical review pin was not recorded in the source report.

1. add_chart_arguments: derive paired suffix names from a reusable field spec to avoid drift; assert single and paired namespaces carry equivalent values.
2. request_from_args: report timezone and coordinate parsing errors separately; use one fixture for each invalid field.
3. register_commands: generate an expected command-to-handler map for documentation checks; assert every registered name has a callable handler.
4. _add_save_arguments: clarify overwrite behavior in help and make existing-output handling explicit; test an output path already present.
5. _register_jyotisha: add parser snapshots for omitted versus explicitly set options; ensure defaults remain traceable.
6. _register_comparisons: add pair order labels in serialized results; verify reversing inputs swaps labels consistently.
7. run_command: preserve machine-readable distinction between error and empty optional result; exercise both via handler doubles.
8. ogham.layouts: return detached snapshots so caller edits do not change later draws; mutate an obtained mapping in a test.
9. ogham._corpus: validate expected corpus record IDs on first load; test deterministic diagnosis with a duplicate record.
10. ogham.cast: attach the selected layout name to structured output for reproducibility; verify two seeded layouts remain distinguishable.

## 2026-12-19

**Sága | RuneForgeAI Research Skald**

Default branch `main` at [`eb2d48c481d6`](https://github.com/hrabanazviking/astrology-engine/tree/eb2d48c481d6dc5f0460123e729e02b6746e1abb); active.

1. stars._sep: add circular symmetry and wraparound property checks; ensure equivalent angles produce identical angular distance.
2. stars.star_longitude: document whether aliases and capitalization resolve; test two names for a shared catalog entry where applicable.
3. stars.load_stars: validate epoch and coordinate metadata on the catalog boundary; check malformed latitudes do not silently enter a result.
4. stars._precess_ecliptic: compare output at reference epoch to unchanged input; test several longitudes with nonzero latitude.
5. stars.star_hits: independently test latitude absent versus a zero-latitude observation; make missing-location semantics explicit.
6. runic._parse_time: define behavior for midnight and end-of-day spelling; test both against downstream hour selection.
7. runic._check_longitude: define equivalent antimeridian input policy; verify consistent local apparent time where representing the same site.
8. runic.runic_hour: exercise all hour boundaries with a one-minute step before and after; catch boundary drift.
9. runic.life_period: make fractional-age boundary policy externally visible; test values bracketing one transition.
10. runic._mansion_row: enumerate recognized row IDs in diagnostics instead of relying on index arithmetic; test first/last and unknown IDs.

## 2026-12-20

**Sága | RuneForgeAI Research Skald**

Default branch `main` at [`eb2d48c481d6`](https://github.com/hrabanazviking/astrology-engine/tree/eb2d48c481d6dc5f0460123e729e02b6746e1abb); active.

1. In _parse_date, enforce literal YYYY-MM-DD or explicitly document accepted alternative ISO forms; check compact dates and week dates against the public contract.
2. In _parse_time, decide whether whitespace and single-digit minutes are accepted rather than inheriting integer coercion; verify error fields on padded and unpadded inputs.
3. In _ordered_half_months, validate uniqueness of starts at corpus load; check two entries with the same start yield an actionable data error.
4. In _correspondences, validate Elder entries have every expected field and return a domain error rather than a raw missing-key exception; check a fixture missing one correspondence.
5. In half_month_rune, expose whether the result used date-only or clock-refined selection; compare outputs on a corpus start date with and without a time.
6. In _zone, declare whether packaged timezone data is needed on systems without zoneinfo files; verify unknown identifiers are distinct from unavailable timezone data using mocked loaders.

## 2026-12-21

**Sága | RuneForgeAI Research Skald**

Default branch `main` at [`eb2d48c481d6`](https://github.com/hrabanazviking/astrology-engine/tree/eb2d48c481d6dc5f0460123e729e02b6746e1abb); active.

1. In to_local_apparent_time, detect nonexistent and ambiguous wall times by round-tripping through UTC and require a disambiguating choice only where necessary; verify the spring gap, both autumn folds, and an ordinary date.
2. In to_local_apparent_time, expose the local apparent calendar date as well as its clock time when longitude and the correction move an instant across midnight; check east and west cases with the same starting UTC date.
3. In _equation_of_time_minutes, declare the fixed 365-day approximation and add a leap-year continuity fixture across February 29 and New Year to make precision limits visible.
4. In _check_longitude, reject Boolean values before converting numeric inputs, preventing a configuration flag from becoming a geographic coordinate; check True, a legitimate 1.0 and a decimal string.
5. In to_local_apparent_time, pin the precision of seconds handling explicitly instead of silently formatting to minutes after parsing more precise timestamps; check two input instants that straddle one apparent-minute boundary.
6. In runic_date_request, reject a zone-without-time combination before resolving the zone to give errors the same priority regardless of platform zone-data availability; check the same incomplete request with valid and unknown names.

## 2026-12-22

**Sága | RuneForgeAI Research Skald**

Default branch `main` at [`eb2d48c481d6`](https://github.com/hrabanazviking/astrology-engine/tree/eb2d48c481d6dc5f0460123e729e02b6746e1abb); active.

1. In oghams, detach each nested stave dictionary, including keywords, from the cached corpus; otherwise a library consumer can alter subsequent readings by mutating a returned list element. Mutate a keyword in one call and verify the next call yields original corpus data.
2. In cast, detach the returned positions list and stave keywords from global/cached state; this preserves isolation even when callers never call oghams directly. Modify both in a returned reading and assert a repeated seeded draw remains unchanged.
3. In cast, make the fallback-to-unrestricted-pool visible as an output annotation, including intended aicme and effective aicme; the fifth draw without forfeda is intentional but otherwise opaque. Compare a seeded aicme cast with and without forfeda.
4. In cast, treat an unexpectedly empty family in the canonical census as malformed data rather than the intended forfeda fallback; this guards the family constraint. Replace the Beith family with an empty fixture and assert a domain diagnostic.
5. In cast, include the corpus version from data/ogham.json in output so old seeded readings can be interpreted after corpus revisions. Compare two corpus fixtures sharing the seed but carrying different versions.
6. In cast, test the census family membership and no-duplicate-name invariant across a bounded set of seeds and every layout; this guards changes to selection without asserting a particular divinatory result.
7. In _corpus, wrap file absence and malformed JSON as distinct CalculationError outcomes with a resource identifier; callers can present useful recovery steps. Mock missing resource and invalid JSON separately.
8. In cast, make the corpus source and note available alongside historical_claim; this preserves the distinction between medieval tree gloss and modern divinatory synthesis when serialized readings travel outside the project. Compare the three metadata fields with the corpus fixture.

## 2026-12-23

**Sága | RuneForgeAI Research Skald**

Default branch `main` at [`eb2d48c481d6`](https://github.com/hrabanazviking/astrology-engine/tree/eb2d48c481d6dc5f0460123e729e02b6746e1abb); active.

1. In upcoming_transits, preserve a sample's Julian day beside each orb instead of assuming every body appears on every day; a missing intermediate observation then cannot shift a later event's reported date. Test an omitted synthetic day.
2. In upcoming_transits, reject nonfinite orbs and nonfinite interval endpoints before conversion to integer days; compare ordinary positive finite input with NaN and infinity.
3. In upcoming_transits, explicitly handle only one supplied longitude/latitude coordinate instead of silently dropping angles; a parameterized test should distinguish complete pair, neither, and each partial pair.
4. In upcoming_transits, enforce or document the exact inclusive output interval independently of the wider sampling window; test a refined event immediately outside both ends.
5. In _refine, constrain candidate refinement to a bracket known to have an interior minimum, otherwise compare the bracket endpoints; test a monotonic synthetic orb series.
6. In upcoming_transits, evaluate daily endpoint hits separately from interior minima rather than relying on extra sampling days to cover short intervals; test an event at the first requested instant and one at the last.
7. In upcoming_transits, use a total ordering including body, aspect and point for same-day results rather than implicitly depending on generation loop order; compare two fixtures with reordered point inputs.
8. In upcoming_transits, identify a single missing body as an incomplete scan rather than reporting an apparently complete calendar; mock one unavailable body and preserve explicitly complete results for the others.
9. In upcoming_transits, retain unrounded orb values until after deduplication so two events that round identically are compared at calculation precision; check minima differing in the fourth decimal place.
10. In inputs.parse_civil, provide a separate field context for a syntactically valid but impossible date and a syntactically valid but impossible time; test February 30 and an invalid hour without relying on platform exception wording.

## 2026-12-24

**Sága | RuneForgeAI Research Skald**

Default branch `main` at [`eb2d48c481d6`](https://github.com/hrabanazviking/astrology-engine/tree/eb2d48c481d6dc5f0460123e729e02b6746e1abb); active.

1. In aspects.house_of, check that the cumulative forward cusp spans define one circular partition rather than allowing overlapping houses from a misordered sequence; verify a valid wraparound at zero and a fixture with interchanged cusps.
2. In aspects.house_of, give identical consecutive cusps an explicit invalid-partition outcome instead of treating them as an empty house without explanation; use a twelve-entry synthetic chart with one duplicated cusp.
3. In aspects.cross_aspects, distinguish an absent longitude from a known zero longitude while validating each provided body record; test both cases and ensure the missing point has a clear diagnostic rather than a raw dictionary lookup error.
4. In aspects.circular_midpoint, document the numerical tolerance around an antipode and exercise longitudes just inside and outside that tolerance under both operand orders; this protects the intentional undefined midpoint from precision regressions.
5. In aspects.cross_aspects, test that aspect results at the configured inclusive orb boundary survive serialization without silently changing their inclusion; use artificial longitude pairs immediately below, on and above the boundary.
6. In inputs.resolve_utc, carry timezone correction provenance out of the resolution path through a structured optional explanation rather than dropping the note returned by correct_timezone; compare an exact known zone with a deliberately corrected spelling.
7. In watch._refine, stop iteration when floating-point midpoint evaluations no longer shrink the bracket, retaining the configured iteration maximum as a fallback; verify against a synthetic near-zero-width bracket and compare the result with the fixed forty-iteration baseline.
8. In watch.upcoming_transits, load the configured aspect constants once per scan and share the aspect-name lookup during refinement; this removes repeated dictionary construction from every qualifying series. Verify identical records and count mapping construction on a synthetic multi-aspect scan.

## 2026-12-25

**Sága | RuneForgeAI Research Skald**

Default branch `main` at [`eb2d48c481d6`](https://github.com/hrabanazviking/astrology-engine/tree/eb2d48c481d6dc5f0460123e729e02b6746e1abb); active.

1. In inputs.resolve_utc, calculate each candidate UTC instant once and reuse it in the round-trip predicate rather than converting each fold twice; verify unchanged results for normal civil time, repeated hour and skipped hour.
2. In inputs.validate_profile, allow a structured profile validation method returning field-specific allowed option metadata independently of typo hints; verify a UI can populate valid options without comparing exception text.
3. In models.EphemerisRequest, add an admitted-date range contract tied to the selected ephemeris data version; this avoids relying on downstream calculation behavior for values outside a supported dataset. Exercise synthetic first/last supported values and a value outside the declared range.
4. In ogham.cast, expose the actual aicme used versus the desired family when a position falls back to the whole grove; verify the fifth aicme position reports a fallback when forfeda are excluded and none in a standard full cast.
5. In ogham.cast, create an auditable cast algorithm version that accompanies the seed and corpus identifier; compare replay under the same version against a deliberate algorithm-version change.
6. In ogham.cast, validate the requested layout's family requirements against the corpus before drawing; report a missing ordinary family as a corpus issue rather than a normal wild draw. Test a fixture missing Beith and one intentionally excluding Forfeda.

## 2026-12-26

**Sága | RuneForgeAI Research Skald**

Default branch `main` at [`eb2d48c481d6`](https://github.com/hrabanazviking/astrology-engine/tree/eb2d48c481d6dc5f0460123e729e02b6746e1abb); active.

1. In aspects.house_of, validate that all twelve positive cusp spans sum to a single circle, rather than accepting overlapping or misordered cusp sets; check a normal ordered set, duplicated cusp, and shuffled set.
2. In midpoints.midpoint, reconcile its exact-antipode semantics with aspects.circular_midpoint's undefined result; document and test swapping the order of diametrically opposite points.
3. In midpoints.all_midpoints and midpoint_hits, preserve full precision for the hit classification and round only published values; test a synthetic point just outside the orb that display rounding would otherwise admit.
4. In midpoint_hits, validate a finite orb and reject partially supplied latitude/longitude pairs instead of silently skipping angular points; test finite, nonfinite, and one-coordinate requests.
5. In ashtakavarga.bhinna, check every needed contributor has an integer sign index in the documented range before applying modulo; test complete valid, missing contributor, and out-of-range inputs.
6. In ashtakavarga.apply_reductions, validate the complete planet key set and each 12-position nonnegative row before reduction; use synthetic malformed and complete rows and check the input is not mutated.
7. In ashtakavarga, update the module documentation that calls reductions future work to match compute_ashtakavarga's actual reduction invocation; check that the documented stages and emitted report keys agree.
8. In ashtakavarga.bhinna, make the expected total of 337 an explicit corpus conformance check rather than an implicit assumption; compare valid data with a copied rule fixture containing one absent contribution.
9. In ashtakavarga.compute_ashtakavarga, use a typed calculation diagnostic for an unknown Lagna like other chart contracts rather than raw ValueError; exercise a stub chart with absent and finite Lagna values.

## 2026-12-27

**Sága | RuneForgeAI Research Skald**

Default branch `main` at [`eb2d48c481d6`](https://github.com/hrabanazviking/astrology-engine/tree/eb2d48c481d6dc5f0460123e729e02b6746e1abb); active.

1. In astroengine/profections.py essential_dignity, report an unsupported planet/sign as an unknown input instead of the valid category peregrine; test a misspelled sign, an unsupported body, and a recognized peregrine combination.
2. In profections.profection, explicitly document the completed-year convention for February 29 birthdays in non-leap years and add boundary tests for February 28 and March 1; this prevents inconsistent interpretations by consumers.
3. In profections.profection, validate finite ascendant and optional lord longitude through the engine's CalculationError contract; test NaN, infinity, and a finite longitude wrapping across zero.
4. In draconic.draconic_contacts, calculate contacts from unrounded draconic positions rather than the display-rounded chart dictionary; test a conjunction lying just outside the requested orb but inside after rounding.
5. In draconic.draconic_contacts, derive both coordinate systems from the same ephemeris and house-angle snapshot to avoid duplicate computation and mismatching observations; test a stub provider whose return value changes on subsequent calls.
6. In draconic.draconic_chart, distinguish intentionally omitted angles from incomplete coordinate input, returning a typed diagnostic for one coordinate only; test both missing, only latitude and both coordinates.
7. In draconic.draconic_contacts, check orb is finite and within the chosen angular range before querying the ephemeris; test NaN, infinity, and valid boundary values.
8. In partitions.uniform_partition, validate that count is a positive integer and span/origin are finite with positive span before boundary allocation; test fractional count, invalid span and ordinary partition.
9. In partitions.uniform_partition, guard against indistinguishable adjacent boundaries when origin magnitude exceeds the representable resolution of the interval; test an ordinary partition and one whose neighboring boundaries collapse.
10. In draconic.draconic_chart, make rounding canonical at the circular endpoint, emitting zero rather than a display value of 360 degrees; test a longitude within half a displayed millidegree of the wrap.

## 2026-12-28

Default branch `main` at [`f33f80bc9957`](https://github.com/hrabanazviking/astrology-engine/tree/f33f80bc99572372686017e531232b65d21e87ef); active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Code: astroengine/houses.py, legacy_astronomy.py; prior proposals reviewed.

1. In astroengine/houses.py _codes, validate each configured Swiss system code as exactly one ASCII byte with a typed CalculationError before ephemeris calls; test a multibyte, multi-character and valid code in stub rule data.
2. In astroengine/houses.py _codes, require the supported SYSTEMS set to match the rule catalog's implemented entries through a conformance test; remove one required key in a fixture and verify the advertised system fails validation explicitly.
3. In astroengine/legacy_astronomy.py LegacyPositions.__init__, detach nested positions, unavailable and provenance mappings from the input snapshot so library consumers cannot modify caller-owned records; test nested mutation isolation.
4. In astroengine/legacy_astronomy.py legacy_positions, check the complete required-body set and report the missing north node as a domain error instead of indexing a missing key; stub an incomplete response and complete one.
5. In legacy_astronomy.py legacy_positions, derive the south-node latitude and sign fields via a common position serializer rather than separately computing sign/minute display; fixture a north longitude at a sign boundary and verify the derived south node's fields are internally consistent.

Limitations: Static source review only; no tests run or repository changes.

## 2026-12-29

Default branch `main` at [`03747f38bf36`](https://github.com/hrabanazviking/astrology-engine/tree/03747f38bf3675b133a5388f8420368d76dcd080); active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Code: astroengine/ephemeris.py calculate, houses_at_jd, equatorial_positions and positions_at_jd..

1. In astroengine/ephemeris.py _houses, enforce exactly 12 finite cusps and finite required angle values just as houses_at_jd does; test malformed stub house return, ensuring calculate never emits an invalid chart.
2. In houses_at_jd, validate the minimum required angle count before accessing angles[1]; test a finite one-angle stub and a normal Swiss response.
3. In calculate, validate that UTC is timezone-aware and actually normalize it to UTC or reject a nonzero offset before computing Julian day; check equivalent UTC and offset timestamps.
4. In equatorial_positions, apply the same finite-coordinate and negative-backend-flags checks used in _body; stub an invalid RA and an invalid returned flag separately.
5. In equatorial_positions, validate requested ephemeris path as an existing directory before setting it, matching calculate; stub a nonexistent path and a valid temp directory.
6. In positions_at_jd, detect overlap between required and optional registry names before calling Swiss so an optional alias cannot overwrite a required position; test a duplicate name and disjoint registries.
7. In positions_at_jd, handle optional _body CalculationError separately from required errors, reporting unavailable optional invalid coordinates in the result; check one invalid optional and one valid required body.
8. In calculate, guard ayanamsa result finiteness before publishing provenance; stub an unavailable sidereal value and tropical mode.
9. In solar_day_events, validate the rule sequence includes exactly the promised rise/set sequence and structurally matches result labels instead of indexing a short list; test an incomplete rule fixture.
10. In equatorial_positions, normalize computed Greenwich sidereal degrees to a canonical circular interval and assert finiteness; check near-wrap and invalid synthetic results.

Limitations: Static source review only; no tests run or repository changes.


## 2026-12-30

Default branch `main` at [`1bbf97b94d6d`](https://github.com/hrabanazviking/astrology-engine/tree/1bbf97b94d6de8ef696a865573c5b69313840073); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: Code: astroengine/aspects.py, rules.py, models.py, houses.py; cumulative ledger; second sample: astroengine/profections.py

1. **astroengine/aspects.py signed_arc** — Normalize each operand before subtraction and explicitly reject nonfinite inputs
   - Payoff: Avoids overflow or undefined arcs with extreme finite longitude inputs
   - Check: Compare signed arcs of huge values and normalized equivalents.
2. **astroengine/aspects.py cross_aspects** — Reject duplicate entries in relationship_bodies and duplicate configured aspect names in rule-validation stage
   - Payoff: Prevents duplicate aspect hits from malformed catalog input
   - Check: Synthetic rule fixture duplicates one body and one aspect.
3. **astroengine/aspects.py cross_aspects** — Validate orb and angle metadata as finite, nonnegative and within geometric bounds before scanning
   - Payoff: Prevents unusable rules from silently suppressing results
   - Check: Stub negative orb, angle beyond 180, and valid endpoints.
4. **astroengine/aspects.py cross_aspects** — Cache normalized longitudes once per present body per chart before the nested loops
   - Payoff: Reduces repeated conversions and centralizes coordinate validity
   - Check: Compare output and normalization-call counts with a fixed fixture.
5. **astroengine/rules.py load_rules** — Attach resource provenance (repository data or installed package) to a diagnostic accessor without changing returned rule mappings
   - Payoff: Helps explain differing installed and development calculations
   - Check: Fixture both resource routes with distinct model identifiers.
6. **astroengine/rules.py load_rules** — Reject a decoded nonmapping top-level rule resource with resource-name context
   - Payoff: Makes corrupted rule errors actionable
   - Check: Fixture valid object and valid JSON array.
7. **astroengine/models.py ChartRequest** — Provide named constructor for explicitly unknown birth time rather than conflating omission and empty string
   - Payoff: Clarifies optional time semantics
   - Check: Compare None, empty and valid time request validation.
8. **astroengine/profections.py _parse** — Require an actual string and standardize TypeError into CalculationError
   - Payoff: Keeps wrong-typed dates inside the published calculation boundary
   - Check: Check None, numerical date and valid ISO date.
9. **astroengine/profections.py essential_dignity** — Precompute opposite domicile sign lookup rather than repeatedly finding sign indices while scanning rulers
   - Payoff: Simplifies auditable rule mapping and avoids repeated index lookups
   - Check: Compare the full planet-by-sign result grid before and after.
10. **astroengine/profections.py profection** — Return explicit age-cycle number alongside the existing profected house as optional metadata
   - Payoff: Disambiguates the same house at ages separated by twelve years
   - Check: Compare ages 0,12,24 with same house and different cycle.

Coverage note: Static source review only; no executions or writes. Ten distinct new proposals; sampled, not exhaustive.



## 2026-12-31

Default branch `main` at [`fc01bb2e0a5c`](https://github.com/hrabanazviking/astrology-engine/tree/fc01bb2e0a5cb4715acf9ae5e11cb6ac6b544236); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: bounded pinned-source sample and cumulative idea-ledger comparison. No execution.

1. **astroengine/ephemeris.py zodiac_position** — Accept only finite numeric longitude, reject bool explicitly
   - Payoff: Consistent domain errors rather than conversion failures
   - Check: Fixtures NaN, bool and 360 degrees.
2. **astroengine/ephemeris.py positions_at_jd** — Include configured rule revision in returned provenance
   - Payoff: Trace calculations to exact registry metadata
   - Check: Compare two mocked rule revisions.
3. **astroengine/ephemeris.py calculate** — Add explicit derived-from marker for South Node
   - Payoff: Distinguishes derived position from an independently sampled body
   - Check: Check node relation and source attribution.
4. **astroengine/ephemeris.py equatorial_positions** — Apply finite-result validation consistently to coordinate and sidereal-time outputs
   - Payoff: Avoid invalid geolocation snapshot values
   - Check: Stub finite and nonfinite Swiss outputs.
5. **astroengine/ephemeris.py _body** — Check expected coordinate tuple length before accessing components
   - Payoff: Provides descriptive error if backend contract changes
   - Check: Mock shortened and correct return tuples.

Coverage note: 5 qualifying public proposals; bounded sample, no code changes or tests executed.


## 2027-01-01

Default branch `main` at [`cf5a2a541d92`](https://github.com/hrabanazviking/astrology-engine/tree/cf5a2a541d9219fb56a8e715604089c5f8625705); public, active.

Proposal-only review by Sága | RuneForgeAI Research Skald. Scope: bounded pinned-source sample and cumulative idea-ledger comparison. No execution.

1. **astroengine/aspects.py cross_aspects** — Preselect relationship bodies: Build filtered name lists once before cross product
   - Payoff: Reduces repeated membership checks for partial charts
   - Check: Compare full and sparse chart output ordering..
2. **astroengine/aspects.py cross_aspects** — Distinguish orb ties: Document and test deterministic tie ordering for equal orbs
   - Payoff: Makes output stable for exact symmetrical configurations
   - Check: Swap input insertion orders and assert same results..
3. **astroengine/aspects.py cross_aspects** — Motion status reason: Add optional reason explaining uncomputed cross-chart motion status
   - Payoff: Prevents consumers interpreting null as no motion
   - Check: Compare static cross-chart output and a supported motion result..
4. **astroengine/profections.py profection** — Birth anniversary metadata: Return next annual boundary date under documented anniversary convention
   - Payoff: Helps calendar displays schedule reevaluation
   - Check: Check birthday, day before, and year crossing with explicit calendar policy..
5. **astroengine/profections.py profection** — Time-lord rationale: Return the domicile sign used to select time lord as explicit rule metadata
   - Payoff: Makes selection audit independent of inferred downstream dignity
   - Check: Check two consecutive annual profections..
6. **astroengine/models.py EphemerisRequest** — Frame-aware request representation: Provide a documented serializable request representation carrying frame and backend configuration as distinct fields
   - Payoff: Supports reproducible batch receipts
   - Check: Round-trip two requests differing only in ayanamsa..
7. **astroengine/runic.py half_month_rune** — Time-sensitive upcoming boundary: Represent next boundary date and local clock separately rather than always advancing same-date start to next year
   - Payoff: Preserves same-day before-start transition meaning
   - Check: Check fixture on boundary date one minute before and after start..
8. **astroengine/runic.py half_month_rune** — Corpus order contract: Report explicit rule version for current runic calendar lookup
   - Payoff: Lets applications distinguish corpus revisions
   - Check: Compare two synthetic corpus snapshots..
9. **astroengine/vedic.py compute_vedic** — Partial houses status: Return explicit house-availability reason alongside a null lagna
   - Payoff: Clarifies that missing birth time does not invalidate graha positions
   - Check: Compare chart with unavailable houses and a timed chart..
10. **astroengine/vedic.py compute_vedic** — Reuse immutable lookup: Pass one resolved Vedic rule snapshot through all nakshatra lookups
   - Payoff: Keeps one D1 response coherent and avoids repeated resource reads
   - Check: Mock rule loader count for multi-body chart and compare outputs..

Coverage note: 10 qualifying public proposals; bounded sample, no code changes or tests executed.
