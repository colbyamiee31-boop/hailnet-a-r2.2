"""V3.1 Stage 1 (Blind Dual-Solver Verification + 44 Witnesses) & Stage 2 (M2 Physics/Identifiability + 132 Rules)."""
from __future__ import annotations

import csv
import json
import os
from output_safety import reserve_new_output
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from indep_mechanics import (
    FORCE_MAX_N,
    FORCE_MIN_N,
    FREE,
    IDS,
    PRIOR_ROOT,
    ROUND2_ROOT,
    assemble_equilibrium_matrix,
    build_joint_system,
    build_single_state_exact_inc,
    build_single_state_system,
    read_raw_sequence_from_excel,
    solve_lp_interval,
    svd_rank_and_null,
)

V31_ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("HAILNETA_STAGE1_OUTPUT_ROOT", V31_ROOT / "runs" / "baseline")).resolve()


def csv_out(name: str, rows: list[dict]):
    with (OUT / name).open("x", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        w.writerows(rows)


def main():
    reserve_new_output(OUT, [V31_ROOT / "config", V31_ROOT / "data" / "core_results", V31_ROOT / "src", V31_ROOT / "scripts", ROUND2_ROOT, Path(os.environ.get("HAILNETA_RAW_DATA_ROOT", V31_ROOT / "data" / "raw"))])
    protocol = json.loads((PRIOR_ROOT / "frozen/protocol.json").read_text(encoding="utf8"))
    noise_cfg = json.loads((PRIOR_ROOT / "frozen/v1_noise.json").read_text(encoding="utf8"))
    books = json.loads((PRIOR_ROOT / "frozen/workbooks.json").read_text(encoding="utf8"))
    sec_meta = json.loads((ROUND2_ROOT / "frozen/secondary_protocol.json").read_text(encoding="utf8"))["boundary_certificate"]

    halfband = float(protocol["noise_multiplier"])
    shift = float(sec_meta["target_shift_N"])
    sensors = list(protocol["shared_force_inputs"])
    targets = list(protocol["target_N"])
    cb2_idx = IDS.index("CB2")
    n_free = len(FREE)

    # Read all 4 sequences directly from raw Excel
    raw_data = {tag: read_raw_sequence_from_excel(tag, protocol, noise_cfg, books) for tag in ("low", "high", "CT3", "CV3")}

    # --- STAGE 1A: 6 Representative Blind Cases (Dual-Solver: highs-ds vs highs-ipm + Abs vs Inc) ---
    rep_cases = [("low", 0), ("low", 9), ("low", 21), ("high", 0), ("high", 4), ("CT3", 1)]
    rep_rows = []
    for tag, sid in rep_cases:
        rec = raw_data[tag]
        st = next(s for s in rec["stages"] if s["id"] == sid)
        f0 = rec["f0_cond_N"]
        A_abs, obs_abs, sc_abs, bnd_abs = build_single_state_system(st, rec, sensors, protocol, f0_shift=f0)
        A_inc, obs_inc, sc_inc, bnd_inc = build_single_state_exact_inc(st, rec, sensors, protocol, f0)
        c13 = np.eye(13)[cb2_idx]
        p_ds = solve_lp_interval(A_abs, obs_abs, sc_abs, bnd_abs, c13, halfband, method="highs-ds")
        p_ipm = solve_lp_interval(A_abs, obs_abs, sc_abs, bnd_abs, c13, halfband, method="highs-ipm")
        p_inc = solve_lp_interval(A_inc, obs_inc, sc_inc, bnd_inc, c13, halfband, method="highs-ds")
        assert p_ds.status == p_ipm.status == p_inc.status == "BOUNDED", f"Rep case {tag}:{sid} failed!"
        ds_ipm_diff = max(abs(p_ds.low - p_ipm.low), abs(p_ds.high - p_ipm.high))
        abs_inc_diff = max(abs(p_ds.low - (p_inc.low + f0[cb2_idx])), abs(p_ds.high - (p_inc.high + f0[cb2_idx])))
        assert ds_ipm_diff < 1e-6 and abs_inc_diff < 1e-6, f"Solver/formulation mismatch at {tag}:{sid}"
        rep_rows.append({
            "sequence": tag, "stage": sid, "status": p_ds.status,
            "CB2_ds_low_N": p_ds.low, "CB2_ds_high_N": p_ds.high,
            "ds_vs_ipm_max_diff_N": ds_ipm_diff, "abs_vs_inc_max_diff_N": abs_inc_diff,
        })
    csv_out("stage1_6_representative_blind.csv", rep_rows)
    print("STAGE 1A (6 representative blind cases, dual-solver + abs/inc): PASSED")

    # --- STAGE 1B: Extend to ALL 48 configs & ALL 44 witnesses (M1 & M2) ---
    witness44_rows = []
    balance48_rows = []
    gate132_rows = []
    m2_phys_rows = []
    m3_prov_rows = []

    for tag, rec in raw_data.items():
        # M3 provenance check: Time=1 struts vs nominal
        t1_vals = list(rec["time1_struts_N"].values())
        t1_mean = float(np.mean(t1_vals))
        rel_dev = abs(t1_mean + rec["nominal_N"]) / rec["nominal_N"]
        m3_prov_rows.append({
            "sequence": tag, "nominal_N": rec["nominal_N"],
            "Time1_S1_N": rec["time1_struts_N"]["S1"],
            "Time1_S2_N": rec["time1_struts_N"]["S2"],
            "Time1_S3_N": rec["time1_struts_N"]["S3"],
            "Time1_strut_mean_N": t1_mean,
            "relative_deviation_from_nominal": rel_dev,
            "within_5pct_protocol_band": rel_dev <= protocol["nominal_preload_envelope_fraction"],
        })

        stages = rec["stages"]
        f0 = rec["f0_cond_N"]
        A_j2, obs_j2, sc_j2, bnd_j2 = build_joint_system(stages, rec, sensors, protocol, use_nominal_5pct=False)
        A_j3, obs_j3, sc_j3, bnd_j3 = build_joint_system(stages, rec, sensors, protocol, use_nominal_5pct=True)
        n_v = A_j2.shape[1]

        # M2 initial prestress physical check (ref block 0)
        for mem in ("CT1", "CV1", "CB2", "S1", "S2", "S3"):
            c_m = np.zeros(n_v)
            c_m[IDS.index(mem)] = 1.0
            rk, smin, cond, np_val = svd_rank_and_null(A_j2, sc_j2, c_m, protocol["rank_rcond"])
            pr = solve_lp_interval(A_j2, obs_j2, sc_j2, bnd_j2, c_m, halfband, method="highs-ds")
            m2_phys_rows.append({
                "sequence": tag, "ref_stage": stages[0]["id"], "member": mem,
                "member_type": "strut_compression" if mem.startswith("S") else "cable_tension",
                "rank": rk, "total_vars": n_v, "null_proj": np_val,
                "status": pr.status, "low_N": pr.low, "high_N": pr.high,
                "halfwidth_N": (pr.high - pr.low) / 2 if pr.status == "BOUNDED" else None,
                "physically_valid_sign": (pr.high <= 0.0 if mem.startswith("S") else pr.low >= 0.0) if pr.status == "BOUNDED" else False,
            })

        # Reference M1
        A_m1_r, obs_m1_r, sc_m1_r, bnd_m1_r = build_single_state_system(stages[0], rec, sensors, protocol, f0_shift=f0)
        pr_m1_ref = {t: solve_lp_interval(A_m1_r, obs_m1_r, sc_m1_r, bnd_m1_r, np.eye(13)[IDS.index(t)], halfband) for t in targets}

        for k, st in enumerate(stages):
            sid = st["id"]
            A_m1, obs_m1, sc_m1, bnd_m1 = build_single_state_system(st, rec, sensors, protocol, f0_shift=f0)
            p_m1_ds = solve_lp_interval(A_m1, obs_m1, sc_m1, bnd_m1, np.eye(13)[cb2_idx], halfband, method="highs-ds")
            p_m1_ipm = solve_lp_interval(A_m1, obs_m1, sc_m1, bnd_m1, np.eye(13)[cb2_idx], halfband, method="highs-ipm")
            ds_ipm = max(abs(p_m1_ds.low - p_m1_ipm.low), abs(p_m1_ds.high - p_m1_ipm.high))
            assert p_m1_ds.status == "BOUNDED" and ds_ipm < 1e-5

            # M2 absolute CB2 at block k
            c_abs = np.zeros(n_v)
            c_abs[k * 13 + cb2_idx] = 1.0
            p_m2_ds = solve_lp_interval(A_j2, obs_j2, sc_j2, bnd_j2, c_abs, halfband, method="highs-ds")
            assert p_m2_ds.status == "BOUNDED"

            mid_m1 = 0.5 * (p_m1_ds.lo_x + p_m1_ds.hi_x)
            res_m1 = A_m1 @ mid_m1 - obs_m1
            z_m1 = res_m1 / sc_m1
            balance48_rows.append({
                "sequence": tag, "stage": sid, "role": "reference" if k == 0 else "nonreference",
                "M1_status": p_m1_ds.status, "M2_status": p_m2_ds.status,
                "M1_ds_vs_ipm_diff_N": ds_ipm,
                "M1_mid_max_bal_N": float(np.max(np.abs(res_m1[:n_free]))),
                "M1_mid_max_bal_sigma": float(np.max(np.abs(z_m1[:n_free]))),
                "M1_mid_max_sens_sigma": float(np.max(np.abs(z_m1[n_free:]))),
            })

            if k == 0:
                continue

            # Verify 40 N witness pair on M2 (joint) AND M1 (single)
            b_k = assemble_equilibrium_matrix(st["q_m"])
            row_0y = int(np.flatnonzero(FREE == 1)[0])
            e_y = float(b_k[row_0y, cb2_idx])
            v_j = np.zeros(n_v)
            v_j[k * 13 + cb2_idx] = 1.0
            v_j[k * 13 + 12] = -e_y
            mid_j = 0.5 * (p_m2_ds.lo_x + p_m2_ds.hi_x)
            minus_j, plus_j = mid_j - (shift / 2.0) * v_j, mid_j + (shift / 2.0) * v_j

            lo_b = np.array([b[0] if b[0] is not None else -np.inf for b in bnd_j2])
            hi_b = np.array([b[1] if b[1] is not None else np.inf for b in bnd_j2])

            def vec_stats(x):
                r = A_j2 @ x - obs_j2
                z = np.abs(r / sc_j2)
                n_bal = len(stages) * n_free
                return {
                    "max_bal_N": float(np.max(np.abs(r[:n_bal]))),
                    "max_bal_sig": float(np.max(z[:n_bal])),
                    "max_sens_sig": float(np.max(z[n_bal:])),
                    "max_bnd_excess_N": max(0.0, float(np.max(lo_b - x)), float(np.max(x - hi_b))),
                }

            sm, sp = vec_stats(minus_j), vec_stats(plus_j)
            op_diff = float(np.max(np.abs(A_j2 @ plus_j - A_j2 @ minus_j)))
            cb2_diff = float(plus_j[k * 13 + cb2_idx] - minus_j[k * 13 + cb2_idx])
            w_pass = (
                max(sm["max_bal_sig"], sm["max_sens_sig"], sp["max_bal_sig"], sp["max_sens_sig"]) <= halfband + 1e-9
                and max(sm["max_bnd_excess_N"], sp["max_bnd_excess_N"]) <= 1e-9
                and op_diff <= 1e-9
                and abs(cb2_diff - shift) <= 1e-9
            )
            witness44_rows.append({
                "sequence": tag, "stage": sid, "M2_witness_pass": w_pass,
                "CB2_shift_N": cb2_diff, "max_obs_op_diff_N": op_diff,
                "minus_max_bal_N": sm["max_bal_N"], "minus_max_bal_sigma": sm["max_bal_sig"],
                "minus_max_sens_sigma": sm["max_sens_sig"], "minus_max_bnd_excess_N": sm["max_bnd_excess_N"],
                "plus_max_bal_N": sp["max_bal_N"], "plus_max_bal_sigma": sp["max_bal_sig"],
                "plus_max_sens_sigma": sp["max_sens_sig"], "plus_max_bnd_excess_N": sp["max_bnd_excess_N"],
            })

            # 132 gate rules (M2 & M3 & M1) + held-out Result_Forces truth check
            for t in targets:
                t_idx = IDS.index(t)
                c_del = np.zeros(n_v)
                c_del[k * 13 + t_idx] = 1.0
                c_del[0 * 13 + t_idx] = -1.0
                _, _, _, np2 = svd_rank_and_null(A_j2, sc_j2, c_del, protocol["rank_rcond"])
                p2 = solve_lp_interval(A_j2, obs_j2, sc_j2, bnd_j2, c_del, halfband, method="highs-ds")
                p3 = solve_lp_interval(A_j3, obs_j3, sc_j3, bnd_j3, c_del, halfband, method="highs-ds")
                hw2 = (p2.high - p2.low) / 2.0 if p2.status == "BOUNDED" else None
                hw3 = (p3.high - p3.low) / 2.0 if p3.status == "BOUNDED" else None
                cls2 = "TARGET_NULLSPACE" if np2 > 1e-7 else ("DATA_FEASIBLE_SET_EMPTY" if hw2 is None else ("BOUNDED_TOO_WIDE" if hw2 > 50.0 else "ACCEPT"))
                cls3 = "TARGET_NULLSPACE" if np2 > 1e-7 else ("DATA_FEASIBLE_SET_EMPTY" if hw3 is None else ("BOUNDED_TOO_WIDE" if hw3 > 50.0 else "ACCEPT"))

                true_delta = st["rf_delta_N"].get(t) - stages[0]["rf_delta_N"].get(t) if t in st["rf_delta_N"] and t in stages[0]["rf_delta_N"] else None
                in_m2_band = (p2.low - 1e-6 <= true_delta <= p2.high + 1e-6) if (true_delta is not None and p2.status == "BOUNDED") else None

                gate132_rows.append({
                    "sequence": tag, "stage": sid, "target": t,
                    "M2_null_proj": np2, "M2_class": cls2,
                    "M2_delta_low_N": p2.low, "M2_delta_high_N": p2.high, "M2_halfwidth_N": hw2,
                    "M3_class": cls3, "M3_halfwidth_N": hw3,
                    "true_Result_Forces_delta_N": true_delta, "true_delta_inside_M2_interval": in_m2_band,
                })

    # --- STAGE 2: Identifiability growth on low ({0,9} -> {0,9,13,17,21} -> {0,9..21}) ---
    low_rec = raw_data["low"]
    ident_rows = []
    for label, sub_ids in (("low_2_states_0_9", [0, 9]), ("low_5_states", [0, 9, 13, 17, 21]), ("low_14_states_all", [s["id"] for s in low_rec["stages"]])):
        sub_st = [s for s in low_rec["stages"] if s["id"] in sub_ids]
        Aj, obsj, scj, bndj = build_joint_system(sub_st, low_rec, sensors, protocol, use_nominal_5pct=False)
        for mem in ("CT1", "CV1", "CB2", "S1"):
            c = np.zeros(Aj.shape[1])
            c[IDS.index(mem)] = 1.0
            rk, smin, cond, npv = svd_rank_and_null(Aj, scj, c, protocol["rank_rcond"])
            pr = solve_lp_interval(Aj, obsj, scj, bndj, c, halfband)
            ident_rows.append({
                "subset": label, "n_states": len(sub_st), "n_vars": Aj.shape[1],
                "member": mem, "rank": rk, "sigma_min": smin, "cond_num": cond, "null_proj": npv,
                "F0_low_N": pr.low, "F0_high_N": pr.high,
                "F0_halfwidth_N": (pr.high - pr.low) / 2.0 if pr.status == "BOUNDED" else None,
            })

    csv_out("indep_48_balance_residuals.csv", balance48_rows)
    csv_out("indep_44_witnesses_verification.csv", witness44_rows)
    csv_out("indep_132_gate_verification.csv", gate132_rows)
    csv_out("m2_initial_prestress_feasibility.csv", m2_phys_rows)
    csv_out("m3_nominal_band_provenance.csv", m3_prov_rows)
    csv_out("m2_identifiability_growth_low.csv", ident_rows)

    summary = {
        "stage1_6_rep": "PASS",
        "all_48_M1_ds_vs_ipm_max_diff_N": max(r["M1_ds_vs_ipm_diff_N"] for r in balance48_rows),
        "all_44_M2_witnesses_pass": sum(r["M2_witness_pass"] for r in witness44_rows),
        "all_44_M2_max_op_diff_N": max(r["max_obs_op_diff_N"] for r in witness44_rows),
        "gate132_M2_counts": dict(Counter(r["M2_class"] for r in gate132_rows)),
        "gate132_M3_counts": dict(Counter(r["M3_class"] for r in gate132_rows)),
        "CT2_CV2_true_delta_inside_M2_interval": {
            "checked": sum(r["true_delta_inside_M2_interval"] is not None for r in gate132_rows if r["target"] != "CB2"),
            "inside": sum(r["true_delta_inside_M2_interval"] is True for r in gate132_rows if r["target"] != "CB2"),
        },
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
