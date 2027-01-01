#!/usr/bin/env python3
"""fig5_contract_architecture.py — 图 5.2：三条变异路径在契约下的形态

纯示意图（无实验数据源）。内容与论文三 v010 第 3 节、第 5.2 节一致，按毕业论文
统一风格用中文重绘：
  上排：三条变异路径（追加 / 收缩 / 载入），按同一条基数规则维护；
  中排：参数张量 P、账本 L、优化器状态 O 三族并排，长度随时相等；
  下排：执行与检验（运行期一致性校验、回归套件、修复计数、关闭时逐位一致）。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch5/fig5_contract_architecture.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch

from thesis_style import (C, FS_SMALL, apply_style, canvas_fig, save)

apply_style()

EDGE = C["edge"]
fig, ax = canvas_fig(8.6, xlim=(0, 100), ylim=(0, 56))


def box(x, y, w, h, text, fc, ec=EDGE, ls="-", lw=0.8, fs=FS_SMALL, bold=False):
    ax.add_patch(mpatches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0,rounding_size=0.8",
        fc=fc, ec=ec, lw=lw, ls=ls, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
            fontsize=fs, color=C["ink"], linespacing=1.45, zorder=3,
            fontweight="bold" if bold else "normal")


def arrow(p, q, color=EDGE, ls="-", lw=0.9, ms=7, style="-|>"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms,
                                 color=color, lw=lw, ls=ls,
                                 shrinkA=0, shrinkB=1.0, zorder=1))


# ------------------------------------------------------------ 上排：三条变异路径
TOP_Y, TOP_H = 44.0, 9.0
box(2.0, TOP_Y, 28.0, TOP_H, "追加：创建即锚定", C["blue_bg"], ec=C["blue"])
box(36.0, TOP_Y, 28.0, TOP_H, "收缩：同一个掩码", C["blue_bg"], ec=C["blue"])
box(70.0, TOP_Y, 28.0, TOP_H, "载入：一等公民", C["blue_bg"], ec=C["blue"])

# ------------------------------------------------------------ 中排：三族张量
MID_Y, MID_H = 23.0, 13.0
box(2.0, MID_Y, 26.0, MID_H, "参数张量 P\n（几何 · 外观）",
    C["orange_bg"], ec=C["orange"])
box(37.0, MID_Y, 26.0, MID_H, "生命周期账本 L\n（归属、观测计数、谱系）",
    C["orange_bg"], ec=C["orange"])
box(72.0, MID_Y, 26.0, MID_H, "优化器状态 O\n（随参数重建）",
    C["orange_bg"], ec=C["orange"])
# 三族等长标注
ax.annotate("", xy=(72.0, MID_Y - 2.2), xytext=(2.0, MID_Y - 2.2),
            arrowprops=dict(arrowstyle="<->", color=EDGE, lw=0.7,
                            shrinkA=0, shrinkB=0))
ax.text(50.0, MID_Y - 4.4, "三族基数在任意时刻相等", ha="center", va="top",
        fontsize=FS_SMALL, color=C["ink"])

# 三条路径 -> 中排：每条路径下落到三族
for xc in (16.0, 50.0, 84.0):
    ax.plot([xc, xc], [TOP_Y, MID_Y + MID_H + 1.6], color=EDGE, lw=0.8, zorder=1)
    arrow((xc, MID_Y + MID_H + 2.4), (xc, MID_Y + MID_H + 0.2))
# 路径之间的横向连接（同一规则）
ax.plot([30.0, 36.0], [TOP_Y + TOP_H / 2, TOP_Y + TOP_H / 2], color=EDGE, lw=0.7, ls=(0, (2, 2)))
ax.plot([64.0, 70.0], [TOP_Y + TOP_H / 2, TOP_Y + TOP_H / 2], color=EDGE, lw=0.7, ls=(0, (2, 2)))

# 中排内部：L 与 P 同规则、O 随 P 重建
ax.annotate("", xy=(37.0, MID_Y + MID_H * 0.62), xytext=(28.0, MID_Y + MID_H * 0.62),
            arrowprops=dict(arrowstyle="<->", color=C["orange"], lw=0.8,
                            shrinkA=0, shrinkB=0))
ax.text(32.5, MID_Y + MID_H * 0.62 + 1.4, "同掩码", ha="center", va="bottom",
        fontsize=FS_SMALL, color=C["orange"])
ax.annotate("", xy=(72.0, MID_Y + MID_H * 0.38), xytext=(63.0, MID_Y + MID_H * 0.38),
            arrowprops=dict(arrowstyle="->", color=C["orange"], lw=0.8,
                            shrinkA=0, shrinkB=0))
ax.text(67.5, MID_Y + MID_H * 0.38 - 1.4, "重建", ha="center", va="top",
        fontsize=FS_SMALL, color=C["orange"])

# ------------------------------------------------------------ 下排：执行与检验
BOT_Y, BOT_H = 5.0, 8.6
box(2.0, BOT_Y, 21.0, BOT_H, "运行期一致性校验\n不一致即报错终止", C["grey_bg"])
box(26.5, BOT_Y, 21.0, BOT_H, "回归套件\n重放与负面对照", C["grey_bg"])
box(51.0, BOT_Y, 21.0, BOT_H, "修复计数\n健康时为零", C["grey_bg"])
box(75.5, BOT_Y, 22.5, BOT_H, "关闭开关\n逐位一致", C["grey_bg"])
# 中排 -> 下排
for xc in (12.5, 64.5):
    ax.plot([xc, xc], [MID_Y, BOT_Y + BOT_H + 1.4], color=EDGE, lw=0.8, zorder=1)
    arrow((xc, BOT_Y + BOT_H + 2.2), (xc, BOT_Y + BOT_H + 0.2))

save(fig, "ch5_contract_architecture")
