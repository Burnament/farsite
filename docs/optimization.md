# Benchmark-specific exploration

These are bounded local searches, **not accepted tournament entries**. Administration orchestrates calls, this repository owns native preparation/output conversion, data supply supplies bounded source subsets, and analytics recomputes geometry diagnostics. No historical skill, ROI or scientific validation is inferred from a smoke or an idealized case.

Install this repository’s `native` optional dependencies for preparation/export; the shared-input preparation also needs data supply’s `streams` dependencies. Administration’s coordinator defaults to the active Python interpreter and accepts `--python` explicitly.

## Reproduce the first pass

1. Build/install the pinned engine described in [native setup](native.md). Preserve the original runtime. Obtain the tiny shared weather subset with administration's `automation/prepare_search_inputs.py`, which calls data supply's lazy gridMET adapter for three August 2020 days and a bounded Colorado window.
2. Run `python automation/prepare_search.py --shared PATH --candidate half-v0 --objective half --variant 0`. Supported first-pass objectives are `half`, `two_thirds`, `largest`, `fastest` and `compute`, each with variants 0/1. Candidate directories are immutable. These are idealized/sample landscapes conditioned on observed daily variables, not reconstructions of the sampled weather location.
3. Execute the resulting case through the model-owned native entry point, with a fresh `results/` destination. WRF uses `run_native_container.py --case PATH`; other models use `run_native.py --case PATH` and an explicit engine root when needed. Administration's `automation/explore_models.py` coordinates the first pass and preserves per-attempt receipts/ledgers.
4. Run `python automation/export_search.py --run RUN --output RUN/geometry-probe`. The standardized diagnostic package contains polygons, declared metre-coordinate semantics, native/output/geometry hashes and measured accounting. It is deliberately separate from the accepted-run contract; local-coordinate identity and empty initial snapshots are not hidden.
5. Evaluate with analytics' `burnament_analytics.exploration`. It verifies receipt/accounting bindings and recomputes area/perimeter from polygons, uses an anchored zero-intercept diagnostic only with six nonempty snapshots and a tenfold area range, and rejects noncumulative/censored data. Its descriptive per-model selections never enter official scoreboards.

## Search boundaries

The first pass uses two candidates per objective. Half/thirds trials examine geometry response, largest/fastest examine extent/expansion, and compute trials keep their forcing identical while changing numerical controls where supported. Daily gridMET wind is converted explicitly from m/s; temperature and humidity retain documented native conversions. Other sample weather codes, fuel moisture assumptions and idealized atmospheric profiles remain disclosed model assumptions. Some initial candidates combine wind from one sampled day with temperature/humidity/fuel moisture from another; these are expressly constructed forcing scenarios, not coherent observed weather reconstructions. No future FIRED footprint or completed-fire VASE feature is supplied as a predictor.

`refine_search.py` reproduces v2/v3 candidates from their prepared v0 seed for ELMFIRE, Cell2Fire and FARSITE. Later adaptive controls and unsuccessful proposals are recorded in the dated evidence summary. Never change a fitting window or observation time to improve a displayed target match. Source changes, seeds, input variants, numerical tolerances and failed attempts belong in the record.

## Native semantics and actual refinements

The upstream LCP metadata explicitly declares metres and a custom WFDSS Albers CRS. Arrival values are converted from elapsed minutes to seconds and truncated to 120 minutes, with 10-minute snapshots. The original polygon ignition exceeds the proposed 900 m² cap. Point-ignition variants produced no resolved spread; a 400 m² square was then tried. One proposal violated the engine constraint that perimeter resolution must be at least distance resolution; the failed runs are retained, and the next proposal respected it.

## Limits before an official entry

The scaling campaign's common fixed window and complete matched cohort have not been met. Historical optimization still needs aligned fuel/forcing/ignition inputs and held-out dated observations. Effective parameter inventories, complete data accounting, rights/scenario review, fixed compute comparisons and ratified campaign settings remain required. Different native probe horizons and hardware are not a cross-model ranking. Raw local engine caches and generated inputs/outputs stay ignored; small sanitized evidence summaries retain hashes and limitations.

See [official rules](tournament-rules.md) and [benchmark goals](benchmark-goals.md).

## Recorded search outcome

The [sanitized local summary](https://github.com/Burnament/farsite/blob/main/evidence/optimization-summary.json) binds candidate selections and all native attempt hashes to the central analytics report. These are per-model exploratory diagnostics, not a cross-model ranking. The [analytics exploration record](https://burnament.github.io/analytics/exploration/) describes the cohorts, failures and remaining eligibility gaps.
