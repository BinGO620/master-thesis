#!/usr/bin/env python3
"""fig4_rd_curves.py — 图 4.4：七条 BONN 序列上的率失真曲线

数据源（真实工件）：
  /data/RoGS-Map/results/gs_compress/evidence/rd/L2_*_rd_table.json
  七条序列 × 两臂（baseline / final）× 三种子，跨 seed 均值。
  (a) 全图 PSNR（两臂：实线+空心标记 = baseline 臂，虚线+实心标记 = final 臂；
      阴影带 = 跨 seed 四分位区间）；(b) 静态区 PSNR（baseline 臂）。
横轴为字节每基元。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch4/fig4_rd_curves.py
"""
import json
import pathlib
import re
import sys
from collections import defaultdict

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np
import matplotlib.pyplot as plt

from thesis_style import (C, FS_LABEL, FS_SMALL, SEQ_STYLE, apply_style,
                          new_fig, panel_label, save, tidy)

apply_style()

RD = pathlib.Path("/data/RoGS-Map/results/gs_compress/evidence/rd")
SEQS = ["balloon", "balloon2", "crowd", "crowd2", "crowd3", "person_tracking", "person_tracking2"]
SEQ_LABEL = {"person_tracking": "pt1", "person_tracking2": "pt2"}


def load_curves():
    data = defaultdict(lambda: defaultdict(lambda: ([], [])))
    for f in sorted(RD.glob("L2_*_rd_table.json")):
        d = json.loads(f.read_text())
        m = re.match(r"L2_(.+)_(baseline|final)_s(\d+)", d["tag"])
        if not m:
            continue
        seq, arm = m.group(1), m.group(2)
        for r in d["rows"]:
            if r.get("kind") == "baseline" or not r.get("render"):
                continue
            key = round(r["rate_bytes_per_prim"], 2)
            data[(seq, arm)][key][0].append(r["render"]["mean_psnr"])
            data[(seq, arm)][key][1].append(r["render"]["mean_static_psnr"])
    return data


data = load_curves()
fig, (ax1, ax2) = new_fig(7.4, nrows=1, ncols=2,
                          gridspec_kw={"width_ratios": [1.12, 1]})

# ---- (a) 全图 PSNR：两臂
for seq in SEQS:
    ckey, mk = SEQ_STYLE[seq]
    col = C[ckey]
    for arm, ls, mfc in (("baseline", "-", "none"), ("final", "--", col)):
        pts = data.get((seq, arm))
        if not pts:
            continue
        rates = sorted(pts)
        mean = [np.mean(pts[k][0]) for k in rates]
        lo = [np.percentile(pts[k][0], 25) for k in rates]
        hi = [np.percentile(pts[k][0], 75) for k in rates]
        ax1.plot(rates, mean, ls=ls, marker=mk, ms=3.6, color=col, mfc=mfc,
                 mew=0.7, lw=1.0, label=SEQ_LABEL.get(seq, seq) if arm == "baseline" else None)
        if arm == "final":
            ax1.fill_between(rates, lo, hi, color=col, alpha=0.10, lw=0)
ax1.set_xlabel("字节每基元")
ax1.set_ylabel("全图 PSNR（dB）")
tidy(ax1)
panel_label(ax1, "(a)", x=0.0, y=1.01, ha="left")

# ---- (b) 静态区 PSNR：baseline 臂
for seq in SEQS:
    pts = data.get((seq, "baseline"))
    if not pts:
        continue
    ckey, mk = SEQ_STYLE[seq]
    col = C[ckey]
    rates = sorted(pts)
    mean = [np.mean(pts[k][1]) for k in rates]
    ax2.plot(rates, mean, "-", marker=mk, ms=3.6, color=col, mfc="none",
             mew=0.7, lw=1.0)
ax2.set_xlabel("字节每基元")
ax2.set_ylabel("静态区 PSNR（dB）")
tidy(ax2)
panel_label(ax2, "(b)", x=0.0, y=1.01, ha="left")

handles, labels = ax1.get_legend_handles_labels()
fig.legend(handles, labels, loc="upper center", ncol=7, frameon=False,
           bbox_to_anchor=(0.5, 1.02), fontsize=FS_SMALL, handlelength=1.8,
           columnspacing=1.1)
fig.tight_layout(rect=(0, 0, 1, 0.93))
save(fig, "ch4_rd_curves")
