#!/usr/bin/env python3
"""中期报告全部 11 幅图，按 15 cm 版心重画（v3.0）。

原则：画布宽 = 5.906 in = 15 cm，嵌入 Word 时按 1:1 放入 15 cm，字号即真实字号。
正文为五号（10.5 pt）宋体；图内文字取 8–9 pt 无衬线，视觉上与正文相当。
因此不再需要“先按 16 cm 画、再缩到 15 cm”这一步，也不会出现图内字比正文大的问题。

产物：figs/（png 330 dpi + pdf + svg）与 figs_embed/（同尺寸 png，供 docx 内嵌）。
漫游数据源：
  factorial  /data/RoGS-SLAM/results/evidence/wpa_factorial_readout.json
  rate-dist  monogs results/gs_compress/evidence/rd/L2_*_rd_table.json
  lineage    monogs research/r3_takeover/evidence_data/coord_design_audit_2026-12-06/
  renders    monogs results/paper2_fulltable/render_compare/、paper2/figures/fig6_dynport_repair
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle, Ellipse
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figs"
EMBED = HERE.parent / "figs_embed"
MONOGS = Path("/home/cb/data/monogs-ours")
ROGS = Path("/data/RoGS-SLAM")

CM = 1 / 2.54
W = 15.0 * CM          # 5.9055 in：与 docx 嵌入宽度 15 cm 一致

INK = "#222222"
EDGE = "#555555"
GREY = "#B9B9B9"
BLUE, ORANGE, GREEN, PURPLE, RED = "#4C78A8", "#E8933A", "#59A14F", "#9B7FBF", "#C0392B"
C1F, C2F, C3F = "#DCE7F3", "#F6E7D4", "#DFEBD8"

# 图内字号：轴标 9、刻度 8.5、图例 8、示意框 8.5、注 7.5
plt.rcParams.update({
    "font.family": ["Noto Sans CJK JP", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 9,
    "axes.labelsize": 9.5,
    "axes.titlesize": 9.5,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "legend.fontsize": 8.5,
    "axes.linewidth": 0.8,
    "axes.edgecolor": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK,
    "xtick.major.width": 0.7, "ytick.major.width": 0.7,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.dpi": 330,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
})


def save(fig, name, target_cm: float = 15.0):
    """按 target_cm 定宽出图，不做 tight 裁剪——画布宽就是成品宽，
    因此图内 9 pt 在 Word 里仍按 9 pt 显示，与正文（五号 10.5 pt）相称。"""
    OUT.mkdir(exist_ok=True)
    EMBED.mkdir(exist_ok=True)
    w_in, h_in = fig.get_size_inches()
    if abs(w_in * 2.54 - target_cm) > 0.05:      # 按目标宽等比缩放画布
        k = target_cm / (w_in * 2.54)
        fig.set_size_inches(w_in * k, h_in * k)
    if not fig.get_layout_engine() and not getattr(fig, "_manual_layout", False):
        fig.tight_layout(pad=0.12)
    fig.savefig(OUT / f"{name}.png", dpi=330)
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.svg")
    fig.savefig(EMBED / f"{name}.png", dpi=330)
    w_cm = Image.open(EMBED / f"{name}.png").size[0] / 330 * 2.54
    h_cm = Image.open(EMBED / f"{name}.png").size[1] / 330 * 2.54
    plt.close(fig)
    print(f"  wrote {name}  {w_cm:.2f} x {h_cm:.2f} cm")


# =====================================================================
# 示意图通用件
# =====================================================================
def box(ax, x, y, w, h, text, fc="#FFFFFF", ec=EDGE, fs=8.5, lw=0.9, ls="-",
        tc=INK, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.10",
                                fc=fc, ec=ec, lw=lw, ls=ls, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=tc, linespacing=1.45, zorder=3,
            fontweight="bold" if bold else "normal")


def arrow(ax, p, q, color=EDGE, ls="-", lw=1.0, style="-|>", ms=9, z=1):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms,
                                 color=color, lw=lw, ls=ls, shrinkA=1, shrinkB=1, zorder=z))


# =====================================================================
# 图 1  三项研究内容在系统中的位置
# =====================================================================
def fig1_overview():
    fig, ax = plt.subplots(figsize=(W, 2.55))
    ax.set_xlim(0, 10.0); ax.set_ylim(0, 6.4); ax.axis("off")
    stages = [("RGB-D\n输入", GREY, 0.10), ("跟踪\n可靠性加权", BLUE, 1.92),
              ("高斯地图\n在线生长", GREY, 3.74), ("运行后地图\n压缩 · 修复", GREEN, 5.56),
              ("载入下一会话\n状态 · 坐标", ORANGE, 7.38)]
    w, h, y = 1.72, 1.10, 3.85
    for t, c, x in stages:
        box(ax, x, y, w, h, t, fc=c, ec=EDGE, tc="white" if c is not GREY else INK, fs=8.5)
    for x in (0.10, 1.92, 3.74, 5.56, 7.38):
        arrow(ax, (x + w + 0.02, y + h / 2), (x + w + 0.09, y + h / 2), ms=7)
    ax.plot([0.10, 5.46], [5.55, 5.55], color="#888888", lw=0.8)
    ax.text(2.78, 5.68, "在线", ha="center", fontsize=8.5, color="#555555")
    ax.plot([5.56, 9.10], [5.55, 5.55], color="#888888", lw=0.8, ls=(0, (3, 2)))
    ax.text(7.33, 5.68, "离线 / 跨会话", ha="center", fontsize=8.5, color="#555555")
    labels = [(1.92, BLUE, "研究内容一", "动态场景\n鲁棒跟踪", "MMM 2027 已录用"),
              (5.56, GREEN, "研究内容二", "地图压缩\n与离线修复", "CVM 2027 已投稿"),
              (7.38, ORANGE, "研究内容三", "跨会话接管\n坐标一致性", "论文初稿完成")]
    for x, c, l1, l2, l3 in labels:
        arrow(ax, (x + w / 2, y - 0.55), (x + w / 2, y - 0.02), color=c, lw=1.2)
        ax.add_patch(FancyBboxPatch((x - 0.10, 0.16), w + 0.20, 2.70,
                                    boxstyle="round,pad=0.02,rounding_size=0.10",
                                    fc=c, ec=c, lw=0.9, alpha=0.12, zorder=1))
        ax.text(x + w / 2, 2.10, l1, ha="center", fontsize=8.6, color=c, fontweight="bold")
        ax.text(x + w / 2, 1.38, l2, ha="center", fontsize=8.4, color=INK, linespacing=1.45)
        ax.text(x + w / 2, 0.70, l3, ha="center", fontsize=7.8, color="#555555")
    save(fig, "ov_framework")


# =====================================================================
# 图 2  研究内容一的系统流程
# =====================================================================
def fig2_pipeline():
    fig, ax = plt.subplots(figsize=(W, 2.65))
    ax.set_xlim(0, 10.0); ax.set_ylim(0, 4.3); ax.axis("off")
    xs = [0.20, 1.62, 3.04, 4.46, 5.88, 7.30]
    labels = ["当前帧\nRGB-D", "位姿求解", "关键帧\n筛选", "高斯地图\n优化", "地图维护", "高斯地图"]
    fus = ["#F2F2F2", C1F, C1F, "#F2F2F2", "#F2F2F2", GREY]
    w, h, y = 1.26, 0.95, 2.30
    for i, (x, t, fc) in enumerate(zip(xs, labels, fus)):
        box(ax, x, y, w, h, t, fc=fc, fs=8.5)
        if i:
            arrow(ax, (xs[i - 1] + w + 0.02, y + h / 2), (x - 0.14, y + h / 2), ms=7)
    box(ax, 1.10, 0.55, 4.55, 1.12,
        "可靠性信号\n光流不一致 → 稳健归一化 → 权重\n权重范围 0.10 至 1，只降不升",
        fc="#EAF1F8", ec=BLUE, fs=8.0, lw=1.1)
    arrow(ax, (2.25, 1.69), (2.25, y - 0.02), color=BLUE, lw=1.2)
    arrow(ax, (4.98, 1.69), (4.98, y - 0.02), color=BLUE, lw=1.2)
    ax.text(1.86, 1.78, "①", ha="center", fontsize=9, color=BLUE, fontweight="bold")
    ax.text(5.38, 1.78, "②", ha="center", fontsize=9, color=BLUE, fontweight="bold")
    box(ax, 4.46, 3.42, 2.60, 0.50, "语义掩码（可选，仅组合配置）",
        fc="#FFF8EE", ec=ORANGE, fs=8.0, lw=1.0, ls="--")
    arrow(ax, (5.76, 3.40), (5.76, y + h + 0.02), color=ORANGE, lw=1.0, ls="--")
    ax.text(5.00, 0.18, "① 位姿求解的残差权重　② 基元的确认与删除",
            fontsize=7.8, color="#555555", ha="center")
    save(fig, "c1_fig1_pipeline")


# =====================================================================
# 图 3  三因子析因
# =====================================================================
def fig3_factorial():
    d = json.loads((ROGS / "results/evidence/wpa_factorial_readout.json").read_text())
    seqs = ["mv_no_box", "mv_no_box2", "pt2", "balloon", "pt1"]
    seq_label = {"mv_no_box": "纯物体 1", "mv_no_box2": "纯物体 2", "pt2": "困难人 2",
                 "balloon": "混合运动", "pt1": "困难人 1"}
    arms = ["K0R0L0", "K1R0L0", "K0R1L0", "K0R0L1", "K1R1L0", "K1R0L1", "K0R1L1", "K1R1L1"]

    def _lab(a):
        if a == "K0R0L0":
            return "全关"
        if a == "K1R1L1":
            return "全开"
        names = ("覆盖", "重加权", "可靠性")
        on = [n for n, c in zip(names, (a[1], a[3], a[5])) if c == "1"]
        return ("仅" + on[0]) if len(on) == 1 else "+".join(on)

    shades = ["#D6E4F0", "#A8C6E4", "#7AA6D6", "#4C86C6", "#2E6BAA",
              "#1B4F86", "#123A66", "#0B2646"]
    fig, ax = plt.subplots(figsize=(W, 2.75))
    x = np.arange(len(seqs)); w = 0.105
    for i, a in enumerate(arms):
        vals = [d["layers"][s][a]["ate_mean"] for s in seqs]
        errs = [d["layers"][s][a]["ate_sd"] for s in seqs]
        ax.bar(x + (i - (len(arms) - 1) / 2) * w, vals, w, yerr=errs, capsize=1.5,
               color=shades[i], edgecolor="#333333", linewidth=0.35, label=_lab(a),
               error_kw=dict(lw=0.55, ecolor="#555555"))
    ax.set_xticks(x); ax.set_xticklabels([seq_label[s] for s in seqs])
    ax.set_xlabel("序列"); ax.set_ylabel("ATE RMSE (cm)"); ax.set_ylim(0, 62)
    # 8 项图例分两行各 4 项：matplotlib 默认按列填充，这里把句柄重排成按行读的顺序
    h, l = ax.get_legend_handles_labels()
    order = [0, 4, 1, 5, 2, 6, 3, 7]
    ax.legend([h[i] for i in order], [l[i] for i in order], ncol=4, loc="lower center",
              bbox_to_anchor=(0.5, 1.005), frameon=False, handlelength=0.9,
              columnspacing=1.0, fontsize=7.5)
    ax.grid(axis="y", alpha=0.22, lw=0.5); ax.set_axisbelow(True)
    save(fig, "c1_fig2_factorial")


# =====================================================================
# 图 4  balloon 地图渲染
# =====================================================================
def fig4_map():
    """图 5：balloon 序列五联图（观测场景 2 幅 + 三臂最终地图）。
    源 = MMM 2027 camera-ready 的离线渲染件（fig2_renders/）：
    vanilla_f400（未修改基线，行人残影）、maskfree_f400（无掩码臂）、combined_f400（组合臂）。
    原图内标签为英文，这里按 15 cm 版心重排为中文标题；图体不改，仅加一处残影标注。"""
    R = HERE.parents[3] / "01_small_papers/MMM2027/figure_src/fig2_renders"
    panels = [
        ("input_f80.png", "第 80 帧\n（有人）", INK, False),
        ("input_f400.png", "第 400 帧\n（人已离开）", INK, False),
        ("vanilla_f400.png", "未修改基线", "#666666", False),
        ("maskfree_f400.png", "无掩码臂\nATE 12.1 cm", BLUE, True),
        ("combined_f400.png", "组合臂\nATE 3.1 cm", BLUE, True),
    ]
    fig, axes = plt.subplots(1, 5, figsize=(W, 1.62),
                             gridspec_kw={"wspace": 0.045})
    fig.subplots_adjust(left=0.006, right=0.994, bottom=0.01, top=0.76)
    for ax, (fn, title, col, bold) in zip(axes, panels):
        im = Image.open(R / fn).convert("RGB")
        ax.imshow(im)
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_linewidth(0.6)
            sp.set_edgecolor("#B0B0B0" if col == INK else col)
        ax.set_title(title, fontsize=7.4, color=col, pad=2.2,
                     linespacing=1.25, fontweight="bold" if bold else "normal")
    # 只在未修改基线上标出残影位置（面板内坐标）
    ax = axes[2]
    ax.add_patch(Ellipse((0.55, 0.58), 0.40, 0.56, transform=ax.transAxes,
                         facecolor="none", edgecolor="#C46A3B", lw=0.8,
                         linestyle=(0, (2.5, 1.8)), zorder=6))
    ax.annotate("行人残影", xy=(0.55, 0.36), xytext=(0.55, 0.12),
                xycoords="axes fraction", textcoords="axes fraction",
                ha="center", va="center", fontsize=6.6, color="#8A4E17",
                arrowprops={"arrowstyle": "->", "color": "#C46A3B", "lw": 0.7},
                bbox={"boxstyle": "round,pad=0.18", "facecolor": "white",
                      "edgecolor": "#C46A3B", "lw": 0.6}, zorder=7)
    fig._manual_layout = True
    save(fig, "c1_fig3_map")


# =====================================================================
# 图 5  研究内容二的系统概览
# =====================================================================
def fig5_pipeline():
    fig, ax = plt.subplots(figsize=(W, 2.75))
    ax.set_xlim(0, 10.0); ax.set_ylim(0, 4.6); ax.axis("off")
    ax.text(0.15, 4.34, "在线（产生地图）", fontsize=8.6, color="#555555", fontweight="bold")
    on = [("RGB-D\n输入", "#F2F2F2", 0.20), ("动态加权\n跟踪", C1F, 1.75),
          ("高斯地图\n在线生长", "#F2F2F2", 3.30), ("渲染", "#F2F2F2", 4.85)]
    w, h, y = 1.35, 0.92, 2.95
    for t, fc, x in on:
        box(ax, x, y, w, h, t, fc=fc, fs=8.5)
    for x in (0.20, 1.75, 3.30, 4.85):
        arrow(ax, (x + w + 0.02, y + h / 2), (x + w + 0.16, y + h / 2), ms=7)
    ax.plot([0.20, 6.20], [2.66, 2.66], color="#AAAAAA", lw=0.7, ls=(0, (2, 2)))
    ax.text(0.15, 2.42, "离线（本项工作）", fontsize=8.6, color=RED, fontweight="bold")
    box(ax, 0.20, 0.35, 4.15, 1.55,
        "地图压缩\n均匀量化 + 熵编码\n6 倍 / 15 倍两个工作点",
        fc="#FDECEA", ec=RED, fs=8.4, lw=1.1)
    box(ax, 4.95, 0.35, 4.65, 1.55,
        "动态内容修复\n把擦除的动态几何按层序列放回\n恢复 5.5–9.0 dB，静态区 ±0.25 dB",
        fc="#FDECEA", ec=RED, fs=8.4, lw=1.1)
    arrow(ax, (3.97, y - 0.02), (2.28, 1.92), color=RED, lw=1.1, ls="--")
    arrow(ax, (3.97, y - 0.02), (7.28, 1.92), color=RED, lw=1.1, ls="--")
    ax.text(3.97, 2.04, "存档地图", ha="center", fontsize=8.2, color=RED)
    save(fig, "c2_fig1_pipeline")


# =====================================================================
# 图 6  率失真曲线（两面板）
# =====================================================================
def fig6_rd():
    RD = MONOGS / "results/gs_compress/evidence/rd"
    SEQS = ["balloon", "balloon2", "crowd", "crowd2", "crowd3", "person_tracking", "person_tracking2"]
    lab = {"person_tracking": "pt1", "person_tracking2": "pt2"}
    style = {"balloon": ("blue", "o"), "balloon2": ("sky", "s"), "crowd": ("vermillion", "^"),
             "crowd2": ("orange", "v"), "crowd3": ("purple", "D"),
             "person_tracking": ("green", "p"), "person_tracking2": ("black", "*")}
    C = {"blue": "#0072B2", "sky": "#56B4E9", "green": "#009E73", "orange": "#E69F00",
         "vermillion": "#D55E00", "purple": "#CC79A7", "black": "#000000"}
    data = defaultdict(lambda: defaultdict(lambda: ([], [])))
    for f in sorted(RD.glob("L2_*_rd_table.json")):
        dd = json.loads(f.read_text())
        m = re.match(r"L2_(.+)_(baseline|final)_s(\d+)", dd["tag"])
        if not m:
            continue
        seq, arm = m.group(1), m.group(2)
        for r in dd["rows"]:
            if r.get("kind") == "baseline" or not r.get("render"):
                continue
            k = round(r["rate_bytes_per_prim"], 2)
            data[(seq, arm)][k][0].append(r["render"]["mean_psnr"])
            data[(seq, arm)][k][1].append(r["render"]["mean_static_psnr"])
    fig, axes = plt.subplots(1, 2, figsize=(W, 2.55), gridspec_kw={"wspace": 0.28},
                             constrained_layout=True)
    for seq in SEQS:
        ck, mk = style[seq]
        for arm, ls, mfc in [("baseline", "-", "white"), ("final", "--", C[ck])]:
            if (seq, arm) not in data:
                continue
            pts = data[(seq, arm)]
            rates = sorted(pts)
            axes[0].plot(rates, [np.mean(pts[k][0]) for k in rates], ls, marker=mk, ms=3.6,
                         color=C[ck], mfc=mfc, mew=0.8, lw=1.0,
                         label=lab.get(seq, seq) if arm == "baseline" else None)
        if (seq, "baseline") in data:
            pts = data[(seq, "baseline")]
            rates = sorted(pts)
            axes[1].plot(rates, [np.mean(pts[k][1]) for k in rates], "-", marker=mk, ms=3.6,
                         color=C[ck], mfc="white", mew=0.8, lw=1.0, label=lab.get(seq, seq))
    for ax, ylab in [(axes[0], "全图 PSNR (dB)"), (axes[1], "静态区 PSNR (dB)")]:
        ax.set_xlabel("码率 (字节/基元)"); ax.set_ylabel(ylab)
        ax.grid(alpha=0.22, lw=0.5); ax.set_axisbelow(True)
    axes[0].set_title("(a) 全图", loc="left", fontsize=9)
    axes[1].set_title("(b) 静态区", loc="left", fontsize=9)
    handles, labels = axes[0].get_legend_handles_labels()
    # 七个序列的图例横排放在两面板上方外侧（constrained_layout 会为其留出空间）
    fig.legend(handles, labels, ncol=7, loc="outside upper center",
               frameon=False, handlelength=1.0, columnspacing=1.0, fontsize=7.5)
    ln = [Line2D([], [], color=INK, ls="-", marker="o", mfc="white", ms=3.6, lw=1.0),
          Line2D([], [], color=INK, ls="--", marker="o", mfc=INK, ms=3.6, lw=1.0)]
    axes[1].legend(ln, ["基线臂", "最终臂"], loc="lower right", frameon=False, fontsize=7.2)
    save(fig, "c2_fig2_rd")


# =====================================================================
# 图 7  离线修复渲染对比
# =====================================================================
def fig7_repair():
    src = MONOGS / "research/r2_cvm2027/paper/paper2/figures/fig6_dynport_repair/fig6_dynport_repair.pdf"
    tmp = Path(tempfile.mkdtemp())
    subprocess.run(["pdftoppm", "-png", "-r", "300", "-singlefile", str(src), str(tmp / "p")],
                   check=True)
    im = Image.open(tmp / "p.png").convert("RGB")
    w, h = im.size
    # 原图四行三列，行内有白隙；按实测白隙取前两行（crowd2 f271 / f621）
    cols = [(0.108, 0.360), (0.428, 0.678), (0.746, 0.996)]
    rows = [(0.283, 0.510), (0.767, 0.994)]
    row_label = ["crowd2\nf621", "balloon2\nf321"]
    fig, axes = plt.subplots(len(rows), 3, figsize=(W, 2.75))
    for j, t in enumerate(["真值", "擦除后的地图", "离线修复后"]):
        axes[0, j].set_title(t, fontsize=8.5, pad=3)
    for i, (y0, y1) in enumerate(rows):
        for j, (x0, x1) in enumerate(cols):
            axes[i, j].imshow(im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))))
        axes[i, 0].set_ylabel(row_label[i], fontsize=7.5, rotation=90, labelpad=6)
    for ax in axes.ravel():
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_visible(False)
    fig.subplots_adjust(wspace=0.03, hspace=0.05)
    save(fig, "c2_fig3_repair")


# =====================================================================
# 图 8  两类失效
# =====================================================================
def fig8_failure():
    fig, (a, b) = plt.subplots(1, 2, figsize=(W, 1.95), gridspec_kw={"wspace": 0.12})
    for ax in (a, b):
        ax.set_xlim(0, 10); ax.set_ylim(1.2, 5.4); ax.axis("off")
    a.set_title("(a) 状态失效", loc="left", fontsize=8.8, pad=4)
    a.add_patch(Rectangle((0.4, 2.7), 3.5, 1.8, fc="#EAF1F8", ec=BLUE, lw=1.1))
    a.text(2.15, 3.60, "参数张量\n$P$", ha="center", va="center", fontsize=8.8, linespacing=1.4)
    a.add_patch(Rectangle((5.8, 2.7), 3.5, 1.8, fc="#FFFFFF", ec=BLUE, lw=1.1, ls="--"))
    a.text(7.55, 3.60, "账本张量\n$L$", ha="center", va="center", fontsize=8.8, linespacing=1.4)
    a.annotate("", xy=(5.72, 3.60), xytext=(3.98, 3.60),
               arrowprops=dict(arrowstyle="<->", color=INK, lw=1.1))
    # 说明写在两框上方（与子图标题同一条空白带），避免挤进框间窄缝
    a.text(4.85, 4.75, "长度必须相等", ha="center", va="bottom", fontsize=7.6, color="#444444")
    a.text(4.85, 1.95, "载入替换了参数与账本，\n却没有替换优化器状态",
           ha="center", va="top", fontsize=7.8, color="#444444", linespacing=1.45)
    b.set_title("(b) 坐标失效", loc="left", fontsize=8.8, pad=4)
    b.add_patch(Rectangle((0.3, 2.5), 3.2, 1.9, fc="#EAF1F8", ec=BLUE, lw=1.1))
    b.text(1.9, 3.45, "会话 1\n坐标系", ha="center", va="center", fontsize=8.8, linespacing=1.4)
    b.add_patch(Rectangle((5.6, 2.2), 3.5, 1.9, fc="#FFF8EE", ec=ORANGE, lw=1.1, ls="--",
                          angle=-8, rotation_point=(7.35, 3.15)))
    b.text(7.3, 3.0, "会话 2\n坐标系", ha="center", va="center", fontsize=8.8, linespacing=1.4)
    b.annotate("", xy=(5.55, 4.55), xytext=(3.55, 4.35),
               arrowprops=dict(arrowstyle="-|>", color=RED, lw=1.2,
                               connectionstyle="arc3,rad=-0.22"))
    b.text(4.55, 4.72, "刚体变换 $T$", ha="center", va="bottom", fontsize=8.0, color=RED)
    b.text(4.85, 1.75, "两会话各自锚定首帧位姿\n相差数十度旋转与米级平移",
           ha="center", va="top", fontsize=7.8, color="#444444", linespacing=1.45)
    save(fig, "c3_fig1_failure")


# =====================================================================
# 图 9  三对会话三臂
# =====================================================================
PAIRS = [
    ("配对 1\n(10.56°)", 1.6628, 1.8147, 2.9959, 0.1178, 0.0548, 0.2012),
    ("配对 2\n(38.19°)", 2.6234, 2.5978, 3.9460, 0.9056, 0.9201, 0.1969),
    ("配对 3\n(44.05°)", 1.7046, 1.8158, 3.2806, 0.0, 0.0100, 0.0),
]
ARM = {"BE": "#8A8A8A", "corr": "#0072B2", "uncorr": "#D55E00"}
ARM_LABEL = {"BE": "从头建图", "corr": "修正接管", "uncorr": "未修正接管"}


def fig9_necessity():
    fig, ax = plt.subplots(figsize=(W * 0.72, 2.30))
    x = np.arange(len(PAIRS)); w = 0.26
    for i, (arm, vi, si) in enumerate([("BE", 1, 4), ("corr", 2, 5), ("uncorr", 3, 6)]):
        vals = [p[vi] for p in PAIRS]; errs = [p[si] / 2 for p in PAIRS]
        ax.bar(x + (i - 1) * w, vals, w, yerr=errs, capsize=3, color=ARM[arm],
               edgecolor="#333333", linewidth=0.5, label=ARM_LABEL[arm],
               error_kw=dict(lw=0.8, ecolor="#444444"))
        for xi, v in zip(x + (i - 1) * w, vals):
            ax.text(xi, v + 0.08, f"{v:.2f}", ha="center", va="bottom", fontsize=7.6, color=INK)
    ax.set_xticks(x); ax.set_xticklabels([p[0] for p in PAIRS])
    ax.set_xlabel("测试会话配对（括号内为所需旋转）", labelpad=6)
    ax.set_ylabel("ATE (cm)"); ax.set_ylim(0, 5.0)
    ax.legend(loc="upper left", frameon=False, fontsize=8.5)
    ax.grid(axis="y", alpha=0.22, lw=0.5); ax.set_axisbelow(True)
    save(fig, "c3_fig2_necessity", target_cm=12.0)


# =====================================================================
# 图 10  谱系构成
# =====================================================================
def fig10_lineage():
    ev = MONOGS / "research/r3_takeover/evidence_data/coord_design_audit_2026-12-06"
    runs = [("配对 1", json.loads((ev / "b5_provenance_analysis.json").read_text()))]
    for s in (0, 1):
        runs.append((f"配对 3 s{s}",
                     json.loads((ev / f"c3_bx_seed{s}_provenance.json").read_text())))

    def shares(d):
        cc = d["class_counts"]
        root = cc["LOADED-root"]["frac_of_final"] * 100
        return root, root + cc["LOADED-desc"]["frac_of_final"] * 100

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(W, 2.30),
                                  gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.34})
    fig.subplots_adjust(left=0.10, right=0.985, top=0.86, bottom=0.19)
    fig._manual_layout = True           # save() 里跳过 tight_layout
    x = np.arange(len(runs))
    roots = [shares(d)[0] for _, d in runs]
    lin = [shares(d)[1] for _, d in runs]
    ax.bar(x, lin, 0.55, color="#0072B2", edgecolor="#333333", lw=0.5,
           label="载入谱系（根与后代）")
    ax.bar(x, roots, 0.55, color="#D55E00", edgecolor="#333333", lw=0.5, label="仍以根存活")
    for xi, (r, l) in enumerate(zip(roots, lin)):
        ax.text(xi, l - 1.8, f"{l:.1f}%", ha="center", va="top", fontsize=7.6, color="white")
        ax.text(xi, r + 1.2, f"{r:.2f}%", ha="center", va="bottom", fontsize=7.2, color="#7A2E00")
    ax.set_xticks(x); ax.set_xticklabels([t for t, _ in runs])
    ax.set_ylabel("占终地图的百分比 (%)"); ax.set_ylim(0, 78)
    ax.legend(loc="upper center", frameon=False, fontsize=7.0, ncol=2,
              handlelength=1.0, columnspacing=1.2, borderaxespad=0.15)
    ax.grid(axis="y", alpha=0.22, lw=0.5); ax.set_axisbelow(True)
    ax.set_title("(a) 终地图的谱系构成", loc="left", fontsize=8.8)
    keys = [("LOADED-desc", "载入后代", "#999999"), ("NATIVE", "原生基元", "#56B4E9")]
    y = np.arange(len(runs)); h = 0.34
    for i, (k, lab, col) in enumerate(keys):
        vals = [d["class_counts"][k]["opacity_logit"]["p50"] for _, d in runs]
        ax2.barh(y + (0.5 - i) * h, vals, h, color=col, edgecolor="#333333", lw=0.5, label=lab)
        for yi, v in zip(y + (0.5 - i) * h, vals):
            ax2.text(v + 0.08, yi, f"{v:.2f}", va="center", fontsize=7.2)
    ax2.set_yticks(y); ax2.set_yticklabels([t for t, _ in runs], fontsize=7.8)
    ax2.yaxis.set_label_position("right")
    ax2.spines["left"].set_visible(False)
    ax2.tick_params(axis="y", length=0)
    ax2.set_xlabel("不透明度（logit）中位数"); ax2.set_xlim(0, 14.5)
    ax2.legend(loc="center right", frameon=False, fontsize=7.0, ncol=1,
               handlelength=1.0, borderaxespad=0.2)
    ax2.grid(axis="x", alpha=0.22, lw=0.5); ax2.set_axisbelow(True)
    ax2.set_title("(b) 后代与原生基元对比", loc="left", fontsize=8.8)
    save(fig, "c3_fig3_lineage")


# =====================================================================
# 图 11  工作安排
# =====================================================================
def fig11_plan():
    tasks = [("中期检查材料定稿与提交", 0, 0, GREY),
             ("研究内容三论文：摘要压缩、数字核对、投稿", 1, 1, ORANGE),
             ("第 5 章写作", 2, 2, ORANGE),
             ("补充实验（三项）", 2, 3, BLUE),
             ("全文统稿与口径统一", 3, 3, GREEN),
             ("查重、送审与答辩准备", 4, 4, GREEN)]
    miles = [(0.5, "中期检查"), (1.5, "论文投出"), (3.5, "全文定稿"), (4.5, "送审")]
    fig, ax = plt.subplots(figsize=(W, 2.85))
    n = len(tasks)
    for i, (name, s, e, c) in enumerate(tasks):
        ax.barh(n - 1 - i, e - s + 0.70, left=s + 0.15, height=0.52,
                color=c, edgecolor="#333333", lw=0.6, zorder=3)
    ax.set_yticks(range(n))
    ax.set_yticklabels([t[0] for t in tasks][::-1], fontsize=8.2)
    ax.set_xticks([i + 0.5 for i in range(5)])
    ax.set_xticklabels(["2026-12", "2027-01", "2027-02", "2027-03", "2027-04"], fontsize=8.2)
    ax.set_xlim(0, 5); ax.set_ylim(-0.55, n + 0.55)
    ax.grid(axis="x", color="#E4E4E4", lw=0.6, zorder=0)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0)
    for m, t in miles:
        ax.axvline(m, color=RED, lw=0.8, ls=(0, (2, 3)), zorder=1)
        ax.plot(m, n + 0.30, marker="D", color=RED, ms=4, zorder=4, clip_on=False)
        ax.text(m, n + 0.42, t, ha="center", va="bottom", fontsize=7.8, color=RED)
    ax.set_xlabel("时间（月）", labelpad=5)
    save(fig, "plan_gantt")



# =====================================================================
# 图 A  可靠性信号 → 跟踪权重（算法示意）
# =====================================================================
def figA_weight():
    """一张图讲清“连续降权”与“二值掩码”的差别：
    掩码是断崖（d 过阈值直接归零，观测被移除），本文是斜坡（连续下降，但有 0.10 地板，永不清零）。"""
    fig, ax = plt.subplots(figsize=(W * 0.80, 2.35))
    d = np.linspace(0, 4, 600)
    w0 = 0.10
    w = np.maximum(1 / (1 + d ** 2), w0)
    # 二值掩码：d < tau 时 1，否则 0
    mask = np.where(d < 1.0, 1.0, 0.0)
    ax.step(d, mask, where="post", color="#8C8C8C", lw=1.5, ls=(0, (4, 2)), zorder=3,
            label="二值掩码：过阈值即归零，观测被移除")
    ax.plot(d, w, color=ORANGE, lw=2.0, zorder=4,
            label="本文：连续降权，下界 0.10，观测始终保留")
    ax.axhline(w0, color=ORANGE, lw=0.8, ls=(0, (1, 3)), alpha=0.7, zorder=1)
    ax.axvline(1.0, color="#CCCCCC", lw=0.7, zorder=1)
    ax.plot([1.0], [0.5], "o", ms=4.2, color=ORANGE, zorder=5)
    ax.annotate("$d=\\tau$ 时 $w=0.5$", xy=(1.02, 0.5), xytext=(1.28, 0.63),
                fontsize=7.8, color=INK,
                arrowprops={"arrowstyle": "-", "lw": 0.7, "color": "#777777"})
    ax.annotate("地板 0.10：最多衰减十倍", xy=(2.75, w0), xytext=(2.05, 0.30),
                fontsize=7.8, color="#8A4B1E",
                arrowprops={"arrowstyle": "-", "lw": 0.7, "color": ORANGE})
    ax.annotate("掩码在这里把观测丢掉", xy=(1.12, 0.015), xytext=(1.30, 0.055),
                fontsize=7.8, color="#555555",
                arrowprops={"arrowstyle": "-", "lw": 0.7, "color": "#8C8C8C"})
    ax.set_xlim(0, 4); ax.set_ylim(-0.02, 1.10)
    ax.set_xlabel("动态分数 $d=1-s$（$s$ 为静态置信度）", fontsize=8.8)
    ax.set_ylabel("该像素的跟踪权重 $w$", fontsize=8.8)
    ax.set_xticks([0, 1, 2, 3, 4]); ax.set_yticks([0, 0.10, 0.5, 1.0])
    ax.grid(alpha=0.18, lw=0.5); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=7.6, loc="upper right", handlelength=2.2,
              borderaxespad=0.2)
    save(fig, "c1_fig4_weight", target_cm=11.8)


# =====================================================================
# 图 B  一个高斯基元里的 80 字节
# =====================================================================
def figB_bytes():
    """一根横条 = 一个基元的 80 字节。蓝色为渲染器读取的字段，灰色为从不读取的记账字段。
    图内不写结论，结论放 Word 的注。"""
    fields = [("位置 xyz", 12, True), ("不透明度", 4, True), ("尺度", 12, True),
              ("旋转", 16, True), ("颜色", 12, True), ("记账字段 ×6", 24, False)]
    fig, ax = plt.subplots(figsize=(W, 1.85))
    left = 0
    for name, nbytes, used in fields:
        color = BLUE if used else GREY
        ax.barh(0, nbytes, left=left, height=0.44, color=color,
                edgecolor="white", linewidth=1.4, zorder=2)
        if nbytes >= 12:
            ax.text(left + nbytes / 2, 0, name, ha="center", va="center",
                    fontsize=8.6, color="white", zorder=3)
        else:
            ax.annotate(name, xy=(left + nbytes / 2, 0.24),
                        xytext=(left + nbytes / 2, 0.62), ha="center",
                        fontsize=8.0, color=INK,
                        arrowprops={"arrowstyle": "-", "lw": 0.7, "color": "#777777"})
        left += nbytes
    ax.text(56 / 2, -0.40, "渲染器读取 56 字节（14 个字段）", ha="center",
            fontsize=8.4, color=BLUE)
    ax.text(56 + 12, -0.40, "从不读取 24 字节（6 个字段，占 30%）", ha="center",
            fontsize=8.4, color="#666666")
    ax.text(80 + 1.2, 0, "共 80 字节", va="center", fontsize=8.6, color=INK)
    ax.set_xlim(0, 92); ax.set_ylim(-0.78, 0.80)
    ax.set_yticks([]); ax.set_xlabel("每个基元的字节数（20 字段 float32）", labelpad=3)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.set_xticks([0, 20, 40, 60, 80])
    save(fig, "c2_fig4_bytes")


# =====================================================================
# 图 C  接管偏移的逐帧曲线
# =====================================================================
def figC_transient():
    """(a) 全程 50 帧滑动平均；(b) 前 50 帧原始值。
    源：c3_transient_offset_2026-12-11.json 的 pair_shapes.*.curve（PROVENANCE 已登记）。"""
    ev = MONOGS / "research/r3_takeover/evidence_data/coord_design_audit_2026-12-06"
    d = json.loads((ev / "c3_transient_offset_2026-12-11.json").read_text())
    fig, (ax, ins) = plt.subplots(1, 2, figsize=(W, 2.30),
                                  gridspec_kw={"width_ratios": [1.62, 1], "wspace": 0.24})
    for grp, style in (("pair1", dict(color="#666666", ls="-")),
                       ("C3", dict(color="#222222", ls="--"))):
        ps = d["pair_shapes"][grp]
        cur = np.asarray(ps["curve"], dtype=float)
        k = 50
        sm = np.convolve(cur, np.ones(k) / k, mode="valid")
        lbl = {"pair1": f"配对 1（10.6°，n={ps['n_seeds']}）",
               "C3": f"配对 3（44.1°，n={ps['n_seeds']}）"}[grp]
        ax.plot(np.arange(len(sm)) + k // 2, sm, lw=1.2, label=lbl, zorder=3, **style)
        ins.plot(np.arange(50), cur[:50], lw=1.1, zorder=3, **style)
    ax.axhline(0, color="#AAAAAA", lw=0.7, zorder=1)
    ax.set_xlabel("帧"); ax.set_ylabel("逐帧 $\\Delta$APE（cm）")
    ax.legend(frameon=False, fontsize=7.4, loc="upper right")
    ax.grid(alpha=0.18, lw=0.5); ax.set_axisbelow(True)
    ax.set_title("(a) 全程（50 帧滑动平均）", fontsize=8.6, loc="left")
    ins.axhline(0, color="#AAAAAA", lw=0.7, zorder=1)
    ins.set_xlabel("帧"); ins.set_ylabel("$\\Delta$APE（cm）")
    ins.grid(alpha=0.18, lw=0.5); ins.set_axisbelow(True)
    ins.set_title("(b) 前 50 帧（原始值）", fontsize=8.6, loc="left")
    save(fig, "c3_fig4_transient")

ALL = {
    "f1": fig1_overview, "f2": fig2_pipeline, "f3": fig3_factorial, "f4": fig4_map,
    "f5": fig5_pipeline, "f6": fig6_rd, "f7": fig7_repair, "f8": fig8_failure,
    "f9": fig9_necessity, "f10": fig10_lineage, "f11": fig11_plan,
    "fa": figA_weight, "fb": figB_bytes, "fc": figC_transient,
}

if __name__ == "__main__":
    for w in (sys.argv[1:] or list(ALL)):
        ALL[w]()
