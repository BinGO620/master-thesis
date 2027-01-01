#!/usr/bin/env python3
"""fig5_failure_modes.py — 图 5.1：会话边界暴露的两种失效（示意图，无数据源）

(a) 状态失效：载入替换了参数与账本，却没有与维护它们的优化器状态一起交换；
(b) 坐标失效：两次会话各自锚在自己的首帧相机位姿上，地图跨过边界时带一个刚体位移。

内容与论文三 v010 的 Fig. 1 一致，按毕业论文统一风格用中文重绘。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch5/fig5_failure_modes.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch

from thesis_style import (C, FS_LABEL, FS_SMALL, apply_style, canvas_fig, save)

apply_style()

EDGE = C["edge"]
fig, ax = canvas_fig(7.4, xlim=(0, 100), ylim=(0, 48))

# 左右两个面板各占 48 宽
for px in (0.5, 50.5):
    ax.add_patch(mpatches.FancyBboxPatch(
        (px, 1.0), 49.0, 46.0, boxstyle="round,pad=0,rounding_size=1.0",
        fc="white", ec=C["grid"], lw=0.6, zorder=0))


def box(x, y, w, h, text, fc, ec=EDGE, ls="-", lw=0.8, fs=FS_SMALL):
    ax.add_patch(mpatches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8",
        fc=fc, ec=ec, lw=lw, ls=ls, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=C["ink"], linespacing=1.45, zorder=3)


def arrow(p, q, style="-|>", color=EDGE, ls="-", lw=0.9, ms=7):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms,
                                 color=color, lw=lw, ls=ls,
                                 shrinkA=0, shrinkB=1.0, zorder=1))


# ------------------------------------------------------------ (a) 状态失效
ax.text(25.0, 44.2, "(a) 状态失效", ha="center", va="center", fontsize=FS_LABEL,
        fontweight="bold", color=C["ink"])
box(4.0, 22.5, 18.0, 13.0, "参数张量 P\n（几何、外观）", C["blue_bg"], ec=C["blue"])
box(28.0, 22.5, 18.0, 13.0, "生命周期账本 L\n（归属、观测计数）", C["blue_bg"], ec=C["blue"])
arrow((22.6, 27.6), (27.4, 27.6), style="<->", color=C["blue"])
ax.text(25.0, 37.6, "长度必须相等", ha="center", va="center",
        fontsize=FS_SMALL, color=C["ink"])
box(4.0, 9.0, 42.0, 9.0, "优化器状态 O（载入时为旧张量的引用）", C["grey_bg"])
# P/L -> O（同一基数规则维护：画两小箭头）
arrow((13.0, 23.8), (13.0, 18.2), color=EDGE)
arrow((45.0, 23.8), (45.0, 18.2), color=EDGE)
ax.text(25.0, 4.5, "载入替换 P 与 L，没有交换 O", ha="center", va="center",
        fontsize=FS_SMALL, color=C["muted"])

# ------------------------------------------------------------ (b) 坐标失效
ax.text(75.0, 44.2, "(b) 坐标失效", ha="center", va="center", fontsize=FS_LABEL,
        fontweight="bold", color=C["ink"])
box(51.5, 20.0, 18.0, 15.0, "会话 1 坐标系\n锚在首帧位姿 G0", C["green_bg"], ec=C["green"])
# 倾斜的框：用变换画一个旋转框（会话 2）
import matplotlib.transforms as mtrans
tr = mtrans.Affine2D().rotate_deg_around(83.5, 27.5, 14) + ax.transData
ax.add_patch(mpatches.FancyBboxPatch(
    (74.5, 20.5), 18.0, 14.0, boxstyle="round,pad=0,rounding_size=0.8",
    fc=C["orange_bg"], ec=C["orange"], lw=0.8, ls="--", zorder=2,
    transform=tr))
ax.text(83.5, 27.5, "会话 2 坐标系\n锚在首帧位姿 G0", ha="center", va="center",
        fontsize=FS_SMALL, color=C["ink"], linespacing=1.45, zorder=3,
        transform=tr)
# 刚体变换 T
arrow((74.8, 33.6), (65.0, 37.2), style="->", color=C["orange"], lw=1.0)
ax.text(70.0, 40.6, "刚体变换 T", ha="center", va="center", fontsize=FS_SMALL,
        color=C["orange"])
ax.text(75.0, 4.5, "同一房间，两套坐标系可以相差几十度", ha="center", va="center",
        fontsize=FS_SMALL, color=C["muted"])

save(fig, "ch5_fig1_failure_modes")
