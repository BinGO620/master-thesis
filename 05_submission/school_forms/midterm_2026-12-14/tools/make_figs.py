#!/usr/bin/env python3
"""中期检查报告的两张示意图：总体框架、工作安排。输出到报告目录 figs/。

数据图一律取自论文原图（已另由 pdftoppm 转出）；这里只画示意性的框图与甘特图，
甘特图的时间段取自报告栏⑥的计划，按月粒度，不落到日。
"""
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.font_manager import FontProperties
import os

OUT = sys.argv[1]
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
if not os.path.exists(REG):
    REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Light.ttc"
f_reg = FontProperties(fname=REG)
f_bold = FontProperties(fname=BOLD)

BLUE, GREEN, ORANGE, GREY = "#4C78A8", "#59A14F", "#E8871E", "#B8B8B8"


def framework():
    fig, ax = plt.subplots(figsize=(12.8, 4.3), dpi=300)
    ax.set_xlim(0, 12.8)
    ax.set_ylim(0, 4.5)
    ax.axis("off")
    boxes = [
        ("输入帧\nRGB-D", GREY, None),
        ("跟踪\n逐像素可靠性加权", BLUE, "内容一"),
        ("高斯地图\n在线生长", GREY, None),
        ("运行后地图\n压缩\n动态内容修复", GREEN, "内容二"),
        ("载入下一会话\n状态一致\n坐标修正", ORANGE, "内容三"),
        ("继续建图", GREY, None),
    ]
    w, h, y = 1.80, 1.22, 2.75
    gap = (12.8 - len(boxes) * w) / (len(boxes) + 1)
    xs = []
    for i, (text, color, _) in enumerate(boxes):
        x = gap + i * (w + gap)
        xs.append(x)
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    linewidth=1.1, edgecolor="#444444", facecolor=color))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontproperties=f_reg,
                fontsize=11 if i not in (3, 4) else 10.5,
                color="white" if color != GREY else "#222222", linespacing=1.5)
        if i < len(boxes) - 1:
            ax.annotate("", xy=(x + w + gap - 0.04, y + h / 2), xytext=(x + w + 0.04, y + h / 2),
                        arrowprops=dict(arrowstyle="-|>", color="#444444", lw=1.1))
    # 三个研究内容的标注框
    labels = {
        1: ("研究内容一\n动态场景鲁棒跟踪\nMMM 2027 已录用", BLUE),
        3: ("研究内容二\n地图压缩与离线修复\nCVM 2027 已投稿", GREEN),
        4: ("研究内容三\n跨会话接管坐标一致性\n论文初稿完成，未投稿", ORANGE),
    }
    for i, (text, color) in labels.items():
        x = xs[i]
        ax.annotate("", xy=(x + w / 2, y - 0.06), xytext=(x + w / 2, 1.98),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.3))
        ax.add_patch(FancyBboxPatch((x - 0.12, 0.18), w + 0.24, 1.72,
                                    boxstyle="round,pad=0.02,rounding_size=0.08",
                                    linewidth=1.1, edgecolor=color, facecolor=color, alpha=0.13))
        ax.text(x + w / 2, 1.04, text, ha="center", va="center", fontproperties=f_reg,
                fontsize=9.2, color="#222222", linespacing=1.75)
    ax.text(0.12, 4.26, "在线", fontproperties=f_bold, fontsize=10.5, color="#555555")
    ax.plot([xs[0], xs[2] + w], [4.2, 4.2], color="#888888", lw=0.9)
    ax.text(xs[2] + w + 0.12, 4.26, "离线 / 跨会话", fontproperties=f_bold, fontsize=10.5, color="#555555")
    ax.plot([xs[3], xs[5] + w], [4.2, 4.2], color="#888888", lw=0.9, linestyle=(0, (3, 2)))
    fig.savefig(os.path.join(OUT, "ov_framework.png"), bbox_inches="tight", facecolor="white")
    plt.close(fig)


def gantt():
    # (任务, 起始月序号, 结束月序号[含], 颜色)  月序号 0 = 2026-12
    tasks = [
        ("中期检查材料定稿", 0, 0, GREY),
        ("第三项论文：摘要压缩、数字核对、投稿", 1, 1, ORANGE),
        ("第 5 章按现行方案重写", 2, 3, ORANGE),
        ("补充实验（未修正臂补种子、位姿扰动、crowd 补种子）", 2, 3, BLUE),
        ("全文统稿与口径统一", 3, 3, GREEN),
        ("查重、送审与答辩准备", 4, 4, GREEN),
    ]
    milestones = [(0, "中期检查"), (1, "第三项论文投稿"), (3, "统稿完成"), (4, "送审")]
    fig, ax = plt.subplots(figsize=(10.6, 3.9), dpi=300)
    n = len(tasks)
    for i, (name, s, e, c) in enumerate(tasks):
        ax.barh(n - 1 - i, e - s + 0.72, left=s + 0.14, height=0.52, color=c, edgecolor="#444444", linewidth=0.8)
    ax.set_yticks(range(n))
    ax.set_yticklabels([t[0] for t in tasks][::-1], fontproperties=f_reg, fontsize=10.5)
    ax.set_xticks([i + 0.5 for i in range(6)])
    ax.set_xticklabels(["2026-12", "2027-01", "2027-02", "2027-03", "2027-04", "2027-05"], fontsize=10)
    ax.set_xlim(0, 6)
    ax.set_ylim(-0.6, n + 0.62)
    ax.grid(axis="x", color="#DDDDDD", lw=0.7)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for m, text in milestones:
        ax.axvline(m + 0.5, color="#C0392B", lw=0.8, linestyle=(0, (2, 3)), alpha=0.7)
        ax.plot(m + 0.5, n + 0.05, marker="D", color="#C0392B", markersize=5.5, clip_on=False)
        ax.text(m + 0.5, n + 0.2, text, ha="center", va="bottom", fontproperties=f_reg, fontsize=9.2, color="#C0392B")
    fig.subplots_adjust(left=0.36, right=0.985, top=0.93, bottom=0.13)
    fig.savefig(os.path.join(OUT, "plan_gantt.png"), dpi=300, facecolor="white")
    plt.close(fig)


framework()
gantt()
print("ok")
