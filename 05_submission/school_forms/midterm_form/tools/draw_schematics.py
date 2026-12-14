#!/usr/bin/env python3
"""中期报告示意图（A1、B1、C1、D1、E1）。纯示意，无实验数据源。

与 redraw_figs.py 共用同一套字体与色板约定：单栏宽 16 cm，字号 9–11 pt。
输出 png(300dpi) + pdf + svg 到 ../figs/。
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figs"

INK = "#222222"
EDGE = "#555555"
GREY = "#B9B9B9"
BLUE, ORANGE, GREEN, PURPLE, RED = "#4C78A8", "#E8933A", "#59A14F", "#9B7FBF", "#C0392B"
C1F, C2F, C3F = "#DCE7F3", "#F6E7D4", "#DFEBD8"

plt.rcParams.update({
    "font.family": ["Noto Sans CJK JP", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 10,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
    "savefig.bbox": "tight",
})


def save(fig, name):
    for ext in ("png", "pdf", "svg"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=300 if ext == "png" else None)
    plt.close(fig)
    print("  wrote", name)


def box(ax, x, y, w, h, text, fc="#FFFFFF", ec=EDGE, fs=10, lw=1.0, ls="-", tc=INK, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.10",
                                fc=fc, ec=ec, lw=lw, ls=ls, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tc, linespacing=1.5, zorder=3,
            fontweight="bold" if bold else "normal")


def arrow(ax, p, q, color=EDGE, ls="-", lw=1.2, style="-|>", ms=11, z=1):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms,
                                 color=color, lw=lw, ls=ls, shrinkA=1, shrinkB=1, zorder=z))


# =====================================================================
# A1  三项研究内容在系统中的位置
# =====================================================================
def a1_overview():
    fig, ax = plt.subplots(figsize=(6.30, 3.60))
    ax.set_xlim(0, 10.0); ax.set_ylim(0, 6.4); ax.axis("off")
    stages = [
        ("RGB-D\n输入", GREY, 0.10),
        ("跟踪\n可靠性加权", BLUE, 1.92),
        ("高斯地图\n在线生长", GREY, 3.74),
        ("运行后地图\n压缩 · 修复", GREEN, 5.56),
        ("载入下一会话\n状态 · 坐标", ORANGE, 7.38),
    ]
    w, h, y = 1.72, 1.10, 3.85
    for t, c, x in stages:
        box(ax, x, y, w, h, t, fc=c, ec=EDGE,
            tc="white" if c is not GREY else INK, fs=9.2)
    for x in (0.10, 1.92, 3.74, 5.56, 7.38):
        arrow(ax, (x + w + 0.02, y + h / 2), (x + w + 0.09, y + h / 2), ms=9)
    # 在线 / 离线 区间标注
    ax.plot([0.10, 5.46], [5.55, 5.55], color="#888888", lw=0.9)
    ax.text(2.78, 5.70, "在线", ha="center", fontsize=9.5, color="#555555")
    ax.plot([5.56, 9.10], [5.55, 5.55], color="#888888", lw=0.9, ls=(0, (3, 2)))
    ax.text(7.33, 5.70, "离线 / 跨会话", ha="center", fontsize=9.5, color="#555555")
    # 三个研究内容标签
    labels = [(1.92, BLUE, "研究内容一", "动态场景\n鲁棒跟踪", "MMM 2027\n已录用", 1.92),
              (5.56, GREEN, "研究内容二", "地图压缩\n与离线修复", "CVM 2027\n已投稿", 3.62),
              (7.38, ORANGE, "研究内容三", "跨会话接管\n坐标一致性", "论文初稿\n已完成", 2.28)]
    for x, c, l1, l2, l3, bw in labels:
        arrow(ax, (x + w / 2, y - 0.55), (x + w / 2, y - 0.02), color=c, lw=1.4)
        ax.add_patch(FancyBboxPatch((x - 0.10, 0.16), w + 0.20, 2.70,
                                    boxstyle="round,pad=0.02,rounding_size=0.10",
                                    fc=c, ec=c, lw=1.0, alpha=0.12, zorder=1))
        ax.text(x + w / 2, 2.12, l1, ha="center", fontsize=9.6, color=c, fontweight="bold")
        ax.text(x + w / 2, 1.40, l2, ha="center", fontsize=9.2, color=INK, linespacing=1.5)
        ax.text(x + w / 2, 0.72, l3, ha="center", fontsize=8.4, color="#555555", linespacing=1.45)
    save(fig, "ov_framework")


# =====================================================================
# B1  研究内容一的系统流程
# =====================================================================
def b1_pipeline():
    fig, ax = plt.subplots(figsize=(6.30, 2.75))
    ax.set_xlim(0, 10.0); ax.set_ylim(0, 4.3); ax.axis("off")
    xs = [0.20, 1.62, 3.04, 4.46, 5.88, 7.30]
    labels = ["当前帧\nRGB-D", "位姿求解", "关键帧\n筛选", "高斯地图\n优化", "地图维护", "高斯地图"]
    fus = ["#F2F2F2", C1F, C1F, "#F2F2F2", "#F2F2F2", GREY]
    w, h, y = 1.26, 0.95, 2.30
    for i, (x, t, fc) in enumerate(zip(xs, labels, fus)):
        box(ax, x, y, w, h, t, fc=fc, fs=9.4)
        if i:
            arrow(ax, (xs[i - 1] + w + 0.02, y + h / 2), (x - 0.14, y + h / 2))
    # 可靠性信号：两个作用点
    box(ax, 1.10, 0.55, 4.55, 1.12,
        "可靠性信号\n光流不一致 → 稳健归一化 → 权重\n权重范围 0.10 至 1，只降不升",
        fc="#EAF1F8", ec=BLUE, fs=8.6, lw=1.3)
    arrow(ax, (2.25, 1.69), (2.25, y - 0.02), color=BLUE, lw=1.4)
    arrow(ax, (4.98, 1.69), (4.98, y - 0.02), color=BLUE, lw=1.4)
    ax.text(1.86, 1.80, "①", ha="center", fontsize=10, color=BLUE, fontweight="bold")
    ax.text(5.38, 1.80, "②", ha="center", fontsize=10, color=BLUE, fontweight="bold")
    # 语义掩码：可选
    box(ax, 4.46, 3.42, 2.60, 0.50, "语义掩码（可选，仅组合配置）",
        fc="#FFF8EE", ec=ORANGE, fs=8.8, lw=1.1, ls="--")
    arrow(ax, (5.76, 3.40), (5.76, y + h + 0.02), color=ORANGE, lw=1.2, ls="--")
    ax.text(5.00, 0.22, "① 位姿求解的残差权重　② 基元的确认与删除",
            fontsize=8.8, color="#555555", ha="center")
    save(fig, "c1_fig1_pipeline")


# =====================================================================
# C1  研究内容二：在线产出 + 离线两件事
# =====================================================================
def c1_pipeline():
    fig, ax = plt.subplots(figsize=(6.30, 2.85))
    ax.set_xlim(0, 10.0); ax.set_ylim(0, 4.6); ax.axis("off")
    ax.text(0.15, 4.36, "在线（产生地图）", fontsize=9.6, color="#555555", fontweight="bold")
    on = [("RGB-D\n输入", "#F2F2F2", 0.20), ("动态加权\n跟踪", C1F, 1.75),
          ("高斯地图\n在线生长", "#F2F2F2", 3.30), ("渲染", "#F2F2F2", 4.85)]
    w, h, y = 1.35, 0.92, 2.95
    for t, fc, x in on:
        box(ax, x, y, w, h, t, fc=fc, fs=9.3)
    for x in (0.20, 1.75, 3.30, 4.85):
        arrow(ax, (x + w + 0.02, y + h / 2), (x + w + 0.16, y + h / 2))
    ax.plot([0.20, 6.20], [2.66, 2.66], color="#AAAAAA", lw=0.8, ls=(0, (2, 2)))
    # 离线两件事
    ax.text(0.15, 2.44, "离线（本项工作）", fontsize=9.6, color=RED, fontweight="bold")
    box(ax, 0.20, 0.35, 4.15, 1.55,
        "地图压缩\n均匀量化 + 熵编码\n6 倍 / 15 倍两个工作点",
        fc="#FDECEA", ec=RED, fs=9.2, lw=1.3)
    box(ax, 4.95, 0.35, 4.65, 1.55,
        "动态内容修复\n把擦除的动态几何按层序列放回\n恢复 5.5–9.0 dB，静态区 ±0.25 dB",
        fc="#FDECEA", ec=RED, fs=9.2, lw=1.3)
    # 从地图框下引两条虚线
    arrow(ax, (3.97, y - 0.02), (2.28, 1.92), color=RED, lw=1.3, ls="--")
    arrow(ax, (3.97, y - 0.02), (7.28, 1.92), color=RED, lw=1.3, ls="--")
    ax.text(3.97, 2.06, "存档地图", ha="center", fontsize=9.2, color=RED)
    save(fig, "c2_fig1_pipeline")


# =====================================================================
# D1  跨会话接管的两类失效
# =====================================================================
def d1_failure():
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.30, 2.35),
                               gridspec_kw={"wspace": 0.16})
    for ax in (a, b):
        ax.set_xlim(0, 10); ax.set_ylim(0, 7.2); ax.axis("off")
    # (a) 状态失效
    a.set_title("(a) 状态失效", loc="left", fontsize=10.5)
    a.add_patch(Rectangle((0.4, 3.1), 3.6, 2.2, fc="#EAF1F8", ec=BLUE, lw=1.4))
    a.text(2.2, 4.2, "参数张量\n$P$", ha="center", va="center", fontsize=10.5, linespacing=1.6)
    a.add_patch(Rectangle((5.8, 3.1), 3.6, 2.2, fc="#FFFFFF", ec=BLUE, lw=1.4, ls="--"))
    a.text(7.6, 4.2, "账本张量\n$L$", ha="center", va="center", fontsize=10.5, linespacing=1.6)
    a.annotate("", xy=(5.55, 4.2), xytext=(4.15, 4.2),
               arrowprops=dict(arrowstyle="<->", color=INK, lw=1.4))
    # 放在双箭头正上方，避开两个方框的边框或内部文字
    a.text(4.85, 4.42, "长度必须相等", ha="center", va="bottom", fontsize=8.6,
           color="#444444")
    a.text(4.9, 2.00, "载入替换了参数与账本，\n却没有替换优化器状态",
           ha="center", va="top", fontsize=9.2, color="#444444", linespacing=1.5)
    # (b) 坐标失效
    b.set_title("(b) 坐标失效", loc="left", fontsize=10.5)
    b.add_patch(Rectangle((0.3, 2.9), 3.3, 2.6, fc="#EAF1F8", ec=BLUE, lw=1.4))
    b.text(1.95, 4.2, "会话 1\n坐标系", ha="center", va="center", fontsize=10.5, linespacing=1.6)
    b.add_patch(Rectangle((5.6, 2.6), 3.6, 2.6, fc="#FFF8EE", ec=ORANGE, lw=1.4, ls="--",
                          angle=-9, rotation_point=(7.4, 3.9)))
    b.text(7.35, 3.55, "会话 2\n坐标系", ha="center", va="center", fontsize=10.5, linespacing=1.6)
    b.annotate("", xy=(5.5, 5.0), xytext=(3.7, 4.5),
               arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.5,
                               connectionstyle="arc3,rad=-0.25"))
    b.text(3.55, 5.35, "刚体变换 $T$", ha="center", fontsize=9.4, color=RED)
    b.text(4.8, 1.55, "两个会话各自锚定在首帧相机位姿上\n相差数十度旋转与米级平移",
           ha="center", va="top", fontsize=9.2, color="#444444", linespacing=1.5)
    save(fig, "c3_fig1_failure")


# =====================================================================
# E1  工作安排
# =====================================================================
def e1_plan():
    tasks = [("中期检查材料定稿与提交", 0, 0, GREY),
             ("第三项论文：摘要压缩、数字核对、投稿", 1, 1, ORANGE),
             ("第 5 章按现行方案重写", 2, 2, ORANGE),
             ("补充实验（三项）", 2, 3, BLUE),
             ("全文统稿与口径统一", 3, 3, GREEN),
             ("查重、送审与答辩准备", 4, 4, GREEN)]
    miles = [(0.5, "中期检查"), (1.5, "论文投出"), (3.5, "全文定稿"), (4.5, "送审")]
    fig, ax = plt.subplots(figsize=(6.30, 3.0))
    n = len(tasks)
    for i, (name, s, e, c) in enumerate(tasks):
        ax.barh(n - 1 - i, e - s + 0.70, left=s + 0.15, height=0.52,
                color=c, edgecolor="#333333", lw=0.8, zorder=3)
    ax.set_yticks(range(n))
    ax.set_yticklabels([t[0] for t in tasks][::-1], fontsize=9.4)
    ax.set_xticks([i + 0.5 for i in range(5)])
    ax.set_xticklabels(["2026-12", "2027-01", "2027-02", "2027-03", "2027-04"], fontsize=9.4)
    ax.set_xlim(0, 5); ax.set_ylim(-0.55, n + 0.55)
    ax.grid(axis="x", color="#E4E4E4", lw=0.7, zorder=0)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0)
    for m, t in miles:
        ax.axvline(m, color=RED, lw=0.9, ls=(0, (2, 3)), zorder=1)
        ax.plot(m, n + 0.30, marker="D", color=RED, ms=5, zorder=4, clip_on=False)
        ax.text(m, n + 0.42, t, ha="center", va="bottom", fontsize=8.8, color=RED)
    ax.set_xlabel("时间（月）", labelpad=6)
    save(fig, "plan_gantt")


# =====================================================================
# B3  balloon 序列：真值与两个臂的地图渲染（重排论文二的单帧渲染）
# =====================================================================
def b3_render():
    R = Path("/home/cb/data/monogs-ours/results/paper2_fulltable/render_compare")
    arms = [("baseline", "无掩码臂", "r33_rebase_baseline_balloon_seed0_2026-09-16-01-37-09"),
            ("final", "组合臂", "r33_rebase_final_balloon_seed0_2026-09-16-01-37-09")]
    frames = [125, 375]
    tiles = {}
    for key, label, d in arms:
        for fr in frames:
            p = R / d / f"cmp_f{fr:05d}.png"
            im = Image.open(p).convert("RGB")
            w, h = im.size
            tiles[(key, fr)] = (im.crop((0, 0, w // 2, h)), im.crop((w // 2, 0, w, h)))

    fig, axes = plt.subplots(len(frames), 3, figsize=(6.30, 3.6))
    col_titles = ["真值", "无掩码臂", "组合臂"]
    for j, t in enumerate(col_titles):
        axes[0, j].set_title(t, fontsize=10.5, pad=6)
    for i, fr in enumerate(frames):
        gt = tiles[("baseline", fr)][0]
        axes[i, 0].imshow(gt)
        for j, (key, label, _) in enumerate(arms, start=1):
            axes[i, j].imshow(tiles[(key, fr)][1])
        axes[i, 0].set_ylabel(f"第 {fr} 帧", fontsize=9.5, rotation=90, labelpad=14)
    for ax in axes.ravel():
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.subplots_adjust(wspace=0.03, hspace=0.06)
    fig.text(0.5, 0.005, "同一帧下，真值（左）与两臂存盘地图的离线渲染；渲染使用各臂最终地图",
             ha="center", va="bottom", fontsize=8.8, color="#555555")
    save(fig, "c1_fig3_map")


# =====================================================================
# C3  离线修复：真值 / 擦除 / 修复（论文二的整图重排，加中文标注）
# =====================================================================
def c3_repair():
    import subprocess, tempfile
    src = Path("/home/cb/data/monogs-ours/research/r2_cvm2027/paper/paper2/figures/fig6_dynport_repair/fig6_dynport_repair.pdf")
    tmp = Path(tempfile.mkdtemp())
    subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile", str(src), str(tmp / "p")], check=True)
    im = Image.open(tmp / "p.png").convert("RGB")
    w, h = im.size
    # 原图三列：真值 / 擦除 / 修复；四行对应四个帧。列边界按整列白隙实测。
    cols = [(0.076, 0.352), (0.382, 0.669), (0.694, 0.986)]
    fig, axes = plt.subplots(1, 3, figsize=(6.30, 3.30))
    titles = ["真值", "擦除后的地图", "离线修复后"]
    for (x0, x1), ax, t in zip(cols, axes, titles):
        ax.imshow(im.crop((int(x0 * w), 0, int(x1 * w), h)))
        ax.set_title(t, fontsize=10.5, pad=6)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.subplots_adjust(wspace=0.04)
    fig.text(0.5, 0.01, "四个帧自上而下；修复把被擦除的动态几何按层序列放回，静态区不变",
             ha="center", va="bottom", fontsize=8.8, color="#555555")
    save(fig, "c2_fig3_repair")


# =====================================================================
# 供 docx 单元格内嵌的宽扁版
# =====================================================================
EMBED = OUT.parent / "figs_embed"


def _save_embed(fig, name):
    EMBED.mkdir(exist_ok=True)
    fig.savefig(EMBED / f"{name}.png", dpi=330)
    plt.close(fig)
    print("  embed", name)


def embed_b3_map():
    """两帧 × 三列（真值/无掩码/组合），压扁到 3.0:1"""
    R = Path("/home/cb/data/monogs-ours/results/paper2_fulltable/render_compare")
    arms = [("r33_rebase_baseline_balloon_seed0_2026-09-16-01-37-09", "无掩码臂"),
            ("r33_rebase_final_balloon_seed0_2026-09-16-01-37-09", "组合臂")]
    frames = [125, 375]
    tiles = {}
    for d, label in arms:
        for fr in frames:
            im = Image.open(R / d / f"cmp_f{fr:05d}.png").convert("RGB")
            w, h = im.size
            tiles[(d, fr)] = (im.crop((0, 0, w // 2, h)), im.crop((w // 2, 0, w, h)))
    fig, axes = plt.subplots(len(frames), 3, figsize=(7.4, 2.5))
    for j, t in enumerate(["真值", "无掩码臂", "组合臂"]):
        axes[0, j].set_title(t, fontsize=8.6, pad=3)
    for i, fr in enumerate(frames):
        axes[i, 0].imshow(tiles[(arms[0][0], fr)][0])
        for j, (d, _) in enumerate(arms, start=1):
            axes[i, j].imshow(tiles[(d, fr)][1])
        axes[i, 0].set_ylabel(f"第 {fr} 帧", fontsize=8, rotation=90, labelpad=10)
    for ax in axes.ravel():
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.subplots_adjust(wspace=0.03, hspace=0.05)
    _save_embed(fig, "c1_fig3_map")


def embed_c3_repair():
    """修复对比压扁：只取两帧 × 三列"""
    import subprocess, tempfile
    src = Path("/home/cb/data/monogs-ours/research/r2_cvm2027/paper/paper2/figures/fig6_dynport_repair/fig6_dynport_repair.pdf")
    tmp = Path(tempfile.mkdtemp())
    subprocess.run(["pdftoppm", "-png", "-r", "240", "-singlefile", str(src), str(tmp / "p")], check=True)
    im = Image.open(tmp / "p.png").convert("RGB")
    w, h = im.size
    cols = [(0.076, 0.352), (0.382, 0.669), (0.694, 0.986)]
    rows = [(0.02, 0.26), (0.27, 0.51)]          # 前两行即可
    fig, axes = plt.subplots(len(rows), 3, figsize=(7.4, 2.35))
    for j, t in enumerate(["真值", "擦除后", "离线修复"]):
        axes[0, j].set_title(t, fontsize=8.6, pad=3)
    for i, (y0, y1) in enumerate(rows):
        for j, (x0, x1) in enumerate(cols):
            axes[i, j].imshow(im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))))
    for ax in axes.ravel():
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.subplots_adjust(wspace=0.03, hspace=0.05)
    _save_embed(fig, "c2_fig3_repair")


def embed_d1_failure():
    """两类失效的宽扁版"""
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.4, 2.3), gridspec_kw={"wspace": 0.14})
    for ax in (a, b):
        ax.set_xlim(0, 10); ax.set_ylim(0, 6.6); ax.axis("off")
    a.set_title("(a) 状态失效", loc="left", fontsize=9.5)
    a.add_patch(Rectangle((0.4, 2.9), 3.5, 1.9, fc="#EAF1F8", ec=BLUE, lw=1.2))
    a.text(2.15, 3.85, "参数\n$P$", ha="center", va="center", fontsize=9.5, linespacing=1.4)
    a.add_patch(Rectangle((5.8, 2.9), 3.5, 1.9, fc="#FFFFFF", ec=BLUE, lw=1.2, ls="--"))
    a.text(7.55, 3.85, "账本\n$L$", ha="center", va="center", fontsize=9.5, linespacing=1.4)
    a.annotate("", xy=(5.6, 3.85), xytext=(4.1, 3.85),
               arrowprops=dict(arrowstyle="<->", color=INK, lw=1.2))
    # 放在双箭头正上方：y=3.85 是箭头线，方框上沿 4.8，标签贴着箭头不压框
    a.text(4.85, 3.98, "长度必须相等", ha="center", va="bottom", fontsize=8.0, color="#444")
    a.text(4.85, 1.95, "载入替换了参数与账本，却没有替换优化器状态",
           ha="center", va="top", fontsize=8.2, color="#444")
    b.set_title("(b) 坐标失效", loc="left", fontsize=9.5)
    b.add_patch(Rectangle((0.3, 2.7), 3.2, 2.3, fc="#EAF1F8", ec=BLUE, lw=1.2))
    b.text(1.9, 3.85, "会话 1\n坐标系", ha="center", va="center", fontsize=9.5, linespacing=1.4)
    b.add_patch(Rectangle((5.6, 2.4), 3.5, 2.3, fc="#FFF8EE", ec=ORANGE, lw=1.2, ls="--",
                          angle=-8, rotation_point=(7.35, 3.55)))
    b.text(7.3, 3.3, "会话 2\n坐标系", ha="center", va="center", fontsize=9.5, linespacing=1.4)
    b.annotate("", xy=(5.5, 4.55), xytext=(3.6, 4.1),
               arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.3,
                               connectionstyle="arc3,rad=-0.22"))
    b.text(3.5, 4.95, "刚体变换 $T$", ha="center", fontsize=8.4, color=RED)
    b.text(4.85, 1.65, "两会话各自锚定首帧位姿，相差数十度旋转与米级平移",
           ha="center", va="top", fontsize=8.2, color="#444")
    _save_embed(fig, "c3_fig1_failure")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    which = sys.argv[1:] or ["a1", "b1", "c1", "d1", "e1"]
    for w in which:
        {"a1": a1_overview, "b1": b1_pipeline, "c1": c1_pipeline,
         "d1": d1_failure, "e1": e1_plan, "b3": b3_render, "c3": c3_repair,
         "eb3map": embed_b3_map, "ec3repair": embed_c3_repair,
         "ed1fail": embed_d1_failure}[w]()
