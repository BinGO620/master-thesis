#!/usr/bin/env python3
"""fig4_bytes.py — 图 4.2：一个高斯基元的 80 字节构成

纯示意（无外部数据，80 字节结构来自论文二的存储普查口径）：
  光栅化器读取的 14 个字段共 56 字节；渲染器从不读取的 6 个记账字段共 24 字节。
  24 / 80 = 30%。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch4/fig4_bytes.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib.patches as mpatches

from thesis_style import (C, FS_SMALL, apply_style, canvas_fig, save)

apply_style()

# 画布 100 x 22 单位（1 单位 = 0.1556 cm）
fig, ax = canvas_fig(5.2, xlim=(0, 100), ylim=(0, 22))

FIELDS = [
    ("位置 xyz", 12, True),
    ("不透明度", 4, True),
    ("尺度", 12, True),
    ("旋转", 16, True),
    ("直流颜色", 12, True),
    ("记账字段 ×6", 24, False),
]
TOTAL = sum(n for _, n, _ in FIELDS)
assert TOTAL == 80

X0, BAR_W = 2.0, 96.0          # 条形占满画布宽
BY, BH = 8.6, 4.6
unit = BAR_W / TOTAL           # 每字节的宽度（画布单位）
left = X0
for name, n, used in FIELDS:
    w = n * unit
    fc = C["blue"] if used else C["grey"]
    ax.add_patch(mpatches.Rectangle((left, BY), w, BH, fc=fc, ec="white",
                                    lw=0.8, zorder=2))
    if n >= 11:
        ax.text(left + w / 2, BY + BH / 2, name, ha="center", va="center",
                fontsize=FS_SMALL, color="white", zorder=3)
    else:
        # 窄格：标签写在上方，细引线连到格中央
        cx = left + w / 2
        ax.plot([cx, cx], [BY + BH, BY + BH + 1.6], color=C["ink"], lw=0.5, zorder=1)
        ax.text(cx, BY + BH + 2.0, name, ha="center", va="bottom",
                fontsize=FS_SMALL, color=C["ink"], zorder=3)
    left += w

# 说明（条形下方两行）
ax.text(2.0, 5.9, "蓝色：光栅化器读取的 14 个字段，共 56 字节；"
        "灰色：渲染器不读取的 6 个记账字段，共 24 字节，占 30%",
        ha="left", va="center", fontsize=FS_SMALL, color=C["ink"])
ax.text(98.0, 2.6, "合计 80 字节 / 基元", ha="right", va="center",
        fontsize=FS_SMALL, color=C["muted"])

save(fig, "fig4_bytes")
