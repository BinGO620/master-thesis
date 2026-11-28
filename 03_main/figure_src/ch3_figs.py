#!/usr/bin/env python3
"""ch3_figs.py — 第 3 章（研究内容一）的数据图

两张图，全部来自真实工件，不造数据：

  图 A  fig3_factorial.pdf   全因子消融的 8 组合 × 5 序列 ATE
       源 = /data/RoGS-SLAM/results/evidence/wpa_factorial_readout.json
       每组 3 seed，画均值与标准差；按 K/R/L 三个组件的开关组合排列

  图 B  fig3_tum_dynamic.pdf TUM 动态序列上 11 方法的 ATE 分布
       源 = /data/RoGS-SLAM 之外的基线库
            resources/baselines/baselines_result/*/tracking_raw.csv
       取三条 TUM 行走序列（f3_wk_hf/rpy/xyz），画箱线图，
       用来展示「动态程度」对各类方法的分化

复跑：
    /data/conda_envs/monogs-ours/bin/python figure_src/ch3_figs.py
输出到 03_main/figures/（PDF + PNG）。
"""
from __future__ import annotations

import csv
import json
import os
import pathlib
import statistics as st

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = ["Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"
MONOGS = pathlib.Path("/home/cb/data/monogs-ours")
FACTORIAL = pathlib.Path(
    "/data/RoGS-SLAM/results/evidence/wpa_factorial_readout.json"
)
BASE = MONOGS / "resources/baselines/baselines_result"

C_OK, C_BAD, C_MID = "#4a7ba7", "#c0504d", "#9bbb59"


def fig_factorial() -> None:
    """8 组合 × 5 序列的 ATE，按组件开关分组。"""
    d = json.loads(FACTORIAL.read_text())
    layers = d["layers"]
    seqs = ["mv_no_box", "mv_no_box2", "pt2", "balloon", "pt1"]
    seq_label = {
        "mv_no_box": "mv_no_box\n(纯物体)",
        "mv_no_box2": "mv_no_box2\n(纯物体)",
        "pt2": "pt2\n(纯人)",
        "balloon": "balloon\n(混合)",
        "pt1": "pt1\n(困难人)",
    }
    combos = ["K0R0L0", "K1R0L0", "K0R1L0", "K0R0L1",
              "K1R1L0", "K1R0L1", "K0R1L1", "K1R1L1"]
    # 组件：K=关键帧覆盖，R=鲁棒重加权，L=可靠性信号
    combo_label = {
        "K0R0L0": "全关", "K1R0L0": "仅覆盖", "K0R1L0": "仅重加权",
        "K0R0L1": "仅可靠性", "K1R1L0": "覆盖+重加权",
        "K1R0L1": "覆盖+可靠性", "K0R1L1": "重加权+可靠性",
        "K1R1L1": "全开",
    }

    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    width = 0.1
    xs = range(len(seqs))
    for i, combo in enumerate(combos):
        means, errs = [], []
        for s in seqs:
            cell = layers[s][combo]
            means.append(cell["ate_mean"])
            errs.append(cell["ate_sd"])
        off = (i - (len(combos) - 1) / 2) * width
        # 六种部分组合用同一绿色系的不同明度区分，全关/全开用独立色
        partial_shade = {
            "K1R0L0": "#dbe8c8", "K0R1L0": "#c5dba6", "K0R0L1": "#aecb84",
            "K1R1L0": "#97bb62", "K1R0L1": "#80a940", "K0R1L1": "#698f28",
        }
        color = C_OK if combo == "K1R1L1" else (
            C_BAD if combo == "K0R0L0" else partial_shade[combo])
        alpha = 1.0
        ax.bar([x + off for x in xs], means, width, yerr=errs,
               label=combo_label[combo], color=color, alpha=alpha,
               capsize=1.6, error_kw={"elinewidth": 0.7})
    ax.set_xticks(list(xs))
    ax.set_xticklabels([seq_label[s] for s in seqs], fontsize=10)
    ax.set_ylabel("ATE RMSE (cm)", fontsize=11)
    ax.legend(ncol=4, fontsize=9.5, loc="upper center",
              bbox_to_anchor=(0.5, 1.20), frameon=False)
    ax.grid(axis="y", ls=":", lw=0.6, alpha=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig3_factorial.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved fig3_factorial")


def fig_tum_dynamic() -> None:
    """TUM 三条行走序列上各方法的 ATE 箱线图。"""
    SEQS = ["f3_wk_hf", "f3_wk_rpy", "f3_wk_xyz"]
    ORDER = ["WildGS-SLAM", "DynaSLAM", "NGD-SLAM", "RGD-SLAM", "DG-SLAM",
             "RoDyn-SLAM", "DynaGSLAM", "MonoGS", "ORB_SLAM3", "SplaTAM"]
    data, labels = [], []
    for m in ORDER:
        p = BASE / m / "tracking_raw.csv"
        if not p.exists():
            continue
        rows = list(csv.DictReader(p.open()))
        vals = []
        for s in SEQS:
            for r in rows:
                if r["sequence"] == s and r["status"] == "OK":
                    try:
                        v = float(r["ate_rmse_cm"])
                    except (TypeError, ValueError):
                        continue
                    if v < 500:      # 发散值（10^3 以上）单独说明，不压箱线图
                        vals.append(v)
        if len(vals) >= 3:
            data.append(vals)
            labels.append(m)

    fig, ax = plt.subplots(figsize=(7.2, 3.8))
    bp = ax.boxplot(data, tick_labels=labels, patch_artist=True,
                    widths=0.58, showfliers=True,
                    flierprops={"marker": "o", "ms": 3.2, "alpha": 0.55,
                                "markerfacecolor": C_BAD, "markeredgewidth": 0},
                    medianprops={"color": "#333", "lw": 1.3})
    for patch in bp["boxes"]:
        patch.set_facecolor("#c9d9e8")
        patch.set_edgecolor("#5b7d9a")
    ax.set_yscale("log")
    ax.set_ylabel("ATE RMSE (cm，对数轴)", fontsize=10.5)
    ax.tick_params(axis="x", rotation=30, labelsize=9.5)
    ax.grid(axis="y", ls=":", lw=0.6, alpha=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig3_tum_dynamic.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved fig3_tum_dynamic")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig_factorial()
    fig_tum_dynamic()
