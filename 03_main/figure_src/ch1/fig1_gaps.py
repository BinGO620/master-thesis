#!/usr/bin/env python3
"""fig1_gaps.py — 图 1.1：四条技术线索的空缺与三项工作的对应

纯示意图（无实验数据源）。左列是四条技术线索，中列是各自的空缺，
右列是本文对应的研究内容与所在章。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch1/fig1_gaps.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib.patches as mpatches

from thesis_style import (C, FS_LABEL, FS_SMALL, apply_style, canvas_fig, save)

apply_style()

# 画布比 = 100 x 47 单位，数据坐标铺满整张 15.56 cm 宽的图（无留白）
fig, ax = canvas_fig(7.31, xlim=(0, 100), ylim=(0, 47))

EDGE = C["edge"]


def box(x, y, w, h, text, fc, ec=EDGE, fs=FS_SMALL, bold=False):
    ax.add_patch(mpatches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2",
        fc=fc, ec=ec, lw=0.8, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=C["ink"], linespacing=1.45, zorder=3,
            fontweight="bold" if bold else "normal")


def arrow(x1, x2, y):
    ax.annotate("", xy=(x2, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle="-|>", color=EDGE, lw=0.8,
                                mutation_scale=7, shrinkA=0, shrinkB=0))


# 列头
for x, label in [(11, "技术线索"), (43, "留下的空缺"), (82, "本文的对应")]:
    ax.text(x, 44.3, label, ha="center", va="center", fontsize=FS_LABEL,
            fontweight="bold", color=C["ink"])

# 三列几何
X1, W1 = 1.0, 20.0
X2, W2 = 25.0, 36.0
X3, W3 = 66.0, 33.0
Y0, ROWH, GAP = 32.0, 8.2, 2.4

rows = [
    ("动态干扰处理", "免语义判别在动态\n占比高时失效",
     "研究内容一\n可靠性引导观测处理（第 3 章）", "obs"),
    ("表示与动态建模", "在线增量下难同时\n守住帧率与精度", "（本文不进入，留作最远展望）", None),
    ("运行后地图", "不分析错误来自何处，\n也不管能否复用",
     "研究内容二\n表示、压缩与离线修复（第 4 章）", "map"),
    ("地图状态连续性", "载入的图落在错误坐标\n且不报错",
     "研究内容三\n坐标修正与代价界（第 5 章）", "state"),
]

for i, (lead, gap, sol, layer) in enumerate(rows):
    y = Y0 - i * (ROWH + GAP)
    box(X1, y, W1, ROWH, lead, C["grey_bg"])
    box(X2, y, W2, ROWH, gap, C["orange_bg"] if layer else C["grey_bg"],
        fs=FS_SMALL)
    if layer:
        ec, bg = {"obs": (C["blue"], C["blue_bg"]),
                  "map": (C["green"], C["green_bg"]),
                  "state": (C["orange"], C["orange_bg"])}[layer]
        box(X3, y, W3, ROWH, sol, bg, ec=ec)
    else:
        box(X3, y, W3, ROWH, sol, C["grey_bg"], ec=C["muted"])
    ym = y + ROWH / 2
    arrow(X1 + W1 + 0.6, X2 - 0.6, ym)
    arrow(X2 + W2 + 0.6, X3 - 0.6, ym)

save(fig, "fig1_gaps")
