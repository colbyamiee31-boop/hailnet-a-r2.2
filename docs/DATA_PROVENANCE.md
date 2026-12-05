# Data provenance and computational transformations

## Original dataset

**Feron, Jonas; Bertholet, Alex; Latteur, Pierre (2022).** *Replication Data for: Experimental testing of a tensegrity simplex: self-stress implementation and static loading*. **Open Data @ UCLouvain, V2 (version 2.0)**. DOI: **https://doi.org/10.14428/DVN/CDLVFV**. The official metadata identifies **CC-BY-SA-4.0**, URI https://creativecommons.org/licenses/by-sa/4.0/ .

The four workbook identities are exact archive-member matches. [RAW_WORKBOOK_PROVENANCE.csv](data_provenance/RAW_WORKBOOK_PROVENANCE.csv) gives Low, High, CT3 and CV3 aliases, precise original member paths, member hashes and archive identities. The archived experimental source is 159465395 bytes, SHA-256 `700c8985741be77f6eae1c86bdd7b53471e1a3dece60faefb433d62072f77d7f`. Obtain the raw workbooks from the official provider. They are not bundled, saved or modified by this candidate preparation.

## Original research calculations and processing

The scientific programs reconstruct measured coordinates, normalize member directions, assemble equilibrium/load and multistate observation systems, and evaluate target-level SVD diagnostics and LP force intervals. Stored outputs include 48 configuration diagnostics, 44 witness summaries, 132 target projections and 24 reference-force projections. Sensor-scale comparisons and conditional boundary-budget records are distinct computed analyses.

Comparison columns labelled `true_Result_Forces_delta_N` or `truth_Result_Forces_delta_N` contain workbook forces **after reference-state subtraction**. The 48-row geometry archive contains direction and rank/projection diagnostics **derived from** measured coordinates, not complete raw coordinate rows. Working-scale metadata are processed/frozen parameters, not raw sensor samples. The 88-row view, threshold statistics and manuscript maps reorganize or summarize existing outputs. Full witness joint vectors and rowwise residual arrays were not recovered from the inherited archive; summary records are not presented as those vectors.

## File-specific attribution and licensing

The [derived-result map](DERIVED_RESULTS_LICENSE_MAP.md) and its [JSON counterpart](DERIVED_RESULTS_LICENSE_MAP.json) identify every result file, source sequence, exact workbook member, upstream output and calculation/processing step. All 16 inherited core result files and the two existing manuscript table maps are explicitly covered by the [CC BY-SA 4.0 data notice](../LICENSES/DATA_LICENSE_NOTICE.md); the [full legal text](../LICENSES/CC-BY-SA-4.0.txt) is included.

Preserve the dataset citation, source/license links and the indication that HailNet-A R2.2 performed the documented calculations and transformations. Indicate subsequent changes when redistributing adapted material under the applicable license terms. No endorsement by the original dataset creators or UCLouvain is implied. Uncopyrightable facts and statutory exceptions remain unaffected.

The result license does not apply to source code. The root MIT license covers the seven named scientific and necessary supporting programs. The 18 enumerated result materials retain their separate CC BY-SA 4.0 scope. This v1.4.0 documentation/metadata revision preserves the scientific outputs, program sources and configuration byte for byte.
