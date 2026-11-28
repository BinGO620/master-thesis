#!/usr/bin/env python3
"""fig1_gaps.py — 图 1.2：四条技术线索的空缺与三项工作的对应

纯示意图（无实验数据源）。左列是四条技术线索，中列是各自的空缺，
右列是本文对应的研究内容与所在章。用来说明选题的直接依据。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/fig1_gaps.py
"""
import os
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt

plt.rcParams["font.family"] = ["Noto Sans CJK JP", "DejaVu Sans"]

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"

LEAD = "#dbe5f1"
GAP = "#f2e3d5"
SOL = "#dcead8"
EDGE = "#666666"

fig, ax = plt.subplots(figsize=(7.6, 3.9))
ax.set_xlim(0, 10)
ax.set_ylim(0, 6.4)
ax.axis("off")


def box(x, y, w, h, text, fc, fs=9):
    ax.add_patch(mpatches.FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.05", fc=fc, ec=EDGE, lw=0.9))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


rows = [
    ("动态干扰处理", "免语义判别在动态\n占比高时失效", "研究内容一\n可靠性引导观测处理 [第 3 章]"),
    ("表示与动态建模", "在线增量下难同时\n守住帧率与精度", "（本文不进入，\n留作最远展望）"),
    ("运行后地图", "不分析错误从何而来，\n也不管复用", "研究内容二\n表示、压缩与离线修复 [第 4 章]"),
    ("地图状态连续性", "逐基元状态在载入时\n如何初始化", "研究内容三\n契约与跨会话接管 [第 5 章]"),
]
y0 = 5.0
for i, (lead, gap, sol) in enumerate(rows):
    y = y0 - i * 1.35
    box(0.15, y, 2.0, 0.95, lead, LEAD)
    box(2.65, y, 2.55, 0.95, gap, GAP, fs=8.5)
    fc = SOL if "本文不进入" not in sol else "#eeeeee"
    box(5.7, y, 4.1, 0.95, sol, fc, fs=8.5)
    ax.annotate("", xy=(2.6, y + 0.48), xytext=(2.2, y + 0.48),
                arrowprops={"arrowstyle": "-|>", "lw": 0.8, "color": EDGE})
    ax.annotate("", xy=(5.65, y + 0.48), xytext=(5.25, y + 0.48),
                arrowprops={"arrowstyle": "-|>", "lw": 0.8, "color": EDGE})

for x, label in [(1.15, "技术线索"), (3.9, "留下的空缺"), (7.75, "本文的对应")]:
    ax.text(x, 6.15, label, ha="center", fontsize=9.5, fontweight="bold")

fig.tight_layout()
for ext in ("pdf", "png"):
    fig.savefig(OUT / f"fig1_gaps.{ext}", dpi=300, bbox_inches="tight")
plt.close(fig)
print("saved fig1_gaps")
