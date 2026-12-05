# Derived-result license and source map

All 16 files under `data/core_results/` are existing computational/processed outputs. The two existing manuscript table maps are also listed explicitly. These 18 files are not 18 independent experiments or newly calculated results. No raw third-party workbook or full original experimental table is distributed.

| File | Records | Material class | Original calculation / processing | Experimental sequence sources |
| --- | ---: | --- | --- | --- |
| `data/core_results/geometry/boundary_budget_summary.json` | aggregate JSON | aggregate of computational and processed records | Aggregate conditional budgets and geometric coefficients; legacy witness field is not the primary V3.1 44-witness evidence | low, high, CT3, CV3 |
| `data/core_results/geometry/conditional_boundary_budget.csv` | 176 | conditional calculation on processed geometry | 176 conditional budgets from signed directions and frozen guide-bound scenarios; other uncertainty terms assumed exact | low, high, CT3, CV3 |
| `data/core_results/geometry/geometry_null_direction_48.csv` | 48 | processed geometry and independent diagnostics | Geometry reconstruction, member direction normalization, null-direction and single-state observation-rank diagnostics | low, high, CT3, CV3 |
| `data/core_results/heldout/heldout_intervals_88.csv` | 88 | processed view of experimental comparisons and model results | Select 88 CT2/CV2 rows from frozen 132-row output; retain exact numeric strings and source row numbers | low, high, CT3, CV3 |
| `data/core_results/postprocessing/halfwidth_threshold_summary.csv` | 25 | aggregate postprocessing of model results | Count 88 archived CT2/CV2 half-widths at 50/100/150/200/300 N by sequence and pooled population | low, high, CT3, CV3 |
| `data/core_results/sensitivity/GATE_AND_INTERVAL_COMPARISON_132.csv` | 132 | processed experimental comparisons and model results | Compare baseline sqrt(2)a_j and 2a_j model projections, target diagnostics and archived held-out increments | low, high, CT3, CV3 |
| `data/core_results/sensitivity/HELDOUT_COVERAGE_AND_WIDTH_SUMMARY.csv` | 7 | aggregate of computational and processed records | Summarize archived baseline and sensor-scale sensitivity held-out target records | low, high, CT3, CV3 |
| `data/core_results/sensitivity/PLATFORM_COMPARISON_44.csv` | 44 | independent calculation on experimental inputs | Compare 44 baseline/sensitivity platform feasibility outcomes and CB2 intervals | low, high, CT3, CV3 |
| `data/core_results/sensitivity/SCALE_ISOLATION_CHECK.csv` | 8 | processed working scale metadata | Record sqrt(2)a_j versus 2a_j cross-state scales for CT1/CV1 under frozen configuration | low, high, CT3, CV3 |
| `data/core_results/sensitivity/SUMMARY.json` | aggregate JSON | aggregate of computational and processed records | Summarize archived sensor-scale sensitivity outputs | low, high, CT3, CV3 |
| `data/core_results/sensitivity/WITNESS_COMPARISON_44.csv` | 44 | independent calculation on experimental inputs | Compare baseline and 2a_j sensitivity witness diagnostics at 44 platforms | low, high, CT3, CV3 |
| `data/core_results/V3_1/indep_132_gate_verification.csv` | 132 | processed experimental comparisons and model results | M2 SVD target diagnostics and LP force-increment projections; reference subtraction for held-out comparisons | low, high, CT3, CV3 |
| `data/core_results/V3_1/indep_44_witnesses_verification.csv` | 44 | independent calculation on experimental inputs | CB2 null-direction pair construction and recorded feasibility/operator-difference diagnostics at 44 platforms | low, high, CT3, CV3 |
| `data/core_results/V3_1/indep_48_balance_residuals.csv` | 48 | independent calculation on experimental inputs | Conditional M1 feasibility, midpoint residuals and solver-endpoint comparison over 48 configurations | low, high, CT3, CV3 |
| `data/core_results/V3_1/m2_identifiability_growth_low.csv` | 12 | independent calculation on experimental inputs | Nested 2/5/14-state Low-sequence identifiability and reference-force LP projection | low |
| `data/core_results/V3_1/m2_initial_prestress_feasibility.csv` | 24 | independent calculation on experimental inputs | Four sequences x six members: full-precision LP lower/upper endpoints and half-widths | low, high, CT3, CV3 |
| `docs/manuscript_links/SI_TABLE_S5_24_ROW_MAP.csv` | 24 | processed copy or mapping of archived computational results | Copy full-precision archived reference projections with manuscript locators | low, high, CT3, CV3 |
| `docs/manuscript_links/SI_TABLE_S6_THRESHOLD_SUMMARY.csv` | 25 | processed copy or mapping of archived computational results | Copy the archived half-width threshold summary | low, high, CT3, CV3 |

The [JSON map](DERIVED_RESULTS_LICENSE_MAP.json) gives every file's SHA-256, exact workbook archive members and member hashes, processing lineage, upstream output files and license scope. Four input identities and aliases are documented in [RAW_WORKBOOK_PROVENANCE.csv](data_provenance/RAW_WORKBOOK_PROVENANCE.csv).

Every listed file is distributed under CC BY-SA 4.0 for the licensable research material and computational contributions it contains. The original source is Feron, Bertholet and Latteur (2022), Open Data @ UCLouvain, V2, DOI [10.14428/DVN/CDLVFV](https://doi.org/10.14428/DVN/CDLVFV), also under CC BY-SA 4.0. Preserve this attribution and the documented transformation history. See the [data notice](../LICENSES/DATA_LICENSE_NOTICE.md) and [full legal text](../LICENSES/CC-BY-SA-4.0.txt).

The seven source programs enumerated in the root LICENSE retain their scoped MIT terms. CC BY-SA is not applied to source code by this data notice. Numerical facts or other elements outside copyright remain unaffected by the notice.

Historical producer names in this map describe the original processing lineage. The reference-table export and held-out row-copy utilities are internal-only in the frozen rc.4 scope; their archived numerical outputs remain unchanged. Current calculation dependencies are enumerated in PUBLIC_SCOPE.md.
