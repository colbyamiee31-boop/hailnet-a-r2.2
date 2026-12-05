# Results and field conventions

The file-by-file inventory is `RESULT_INDEX.csv`; `DATA_DICTIONARY.csv` covers every column in the distributed result CSVs and every scalar leaf of the two aggregate JSON files. All 14 inherited scientific outputs retain their original bytes. The two additional tables are explicitly identified as existing-output postprocessing or direct record views.

## Record groups

- **48 configurations:** `V3_1/indep_48_balance_residuals.csv` records M1 midpoint equilibrium/sensor residuals and dual-solver endpoint differences. `geometry/geometry_null_direction_48.csv` records direction and null-space diagnostics for the same configuration count. These are complementary tables, not 96 independent states. Neither is a full coordinate export.
- **44 constructive witnesses:** `V3_1/indep_44_witnesses_verification.csv` records 40 N CB2 pair separation, operator differences and feasibility maxima. All 44 archived checks pass. The CSV is a diagnostic summary, not an archive of complete positive/negative joint force vectors or per-row residual arrays.
- **132 M2 targets:** `V3_1/indep_132_gate_verification.csv` contains CB2, CT2 and CV2 increment targets at 44 non-reference platforms. Its M3 fields are historical nominal-envelope diagnostics preserved with the frozen file; the primary results discussed here are M2.
- **88 held-out comparisons:** `heldout/heldout_intervals_88.csv` copies the CT2/CV2 rows from that 132-row source. Workbook `Result_Forces` increments are the held-out comparison values. All archived inclusion flags are true. This 88-row view is not additional evidence independent of the 132 rows.
- **24 reference-force projections:** `V3_1/m2_initial_prestress_feasibility.csv` contains absolute reference-force intervals for CT1, CV1, CB2, S1, S2 and S3 in four sequences. These differ from the 132 relative-force projections. SI Table S5 displays their half-widths at two decimal places; the CSV retains full precision.
- **12 Low subset projections:** `m2_identifiability_growth_low.csv` documents nested state growth. Its rank and smallest retained singular value describe the scaled joint operator, while each null projection and interval concerns the specified member target.

## Sensitivity and conditional budgets

The six files under `sensitivity/` preserve the archived sqrt(2) a_j versus 2 a_j comparison. The `archived_` prefix is the baseline; `new_` is the recorded sensitivity scenario, not a new V1.4 computation. The seven summary slices overlap. `SUMMARY.json` also records the NumPy and SciPy versions used by that workflow.

`geometry/conditional_boundary_budget.csv` contains 176 hypothetical boundary-only budget rows. It is checked by an independent formula postprocessor. `boundary_budget_summary.json` is a historical aggregate: its `max_witness_observation_difference` is a legacy boundary-workflow field and should not substitute for the V3.1 witness CSV. Complete signed guide-observation rank diagnostics apply to the single-state augmented operator.

`postprocessing/halfwidth_threshold_summary.csv` contains 25 counts for SI Table S6. The pooled population is 88; sequence populations are Low 26, High 10, CT3 22 and CV3 30. At thresholds 50/100/150/200/300 N, pooled counts meeting the half-width criterion are 0/0/17/39/78. These are study thresholds rather than universal force-measurement standards.

## Units, signs and status labels

Forces, bounds and force residuals use N; reconstructed coordinates in the program use m. Positive member force is tension; negative member force is compression. Cable bounds and strut bounds follow this convention. A `_delta_` field is loaded minus reference force; `F0_` and reference-table endpoints are absolute reference forces. Half-width is (upper-lower)/2. A `sigma` token in legacy CSV/config names means the inherited working scale a_j, not an established probabilistic interpretation.

`TARGET_NULLSPACE` indicates target sensitivity to the structural null space. `BOUNDED_TOO_WIDE` indicates a bounded LP interval wider than the reporting criterion. LP infeasibility, unboundedness and solver failure are distinct outcomes. Boolean flags are the original archived flags; maximum residuals are scaled only when the field explicitly identifies a scale. CSV strings preserve their source precision, including small floating-point residuals. Use `source_csv_row` in the held-out view to locate the exact source record.
