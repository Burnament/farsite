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
