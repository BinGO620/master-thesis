#!/usr/bin/env python3
"""fig3_reliability_signal.py — 图 3.1：可靠性信号从两条流量到权重的通路

纯示意图（无实验数据源；公式与常数取自第 3.2.3 节，与小论文 MMM 2027 的
Fig. 2 内容一致，本图按毕业论文统一风格用中文重绘）。

通路：帧 t 的深度与位姿 + 冻结 RAFT 观测光流 + 刚体流 → 不一致量 a
     → 稳健 MAD 归一化得 e_flow；深度残差几何线索 g（由渲染不透明度 v 门控）
     → 静态置信度 s = (1 − e_flow)(1 − vg) → 有下界 Cauchy 权重 w_rel
     → 两个消费位置：site 1 跟踪残差，site 2 候选确认。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch3/fig3_reliability_signal.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch

from thesis_style import (C, FS_SMALL, apply_style, canvas_fig, save)

apply_style()

EDGE = C["edge"]

# 画布 100 x 52 单位，铺满 15.56 cm 宽（1 单位 = 0.1556 cm）
fig, ax = canvas_fig(8.1, xlim=(0, 100), ylim=(0, 52))


def box(x, y, w, h, lines, fc, ec=EDGE, lw=0.8, ls="-", rs=0.8):
    """lines: [(kind, text), ...]，kind = 'zh'（中文行，纯文本）或 'math'（公式行）。"""
    ax.add_patch(mpatches.FancyBboxPatch(
        (x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rs}",
        fc=fc, ec=ec, lw=lw, ls=ls, zorder=2))
    n = len(lines)
    # 垂直均布：行高约 3.6 单位
    step = 3.7
    y0 = y + h / 2 + (n - 1) * step / 2
    for i, (kind, s) in enumerate(lines):
        ax.text(x + w / 2, y0 - i * step, s, ha="center", va="center",
                fontsize=FS_SMALL, color=C["ink"], zorder=4)


def arrow(p, q, color=EDGE, ls="-", lw=0.9, ms=7):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=ms,
                                 color=color, lw=lw, ls=ls,
                                 shrinkA=0, shrinkB=1.0, zorder=1))


# ---- 输入排（y 36–45）
IN_Y, IN_H = 36.0, 9.0
box(1.0, IN_Y, 17.0, IN_H, [("zh", "帧 t"), ("zh", "深度 · 位姿")], C["grey_bg"])
box(21.5, IN_Y, 23.0, IN_H, [("zh", "观测光流"), ("zh", "冻结的 RAFT 给出")], C["grey_bg"])
box(47.5, IN_Y, 23.0, IN_H, [("zh", "刚体流"), ("zh", "反投影后按自运动重投影")], C["grey_bg"])
box(75.5, IN_Y, 23.5, IN_H, [("zh", "几何线索 g"), ("zh", "深度残差 · 不透明度门控")], C["grey_bg"])

# ---- 计算排（y 18–28）
CP_Y, CP_H = 18.6, 9.6
box(5.0, CP_Y, 22.0, CP_H, [("zh", "不一致量 a"), ("math", r"$a=\|f_{\mathrm{obs}}-f_{\mathrm{static}}\|_2$")],
    C["orange_bg"], ec=C["orange"])
box(34.0, CP_Y, 22.0, CP_H, [("zh", "提示量"), ("math", r"$e_{\mathrm{flow}}=1-e^{-\tilde a/\sigma}$")],
    C["orange_bg"], ec=C["orange"])
box(63.5, CP_Y, 35.5, CP_H,
    [("zh", "静态置信度 s 与 Cauchy 权重"), ("math", r"$s=(1-e_{\mathrm{flow}})(1-vg)$"),
     ("zh", "权重下界 0.10，只降不升")],
    C["orange_bg"], ec=C["orange"])

# ---- 消费排（y 3–11）
SITE_Y, SITE_H = 3.4, 7.6
box(38.0, SITE_Y, 26.0, SITE_H, [("zh", "site 1：跟踪残差")], "white", ec=C["blue"], ls=(0, (3, 2)))
box(70.0, SITE_Y, 26.0, SITE_H, [("zh", "site 2：候选确认")], "white", ec=C["blue"], ls=(0, (3, 2)))

# ---- 连线：输入 -> 计算
# 帧 t -> 观测光流、帧 t -> 刚体流（经顶部）
arrow((18.0, IN_Y + IN_H / 2), (21.5, IN_Y + IN_H / 2))
bus_top = 50.5
ax.plot([9.5, 9.5], [IN_Y + IN_H, bus_top], color=EDGE, lw=0.8, zorder=1)
ax.plot([9.5, 59.0], [bus_top, bus_top], color=EDGE, lw=0.8, zorder=1)
ax.plot([59.0, 59.0], [bus_top, IN_Y + IN_H + 2.0], color=EDGE, lw=0.8, zorder=1)
arrow((59.0, IN_Y + IN_H + 2.0), (59.0, IN_Y + IN_H + 0.2))
# 两流量 -> a：左侧竖线（观测光流下沿到 a 顶），右侧折线（刚体流下沿到 a 顶右）
ax.plot([33.0, 33.0], [IN_Y, CP_Y + CP_H + 2.0], color=EDGE, lw=0.8, zorder=1)
arrow((33.0, CP_Y + CP_H + 2.9), (33.0, CP_Y + CP_H + 0.2))
ax.plot([59.0, 59.0], [IN_Y, CP_Y + CP_H + 2.0], color=EDGE, lw=0.8, zorder=1)
ax.plot([59.0, 19.0], [CP_Y + CP_H + 2.0, CP_Y + CP_H + 2.0], color=EDGE, lw=0.8, zorder=1)
arrow((19.0, CP_Y + CP_H + 2.0), (19.0, CP_Y + CP_H + 0.2))
# a -> e_flow -> (s, w)
arrow((27.0, CP_Y + CP_H / 2), (34.0, CP_Y + CP_H / 2))
arrow((56.0, CP_Y + CP_H / 2), (63.5, CP_Y + CP_H / 2))
# g -> s（竖直向下）
arrow((87.2, IN_Y), (87.2, CP_Y + CP_H + 0.2))

# (s, w) -> 两个消费位置
bus_s = 14.6
ax.plot([81.2, 81.2], [CP_Y, bus_s], color=C["blue"], lw=0.9, zorder=1)
ax.plot([51.0, 81.2], [bus_s, bus_s], color=C["blue"], lw=0.9, zorder=1)
ax.plot([51.0, 51.0], [bus_s, SITE_Y + SITE_H + 0.2], color=C["blue"], lw=0.9, zorder=1)
ax.plot([83.0, 83.0], [bus_s, SITE_Y + SITE_H + 0.2], color=C["blue"], lw=0.9, zorder=1)
arrow((51.0, SITE_Y + SITE_H + 1.6), (51.0, SITE_Y + SITE_H + 0.2), color=C["blue"])
arrow((83.0, SITE_Y + SITE_H + 1.6), (83.0, SITE_Y + SITE_H + 0.2), color=C["blue"])

save(fig, "ch3_reliability_signal")
