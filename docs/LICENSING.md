# Licensing by material

| Material | Exact scope | License/status |
| --- | --- | --- |
| Original scientific programs | `src/indep_mechanics.py`, `src/run_stage1_and_stage2.py`, `src/run_sensor_scale_once.py` | MIT |
| Necessary supporting programs | `src/output_safety.py`, `scripts/postprocess_common.py`, `scripts/build_conditional_boundary_budget.py`, `scripts/summarize_halfwidth_thresholds.py` | MIT, explicitly approved by the project author |
| Computational/processed result material | 16 core output files and two table maps enumerated in `DERIVED_RESULTS_LICENSE_MAP.json` | CC BY-SA 4.0, with source attribution and transformation history retained |
| Original experimental workbooks | Official UCLouvain V2 members; not distributed here | Provider's CC BY-SA 4.0 terms |
| Configuration and other documentation | Outside the seven-program and 18-result scopes above | No automatic relicensing by either grant |

The [root LICENSE](../LICENSE) lists exactly seven source files. It does not grant MIT rights to the data or result tables. [AUTHORS.md](../AUTHORS.md) distinguishes scientific-code authorship from necessary support-tool contributions and AI-assisted preparation; the author-approved MIT decision does not reassign that history.

The confirmed [data notice](../LICENSES/DATA_LICENSE_NOTICE.md), [CC BY-SA 4.0 legal text](../LICENSES/CC-BY-SA-4.0.txt) and [source/transformation map](DERIVED_RESULTS_LICENSE_MAP.md) remain unchanged. The original source is Feron, Bertholet and Latteur (2022), Open Data @ UCLouvain, V2, https://doi.org/10.14428/DVN/CDLVFV. The data notice does not apply CC BY-SA to scientific or supporting source code.

The four optional copying, launch and package-verification utilities excluded in rc.4 remain outside the public candidate. The public file boundary is fixed in [PUBLIC_SCOPE.md](PUBLIC_SCOPE.md).

## Automatic archive metadata

The `.zenodo.json` software-license field is `mit`, identifying the seven enumerated source programs. Its description and notes retain CC BY-SA 4.0 for the 18 result materials and do not extend MIT to them. Original experimental workbooks remain external. The archive creator list follows the final manuscript; `CITATION.cff` separately credits the original scientific implementation. The v1.4.0 archive is public at version DOI [10.5281/zenodo.24860983](https://doi.org/10.5281/zenodo.24860983), with Concept DOI [10.5281/zenodo.24860982](https://doi.org/10.5281/zenodo.24860982). The associated manuscript DOI remains unassigned. The `.zenodo.json` file records the metadata supplied before the v1.4.0 DOI was minted; future software versions will receive their own version DOI.
