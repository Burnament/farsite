<div class="eyebrow">BURNAMENT / FARSITE</div>

# FARSITE

**Time-varying perimeter growth.** FARSITE (Fire Area Simulator), developed by Mark Finney, simulates the growth of surface and crown fires across heterogeneous landscapes under changing environmental conditions.

[Model guide](model.md){ .md-button .md-button--primary }
[Research & citations](literature.md){ .md-button }

## How this model works

Fire fronts advance through vector wave-front propagation using Huygens-style elliptical growth and linked fire-behaviour models.

**Comparison context.** Empirical submodels and fuel classifications constrain transfer to unfamiliar fuel complexes. Weather interpolation, spotting and suppression assumptions affect results. FARSITE should not be substituted for constant-condition MTT without documenting the change.

[Upstream documentation and software](model.md#authoritative-starting-points)

!!! info "Integration status · shared tools ready"
    This is the Burnament model integration repository, separate from upstream
    FARSITE. A pinned native/component smoke has executed locally; see [native setup](native.md). Historical benchmark adaptation and validation remain pending. The example below
    uses synthetic polygons and does not measure FARSITE skill.

[Run the contract example](getting-started.md) · [Read the shared contract](contract.md)

## From inputs to comparison

<div class="grid cards" markdown>

- **Discover & record**

    Stream or subset input assets. Preserve sources, licenses, citations and exact checksums.

- **Run & reproduce**

    Capture parameters, seed, code commit, container digest and execution environment.

- **Measure & inspect**

    Validate polygon snapshots, calculate area and perimeter, and retain QA with each run.

- **Connect & compare**

    Publish immutable bundles to a shared lake. Join standardized rows across model repositories.

</div>

## Synthetic interchange demonstration

The demonstration grows a square from 100 to 300 metres on a side. Its area increases
from 10,000 to 90,000 m² while its perimeter increases from 400 to 1,200 m.

![Synthetic perimeter versus area: three square snapshots with increasing area and perimeter.](assets/perimeter-area.svg)

[Inspect the example and QA](examples.md)

## What every model contributes

A model adapter supplies elapsed-time polygon snapshots in a declared projected CRS.
The shared layer produces comparable metrics and a provenance-preserving bundle.
The tournament analysis must also match scenario, observation time, resolution and
measurement conventions before drawing conclusions.

[Set up this model integration](getting-started.md) · [Data lake and operations](operations.md)

## Competition preparation

The [readiness record](competition-readiness.md) links new fixed-horizon native review candidates, historical input staging and remaining acceptance gates. These results remain unranked.
