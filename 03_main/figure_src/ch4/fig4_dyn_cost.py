#!/usr/bin/env python3
"""fig4_dyn_cost.py — 图 4.6：反动态代价的逐序列读数

数据源（真实工件）：
  /data/RoGS-Map/results/paper2_fulltable/evidence/dyn_cost_5seq_2026-10-05.json
  冻结地图插入探针，基线臂，动态区 PSNR 增益（dB），按拥挤度升序。
  三条 crowd 序列最高（21–22 dB），单物体/单行人序列最低（17.9–19.5 dB）。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch4/fig4_dyn_cost.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from thesis_style import (C, FS_SMALL, apply_style, new_fig, save, tidy)

apply_style()

SRC = pathlib.Path(
    "/data/RoGS-Map/results/paper2_fulltable/evidence/dyn_cost_5seq_2026-10-05.json")
d = json.loads(SRC.read_text())
rows = [(r["seq"], r["bad_psnr_gain_db"]) for r in d["rows"] if r["arm"] == "baseline"]
rows.sort(key=lambda x: x[1])

seqs = [r[0] for r in rows]
gains = [r[1] for r in rows]
y = list(range(len(seqs)))

fig, ax = new_fig(6.6)
colors = [C["vermillion"] if "crowd" in s else (C["blue"] if s.startswith("person") else C["green"])
          for s in seqs]
ax.barh(y, gains, color=colors, height=0.58, edgecolor="none")
ax.set_yticks(y)
ax.set_yticklabels(seqs)
ax.set_xlabel("动态区 PSNR 增益（dB）")
ax.set_xlim(0, 25)
for i, g in enumerate(gains):
    ax.text(g + 0.4, i, f"{g:.1f}", va="center", ha="left", fontsize=FS_SMALL,
            color=C["ink"])
tidy(ax, grid_axis="x")
fig.tight_layout()
save(fig, "ch4_dyn_cost")
