# FARSITE competition readiness

This integration is the pinned **public mbedward FARSITE fork**, not a claim about the latest official executable. Status: **review candidates available; no accepted competition entries**. Source rights/scenario/accounting reviews and campaign ratification remain pending.

The long-run target is now **at least 60 simulation days**. The [JS2 preparation record](js2-compute.md) has a separate long-duration FIRED event and verified input preview; the shorter runs below remain diagnostics.

## What now runs

- A fresh native build path (`automation/build_native.py`) pins the source revision and applies the recorded portability patch without overwriting an existing installation.
- A dedicated native engine Dockerfile (built and run locally on Linux ARM64) lives in `containers/native/`; the inherited `containers/model` remains a contract-tools image and must not be described as the FARSITE engine.
- `prepare_campaign.py` authors a reproducible constant-fuel 60 km square, 30 m, EPSG:32613 landscape with a 400 m² polygon ignition contained in one evaluation cell (900 m² raster support). The coordinates are synthetic placement, not a claim about actual fuels there.
- All forcing variables come from the same gridMET sample day. Daily extrema and wind are deliberately held constant hourly. This is a constructed experiment, not a reconstruction of observed hourly weather.
- `farsite_adapter.arrival` converts explicit elapsed **minutes** to seconds, checks landscape/arrival alignment and CRS, preserves a fixed 24-hour horizon and 10-minute cadence, binds native/input hashes, and flags clipping. It never silently shifts the fitting window or repairs invalid geometry.
- Nine native realizations (three fuels × three declared seeds) have 145 snapshots each. Analytics independently verifies geometry/receipt bindings. The three seed variants in each fuel produced identical geometry; they are not evidence of nine independent environments or effective stochastic replication.

The earlier 18 km-domain trial was boundary-censored. It is retained in the attempt ledger, not scored as a largest/fastest success. The larger v2 cohort was separately declared and used the same domain/window for all nine runs.

## Review outputs

See [sanitized analytics diagnostics](https://github.com/Burnament/farsite/blob/main/evidence/competition-20261206/analytics-diagnostics.json) and the readiness manifest. Local raw native results and standardized review polygons are under `results/review-v2-20261206/`; these are ignored data, not durable public archives. Do not rely on a local path as an artifact-access guarantee for another machine.

| Constant fuel | Realizations | Exploratory exponent | Newly burned area, 24 h | Maximum equivalent-radius rate |
| --- | ---: | ---: | ---: | ---: |
| 1 | 3 | 0.510936 | 347.6835 km² | 0.125914 m/s |
| 4 | 3 | 0.510838 | 584.1720 km² | 0.161236 m/s |
| 8 | 3 | 0.524072 | 0.3051 km² | 0.029205 m/s |

These are scenario-specific diagnostics, not official target-error, historical, efficiency or extreme rankings. Different fuel types are distinct scenarios. The full common scaling area-window endpoint requirement and proposed 1,000-realization cohort are not met. The ⅔ track is measured, but these cases remain much closer to ½. Native CPU time is measured; complete effective parameters, preparation/training/transfer scope and predictive skill yield remain unresolved.

## Reproduce the review cohort

Install `.[native,dev]` and the analytics package. Use the sibling administration checkout for measurement; the engine and consumed weather subset must match the recorded source hashes.

```sh
python automation/build_native.py --destination .local/fresh-engine --jobs 2
# The cohort currently uses the pinned engine at .local/engine.
PYTHONPATH=src:../analytics/src python automation/run_campaign.py \
  --shared /path/to/commons-weather-subset.json --campaign NEW-COHORT-ID
```

Fresh destinations preserve old ledgers and outputs. Reused cases must bind the measured native receipt. The orchestrator is a bounded nine-run review job, not a campaign-dispatch or acceptance bypass. Record new shared inputs and scenarios rather than reusing a date/name with different contents.

## Historical inputs now staged

Development event **FIRED 427976**, 2020-06-01 through 2020-06-08, has six cumulative observed snapshots. It is identified by source-native ID; no incident-name crosswalk is asserted. Eight bounded daily gridMET variables (including circular wind direction), numeric LANDFIRE 2016 fuel/canopy and 2020 topographic layers are available locally with source/subset receipts. The 0.2-degree predictor domain is centered on the first observed state; hidden final geometry did not define the domain.

`prepare_historical.py` obtains a single reference and bounded weather through data supply; `fetch_historical_landscape.py` uses its registered LANDFIRE adapter. The initial NetCDF3 export failed on upstream unsigned metadata; the fixed export preserves selected arrays/coordinates/attributes in small JSON subsets. Earlier failed exports remain recorded locally. No national archive was downloaded.

`prepare_hindcast.py` prepares a **first-observation-initialized development hindcast**, declaring the observed initial footprint, daily weather disaggregation, calendar alignment, moisture/cloud assumptions and unreviewed landscape-unit/vintage interpretation. Future reference polygons are not passed to the engine. This is not an independent ignition forecast or a held-out accuracy claim. FIRED observation dates are not exact ignition times; reconstructed hourly meteorology is not observed hourly forcing.

Raw reference/weather/landscape subsets stay in ignored `results/historical-20261206/`; public receipts describe access and hashes without implying data redistribution approval. Set `BURNAMENT_FIRE_VASE_LAKE` to an existing read-only registered lake mount. No bulk-download fallback is used.

## Historical run outcome

The full seven-day attempt timed out at 240 seconds (239.979 native CPU seconds), without required outputs. A separately declared two-day development prefix completed in 64.822 native CPU seconds. Its output reached the domain boundary, so it is ineligible for official historical ranking. Diagnostic comparison at the two future daily observations gave mean IoU 0.13034 and relative-area skill versus persistence −13.1708 (worse than persistence). This is a development failure signal, not validated historical accuracy. Initial raster area was 5.0427 km² versus 5.1672 km² in the prescribed observed state; that initialization discrepancy and observation resolution must also be reviewed.

The hindcast uses observed future daily meteorology as prescribed retrospective forcing; it is a conditional hindcast, not an operational weather forecast. Raw future fire polygons are kept out of native inputs. Results and the failed full-event attempt remain in the [sanitized evidence](https://github.com/Burnament/farsite/tree/main/evidence/competition-20261206).

## Remaining gates

1. Review exact engine and dependency notices, dataset rights, unit conversions, first-state assimilation and historical cutoff. A circa-2016 layer is not automatically information available before every 2020 forecast.
2. Lock common scenario IDs, source/worker/scoring commits, hardware, budgets, replicates, operator settings and benchmark-specific required windows. Publish approval evidence with real responsible reviewers.
3. Complete the effective parameter/default/fuel-coefficient inventory; do not count only input switches as the model's entire parameter complexity. Review resource/data boundaries, including preparation and failed work.
4. Curate independent events/forcing and a held-out cohort; satisfy size-bin and replication requirements when adopted. Preserve non-spreading, failed and censored cases.
5. Archive accepted native and standardized artifacts durably, then submit through administration's fail-closed intake. Proposed rules cannot admit ranked results.

[Native setup](native.md) · [Optimization history](optimization.md) · [Admin status](https://burnament.github.io/administration-/model-status/)

## Native build automation

The manual **Build pinned FARSITE native engine** workflow builds the actual simulator and uploads image/executable identity records. It does not replace the shared model worker, run simulations, publish an image or grant approval. The initial clean container build exposed CRLF patch-context differences; applying the existing patch with whitespace-tolerant context fixed the build without changing its intended edits. Base OS/compiler versions still need campaign pinning before repeatable numerical comparisons.
