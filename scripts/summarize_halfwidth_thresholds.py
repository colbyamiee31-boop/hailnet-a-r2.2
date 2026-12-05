"""Tabulate archived CT2/CV2 half-widths. Never assembles or solves an LP."""
import argparse
from decimal import Decimal
from postprocess_common import ROOT, create_output, digest, load_rows, write_rows, record

def summarize(input_path):
    all_rows = load_rows(input_path)
    rows = [r for r in all_rows if r['target'] in ['CT2', 'CV2']]
    if len(all_rows) != 132 or len(rows) != 88 or len({(r['sequence'],r['stage'],r['target']) for r in rows}) != 88:
        raise ValueError('Expected frozen 132 records and 88 unique CT2/CV2 targets')
    if any(r['M2_class'] != 'BOUNDED_TOO_WIDE' or not Decimal(r['M2_halfwidth_N']).is_finite() for r in rows):
        raise ValueError('Archived baseline classification or half-width is invalid')
    result = []
    for seq in ['ALL', 'low', 'high', 'CT3', 'CV3']:
        selected = rows if seq == 'ALL' else [r for r in rows if r['sequence'] == seq]
        for threshold in [50, 100, 150, 200, 300]:
            yes = sum(Decimal(r['M2_halfwidth_N']) <= Decimal(threshold) for r in selected)
            result.append(dict(sequence=seq, halfwidth_threshold_N=threshold, total=len(selected),
                               meet_halfwidth=yes, do_not_meet=len(selected)-yes))
    return result

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', default=str(ROOT/'data/core_results/V3_1/indep_132_gate_verification.csv'))
    p.add_argument('--output', required=True, help='new directory; even an existing empty directory is refused')
    a = p.parse_args(); result = summarize(a.input); out = create_output(a.output)
    write_rows(out/'halfwidth_threshold_summary.csv', result)
    record(out/'acceptance.json', dict(source_sha256=digest(a.input), source_records=132,
           selected_records=88, summary_rows=len(result), comparison='full precision <= threshold',
           SVD_LP_M2_execution=False, manuscript_table_comparison='separate audit step; not inferred by this script'))
