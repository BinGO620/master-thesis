#!/usr/bin/env python3
"""fig3_tum_dynamic.py — 图 3.4：TUM 三条行走序列上各方法的 ATE 分布

数据源（真实工件）：
  monogs-ours/resources/baselines/baselines_result/*/tracking_raw.csv
  三条 TUM 行走序列（f3_wk_hf / f3_wk_rpy / f3_wk_xyz），每方法 3 种子 × 3 序列。
  发散值（ATE ≥ 500 cm）不入箱线图，在正文说明。
按中位数升序排列；纵轴为对数。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch3/fig3_tum_dynamic.py
"""
import csv
import pathlib
import statistics as st
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from thesis_style import (C, apply_style, new_fig, save, tidy)

apply_style()

MONOGS = pathlib.Path("/data/monogs-ours")
BASE = MONOGS / "resources/baselines/baselines_result"
SEQS = ["f3_wk_hf", "f3_wk_rpy", "f3_wk_xyz"]
ORDER = ["WildGS-SLAM", "DynaSLAM", "NGD-SLAM", "RGD-SLAM", "DG-SLAM",
         "RoDyn-SLAM", "DynaGSLAM", "MonoGS", "ORB_SLAM3", "SplaTAM"]

data = []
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
                if v < 500:
                    vals.append(v)
    if len(vals) >= 3:
        data.append((m, vals))

# 按中位数升序
data.sort(key=lambda t: st.median(t[1]))
labels = [m for m, _ in data]
vals = [v for _, v in data]

fig, ax = new_fig(7.0)
bp = ax.boxplot(vals, tick_labels=labels, patch_artist=True, widths=0.55,
                showfliers=True,
                flierprops={"marker": "o", "ms": 3.2, "alpha": 0.55,
                            "markerfacecolor": C["blue"], "markeredgewidth": 0},
                medianprops={"color": C["ink"], "lw": 1.3},
                whiskerprops={"lw": 0.8, "color": C["edge"]},
                capprops={"lw": 0.8, "color": C["edge"]},
                boxprops={"lw": 0.8, "edgecolor": C["blue"]})
for patch in bp["boxes"]:
    patch.set_facecolor(C["blue_bg"])

ax.set_yscale("log")
ax.set_ylim(2, 950)
ax.set_ylabel("ATE RMSE（cm，对数轴）")
ax.tick_params(axis="x", rotation=28)
ax.tick_params(axis="y", which="minor", length=1.8)
tidy(ax)
fig.tight_layout()
save(fig, "fig3_tum_dynamic")
