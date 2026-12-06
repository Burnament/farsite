# Sixty-day FARSITE runs on JS2

The target is **at least 60 simulation days**. Two-day and 24-hour cases are diagnostic controls only, not substitutes for the long-fire benchmark. Simulation duration and compute wall time are separate quantities.

## Prepared long case

`config/long-campaign.json` describes FIRED event **429894**, observed 2020-08-15 through 2020-10-18 (65 calendar days). The registered archive supplies61 observed snapshots over that span; missing dates are not interpolated. A 60-day rollout ends2020-10-14. This is a development case initialized from the first observed burned state, not an independently known ignition or held-out accuracy claim.

- Domain: fixed 90 × 90 km square centered on the first observed state; EPSG:32610, 30 m grid, 9 million cells. Future burn geometry did not set the domain. Censoring remains an eligibility check, not something this domain size guarantees away.
- Landscape: eight numeric layers via nine bounded windows per layer. Each window is capped at 1 million pixels; no national archive is fetched.
- Weather: eight variables over 61 inclusive daily dates and the full domain. Requests are split into single-year, at-most 31-day windows; gaps and duplicate dates are rejected. Preserve raw gridded subsets even though the present FARSITE RAWS preparation averages them spatially.
- Native integration: 10-minute timestep. The historical review export currently uses daily snapshots; the long plan also declares600-second scaling/speed observation support. Both schedules are bound in `case-with-tracks.json`. Use `export_js2.py --track historical`, `--track scaling` or `--track speed` with separate output destinations. Campaign review is still required before formal comparisons.
- Prepared inputs: `.local/engine/burnament-long-20261206/fired-429894-60d/`.
- Hash-verified local dispatch preview: `results/js2-staging/fired-429894-60d-tracks-preview/`. It is explicitly **not dispatchable**, since model/control source changes are not yet published and the JS2 runner has not been registered.

The actual 60-day native simulation has **not run**. Existing live results remain the shorter diagnostic cohort. Rights, source vintages, landscape units, initial-state/calendar alignment and daily-to-hourly forcing assumptions remain review items.

## Reproduce preparation

Install FARSITE native extras, data supply streams and the sibling admin checkout. Point `BURNAMENT_FIRE_VASE_LAKE` at the existing registered read-only lake. Use fresh output directories.

```sh
PYTHONPATH=src:../data_supply/src python automation/prepare_historical.py \
  --horizon-days 60 --event 429894 --epsg 32610 \
  --domain-plan config/long-campaign.json \
  --output results/NEW-weather --fetch-weather
PYTHONPATH=src:../data_supply/src python automation/fetch_historical_landscape.py \
  --allow-tiled --plan config/long-campaign.json --output results/NEW-landscape
python automation/prepare_hindcast.py --horizon-days 60 \
  --weather results/NEW-weather --landscape results/NEW-landscape \
  --output .local/engine/NEW-long-case
```

Daily wind direction is circularly averaged; hourly temperature/humidity are disclosed sinusoidal reconstructions, not observed hourly meteorology. A real operational forecasting test would require a reviewed weather forecast and its issue-time cutoff.

## External execution and return

Administration owns `.github/workflows/js2-farsite.yml`, the staging/verifier/executor `automation/js2_farsite.py`, and the fixed in-container process measurement helper. The workflow checks out a full model commit, verifies a pre-staged case and every input checksum, builds the native CPU image on the JS2 architecture, and runs the fixed FARSITE entry point with a read-only input mount, writable result mount, CPU/memory limits and native process measurement. Preview jobs are rejected.

Only small job/measurement records return as GitHub artifacts. Native rasters, perimeters and logs remain on the operator-configured persistent volume. CyVerse archival is a separate operator-configured transfer with rights and completion checks; no shared hackathon destination or credentials are inherited. `COMPLETE` is written only after successful execution and required outputs. Failed/time-limited runs retain their evidence without a completion marker.

`automation/export_js2.py` validates the returned completion/job/input identities, creates the model-owned unranked native receipt and calls the same FARSITE exporter. Export serializes snapshots incrementally and hashes files in chunks so a long sequence does not require all geometries or a large geometry file in memory. Independent analytics judging and admin acceptance still follow.

See the [admin JS2 runbook](https://burnament.github.io/administration-/js2-compute/) for registration and dispatch. The source pattern was located through the [ESIIL hackathon](https://github.com/CU-ESIIL/HDR-ML-Hackathon-2026), which links to a self-hosted runner in the Imageomics challenge fork. Its GPU-specific training commands are not part of this CPU workflow.

The current native calendar validator accepts within-year windows; cross-year source weather is supported, but native year rollover must be validated before a cross-year job is admitted. No source/input is silently truncated to satisfy that limitation.
