#!/usr/bin/env python3
"""fig5_map_geometry.py — 图 5.4：终图到官方房间模型的最近点距离中位数

数据源（真实工件）：
  seed_runs_eval.json（P1/P2 的 final/own 中位距离）
  map_level_p3_2026-12-22.json（P3 的 BE 与修正臂；P3 未修正臂无终图 PLY）
在 coord_design_audit_2026-12-06/ 下。点 = 逐 seed，条 = seed 均值。
地图只经公开变换链，无拟合；模型是房间表面，数值用于定位而非评分完整度。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch5/fig5_map_geometry.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np

from thesis_style import (C, FS_SMALL, apply_style, new_fig, save, tidy)

apply_style()

EV = pathlib.Path("/data/monogs-ours/research/r3_takeover/evidence_data/"
                  "coord_design_audit_2026-12-06")
se = json.loads((EV / "seed_runs_eval.json").read_text())
p3 = json.loads((EV / "map_level_p3_2026-12-22.json").read_text())

data = {}
for pk in ("pair1", "pair2"):
    d = {}
    for arm, key in (("BE", "BE"), ("uncorrected", "BX_orig"), ("corrected", "BX_fix")):
        d[arm] = [(se["pairs"][pk]["seeds"][sk][key]["map"]["final/own"]["median_cm"],
                   se["pairs"][pk]["seeds"][sk][key]["map"]["final/own"]["frac_lt_5cm"])
                  for sk in ("s0", "s1", "s2")]
    data[pk] = d
data["pair3"] = {
    "BE": [(p3["runs"]["BE"][k]["median_cm"], p3["runs"]["BE"][k]["frac_lt_5cm"])
           for k in ("s0", "s1", "s2")],
    "uncorrected": [(p3["runs"]["uncorr"][k]["median_cm"], p3["runs"]["uncorr"][k]["frac_lt_5cm"])
                    for k in sorted(p3["runs"]["uncorr"])],
    "corrected": [(p3["runs"]["corr"][k]["median_cm"], p3["runs"]["corr"][k]["frac_lt_5cm"])
                  for k in ("s0", "s1", "s2")],
}

PANELS = [("pair1", "P1（10.6°）"), ("pair2", "P2（38.2°）"), ("pair3", "P3（44.1°）")]
ARMS = [("BE", "自建", C["grey_bg"], C["grey"], None),
        ("uncorrected", "未修正接管", "white", C["vermillion"], None),
        ("corrected", "修正接管", C["blue_bg"], C["blue"], "///")]
x = np.arange(len(PANELS))
w = 0.26

fig, ax = new_fig(7.0)
for j, (arm, lab, fc, ec, hatch) in enumerate(ARMS):
    xs, means = [], []
    for i, (pk, _) in enumerate(PANELS):
        vals = [v[0] for v in data[pk].get(arm, [])]
        if not vals:
            continue
        xs.append(i + (j - 1) * w)
        means.append(float(np.mean(vals)))
        for v in vals:
            ax.plot(i + (j - 1) * w, v, "o", ms=2.6, color=C["ink"], alpha=0.65, zorder=3)
    ax.bar(xs, means, w, color=fc, edgecolor=ec, lw=0.7, hatch=hatch, label=lab)

ax.set_xticks(x)
ax.set_xticklabels([p[1] for p in PANELS])
ax.set_ylabel("终图到房间模型的中位最近点距离（cm）")
ax.set_ylim(0, 26)
tidy(ax)
ax.legend(frameon=False, loc="upper center", ncol=3, fontsize=FS_SMALL,
          bbox_to_anchor=(0.5, 1.12), handlelength=1.4, columnspacing=1.4)
fig.tight_layout()
save(fig, "ch5_fig6_map_geometry")
