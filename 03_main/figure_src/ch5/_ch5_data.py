#!/usr/bin/env python3
"""_ch5_data.py — 第 5 章数据图的共用数据装载（与论文三 v010 同一批工件）

所有路径与 `gen_rewrite_figures.py`（论文三 v010 的生成器）一致，读出后按同样口径
复算（ATE = 自由刚体对齐后的平移 RMSE，correct_scale=False）。本模块只装载，不画图。
"""
from __future__ import annotations

import csv
import json
import math
import pathlib

import numpy as np

REPO = pathlib.Path("/data/monogs-ours")
EV = REPO / "research/r3_takeover/evidence_data/coord_design_audit_2026-12-06"
B = "results/paper3_probe"          # 相对 REPO 的路径

# 三对场景 × 三臂（与 gen_rewrite_figures.py 的 PAIRS 完全一致）
PAIRS = {
    "P1 (10.6°)": {
        "BE": [f"{B}/probeBprime_crowd3_BE/datasets_bonn/contract_full_crowd3_BE/seed_{s}/{d}" for s, d in
               [(0, "2026-11-14-15-36-57"), (1, "2026-11-14-16-32-46"), (2, "2026-11-14-17-29-14")]] + [
               f"{B}/p3_followup_20261226/BE/datasets_bonn/contract_full_crowd3_BE/seed_3/2026-12-27-02-26-00",
               f"{B}/p3_followup_20261226/BE/datasets_bonn/contract_full_crowd3_BE/seed_4/2026-12-27-02-26-08"],
        "uncorrected": [f"{B}/probeBprime_crowd3_BX/datasets_bonn/contract_full_crowd3_BX/seed_{s}/{d}" for s, d in
                        [(0, "2026-11-14-16-34-56"), (1, "2026-11-14-17-30-55"), (2, "2026-11-14-18-26-50")]],
        "corrected": [f"{B}/coordfix_lab_crowd3_BX/datasets_bonn/contract_full_crowd3_BX/seed_{s}/{d}" for s, d in
                      [(0, "2026-12-06-19-41-25"), (1, "2026-12-06-21-43-44"), (2, "2026-12-06-22-34-57")]] + [
                      f"{B}/p3_followup_20261226/P1corr/datasets_bonn/contract_full_crowd3_BX/seed_3/2026-12-26-23-50-29",
                      f"{B}/p3_followup_20261226/P1corr/datasets_bonn/contract_full_crowd3_BX/seed_4/2026-12-27-01-08-42"],
    },
    "P2 (38.2°)": {
        "BE": [f"{B}/contract_pair2_crowd_BE/datasets_bonn/contract_pair2_crowd_BE/seed_{s}/{d}" for s, d in
               [(0, "2026-11-15-00-22-54"), (1, "2026-11-15-01-23-37"), (2, "2026-11-15-02-24-22")]],
        "uncorrected": [f"{B}/contract_pair2_crowd_BX/datasets_bonn/contract_pair2_crowd_BX/seed_{s}/{d}" for s, d in
                        [(0, "2026-11-15-03-25-04"), (1, "2026-11-15-04-22-49"), (2, "2026-11-15-05-21-06")]],
        "corrected": [f"{B}/coordfix_lab_pair2_crowd_BX/datasets_bonn/contract_pair2_crowd_BX/seed_{s}/{d}" for s, d in
                      [(0, "2026-12-06-19-41-28"), (1, "2026-12-06-21-43-49"), (2, "2026-12-06-22-35-02")]],
    },
    "P3 (44.1°)": {
        "BE": [f"{B}/probeBprime_crowd3_BE/datasets_bonn/contract_full_crowd3_BE/seed_{s}/{d}" for s, d in
               [(0, "2026-11-14-15-36-57"), (1, "2026-11-14-16-32-46"), (2, "2026-11-14-17-29-14")]] + [
               f"{B}/p3_followup_20261226/BE/datasets_bonn/contract_full_crowd3_BE/seed_3/2026-12-27-02-26-00",
               f"{B}/p3_followup_20261226/BE/datasets_bonn/contract_full_crowd3_BE/seed_4/2026-12-27-02-26-08"],
        "uncorrected": [f"{B}/c3_nofix_crowd3_BX/seed_0",
                        f"{B}/p3_followup_20261222/c3_nofix_sym/datasets_bonn/contract_full_crowd3_BX/seed_1/2026-12-22-06-13-53",
                        f"{B}/p3_followup_20261222/c3_nofix_sym/datasets_bonn/contract_full_crowd3_BX/seed_2/2026-12-22-06-14-01"],
        "corrected": [f"{B}/c3_coordfix_crowd3_BX_seed0", f"{B}/c3_coordfix_crowd3_BX_seed1",
                      f"{B}/p3_followup_20261222/c3_coordfix_sym/datasets_bonn/contract_full_crowd3_BX/seed_2/2026-12-22-07-29-01",
                      f"{B}/p3_followup_20261226/P3corr/datasets_bonn/contract_full_crowd3_BX/seed_3/2026-12-26-23-50-24",
                      f"{B}/p3_followup_20261226/P3corr/datasets_bonn/contract_full_crowd3_BX/seed_4/2026-12-27-01-08-34"],
    },
}


def ate(path: str | pathlib.Path) -> float:
    """自由刚体对齐（correct_scale=False）后的平移 RMSE（cm）。"""
    j = json.load(open(REPO / path, encoding="utf-8"))
    P = np.asarray(j["trj_est"], dtype=np.float64)[:, :3, 3]
    Q = np.asarray(j["trj_gt"], dtype=np.float64)[:, :3, 3]
    mu, md = P.mean(0), Q.mean(0)
    S = P - mu
    H = (Q - md).T @ S / len(P)
    U, D, Vt = np.linalg.svd(H)
    Sm = np.eye(3)
    if np.linalg.det(U @ Vt) < 0:
        Sm[2, 2] = -1
    R = U @ Sm @ Vt
    t = md - R @ mu
    e = np.linalg.norm((R @ P.T).T + t - Q, axis=1) * 100.0
    return float(math.sqrt(float((e ** 2).mean())))


def pair_stats():
    """{pair: {arm: [ate...]}}"""
    out = {}
    for name, arms in PAIRS.items():
        out[name] = {arm: [ate(REPO / d / "plot/trj_full_final.json") for d in dirs]
                     for arm, dirs in arms.items()}
    return out


def per_frame_ape(path: str | pathlib.Path) -> np.ndarray:
    with open(REPO / path, encoding="utf-8") as f:
        return np.array([float(r["ape_cm"]) for r in csv.DictReader(f)])
