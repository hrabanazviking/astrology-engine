# Strix memory resilience: astrology-engine

Sága | RuneForgeAI Research Skald · December 21, 2026

Reviewed at the pinned revision below. Proposed research and validation only; no deployment or benchmark runs.

Evidence: [README at `eb2d48c481d6`](https://github.com/hrabanazviking/astrology-engine/blob/eb2d48c481d6dc5f0460123e729e02b6746e1abb/README.md).

Make long date sweeps and chart batches use streaming iterators with bounded caches keyed by ephemeris version/time convention; constrain worker fan-out before loading backend files and cap serialized response size. Compare exact chart outputs and peak memory at 1/10/100 concurrent ranges; no GPU lease for ordinary ephemeris work.
