#!/usr/bin/env python3
"""fig4_tail.py — 图 4.1：五个属性通道的范围膨胀比

数据源（真实工件）：
  monogs-ours/results/gs_compress/evidence/tail_census.json
  14 张动态地图，逐通道：膨胀比 ρ = 全范围 / 稳健范围（去掉最极端 0.1%）。
  比值越接近 1 分布越均匀；越大长尾越长。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch4/fig4_tail.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

from thesis_style import (C, apply_style, new_fig, save, tidy)

apply_style()

MONOGS = pathlib.Path("/data/monogs-ours")
TAIL = MONOGS / "results/gs_compress/evidence/tail_census.json"

d = json.loads(TAIL.read_text())
CHANS = [("xyz", "位置"), ("scale", "尺度"), ("rot3", "旋转"),
         ("f_dc", "直流色"), ("opacity", "不透明度")]

names, vals = [], []
for key, label in CHANS:
    v = [m["groups"][key]["q0.1"]["inflation"] for m in d["maps"]
         if key in m.get("groups", {})]
    if v:
        names.append(label)
        vals.append(v)

fig, ax = new_fig(6.6)
bp = ax.boxplot(vals, tick_labels=names, patch_artist=True, widths=0.5,
                medianprops={"color": C["ink"], "lw": 1.4},
                flierprops={"marker": "o", "ms": 3.5, "alpha": 0.6,
                            "markeredgewidth": 0,
                            "markerfacecolor": C["blue"]},
                whiskerprops={"lw": 0.8, "color": C["edge"]},
                capprops={"lw": 0.8, "color": C["edge"]},
                boxprops={"lw": 0.8, "edgecolor": C["blue"]})
for patch in bp["boxes"]:
    patch.set_facecolor(C["blue_bg"])
ax.axhline(1.0, color=C["muted"], lw=0.8, ls="--")
ax.set_ylabel("范围膨胀比 ρ = 全范围 / 稳健范围")
tidy(ax)
fig.tight_layout()
save(fig, "fig4_tail")
