# Burnament · FARSITE

FARSITE (Fire Area Simulator), developed by Mark Finney, simulates the growth of surface and crown fires across heterogeneous landscapes under changing environmental conditions.

This repository houses the Burnament integration and documentation for **FARSITE**.
It currently contains shared contract tools and synthetic fixtures; the upstream
simulator and real model runs are not bundled.

Read the [model guide](docs/model.md) for formulation, native inputs/outputs, upstream
setup, access terms and limitations, and the [literature review](docs/literature.md)
for foundational publications, references and citing works.

```sh
python -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
firebench validate examples/run.json
firebench normalize examples/run.json examples/perimeters.geojson results/demo
pytest
mkdocs serve
```

`results/demo` contains polygons, metrics, the original manifest and QA. Use a fresh
output directory for every run. The example uses placeholder provenance and is not
eligible for tournament analysis.

| Location | Purpose |
| --- | --- |
| `src/firebench/` | Shared validation, normalization CLI and packaged JSON Schema |
| `src/elmfire_adapter/` | Inherited optional ELMFIRE utility; not this model’s adapter |
| `examples/` | Small synthetic inputs; no external data |
| `tests/` | Contract, geometry, metrics and CLI checks; 90% coverage floor |
| `data/` | Local staged inputs (ignored); manifests carry provenance |
| `results/` | Local immutable run bundles (ignored) |
| `containers/model/` | Non-root baseline container; customize for the engine |
| `infra/` | Cloud execution and data lake conventions |
| `docs/` | Human-readable website source |

Start with [the FARSITE onboarding guide](docs/getting-started.md), then implement the
[adapter and comparison contract](docs/contract.md). See [operations](docs/operations.md)
for CI, cloud, security and template maintenance. Decisions are in [CHANGELOG.md](CHANGELOG.md).

Use `farsite` for real model manifests. The shared example intentionally remains
`synthetic`. Native engine integration is described in [the model guide](docs/model.md).
Keep the contract version consistent across repositories.
Enable GitHub Pages under Settings → Pages → Source: GitHub Actions. Deployments run
from `main`; no separate Sites hosting is required. Use branch protection to require
CI before merging and configure dependency/security alerts in repository settings.

Tournament direction comes from the separate
[administration repository](https://github.com/Burnament/administration-). See
[request/return coordination](docs/coordination.md) and the
[inherited ELMFIRE utility](docs/elmfire-import.md), which is not a native adapter for this model.

[Competition readiness and actual review results](docs/competition-readiness.md) — fixed-horizon native cases, historical input access, container verification and remaining approval gates.
