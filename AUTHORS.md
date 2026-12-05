# Authors and contributions

## Scientific implementation

**Pengyang Zhang** is the sole human author of the three original scientific analysis programs: `src/indep_mechanics.py`, `src/run_stage1_and_stage2.py` and `src/run_sensor_scale_once.py`. The scientific implementation includes geometry reconstruction, equilibrium assembly, SVD rank/null-space target diagnostics, LP interval inversion, witness construction and sensor-scale analysis.

## Necessary supporting programs

The four retained supporting programs are `src/output_safety.py`, `scripts/postprocess_common.py`, `scripts/build_conditional_boundary_budget.py` and `scripts/summarize_halfwidth_thresholds.py`. They provide safe output handling, shared file operations, the conditional-budget calculation and threshold statistics. They originate in the project archive-preparation workflow; the retained development history and AI-assisted preparation are documented in the per-file register. No additional human scientific-code author is inferred or invented for those tools.

The project author has explicitly approved all seven enumerated programs for distribution under the scoped [MIT License](LICENSE). That authorization concerns licensing and does not change the contribution history or attribute the original scientific algorithms to the supporting-tool workflow. The four optional export, extraction, launch and package-verification programs excluded in rc.4 remain outside this public scope.

## Associated manuscript

The manuscript authors are **Pengyang Zhang, Shunli Wang and Juan Zhang**. Manuscript coauthorship is recorded separately from scientific-code authorship. The correspondence baseline is main manuscript DRAFT07-R4 and Supporting Information DRAFT03.

## Experimental data and derived results

Original experimental data: **Feron, Jonas; Bertholet, Alex; Latteur, Pierre (2022)**, *Replication Data for: Experimental testing of a tensegrity simplex: self-stress implementation and static loading*, Open Data @ UCLouvain, V2, https://doi.org/10.14428/DVN/CDLVFV, CC BY-SA 4.0.

The study's calculations and processed result materials have separate [CC BY-SA 4.0 attribution and transformation notices](LICENSES/DATA_LICENSE_NOTICE.md). The software MIT grant is not extended to these result files.

## AI-assisted preparation

Codex assisted the archive-preparation, source tracing, documentation and publishing workflow. Such assistance is acknowledged separately; AI tools are not listed as human scientific-code authors or copyright holders. No scientific calculation or result was changed for this publication candidate.
