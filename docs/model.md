# FARSITE: model and integration guide

FARSITE (Fire Area Simulator), developed by Mark Finney, simulates the growth of surface and crown fires across heterogeneous landscapes under changing environmental conditions.

## Formulation and scientific context

Fire fronts advance through vector wave-front propagation using Huygens-style elliptical growth and linked fire-behaviour models.

Finney’s 1998 report documents model structure and evaluation. The shared literature includes the surface spread and vector propagation foundations; later applications should be read against the implementation and weather assumptions they used.

## Inputs and outputs

**Inputs.** Landscape terrain, surface fuel and canopy layers; time-varying weather and winds; fuel moisture; ignition; burn periods and selected spotting and crown-fire options.

**Outputs.** Time-stamped fire perimeters and gridded fire-behaviour products. Preserve simulation start, burn periods, coordinate reference system and perimeter timestamps when exporting.

## Scope and limitations

Empirical submodels and fuel classifications constrain transfer to unfamiliar fuel complexes. Weather interpolation, spotting and suppression assumptions affect results. FARSITE should not be substituted for constant-condition MTT without documenting the change.

Published evaluation belongs to the scenario, implementation and observations tested.
The synthetic square example in this repository checks interchange mechanics; it is
not a FARSITE simulation or a measure of predictive accuracy.

## Obtain and verify the engine

Obtain the exact FARSITE implementation through the official fire-model distribution. Pin the executable version, platform and manuals; run its supplied example and verify the perimeter export path before integration.

**Access and rights.** Use the terms distributed with the exact executable/source release. Government authorship of the research report does not by itself clear every software dependency or dataset.

These are upstream setup requirements, not an automated installation supplied here.
Keep the simulator separate from the shared Python contract package. The baseline
container currently runs contract tools only.

## Burnament adapter boundary

Use `farsite` as the `model_id` in a genuine FARSITE run manifest. Keep
`model_id: synthetic` in the shared example so that a fixture cannot be mistaken for
model evidence. Record the engine version/commit, executable checksum, complete
configuration, hardware, runtime and input provenance for real runs.

1. Prepare the native inputs described above; retain source, access method, format,
   license, required citations, units and checksums. No model data is downloaded by
   this documentation update.
2. Run a documented upstream reference case and preserve its logs before adapting
   a tournament scenario. Record numerical resolution and any configuration changes.
3. Convert the native output to cumulative burned-area polygons at the requested
   elapsed seconds. Declare CRS, no-data handling, threshold, holes and boundary
   clipping. Never substitute an intensity or probability map for burned area.
4. Validate the resulting manifest and polygons with the [shared contract](contract.md),
   then return a provenance-preserving bundle through [coordination](coordination.md).

**Current implementation:** shared validation, polygon normalization and request/return
handling exist. A native/component smoke now runs locally; see [native setup](native.md). An end-to-end historical benchmark adapter and scientific validation remain pending.

The template also carried an [ELMFIRE historical importer](elmfire-import.md).
It is retained as inherited tooling and is not a native adapter for this model.

## Authoritative starting points

- [FARSITE model report](https://doi.org/10.2737/RMRS-RP-4)
- [Official fire modelling software](https://research.fs.usda.gov/firelab/products/dataandtools)

[References and citing literature](literature.md) record the seed publications and
the scope of the citation search. Sources reviewed on 2026-12-04.

## Native setup update — 2026-12-05

See [native execution](native.md) for the locally verified engine/component smoke, version, build adaptations, receipts and remaining adapter/accuracy gaps. Earlier setup descriptions above describe the integration boundary; they do not replace the dated native execution record.
