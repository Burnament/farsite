# Native execution and resource reporting

Current setup: **native-smoke-verified**. public Linux fork with two documented portability fixes; adapted flatland smoke.

```sh
python automation/run_native.py --status
```
When a reviewed case and engine are available:

```sh
python automation/run_native.py --engine-root /path/to/pinned-engine --output results/native-001
```

The model-owned entry point uses administration's reviewed `automation/measure_native.py`
(`BURNAMENT_ADMIN_ROOT` can select that checkout). It records engine/executable/input
identities, wall and local process-tree CPU seconds, peak process RSS, declared
parameter dimensions and logical dataset/version counts. It preserves nonzero exits,
timeouts and missing expected outputs. Unknown effective defaults, GPU/remote costs,
training/preparation costs and transferred bytes remain unknown. Staged input size is
not the same as network transfer. Native runs are local ignored artifacts.

A successful smoke run does not establish model accuracy, a historical reconstruction
or eligibility for a leaderboard. `farsite` remains unranked until native outputs are
converted with a reviewed observation operator, accepted by administration and scored
on a locked matched analytics campaign. Smoke cases are different workloads and
must not be ranked against each other by their raw timing.

Report a reviewed run's `accounting` under `manifest.parameters.accounting` before
normalization/receipt creation; never alter an accepted bundle. The
[analytics accounting policy](https://burnament.github.io/analytics/efficiency/)
defines separate simplicity, compute, data and predictive skill-yield boards.
Declared-only command-line/namelist inventories cannot earn an effective-parameter
rank. Review and complete the defaults/learned-parameter inventory first.

Use [data_supply](https://burnament.github.io/data_supply/) for bounded common
inputs and source receipts. Keep future FIRED geometry and completed-fire VASE
properties in evaluation, apart from predictive inputs.

## Reproduce the public-fork smoke

The ignored engine uses `mbedward/farsite` commit `4537d60ab013fa91d0b49d8efb385ffb1b3ddd13`. Apply the checked-in `patches/farsite-portability.patch`: portable binary file copy replaces Linux-only sendfile, and an invalid pointer/integer comparison becomes a null check. Build all objects in `src` with `make -B -j2 CC=/opt/homebrew/bin/g++-15 'CFLAGS=-c -std=c++11 -O2 -DUNIX -Wno-deprecated -fmax-errors=3'`; rebuilding every object avoids a mixed-compiler ABI.

`config/native-case.json` adapts the upstream flatland sample to 30 minutes, with explicit generated config and output directories. Run `python automation/run_native.py --output results/NEW-ID`. The tested result included perimeter shapefiles and 20 positive arrival-time cells. [Sanitized receipt](https://github.com/Burnament/farsite/blob/main/evidence/native-smoke.json) records the source patch hash and declared-only accounting. This public fork is not the latest official FARSITE binary; its federal-work/BSD notices do not establish the terms of other distributions.

## Expanded preparation

Use [competition readiness](competition-readiness.md) for fresh pinned builds, the dedicated native container, fixed-horizon case preparation, hash-bound FARSITE arrival export and historical development inputs. The old 30-minute sample remains a smoke only.
