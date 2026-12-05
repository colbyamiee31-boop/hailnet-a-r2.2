"""One pass at 2 sigma on the frozen V3.1-M2 model, against archived sqrt(2) sigma rows."""
from collections import Counter
import csv
from hashlib import file_digest
import json
import os
from output_safety import reserve_new_output
from pathlib import Path
import sys

import numpy as np
import scipy

BASE = Path(os.environ.get("HAILNETA_BASELINE_ROOT", Path(__file__).resolve().parents[1])).resolve()
OUT = Path(os.environ.get("HAILNETA_SENSITIVITY_OUTPUT_ROOT", BASE / "runs" / "sensor_scale")).resolve()
BASELINE_RESULTS = Path(os.environ.get("HAILNETA_BASELINE_RESULTS", BASE / "data" / "core_results" / "V3_1")).resolve()
RAW_DATA_ROOT = Path(os.environ.get("HAILNETA_RAW_DATA_ROOT", BASE / "data" / "raw")).resolve()
sys.path.insert(0, str(BASE / "src"))
from indep_mechanics import (FREE, IDS, PRIOR_ROOT, assemble_equilibrium_matrix,
    build_joint_system, read_raw_sequence_from_excel, solve_lp_interval, svd_rank_and_null)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def digest(path):
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest()


def archived(name, nonref=False):
    with (BASELINE_RESULTS / name).open(encoding="utf-8-sig", newline="") as f:
        data = list(csv.DictReader(f))
    return {(r["sequence"], int(r["stage"]), r["target"]) if "target" in r else
            (r["sequence"], int(r["stage"])): r for r in data if not nonref or r["role"] == "nonreference"}


def write_csv(name, rows):
    with (OUT / name).open("x", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_json(name, data):
    with (OUT / name).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def witness(matrix, obs, scale, bounds, interval, step, q, n_bal, halfband, tolerance):
    if interval.status != "BOUNDED":
        return {"new_witness_pass": False, "CB2_increment_difference_N": None,
            "sensor_operator_diff_N": None, "full_operator_diff_N": None,
            "max_balance_scaled": None, "max_sensor_scaled": None, "max_bound_excess_N": None}
    cb = IDS.index("CB2")
    direction = np.zeros(matrix.shape[1])
    direction[step * 13 + cb] = 1.0
    row_0y = int(np.flatnonzero(FREE == 1)[0])
    direction[step * 13 + 12] = -assemble_equilibrium_matrix(q)[row_0y, cb]
    center = (interval.lo_x + interval.hi_x) / 2
    minus, plus = center - 20 * direction, center + 20 * direction
    low = np.array([-np.inf if b[0] is None else b[0] for b in bounds])
    high = np.array([np.inf if b[1] is None else b[1] for b in bounds])
    a_minus, a_plus = matrix @ minus, matrix @ plus
    paired = np.abs(a_plus - a_minus)
    residual = np.maximum(np.abs(a_minus - obs), np.abs(a_plus - obs)) / scale
    max_bound = max(0.0, float(np.max(low - minus)), float(np.max(low - plus)),
                    float(np.max(minus - high)), float(np.max(plus - high)))
    change = float((plus[step * 13 + cb] - plus[cb]) - (minus[step * 13 + cb] - minus[cb]))
    max_bal, max_sensor = float(max(residual[:n_bal])), float(max(residual[n_bal:]))
    observed = float(max(paired[n_bal:]))
    full = float(max(paired))
    passed = (max(max_bal, max_sensor) <= halfband + tolerance and max_bound <= tolerance
              and full <= tolerance and abs(change - 40) <= tolerance)
    return {"new_witness_pass": passed, "CB2_increment_difference_N": change,
        "sensor_operator_diff_N": observed, "full_operator_diff_N": full, "max_balance_scaled":max_bal,
        "max_sensor_scaled":max_sensor,"max_bound_excess_N":max_bound}


def resolve_source_path(name):
    return RAW_DATA_ROOT / name[4:] if name.startswith("raw/") else BASE / name


def main():
    reserve_new_output(OUT, [BASE / "config", BASE / "data" / "core_results", BASE / "src", BASE / "scripts", RAW_DATA_ROOT, PRIOR_ROOT])
    plan = read_json(BASE / "config" / "sensitivity" / "protocol_local.json")
    for name, expected in plan["source_sha256"].items():
        if digest(resolve_source_path(name)) != expected:
            raise ValueError(f"Input changed: {name}")
    freeze = PRIOR_ROOT / "frozen"
    cfg, noise, books = (read_json(freeze / name) for name in ("protocol.json", "v1_noise.json", "workbooks.json"))
    sensors = cfg["shared_force_inputs"]
    halfband, gate = cfg["noise_multiplier"], cfg["target_halfwidth_N"]
    assert (halfband, gate, sensors, cfg["target_N"]) == (3, 50, ["CT1", "CV1"], ["CB2","CT2","CV2"])
    base_stage = archived("indep_48_balance_residuals.csv", nonref=True)
    base_pair = archived("indep_44_witnesses_verification.csv")
    base_gate = archived("indep_132_gate_verification.csv")
    stage_rows, pair_rows, gate_rows, scale_rows = [], [], [], []
    for tag in plan["sequences"]:
        rec = read_raw_sequence_from_excel(tag, cfg, noise, books)
        stages = rec["stages"]
        n_bal = len(stages) * len(FREE)
        mat, obs, archived_scale, bounds = build_joint_system(stages, rec, sensors, cfg, use_nominal_5pct=False)
        sigma = np.tile([rec["noise_N"][chosen] for chosen in sensors], len(stages)-1)
        np.testing.assert_allclose(archived_scale[n_bal:], np.sqrt(2)*sigma, rtol=1e-14)
        scale = archived_scale.copy()
        scale[n_bal:] = 2 * sigma
        assert np.array_equal(scale[:n_bal], archived_scale[:n_bal])
        for j, chosen in enumerate(sensors):
            scale_rows.append({"sequence":tag,"reference_stage":stages[0]["id"],"channel":chosen,
                "historical_sigma_N":sigma[j],"old_delta_scale_N":archived_scale[n_bal+j],
                "new_delta_scale_N":scale[n_bal+j],"multiplier":halfband,"width_gate_N":gate,
                "balance_rows_unchanged":n_bal,"sensor_rows_per_channel":len(stages)-1})
        for k, st in enumerate(stages[1:],start=1):
            key=(tag,st["id"])
            ident={"sequence":tag,"stage":st["id"],"reference_stage":stages[0]["id"]}
            c = np.zeros(mat.shape[1])
            c[k*13+IDS.index("CB2")]=1
            abs_result=solve_lp_interval(mat,obs,scale,bounds,c,halfband)
            stage_rows.append({**ident,"archived_status":base_stage[key]["M2_status"],"new_status":abs_result.status,
                "new_CB2_absolute_low_N":abs_result.low,"new_CB2_absolute_high_N":abs_result.high})
            pair_rows.append({**ident,"archived_witness_pass":base_pair[key]["M2_witness_pass"]=="True",
                **witness(mat,obs,scale,bounds,abs_result,k,st["q_m"],n_bal,halfband,plan["witness_arithmetic_tolerance_N"])})
            for target in cfg["target_N"]:
                old=base_gate[key+(target,)]
                idx=IDS.index(target)
                c=np.zeros(mat.shape[1])
                c[k*13+idx],c[idx]=1,-1
                _,_,_,projection=svd_rank_and_null(mat,scale,c,cfg["rank_rcond"])
                r=solve_lp_interval(mat,obs,scale,bounds,c,halfband)
                hw=None if r.status!="BOUNDED" else (r.high-r.low)/2
                category=("TARGET_NULLSPACE" if projection>1e-7 else
                    "DATA_FEASIBLE_SET_EMPTY" if r.status=="INFEASIBLE" else
                    r.status if hw is None else "BOUNDED_TOO_WIDE" if hw>gate else "ACCEPT")
                truth=float(old["true_Result_Forces_delta_N"])
                truth_current=st["rf_delta_N"][target]-stages[0]["rf_delta_N"][target]
                assert abs(truth-truth_current)<1e-8
                eps=plan["historical_interval_tolerance_N"]
                cover=None if hw is None else r.low-eps<=truth<=r.high+eps
                nested=None if hw is None else r.low<=float(old["M2_delta_low_N"])+eps and r.high>=float(old["M2_delta_high_N"])-eps
                gate_rows.append({**ident,"target":target,"archived_class":old["M2_class"],"new_class":category,
                    "archived_low_N":float(old["M2_delta_low_N"]),"archived_high_N":float(old["M2_delta_high_N"]),
                    "new_low_N":r.low,"new_high_N":r.high,"archived_halfwidth_N":float(old["M2_halfwidth_N"]),
                    "new_halfwidth_N":hw,"truth_Result_Forces_delta_N":truth,"archived_covered":old["true_delta_inside_M2_interval"]=="True",
                    "new_covered":cover,"archived_interval_contained":nested,
                    "archived_target_null_projection":float(old["M2_null_proj"]),"new_target_null_projection":projection})
    assert len(stage_rows)==len(base_stage)==len(pair_rows)==len(base_pair)==44
    assert len(gate_rows)==len(base_gate)==132
    covered=[r for r in gate_rows if r["target"] in {"CT2","CV2"}]
    assert len(covered)==88
    summaries=[]
    for label, gl in [("all_CT2_CV2",covered)]+[(q,[r for r in covered if r["target"]==q]) for q in ("CT2","CV2")]+[(s,[r for r in covered if r["sequence"]==s]) for s in plan["sequences"]]:
        old=np.array([r["archived_halfwidth_N"] for r in gl])
        new=np.array([r["new_halfwidth_N"] for r in gl if r["new_halfwidth_N"] is not None])
        summaries.append({"slice":label,"count":len(gl),"archived_covered":sum(r["archived_covered"] for r in gl),
            "new_covered":sum(r["new_covered"] is True for r in gl),"new_bounded":len(new),
            "archived_mean_halfwidth_N":float(old.mean()),"new_mean_halfwidth_N":float(new.mean()) if new.size else None,
            "archived_min_halfwidth_N":float(old.min()),"new_min_halfwidth_N":float(new.min()) if new.size else None,
            "archived_median_halfwidth_N":float(np.median(old)),"new_median_halfwidth_N":float(np.median(new)) if new.size else None,
            "archived_max_halfwidth_N":float(old.max()),"new_max_halfwidth_N":float(new.max()) if new.size else None})
    write_csv("PLATFORM_COMPARISON_44.csv", stage_rows)
    write_csv("WITNESS_COMPARISON_44.csv", pair_rows)
    write_csv("GATE_AND_INTERVAL_COMPARISON_132.csv", gate_rows)
    write_csv("HELDOUT_COVERAGE_AND_WIDTH_SUMMARY.csv", summaries)
    write_csv("SCALE_ISOLATION_CHECK.csv", scale_rows)
    summary={"archived_platform":dict(Counter(r["archived_status"] for r in stage_rows)),
        "new_platform":dict(Counter(r["new_status"] for r in stage_rows)),
        "archived_witnesses":sum(r["archived_witness_pass"] for r in pair_rows),
        "new_witnesses":sum(r["new_witness_pass"] for r in pair_rows),
        "archived_gate":dict(Counter(r["archived_class"] for r in gate_rows)),
        "new_gate":dict(Counter(r["new_class"] for r in gate_rows)),
        "intervals_contain_archived":sum(r["archived_interval_contained"] is True for r in gate_rows),
        "heldout_summary":summaries[0],"max_heldout_halfwidth_increase_N":max((r["new_halfwidth_N"]-r["archived_halfwidth_N"] for r in covered if r["new_halfwidth_N"] is not None),default=None),
        "max_full_witness_operator_diff_N":max((r["full_operator_diff_N"] for r in pair_rows if r["full_operator_diff_N"] is not None),default=None),
        "numpy":np.__version__,"scipy":scipy.__version__}
    write_json("SUMMARY.json",summary)
    print(json.dumps(summary,ensure_ascii=False))


if __name__ == "__main__":
    main()
