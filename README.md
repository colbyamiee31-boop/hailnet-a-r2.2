# HailNet-A* R2.2

**Target-level force identifiability and interval inversion under unknown boundary actions.**

HailNet-A* combines three-dimensional equilibrium mechanics, singular value decomposition and linear programming to determine which member-force quantities are supported by multistate observations. This repository brings together the scientific implementation, frozen computational results and reproducible table-generation tools for a six-node tensegrity simplex study.

## Research Overview

Member-force estimation becomes ambiguous when an unmeasured support action can reproduce the effect of a member force. Adding load states may improve precision while leaving this structural ambiguity intact. HailNet-A* studies these two questions together: **is a specified force target identifiable, and how tightly can the observations bound it?**

The study uses four experimental sequences from the [UCLouvain tensegrity dataset](https://doi.org/10.14428/DVN/CDLVFV), with 48 recorded configurations and 44 non-reference loading platforms. CT1 and CV1 provide the force observations; CT2 and CV2 provide held-out comparisons. An unknown signed guide-parallel action is represented separately in each state.

## Scientific Contributions

- A target-level null-space test separates structural identifiability from numerical interval width.
- A joint multistate formulation treats reference forces as latent variables and combines equilibrium, observed force increments and physical force bounds.
- Constructive CB2 witness pairs demonstrate how indistinguishable observations can coexist with different target forces.
- Archived LP projections quantify information gained from additional states and support a direct comparison with held-out force increments.
- Measurement-design analysis relates complete signed guide-action observation to the single-state rank deficiency and its conditional force-uncertainty budget.

These contributions are evaluated for the measured simplex geometries and stated boundary model. The implementation exposes the mechanics and optimization steps for inspection and adaptation.

## Computational Framework

```text
Experimental workbooks + frozen configuration
  -> geometry reconstruction and equilibrium assembly
  -> M1 single-state / M2 joint multistate operators
  -> SVD target-null-space diagnostic + HiGHS LP projections
  -> witnesses, force intervals and held-out comparisons
  -> CSV summaries and manuscript tables
```

See the [algorithm and call graph](docs/ALGORITHMS.md) for the actual functions, inputs and outputs.

## Core Algorithms

| Component | Implementation | Purpose |
| --- | --- | --- |
| Geometry and equilibrium | `src/indep_mechanics.py` | Read measured geometry, assemble member equilibrium and external loads |
| SVD and target projection | `svd_rank_and_null` | Determine rank and project a specified target onto the numerical null space |
| Interval inversion | `solve_lp_interval` | Minimize and maximize target force over the LP feasible set using HiGHS |
| M1 and M2 analysis | `src/run_stage1_and_stage2.py` | Single-state diagnostics, joint-state witnesses, target and reference-force projections |
| Sensor-scale sensitivity | `src/run_sensor_scale_once.py` | Compare the archived baseline with a changed cross-state sensor scale |

M2 uses the same equilibrium and force bounds across its target projections. A reporting half-width of 50 N is an illustrative study criterion, applied after interval calculation. The threshold script also reports 100, 150, 200 and 300 N.

## Core Results

| Result | Records | File in `data/core_results/` |
| --- | ---: | --- |
| State-level equilibrium diagnostics | 48 | `V3_1/indep_48_balance_residuals.csv` |
| CB2 constructive-witness diagnostics | 44 | `V3_1/indep_44_witnesses_verification.csv` |
| M2 target-force increment projections | 132 | `V3_1/indep_132_gate_verification.csv` |
| Held-out CT2/CV2 interval comparisons | 88 | `heldout/heldout_intervals_88.csv` |
| Absolute reference-state force projections | 24 | `V3_1/m2_initial_prestress_feasibility.csv` |

The archived witness diagnostics pass at all 44 platforms. All 88 held-out increments fall inside their M2 intervals; none meets the 50 N half-width criterion. At 150, 200 and 300 N, 17, 39 and 78 of the 88 targets meet the respective criterion. The 88-row file is a direct view of the frozen 132-row result, with source-row references.

Additional files document 48 geometry/null-direction diagnostics, Low-sequence state growth, sensor-scale sensitivity and conditional guide-action budgets. [Result descriptions](docs/RESULTS.md), the [field dictionary](docs/DATA_DICTIONARY.csv) and [paper correspondence table](docs/MANUSCRIPT_CODE_DATA_MAP.csv) explain their meaning and provenance.

## Repository Structure

```text
src/                  Scientific mechanics and analysis entry points
scripts/              Conditional-budget and threshold-statistics calculations
config/               Frozen protocols, workbook identities and sensor scales
data/core_results/    Frozen outputs and clearly identified tabular views
data/raw/             Instructions for obtaining the external experimental inputs
docs/                 Algorithms, data dictionary, provenance and reproduction guide
AUTHORS.md            Scientific-code authorship and utility contributions
CITATION.cff          Machine-readable software citation
requirements.txt      Inherited scientific dependency pins
SHA256SUMS.txt         Distributed-file checksums
```

## Installation

Use Python 3.11 or later. Create an isolated environment, activate it using your platform's command, then install the scientific dependencies:

```bash
python -m venv .venv
# Windows PowerShell: .venv/Scripts/Activate.ps1
# Linux/macOS: source .venv/bin/activate
python -m pip install -r requirements.txt
```

The tabular postprocessing tools use only the Python standard library. The dependency pins and recorded environment evidence are explained in [Environment](docs/ENVIRONMENT.md).

## Reproducibility

The public calculation scope is fixed in [PUBLIC_SCOPE.md](docs/PUBLIC_SCOPE.md). Scientific execution uses the original entry points directly, with an explicit external-workbook directory and new output directories. See [Reproducibility](docs/REPRODUCIBILITY.md) for environment-variable settings and run order.

```bash
python src/run_stage1_and_stage2.py
python src/run_sensor_scale_once.py
```

Two retained calculation entries reproduce the conditional guide budget and threshold counts from the archived inputs, each into a new directory:

```bash
python scripts/build_conditional_boundary_budget.py --output runs/budget_01
python scripts/summarize_halfwidth_thresholds.py --output runs/thresholds_01
```

The 24 reference-force projections are generated by the baseline scientific entry. The 88-row held-out view and manuscript table maps are already included; their copying/export utilities are outside the frozen public calculation scope. Use `SHA256SUMS.txt` for file identities and the provider/member hashes in the provenance table when obtaining experimental inputs.

## Data Provenance

Feron, Jonas; Bertholet, Alex; Latteur, Pierre (2022). *Replication Data for: Experimental testing of a tensegrity simplex: self-stress implementation and static loading*. Open Data @ UCLouvain, V2. **[doi:10.14428/DVN/CDLVFV](https://doi.org/10.14428/DVN/CDLVFV)**.

Download the experimental archive from the official dataset. The [provenance guide](docs/DATA_PROVENANCE.md) identifies the exact four archive members, their expected local names and SHA-256 values. Raw workbooks remain available from the original provider. The derived CSVs here retain their scientific output values; their computation lineage is recorded in [RESULT_INDEX.csv](docs/RESULT_INDEX.csv).

## Citation

Scientific analysis code: **Pengyang Zhang**, *HailNet-A\* R2.2: Target-level force identifiability and interval inversion*, version 1.4.0, released on 5 December 2026 and archived on Zenodo. Cite the versioned record using [doi:10.5281/zenodo.24860983](https://doi.org/10.5281/zenodo.24860983); the [Concept DOI](https://doi.org/10.5281/zenodo.24860982) resolves to the evolving record. Pengyang Zhang’s author-provided ORCID is [0000-0001-9451-8764](https://orcid.org/0000-0001-9451-8764). Use [CITATION.cff](CITATION.cff) for software citation.

Associated manuscript: Pengyang Zhang, Shunli Wang and Juan Zhang, *Multistate member-force identifiability and measurement design under unknown boundary actions: A tensegrity simplex study*. The current manuscript candidate corresponds to main manuscript DRAFT07-R8 and Supporting Information DRAFT05. The associated manuscript has not yet been assigned a DOI. See [Citation](docs/CITATION.md) for the distinction between software, manuscript and original-data citations.

## License and Attribution

The three scientific programs and four necessary supporting programs enumerated in [LICENSE](LICENSE) are available under the **MIT License**, as approved by the project author. Pengyang Zhang is the sole human author of the original scientific analysis code; supporting-tool contributions and AI-assisted preparation are described separately in [AUTHORS.md](AUTHORS.md).

The 16 core result files and two result-table maps have a separate **CC BY-SA 4.0** [data notice](LICENSES/DATA_LICENSE_NOTICE.md), preserving the UCLouvain V2 dataset attribution, DOI and documented transformations. MIT is not applied to these data files, and CC BY-SA is not applied to the source code by that notice.

Zenodo automatic archiving metadata are supplied in [`.zenodo.json`](.zenodo.json), using the final manuscript creator order and affiliations. That archive creator list is separate from original scientific-code authorship. The GitHub [v1.4.0 Release](https://github.com/colbyamiee31-boop/hailnet-a-r2.2/releases/tag/v1.4.0) is published, and its Zenodo version record is public at [doi:10.5281/zenodo.24860983](https://doi.org/10.5281/zenodo.24860983). The associated manuscript has not yet been assigned a DOI.
