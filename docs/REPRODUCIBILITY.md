# Reproducibility within the frozen public scope

## Inputs and environment

Use the inherited scientific dependencies in `requirements.txt` and obtain the four official experimental workbooks described in `DATA_PROVENANCE.md`. Compare their SHA-256 values with `docs/data_provenance/RAW_WORKBOOK_PROVENANCE.csv`. `SHA256SUMS.txt` identifies the distributed candidate files. The former package-verification and launch-wrapper utilities are internal-only; direct entry points are used below.

## Direct scientific execution

From the repository root, configure the external input directory and a fresh output location. Replace the example input path with the directory containing the four correctly named workbooks. A PowerShell example is:

```powershell
$env:HAILNETA_RAW_DATA_ROOT = 'C:/path/to/workbooks'
$env:HAILNETA_ROUND2_ROOT = Join-Path (Get-Location).Path 'config/round2'
$env:HAILNETA_STAGE1_OUTPUT_ROOT = Join-Path (Get-Location).Path 'runs/baseline_01'
python src/run_stage1_and_stage2.py
```

This entry generates the baseline M1/M2 outputs, including 48 state records, 44 witness diagnostics, 132 target projections, 24 absolute reference-force projections and the nested Low-subset comparisons. It imports the existing `output_safety.py` and refuses an existing output directory.

For the sensor-scale scenario, retain the input settings and configure the archived baseline and another new output directory:

```powershell
$env:HAILNETA_BASELINE_ROOT = (Get-Location).Path
$env:HAILNETA_BASELINE_RESULTS = Join-Path (Get-Location).Path 'data/core_results/V3_1'
$env:HAILNETA_SENSITIVITY_OUTPUT_ROOT = Join-Path (Get-Location).Path 'runs/sensor_scale_01'
python src/run_sensor_scale_once.py
```

The sensitivity entry compares against the included frozen baseline, rather than overwriting it. Other shells can set the same environment-variable names to their corresponding paths. These commands describe future execution; no scientific entry was run during this scope freeze.

## Two retained result calculations

```bash
python scripts/build_conditional_boundary_budget.py --output runs/budget_01
python scripts/summarize_halfwidth_thresholds.py --output runs/thresholds_01
```

The first applies the archived guide-only formulas to frozen direction coefficients and configuration, generating the 176-row conditional budget supporting Main Table 4. The second counts archived CT2/CV2 interval half-widths at five thresholds, generating the 25-row SI Table S6 summary. Both import `postprocess_common.py`, which imports `output_safety.py`. Their existing output protection remains unchanged.

The reference-table exporter, held-out row copier, launch wrapper and whole-package verifier are excluded from this public candidate. The original 24-force projections, 88-row view and two table maps remain distributed unchanged. Historical program names in source maps identify processing lineage rather than current public runtime requirements.

## Inherited interpretation boundaries

The witness files are diagnostic summaries, not complete positive/negative joint force vectors or rowwise residual arrays. The existing dual-solver evidence retains its original M1/representative-case scope and is not extended to all M2 results. The historical 48-row geometry-diagnostic exporter remains outside this minimal repository; the archived diagnostic file is retained as the documented input to the conditional-budget calculation. The environment and previously accepted verification evidence are inherited from rc.3 and were not re-audited here.
