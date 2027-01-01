#!/usr/bin/env python3
"""fig1_structure.py — 图 1.3：论文组织结构与三项研究内容的对应

纯示意图（无实验数据源）。画全书的章节骨架：
  上：第 1 章 绪论（问题与四项线索的空缺）
  中：第 3 / 4 / 5 章 = 三项研究内容，按「观测层 → 地图层 → 状态层」排开，
      每章下方标它解决的问题，上方标对应的小论文与状态；
      初步框上方用两道横括线标出两个阶段：可靠构建（第 3、4 章）与复用（第 5 章）；
  下：第 6 章 结论与展望。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch1/fig1_structure.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch

from thesis_style import (C, FS_LABEL, FS_SMALL, apply_style, canvas_fig, save)

apply_style()

EDGE = C["edge"]

# 画布 100 x 62 单位，铺满 15.56 cm 宽（1 单位 = 0.1556 cm）
fig, ax = canvas_fig(9.65, xlim=(0, 100), ylim=(0, 62))


def box(x, y, w, h, fc, ec=EDGE, lw=0.8, ls="-", rs=0.9):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rs}",
        fc=fc, ec=ec, lw=lw, ls=ls, zorder=2))


def txt(x, y, s, fs=FS_SMALL, color=None, bold=False, ha="center", va="center",
        rot=0, bbox=None):
    return ax.text(x, y, s, ha=ha, va=va, fontsize=fs,
                   color=color if color is not None else C["ink"],
                   linespacing=1.45, zorder=4, rotation=rot,
                   fontweight="bold" if bold else "normal", bbox=bbox)


# ------------------------------------------------------------------ 顶部：第 1 章
X0, X1 = 1.0, 99.0
box(X0, 55.4, X1 - X0, 6.2, C["grey_bg"])
txt((X0 + X1) / 2, 58.5,
    "第 1 章  绪论：动态场景高斯 SLAM 的可靠构建与复用", bold=True)

# ------------------------------------------------------------------ 三项研究内容
MID_Y, MID_H = 17.0, 30.0           # 框体 17 … 47
cols = [
    (1.0, 29.6, "研究内容一 · 观测层",
     "第 3 章  动态场景下的\n可靠性引导观测处理",
     "动态观测的可信度量化", "RoGS-SLAM\nMMM 2027（已录用）",
     C["blue"], C["blue_bg"], "第 3 章"),
    (33.8, 29.6, "研究内容二 · 地图层",
     "第 4 章  动态场景高斯地图的\n表示、压缩与离线修复",
     "运行后地图的形态、代价与修复", "CVM 2027（在投）",
     C["green"], C["green_bg"], "第 4 章"),
    (66.6, 32.4, "研究内容三 · 状态层",
     "第 5 章  跨会话地图接管的\n坐标修正与代价界",
     "地图跨会话交接的状态与坐标", "MVA 在投稿 v010",
     C["orange"], C["orange_bg"], "第 5 章"),
]

for x, w, layer, title, question, paper, ec, bg, ch in cols:
    box(x, MID_Y, w, MID_H, bg, ec=ec, lw=0.9, rs=1.0)
    # 顶部色带（层名）
    ax.add_patch(FancyBboxPatch(
        (x + 0.8, MID_Y + MID_H - 4.6), w - 1.6, 3.8,
        boxstyle="round,pad=0,rounding_size=0.6", fc=ec, ec="none", zorder=3))
    txt(x + w / 2, MID_Y + MID_H - 2.7, layer, color="white", bold=True)
    # 章题
    txt(x + w / 2, MID_Y + 17.8, title)
    # 细分割线
    ax.plot([x + 3.0, x + w - 3.0], [MID_Y + 11.0, MID_Y + 11.0],
            color=ec, lw=0.5, alpha=0.55, zorder=3)
    # 解决的问题
    txt(x + w / 2, MID_Y + 7.6, question, color=C["ink"])
    # 对应小论文与状态
    txt(x + w / 2, MID_Y + 3.6, paper, color=C["muted"])

# ------------------------------------------------------------------ 阶段括线
# 可靠构建 = 第 3、4 章（覆盖前两框）；复用 = 第 5 章
def bracket(xa, xb, y, label, pad=0.8):
    ax.plot([xa, xa, xb, xb], [y - pad, y, y, y - pad], color=C["ink"], lw=0.7, zorder=1)
    txt((xa + xb) / 2, y + 2.4, label, bold=True)

bracket(1.0, 63.4, 49.8, "可靠构建：第 3、4 章")
bracket(66.6, 99.0, 49.8, "复用：第 5 章")

# ------------------------------------------------------------------ 底部：第 6 章
box(X0, 1.2, X1 - X0, 6.2, C["grey_bg"])
txt((X0 + X1) / 2, 4.3,
    "第 6 章  结论与展望：主要研究结论、适用条件、研究展望", bold=True)

# ------------------------------------------------------------------ 连接线
# 第 1 章 -> 三个研究内容（三条竖线自第 1 章框底到各框顶）
for x, w, *_ in cols:
    ax.plot([x + w / 2, x + w / 2], [55.4, 53.5],
            color=EDGE, lw=0.8, zorder=1)
    ax.plot([x + w / 2, x + w / 2], [48.6, MID_Y + MID_H + 0.2],
            color=EDGE, lw=0.8, zorder=1)
# 三个研究内容 -> 第 6 章
for x, w, *_ in cols:
    ax.plot([x + w / 2, x + w / 2], [MID_Y - 0.2, 7.4],
            color=EDGE, lw=0.8, zorder=1)

save(fig, "fig1_structure")
