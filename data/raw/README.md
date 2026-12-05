# Experimental inputs

Obtain the original experimental archive from UCLouvain: https://doi.org/10.14428/DVN/CDLVFV.

Extract only the four XLSM members identified in `docs/data_provenance/RAW_WORKBOOK_PROVENANCE.csv`. Use the corresponding `local_filename` values when placing them in one directory. The CT3 and CV3 names are local aliases of the exact archived members, without content changes.

Compare the four workbook SHA-256 values with the provenance table before executing the scientific entry points directly; the optional package-verification utility is internal-only in this scope. See `docs/DATA_PROVENANCE.md` for citation, hash identities and data terms. The reader uses cached workbook values and does not execute macros or recalculate workbook formulas.
