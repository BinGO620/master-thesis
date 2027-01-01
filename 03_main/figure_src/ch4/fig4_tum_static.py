#!/usr/bin/env python3
"""fig4_tum_static.py — 图 4.5：TUM 三条静态序列上各方法的 ATE 分布

数据源（真实工件）：
  monogs-ours/resources/baselines/baselines_result/*/tracking_raw.csv
  三条 TUM 静态序列（f1_desk / f2_xyz / f3_office），每方法 3 种子 × 3 序列。
  与图 3.4（动态序列）对照：静态场景里各方法都收敛到 1–3 厘米。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch4/fig4_tum_static.py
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
SEQS = ["f1_desk", "f2_xyz", "f3_office"]
ORDER = ["WildGS-SLAM", "DynaSLAM", "NGD-SLAM", "RGD-SLAM", "DG-SLAM",
         "RoDyn-SLAM", "MonoGS", "ORB_SLAM3", "SplaTAM", "Co-SLAM"]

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
                if v < 100:
                    vals.append(v)
    if len(vals) >= 3:
        data.append((m, vals))

data.sort(key=lambda t: st.median(t[1]))
labels = [m for m, _ in data]
vals = [v for _, v in data]

fig, ax = new_fig(6.6)
bp = ax.boxplot(vals, tick_labels=labels, patch_artist=True, widths=0.56,
                showfliers=True,
                flierprops={"marker": "o", "ms": 3, "alpha": 0.5,
                            "markerfacecolor": C["vermillion"], "markeredgewidth": 0},
                medianprops={"color": C["ink"], "lw": 1.3},
                whiskerprops={"lw": 0.8, "color": C["edge"]},
                capprops={"lw": 0.8, "color": C["edge"]},
                boxprops={"lw": 0.8, "edgecolor": C["blue"]})
for patch in bp["boxes"]:
    patch.set_facecolor(C["blue_bg"])

ax.set_ylabel("ATE RMSE（cm）")
ax.tick_params(axis="x", rotation=30)
tidy(ax)
fig.tight_layout()
save(fig, "fig4_tum_static")
