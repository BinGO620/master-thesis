#!/usr/bin/env python3
"""fig5_lineage.py — 图 5.8：终图的谱系构成与后代属性

数据源（真实工件）：
  monogs-ours/research/r3_takeover/evidence_data/coord_design_audit_2026-12-06/
  b5_provenance_analysis.json（P1 s0）、c3_bx_seed0_provenance.json（P3 s0）、
  c3_bx_seed1_provenance.json（P3 s1）
  (a) 终图的谱系构成，全部份额用同一分母（终图基元数）：载入根 / 载入后代 / 原生；
      载入根切片为亚百分点，数值直接标注；
  (b) 载入后代与原生基元的中位不透明度 logit（各运行）。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch5/fig5_lineage.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np

from thesis_style import (C, FS_SMALL, apply_style, new_fig, panel_label, save, tidy)

apply_style()

EV = pathlib.Path("/data/monogs-ours/research/r3_takeover/evidence_data/"
                  "coord_design_audit_2026-12-06")
RUNS = [
    ("P1 s0", EV / "b5_provenance_analysis.json"),
    ("P3 s0", EV / "c3_bx_seed0_provenance.json"),
    ("P3 s1", EV / "c3_bx_seed1_provenance.json"),
]
runs = [(lab, json.loads(p.read_text())) for lab, p in RUNS]

root = [r["class_counts"]["LOADED-root"]["n"] / r["n_ply"] * 100 for _, r in runs]
desc = [r["class_counts"]["LOADED-desc"]["n"] / r["n_ply"] * 100 for _, r in runs]
nat = [r["class_counts"]["NATIVE"]["n"] / r["n_ply"] * 100 for _, r in runs]
names = [lab for lab, _ in runs]

fig, (ax1, ax2) = new_fig(6.8, nrows=1, ncols=2,
                          gridspec_kw={"width_ratios": [1.35, 1]})

x = np.arange(len(names))
ax1.bar(x, root, 0.55, label="载入根（<0.5%）", color=C["blue"])
ax1.bar(x, desc, 0.55, bottom=root, label="载入后代", color=C["sky"])
ax1.bar(x, nat, 0.55, bottom=np.array(root) + np.array(desc), label="原生",
        color="white", edgecolor=C["ink"], lw=0.6, hatch="///")
ax1.set_xticks(x)
ax1.set_xticklabels(names)
ax1.set_ylabel("占终图基元的比例（%）")
ax1.set_ylim(0, 118)
tidy(ax1)
ax1.legend(loc="upper left", ncol=3, fontsize=FS_SMALL,
           bbox_to_anchor=(0, 1.0), handlelength=1.2, columnspacing=0.8)
for i, r in enumerate(root):
    ax1.text(i, 2.0, f"{r:.2f}%", ha="center", va="bottom", fontsize=FS_SMALL,
             color="white", fontweight="bold")
ax1.text(0.0, 1.10, "(a) 谱系构成（同一分母）", transform=ax1.transAxes,
         ha="left", va="bottom", fontsize=FS_SMALL, color=C["ink"])

w = 0.36
for i, (lab, r) in enumerate(runs):
    cc = r["class_counts"]
    ax2.bar(i - w / 2, cc["LOADED-desc"]["opacity_logit"]["p50"], w,
            color=C["sky"], edgecolor=C["ink"], lw=0.5)
    ax2.bar(i + w / 2, cc["NATIVE"]["opacity_logit"]["p50"], w,
            color="white", edgecolor=C["ink"], lw=0.7, hatch="///")
ax2.set_xticks(np.arange(len(names)))
ax2.set_xticklabels(["P1 s0", "P3 s0", "P3 s1"])
ax2.set_ylabel("中位不透明度 logit")
tidy(ax2)
ax2.text(0.0, 1.10, "(b) 后代与原生（蓝 / 斜纹）", transform=ax2.transAxes,
         ha="left", va="bottom", fontsize=FS_SMALL, color=C["ink"])

fig.tight_layout()
save(fig, "ch5_fig4_lineage")
