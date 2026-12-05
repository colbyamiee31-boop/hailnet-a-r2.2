# Retained auxiliary calculation dependencies

| File | Necessary role | License |
| --- | --- | --- |
| `src/output_safety.py` | Safe output reservation imported by the scientific entries and shared helper | MIT, author approved |
| `scripts/postprocess_common.py` | Shared file/hash/output operations imported by both result-calculation entries | MIT, author approved |
| `scripts/build_conditional_boundary_budget.py` | Numerical formula entry for the 176-row Main Table 4 budget | MIT, author approved |
| `scripts/summarize_halfwidth_thresholds.py` | Threshold-count entry for the 25-row SI Table S6 summary | MIT, author approved |

The [source register](AUXILIARY_TOOL_REGISTER.json) retains the established contribution history, including the distinction between project preparation tools and the original scientific algorithms. The project author has approved the four retained tools under the same scoped MIT grant as the three original scientific programs. No new human author is inferred from that license decision.

The [frozen scope](PUBLIC_SCOPE.md) records the four tools excluded from public distribution. The result-data license remains separate.
