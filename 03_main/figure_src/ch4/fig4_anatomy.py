#!/usr/bin/env python3
"""fig4_anatomy.py — 图 4.3：动态地图的几何统计与外部系统对照

数据源（真实工件）：
  monogs-ours/results/gs_compress/evidence/anatomy_census.json
  （与 RoGS-Map/results/gs_compress/evidence/anatomy_census.json 同一文件）
口径：iso_frac = 最大/最小尺度轴之比在 log 域小于 0.1 的基元占比。
  (a) 本文栈动态序列与 held-out 序列的逐序列分布（箱线图 + 抖动点）；
  (b) 三组的中位占比（先按序列取均值，再跨序列取中位；对数轴）。

中位占比：本文栈 86.6%，held-out 81.1%，DynaGSLAM 0.006%。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch4/fig4_anatomy.py
"""
import json
import pathlib
import statistics as st
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np

from thesis_style import (C, FS_SMALL, apply_style, new_fig, panel_label, save, tidy)

apply_style()

CENSUS = pathlib.Path("/data/monogs-ours/results/gs_compress/evidence/anatomy_census.json")
rows = json.loads(CENSUS.read_text())

groups = defaultdict(list)
for r in rows:
    groups[r["panel"]].append(r)

PANELS = [("ours_dynamic", "本文栈\n动态序列"), ("ours_heldout", "held-out\n序列"),
          ("dynagslam", "DynaGSLAM\n对照")]
seq_mean = {}
for pn, _ in PANELS:
    by_seq = defaultdict(list)
    for r in groups[pn]:
        by_seq[r["seq"]].append(r["iso_frac"] * 100)
    seq_mean[pn] = [sum(v) / len(v) for v in by_seq.values()]

med = {pn: st.median(seq_mean[pn]) for pn, _ in PANELS}

fig, (ax1, ax2) = new_fig(6.4, nrows=1, ncols=2,
                          gridspec_kw={"width_ratios": [1.6, 1]})

# ---- (a) 两组的逐序列分布
dyn = seq_mean["ours_dynamic"]
held = seq_mean["ours_heldout"]
bp = ax1.boxplot([dyn, held], tick_labels=["本文栈动态序列\n（7 条）", "held-out 序列\n（6 条）"],
                 patch_artist=True, widths=0.42,
                 medianprops={"color": C["ink"], "lw": 1.3},
                 flierprops={"marker": "o", "ms": 3.2, "alpha": 0.6,
                             "markeredgewidth": 0, "markerfacecolor": C["blue"]},
                 whiskerprops={"lw": 0.8, "color": C["edge"]},
                 capprops={"lw": 0.8, "color": C["edge"]},
                 boxprops={"lw": 0.8, "edgecolor": C["blue"]})
for patch in bp["boxes"]:
    patch.set_facecolor(C["blue_bg"])
rng = np.random.default_rng(0)
for x0, vals, col in ((0, dyn, C["blue"]), (1, held, C["green"])):
    ax1.scatter(x0 + rng.uniform(-0.11, 0.11, len(vals)), vals, s=12, color=col,
                edgecolors="white", linewidths=0.4, zorder=3)
ax1.set_ylabel("接近各向同性的基元占比（%）")
ax1.set_ylim(55, 100)
tidy(ax1)
panel_label(ax1, "(a)", x=0.0, y=1.01, ha="left")

# ---- (b) 三组中位占比（对数轴）
names = [lab.replace("\n", "") for _, lab in PANELS]
meds = [max(med[pn], 0.01) for pn, _ in PANELS]
colors = [C["blue"], C["green"], C["muted"]]
bars = ax2.bar(range(len(meds)), meds, color=colors, width=0.6)
for i, (b, m) in enumerate(zip(bars, meds)):
    mm = med[PANELS[i][0]]
    ax2.text(b.get_x() + b.get_width() / 2, m * 1.35,
             f"{mm:.1f}%" if mm >= 1 else f"{mm:.3f}%",
             ha="center", va="bottom", fontsize=FS_SMALL, color=C["ink"])
ax2.set_yscale("log")
ax2.set_ylim(0.005, 400)
ax2.set_xticks(range(len(meds)))
ax2.set_xticklabels(["本文栈", "held-out", "DynaGSLAM"])
ax2.set_ylabel("中位占比（%，对数轴）")
tidy(ax2)
panel_label(ax2, "(b)", x=0.0, y=1.01, ha="left")

fig.tight_layout()
save(fig, "fig4_anatomy")
