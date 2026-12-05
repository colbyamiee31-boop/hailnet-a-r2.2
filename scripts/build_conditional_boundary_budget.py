"""Apply the archived guide-only error formula to frozen direction coefficients."""
import argparse
import json
import math
from postprocess_common import ROOT, create_output, digest, load_rows, write_rows, record

def build(geometry, config):
    rows = load_rows(geometry)
    cfg = json.loads(config.read_text(encoding='utf-8-sig'))['boundary_certificate']
    refs = {r['sequence']:float(r['e_y']) for r in rows if r['role']=='reference'}
    loads = [r for r in rows if r['role']=='nonreference']
    if len(rows)!=48 or len(refs)!=4 or len(loads)!=44:
        raise ValueError('Expected four reference and 44 nonreference geometries')
    result = []
    for r in loads:
        et, eb = float(r['e_y']), refs[r['sequence']]
        if not (math.isfinite(et) and math.isfinite(eb)) or min(abs(et),abs(eb))<=1e-9:
            raise ValueError('Undefined guide-only propagation coefficient')
        for rho in cfg['rho_scenarios_N']:
            result.append(dict(sequence=r['sequence'],stage=int(r['stage']),rho_N=rho,
                rho_0_for_paired_N=cfg['rho_reference_N'],
                hp_independent_both_N=rho*(1/abs(et)+1/abs(eb)),
                hp_paired_with_drift_N=cfg['rho_reference_N']*abs(1/et-1/eb)+rho/abs(et),
                qualifier='boundary contribution only; other terms assumed exact; hypothetical bounds'))
    return result

if __name__ == '__main__':
    from pathlib import Path
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--geometry',type=Path,default=ROOT/'data/core_results/geometry/geometry_null_direction_48.csv')
    p.add_argument('--config',type=Path,default=ROOT/'config/round2/frozen/secondary_protocol.json')
    p.add_argument('--frozen',type=Path,default=ROOT/'data/core_results/geometry/conditional_boundary_budget.csv')
    p.add_argument('--output',required=True)
    a=p.parse_args(); result=build(a.geometry,a.config); archived=load_rows(a.frozen)
    keys=lambda r:(r['sequence'],int(r['stage']),float(r['rho_N']))
    old={keys(r):r for r in archived}
    if len(result)!=176 or len(old)!=176 or {keys(r) for r in result}!=set(old):
        raise ValueError('Expected matching 176 unique budget records')
    max_error=0.0
    for r in result:
        t=old[keys(r)]
        for col in ['rho_0_for_paired_N','hp_independent_both_N','hp_paired_with_drift_N']:
            max_error=max(max_error,abs(float(r[col])-float(t[col])))
        if r['qualifier']!=t['qualifier']:raise ValueError('Scope qualifier changed')
    if max_error>1e-10:raise ValueError(f'Frozen formula comparison failed: {max_error}')
    out=create_output(a.output);write_rows(out/'conditional_boundary_budget.csv',result)
    record(out/'acceptance.json',dict(geometry_sha256=digest(a.geometry),config_sha256=digest(a.config),
        frozen_sha256=digest(a.frozen),rows=176,max_absolute_difference_N=max_error,
        numerical_comparison_tolerance_N=1e-10,tolerance_scope='postprocessing floating-point comparison only',
        SVD_LP_M2_execution=False,frozen_reference_modified=False,
        provenance='new V1.3 independent formula postprocessor; not claimed to be the original historical producer'))
