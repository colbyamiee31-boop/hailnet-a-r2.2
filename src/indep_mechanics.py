"""Completely independent V3.1 mechanics, Excel reader, and dual-solver LP verification."""
from __future__ import annotations

import json
import os
import math
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from openpyxl import load_workbook
from scipy.optimize import linprog

ROUND2_ROOT = Path(os.environ.get("HAILNETA_ROUND2_ROOT", Path(__file__).resolve().parents[1] / "config" / "round2")).resolve()
PRIOR_ROOT = ROUND2_ROOT / "prior"

MEMBERS = (
    ("S1", 2, 4), ("S2", 1, 3), ("S3", 0, 5),
    ("CB1", 1, 2), ("CB2", 0, 1), ("CB3", 0, 2),
    ("CT1", 4, 5), ("CT2", 3, 4), ("CT3", 3, 5),
    ("CV1", 2, 5), ("CV2", 1, 4), ("CV3", 0, 3),
)
IDS = tuple(m[0] for m in MEMBERS)
FIXED = np.array([0, 2, 3, 4, 5, 8], dtype=int)
FREE = np.setdiff1d(np.arange(18, dtype=int), FIXED)
FORCE_MIN_N = np.r_[[-10660.0] * 3, [0.0] * 9]
FORCE_MAX_N = np.r_[[0.0] * 3, [6000.0] * 9]


@dataclass
class IndepInterval:
    status: str
    low: float | None = None
    high: float | None = None
    lo_x: np.ndarray | None = None
    hi_x: np.ndarray | None = None


def _num(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _mat(ws, r0, r1, c0, c1):
    return list(ws.iter_rows(min_row=r0, max_row=r1, min_col=c0, max_col=c1, values_only=True))


def read_raw_sequence_from_excel(tag: str, protocol: dict, noise_cfg: dict, books: dict) -> dict:
    """Read geometry, force increments, external loads, and reference struts directly from Excel."""
    wb_path = Path(os.environ.get("HAILNETA_RAW_DATA_ROOT", Path(__file__).resolve().parents[1] / "data" / "raw")) / books[tag]["name"]
    wb = load_workbook(wb_path, read_only=True, data_only=True, keep_vba=False)
    try:
        info = wb["Info_General"]
        ea = wb["Exp_All Forces"]
        df = wb["Data_Exp_Forces"]
        dc = wb["Data_Exp_Coord"]
        ei = wb["Exp_Init Forces cables"]
        rf = wb["Result_Forces"]

        nominal_N = float(_mat(info, 16, 16, 4, 4)[0][0]) * 1000.0
        drive = {int(k): float(v) for k, v in _mat(info, 23, 44, 3, 4) if _num(k) and _num(v)}

        if tag in ("low", "high"):
            windows = {int(k): (int(a), int(b)) for a, b, k in _mat(ea, 47, 67, 4, 6) if _num(a) and _num(b) and _num(k)}
            windows[0] = tuple(protocol["estimated_support_dofs"] and (2, 20))
            ref = 0
            stages = list(range(9, 22)) if tag == "low" else list(range(4, 9))
            hdr_row, ratio_row, sens_row, idx_row = 41, 42, 43, 44
        else:
            windows = {int(k): (int(a), int(b)) for a, b, k in _mat(ea, 46, 66, 4, 6) if _num(a) and _num(b) and _num(k)}
            if tag == "CT3":
                windows[0] = (2, 20)
            ref = min(windows)
            stages = [k for k in sorted(windows) if k != ref]
            hdr_row, ratio_row, sens_row, idx_row = 40, 41, 42, 43

        # Channel mapping
        nicks = _mat(ea, hdr_row, hdr_row, 7, 18)[0]
        ratios = _mat(ea, ratio_row, ratio_row, 7, 18)[0]
        idxs = _mat(ea, idx_row, idx_row, 7, 18)[0]
        if tag in ("CT3", "CV3"):
            # In CT3/CV3 rows 39=index, 40=nickname, 41=ratio, 42=sensor, 43=col_idx
            nicks = _mat(ea, 40, 40, 7, 18)[0]
            ratios = _mat(ea, 41, 41, 7, 18)[0]
            idxs = _mat(ea, 43, 43, 7, 18)[0]
        chans = {str(n): (float(r), int(ix)) for n, r, ix in zip(nicks, ratios, idxs, strict=True)}

        # Read Time=1 struts & Exp_Init conditional F0
        t1_row = _mat(df, 3, 3, 4, 16)[0]
        time1_struts_N = {s: -float(t1_row[chans[s][1]]) * chans[s][0] * 1000.0 for s in ("S1", "S2", "S3")}
        f0_cond = np.zeros(len(IDS), dtype=float)
        for r in _mat(ei, 28, 39, 5, 7):
            nick, _, val = r
            sign = -1.0 if str(nick).startswith("S") else 1.0
            f0_cond[IDS.index(nick)] = float(val) * 1000.0 * sign

        # Read all needed stage force windows
        active = [ref, *stages]
        max_end = max(windows[s][1] for s in active)
        raw_series = {}
        for t_idx, row in enumerate(df.iter_rows(min_row=3, max_row=max_end + 2, min_col=4, max_col=16, values_only=True), 1):
            raw_series[t_idx] = row

        # Optical coordinates
        coord_rows = _mat(dc, 1, 330, 3, 21)
        corr = np.array([r[1:4] for r in coord_rows[8:14]], dtype=float)

        # Held-out Result_Forces increments (rows 10..21, step 0 is col G=7, step k is col 7+k)
        rf_inc_rows = _mat(rf, 10, 21, 5, 30)
        rf_headers = _mat(rf, 8, 8, 5, 30)[0]
        step_to_rf_col = {}
        for ci, h in enumerate(rf_headers):
            if _num(h):
                step_to_rf_col[int(h)] = ci

        stage_list = []
        for s in active:
            b_idx, e_idx = windows[s]
            forces_N = {}
            for m_name in IDS:
                fac, col_i = chans[m_name]
                sign = -1.0 if m_name.startswith("S") else 1.0
                vals = [float(raw_series[t][col_i]) * fac * 1000.0 * sign for t in range(b_idx, e_idx + 1)]
                forces_N[m_name] = float(np.mean(vals))

            start = 45 + 13 * s
            block = coord_rows[start + 6 : start + 12]
            raw_c = np.array([r[10:16] for r in block], dtype=float)
            obs_c = raw_c[:, 3:].copy()
            obs_c[:3] = (raw_c[:3, :3] + raw_c[:3, 3:]) / 2.0
            q_m = (obs_c + corr) / 1000.0

            added = [float(drive[s])] * 3 if tag in ("low", "high") else [0.0] * 3
            rf_delta_N = {}
            if s in step_to_rf_col:
                ci = step_to_rf_col[s]
                for rr in rf_inc_rows:
                    m_name = str(rr[0])
                    sign = -1.0 if m_name.startswith("S") else 1.0
                    rf_delta_N[m_name] = float(rr[ci]) * 1000.0 * sign

            stage_list.append({
                "id": s,
                "q_m": q_m,
                "forces_N": forces_N,
                "added_N": added,
                "rf_delta_N": rf_delta_N,
            })

        return {
            "sequence": tag,
            "nominal_N": nominal_N,
            "noise_N": noise_cfg["high" if tag == "high" else "low"],
            "time1_struts_N": time1_struts_N,
            "f0_cond_N": f0_cond,
            "stages": stage_list,
        }
    finally:
        wb.close()


def assemble_equilibrium_matrix(q_m: np.ndarray) -> np.ndarray:
    q = np.asarray(q_m, dtype=float)
    a = np.zeros((18, 12), dtype=float)
    for i, (_, j, k) in enumerate(MEMBERS):
        d = q[k] - q[j]
        L = float(np.linalg.norm(d))
        u = d / L
        a[3 * j : 3 * j + 3, i] = u
        a[3 * k : 3 * k + 3, i] = -u
    return a[FREE]


def assemble_external_load(added_N) -> np.ndarray:
    add = np.asarray(added_N, dtype=float)
    f = np.zeros((6, 3), dtype=float)
    f[:3, 2] = -45.7
    f[3:, 2] = -41.6 - add
    return f.ravel()[FREE]


def min_member_length(q_m: np.ndarray) -> float:
    q = np.asarray(q_m, dtype=float)
    return min(float(np.linalg.norm(q[j] - q[k])) for _, j, k in MEMBERS)


def build_single_state_system(stage: dict, rec: dict, sensors: list[str], cfg: dict, f0_shift: np.ndarray | None = None):
    q = stage["q_m"]
    b = assemble_equilibrium_matrix(q)
    ex = assemble_external_load(stage["added_N"])
    extra = (FREE[:, None] == np.array(cfg["estimated_support_dofs"])[None, :]).astype(float)
    b_full = np.column_stack((b, extra))
    sel = np.eye(b_full.shape[1])[[IDS.index(s) for s in sensors]]
    A = np.vstack((b_full, sel))
    obs_sens = [stage["forces_N"][s] + (float(f0_shift[IDS.index(s)]) if f0_shift is not None else 0.0) for s in sensors]
    obs = np.r_[-ex, obs_sens]
    s_bal = max(cfg["balance_floor_N"], 8.0 * cfg["geometry_accuracy_m"] * rec["nominal_N"] / min_member_length(q))
    scale = np.r_[np.repeat(s_bal, len(FREE)), [rec["noise_N"][s] for s in sensors]]
    bounds = list(zip(FORCE_MIN_N.tolist(), FORCE_MAX_N.tolist())) + [(None, None)]
    return A, obs, scale, bounds


def build_single_state_exact_inc(stage: dict, rec: dict, sensors: list[str], cfg: dict, f0_vec: np.ndarray):
    q = stage["q_m"]
    b = assemble_equilibrium_matrix(q)
    ex = assemble_external_load(stage["added_N"])
    extra = (FREE[:, None] == np.array(cfg["estimated_support_dofs"])[None, :]).astype(float)
    b_full = np.column_stack((b, extra))
    sel = np.eye(b_full.shape[1])[[IDS.index(s) for s in sensors]]
    A = np.vstack((b_full, sel))
    obs = np.r_[-ex - (b @ f0_vec), [stage["forces_N"][s] for s in sensors]]
    s_bal = max(cfg["balance_floor_N"], 8.0 * cfg["geometry_accuracy_m"] * rec["nominal_N"] / min_member_length(q))
    scale = np.r_[np.repeat(s_bal, len(FREE)), [rec["noise_N"][s] for s in sensors]]
    bounds = [(float(lo - f0), float(hi - f0)) for lo, hi, f0 in zip(FORCE_MIN_N, FORCE_MAX_N, f0_vec)] + [(None, None)]
    return A, obs, scale, bounds


def build_joint_system(stages: list[dict], rec: dict, sensors: list[str], cfg: dict, use_nominal_5pct: bool = False):
    n_st = len(stages)
    n_v = n_st * 13
    rows_a, rows_obs, rows_scale = [], [], []
    bounds = (list(zip(FORCE_MIN_N.tolist(), FORCE_MAX_N.tolist())) + [(None, None)]) * n_st

    for k, st in enumerate(stages):
        Ak, obsk, sck, _ = build_single_state_system(st, rec, sensors, cfg, f0_shift=None)
        blk = np.zeros((len(FREE), n_v), dtype=float)
        blk[:, k * 13 : (k + 1) * 13] = Ak[: len(FREE), :]
        rows_a.append(blk)
        rows_obs.append(obsk[: len(FREE)])
        rows_scale.append(sck[: len(FREE)])

    ref_st = stages[0]
    for k in range(1, n_st):
        st = stages[k]
        for s in sensors:
            idx = IDS.index(s)
            r = np.zeros((1, n_v), dtype=float)
            r[0, k * 13 + idx] = 1.0
            r[0, idx] = -1.0
            rows_a.append(r)
            rows_obs.append(np.array([st["forces_N"][s] - ref_st["forces_N"][s]], dtype=float))
            rows_scale.append(np.array([math.hypot(rec["noise_N"][s], rec["noise_N"][s])], dtype=float))

    if use_nominal_5pct and ref_st["id"] == 0:
        frac = cfg["nominal_preload_envelope_fraction"]
        r = np.zeros((1, n_v), dtype=float)
        r[0, :3] = 1.0 / 3.0
        rows_a.append(r)
        rows_obs.append(np.array([-rec["nominal_N"]], dtype=float))
        rows_scale.append(np.array([frac * rec["nominal_N"] / cfg["noise_multiplier"]], dtype=float))

    return np.vstack(rows_a), np.concatenate(rows_obs), np.concatenate(rows_scale), bounds


def solve_lp_interval(A: np.ndarray, obs: np.ndarray, scale: np.ndarray, bounds: list, c: np.ndarray, halfband: float, method: str = "highs-ds") -> IndepInterval:
    a_norm = A / scale[:, None]
    b_norm = obs / scale
    aub = np.vstack((a_norm, -a_norm))
    rhs = np.r_[b_norm + halfband, -b_norm + halfband]
    lo = linprog(c, A_ub=aub, b_ub=rhs, bounds=bounds, method=method)
    hi = linprog(-c, A_ub=aub, b_ub=rhs, bounds=bounds, method=method)
    if 2 in (lo.status, hi.status):
        return IndepInterval("INFEASIBLE")
    if 3 in (lo.status, hi.status):
        return IndepInterval("UNBOUNDED")
    if lo.status != 0 or hi.status != 0:
        return IndepInterval("LP_FAILED")
    return IndepInterval("BOUNDED", float(c @ lo.x), float(c @ hi.x), lo.x, hi.x)


def svd_rank_and_null(A: np.ndarray, scale: np.ndarray, c: np.ndarray, rcond: float = 1e-9):
    a_norm = A / scale[:, None]
    _, s, vt = np.linalg.svd(a_norm, full_matrices=True)
    thresh = rcond * s[0] if len(s) else 0.0
    rk = int(np.count_nonzero(s > thresh))
    smin = float(s[rk - 1]) if rk > 0 else 0.0
    nproj = float(np.linalg.norm(vt[rk:] @ c))
    return rk, smin, float(s[0]) / smin if smin > 0 else np.inf, nproj
