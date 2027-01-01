#!/usr/bin/env python3
"""fig1_architecture.py — 图 1.2：三研究内容在动态 3DGS-SLAM 流水线中的三层定位

纯示意图（无实验数据源）。中排是动态高斯 SLAM 的流水线，上排是三项研究内容
各自作用的层，下排是贯穿三层的问题来源（动态干扰）。

标签口径与第 1 章 §1.3、第 6 章结论逐字一致：
  观测层 = 可靠性引导观测处理；地图层 = 表示、压缩与离线修复；
  状态层 = 跨会话接管的坐标修正与代价界。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch1/fig1_architecture.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch

from thesis_style import (C, FS_LABEL, FS_SMALL, apply_style, canvas_fig, save)

apply_style()

EDGE = C["edge"]

# 画布 100 x 54 单位（铺满 15.56 cm 宽；1 单位 = 0.1556 cm）
fig, ax = canvas_fig(8.41, xlim=(0, 100), ylim=(0, 54))


def box(x, y, w, h, text, fc, ec=EDGE, fs=FS_SMALL, lw=0.8, ls="-", bold=False):
    ax.add_patch(mpatches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0,rounding_size=0.9",
        fc=fc, ec=ec, lw=lw, ls=ls, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=C["ink"], linespacing=1.45, zorder=3,
            fontweight="bold" if bold else "normal")


def arrow(p, q, color=EDGE, ls="-", lw=0.9, ms=7):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms,
                                 color=color, lw=lw, ls=ls,
                                 shrinkA=0, shrinkB=1.5, zorder=1))


# ---------------------------------------------------------------- 主体流水线
stages = ["RGB-D\n输入", "跟踪\n逐帧位姿优化", "建图\n高斯优化",
          "地图状态\n维护", "地图"]
N = len(stages)
X0, X1 = 1.2, 98.8
GAP = 3.6
BW = (X1 - X0 - (N - 1) * GAP) / N
BY, BH = 24.5, 8.6
cx = []
for i, t in enumerate(stages):
    x = X0 + i * (BW + GAP)
    box(x, BY, BW, BH, t, C["grey_bg"])
    cx.append(x + BW / 2)
for i in range(N - 1):
    xa = X0 + (i + 1) * BW + i * GAP
    arrow((xa + 0.4, BY + BH / 2), (xa + GAP - 0.4, BY + BH / 2))

# 渲染反馈：建图 -> 跟踪（经流水线下方，只在两端有箭头）
fb_y = 19.2
ax.plot([cx[2], cx[2]], [BY - 0.2, fb_y], color=C["muted"], lw=0.8)
ax.plot([cx[1] + 6.0, cx[2]], [fb_y, fb_y], color=C["muted"], lw=0.8)
ax.annotate("", xy=(cx[1] + 6.0, BY - 0.2), xytext=(cx[1] + 6.0, fb_y + 1.6),
            arrowprops=dict(arrowstyle="-|>", color=C["muted"], lw=0.8,
                            mutation_scale=6, shrinkA=0, shrinkB=0))
ax.text((cx[1] + 6.0 + cx[2]) / 2, fb_y - 2.2, "渲染反馈", ha="center", va="top",
        fontsize=FS_SMALL, color=C["muted"])

# ---------------------------------------------------------------- 三项研究内容
top_y, top_h = 39.5, 13.2
# (x0, width, 层名, 内容, 章, 边色, 底色, 箭头落点 x)
layers = [
    (1.2, 35.0, "研究内容一 · 观测层", "可靠性引导观测处理", "第 3 章",
     C["blue"], C["blue_bg"], cx[1]),
    (39.0, 24.5, "研究内容二 · 地图层", "表示、压缩与离线修复", "第 4 章",
     C["green"], C["green_bg"], cx[2]),
    (66.0, 32.8, "研究内容三 · 状态层", "跨会话接管的坐标修正与代价界", "第 5 章",
     C["orange"], C["orange_bg"], cx[3]),
]
for x, w, l1, l2, l3, ec, bg, tx in layers:
    box(x, top_y, w, top_h, f"{l1}\n{l2}\n{l3}", bg, ec=ec)
    arrow((tx, top_y - 0.3), (tx, BY + BH + 0.3), color=ec, lw=1.0)

# ---------------------------------------------------------------- 动态干扰
dy, dh = 2.0, 7.6
box(1.2, dy, 46.0, dh, "动态干扰：行人、搬运物体、物体的出现与移除",
    C["vermillion_bg"], ec=C["vermillion"])
arrow((cx[0], dy + dh + 0.3), (cx[0], BY - 0.3), color=C["vermillion"], lw=1.0)
arrow((cx[1] - 4.0, dy + dh + 0.3), (cx[1] - 4.0, BY - 0.3), color=C["vermillion"], lw=1.0)

save(fig, "fig1_architecture")
