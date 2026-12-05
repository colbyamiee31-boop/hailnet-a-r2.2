# Algorithms and actual call relationships

```mermaid
flowchart TD
  W[Four official experimental workbooks] --> R[read_raw_sequence_from_excel]
  C[Frozen protocol and sensor scales] --> R
  R --> E[assemble_equilibrium_matrix / assemble_external_load]
  E --> M1[build_single_state_system / exact_inc]
  E --> M2[build_joint_system: latent reference and independent guide actions]
  M1 --> LP[solve_lp_interval: HiGHS]
  M2 --> SVD[svd_rank_and_null: target null-space projection]
  M2 --> LP
  SVD --> G[Target identifiability and reporting classification]
  LP --> G
  LP --> F[Witness diagnostics and increment / reference intervals]
  G --> F
  F --> A[Frozen baseline CSV archive]
  M2 --> SS[run_sensor_scale_once: same joint model, changed sensor scale]
  SS --> SA[Frozen sensitivity archive]
  A --> T[Threshold-statistics calculation]
  GD[Archived 48 geometry diagnostics] --> B[Conditional boundary budget postprocessor]
  C --> B

```

## Mechanics and observation model

`run_stage1_and_stage2.main` imports the scientific functions from `indep_mechanics.py`; `run_sensor_scale_once.main` imports the same mechanics, joint-system, SVD and LP functions. These are actual shared calls. The scientific implementation is specific to the stated six-node, 12-member simplex topology and its support freedoms.

`read_raw_sequence_from_excel` reconstructs corrected coordinates in metres and retrieves loads and force records. `assemble_equilibrium_matrix` forms the member-direction matrix; `assemble_external_load` combines known self-weight with added loads. There are 18 nodal equilibrium components and 12 retained free rows. The unknown guide action contributes an additional signed force column. Strut forces use [-10660, 0] N and cable forces [0, 6000] N under the frozen sign convention.

M1 uses a conditional single-state formulation with the workbook reference-force baseline. M2 jointly organizes K states with 13K unknowns, 12K equilibrium rows and two observed force-increment rows per non-reference state. The reference forces remain unknown, and guide actions are independent between states. `build_joint_system` also supports the historical nominal-force comparison option used by the archived M3 diagnostic fields.

## Structural identifiability and intervals

`svd_rank_and_null` applies SVD to the row-scaled operator with relative rank tolerance 1e-9. A target is tested through the norm of its projection on the numerical null space, using the original, unnormalized target coefficients. The reporting code uses projection tolerance 1e-7. This structural test is distinct from LP width and from finite bounds supplied by physical inequalities.

`solve_lp_interval` solves the minimum and maximum of c^T x using SciPy `linprog`, normally `highs-ds`, over |Ax-b| <= k s and the member-force bounds. The frozen multiplier k is 3. CT1/CV1 baseline cross-state scales are sqrt(2) a_j; the sensitivity scenario changes these to 2 a_j. The legacy configuration and CSV variable names containing `sigma` retain their historical names; they denote the inherited working scales a_j used in the paper, without establishing a probabilistic standard-deviation interpretation.

Solver outcomes distinguish bounded, infeasible, unbounded and failed cases. The reporting classification further separates structural non-identifiability and bounded intervals that exceed a specified half-width criterion. A bounded interval alone is not proof of structural identifiability. The 50 N criterion is applied to output width, not inserted as an LP constraint.

## Witnesses and measurement design

The baseline entry constructs CB2 force-shift pairs along the structural null direction and records feasibility and operator-difference maxima for 44 non-reference states. The archived table contains these diagnostics rather than complete joint vectors. The guide-only budget postprocessor combines archived signed CB2 direction coefficients with hypothetical guide-action bounds; its formulas assume the other uncertainty terms exact. These are conditional measurement-design budgets, not new experimentally calibrated guide constraints.

The geometry archive records that adding complete signed guide observation increases the single-state operator rank from 12 to 13 across the measured configurations. This finding applies to that single-state augmented operator; it should not be read as a claim that every joint multistate unknown becomes identifiable.

The two retained `scripts/` calculation entries operate on frozen CSVs through `postprocess_common.py` and `output_safety.py`. Scientific entries run directly; optional launch, copying/export and package-verification utilities are internal-only. See PUBLIC_SCOPE.md for the frozen dependency boundary.
