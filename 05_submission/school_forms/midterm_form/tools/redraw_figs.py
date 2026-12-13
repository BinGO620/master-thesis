#!/usr/bin/env python3
"""中期报告配图重画。全部矢量输出：每张图同时写 png(300dpi)/pdf/svg。

产物目录：本脚本上一级的 figs/。只读源数据，不写回任何论文仓。

源数据（写死，便于复现）：
  B2  fig_b2_factorial    /data/RoGS-SLAM/results/evidence/wpa_factorial_readout.json
  C2  fig_c2_rd           results/gs_compress/evidence/rd/L2_*_rd_table.json
  D2  fig_d2_necessity    results/paper3_probe/**/plot/trj_full_final.json（与 tab_rw_crossarm 同源）
  D3  fig_d3_transient    research/r3_takeover/evidence_data/coord_design_audit_2026-12-06/c3_transient_offset_2026-12-11.json
  D4  fig_d4_lineage      research/r3_takeover/evidence_data/coord_design_audit_2026-12-06/{b5_provenance_analysis,c3_bx_seed0_provenance,c3_bx_seed1_provenance}.json
  B3/C3 渲染拼图          research/r2_cvm2027/paper/paper2/figures/ 下的 pdf（整页拼图，只重排外框与标注）

样式约定：单栏 A4 宽 16 cm(=6.30 in)。字号下限 9 pt（图例/注释）/10 pt（刻度）/11 pt（轴标）。
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figs"
MONOGS = Path("/home/cb/data/monogs-ours")
ROGS = Path("/data/RoGS-SLAM")

# ---------- 统一风格 ----------
INK = "#222222"
GREY = "#8A8A8A"
LIGHT = "#DDDDDD"
# 六色定性色板（色盲安全，取自 Okabe-Ito）
C = {
    "blue": "#0072B2", "sky": "#56B4E9", "green": "#009E73",
    "orange": "#E69F00", "vermillion": "#D55E00", "purple": "#CC79A7",
    "black": "#000000", "grey": "#999999",
}
# 三臂固定色：全文、全图一致
ARM = {"BE": C["grey"], "corr": C["blue"], "uncorr": C["vermillion"]}
ARM_LABEL = {"BE": "从头建图", "corr": "修正接管", "uncorr": "未修正接管"}

plt.rcParams.update({
    "font.family": ["Noto Sans CJK JP", "DejaVu Sans"],
    "axes.unicode_minus": False,
    "font.size": 10,
    "axes.labelsize": 11,
    "axes.titlesize": 11,
    "xtick.labelsize": 10,
    "ytick.labelsize": 10,
    "legend.fontsize": 9,
    "axes.linewidth": 0.9,
    "axes.edgecolor": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "figure.dpi": 160,
    "savefig.bbox": "tight",
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
})

W1 = 6.30  # 单栏宽 16 cm


def save(fig, name: str):
    for ext in ("png", "pdf", "svg"):
        fig.savefig(OUT / f"{name}.{ext}", dpi=300 if ext == "png" else None)
    plt.close(fig)
    print("  wrote", name)


def note(ax, s, xy, color=INK, **kw):
    ax.text(*xy, s, color=color, **kw)


# =====================================================================
# B2  三因子析因：8 组合 × 5 序列，ATE
# =====================================================================
def fig_b2_factorial():
    d = json.loads((ROGS / "results/evidence/wpa_factorial_readout.json").read_text())
    seqs = ["mv_no_box", "mv_no_box2", "pt2", "balloon", "pt1"]
    seq_label = {"mv_no_box": "纯物体 1", "mv_no_box2": "纯物体 2", "pt2": "困难人 2",
                 "balloon": "混合运动", "pt1": "困难人 1"}
    # 按开启组件数从少到多排序（K=覆盖 R=可靠性 L=生命周期）
    arms = ["K0R0L0", "K1R0L0", "K0R1L0", "K0R0L1", "K1R1L0", "K1R0L1", "K0R1L1", "K1R1L1"]
    def _lab(a):
        if a == "K0R0L0":
            return "全关"
        if a == "K1R1L1":
            return "全开"
        # MMM 论文的定义：K=关键帧覆盖，R=鲁棒重加权，L=可靠性信号（生命周期为 D，析因中不变动）
        names = ("覆盖", "重加权", "可靠性")
        on = [n for n, c in zip(names, (a[1], a[3], a[5])) if c == "1"]
        return ("仅" + on[0]) if len(on) == 1 else "+".join(on)
    arm_label = {a: _lab(a) for a in arms}
    # 同色系深浅：开启组件越多颜色越深
    shades = ["#D6E4F0", "#A8C6E4", "#7AA6D6", "#4C86C6", "#2E6BAA",
              "#1B4F86", "#123A66", "#0B2646"]

    fig, ax = plt.subplots(figsize=(W1, 3.55))
    x = np.arange(len(seqs))
    w = 0.105
    for i, a in enumerate(arms):
        vals = [d["layers"][s][a]["ate_mean"] for s in seqs]
        errs = [d["layers"][s][a]["ate_sd"] for s in seqs]
        off = (i - (len(arms) - 1) / 2) * w
        ax.bar(x + off, vals, w, yerr=errs, capsize=1.8, color=shades[i],
               edgecolor="#333333", linewidth=0.45, label=arm_label[a],
               error_kw=dict(lw=0.7, ecolor="#555555"))
    ax.set_xticks(x)
    ax.set_xticklabels([seq_label[s] for s in seqs])
    ax.set_xlabel("序列（按动态类型）")
    ax.set_ylabel("ATE RMSE (cm)")
    ax.set_ylim(0, 62)
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.005), frameon=False,
              handlelength=1.0, columnspacing=1.3, fontsize=9,
              title="开启的组件（覆盖 = 关键帧覆盖，重加权 = 鲁棒重加权，可靠性 = 可靠性信号）", title_fontsize=9)
    ax.grid(axis="y", alpha=0.22, lw=0.6)
    ax.set_axisbelow(True)
    save(fig, "c1_fig2_factorial")


# =====================================================================
# C2  率失真曲线：7 序列 × 3 工作点
# =====================================================================
def fig_c2_rd():
    RD = MONOGS / "results/gs_compress/evidence/rd"
    SEQS = ["balloon", "balloon2", "crowd", "crowd2", "crowd3", "person_tracking", "person_tracking2"]
    lab = {"person_tracking": "pt1", "person_tracking2": "pt2"}
    style = {
        "balloon": ("blue", "o"), "balloon2": ("sky", "s"), "crowd": ("vermillion", "^"),
        "crowd2": ("orange", "v"), "crowd3": ("purple", "D"),
        "person_tracking": ("green", "p"), "person_tracking2": ("black", "*"),
    }
    # (seq, arm) -> {rate: ([psnr], [static])}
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

    fig, axes = plt.subplots(1, 2, figsize=(W1, 3.5), gridspec_kw={"wspace": 0.30})
    for seq in SEQS:
        ck, mk = style[seq]
        for arm, ls, mfc in [("baseline", "-", "white"), ("final", "--", C[ck])]:
            if (seq, arm) not in data:
                continue
            pts = data[(seq, arm)]
            rates = sorted(pts)
            axes[0].plot(rates, [np.mean(pts[k][0]) for k in rates], ls, marker=mk, ms=5,
                         color=C[ck], mfc=mfc, mew=0.9, lw=1.3,
                         label=lab.get(seq, seq) if arm == "baseline" else None)
        if (seq, "baseline") in data:
            pts = data[(seq, "baseline")]
            rates = sorted(pts)
            axes[1].plot(rates, [np.mean(pts[k][1]) for k in rates], "-", marker=mk, ms=5,
                         color=C[ck], mfc="white", mew=0.9, lw=1.3, label=lab.get(seq, seq))
    for ax, ylab in [(axes[0], "全图 PSNR (dB)"), (axes[1], "静态区 PSNR (dB)")]:
        ax.set_xlabel("码率 (字节/基元)")
        ax.set_ylabel(ylab)
        ax.grid(alpha=0.22, lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_title("(a) 全图", loc="left", fontsize=11)
    axes[1].set_title("(b) 静态区", loc="left", fontsize=11)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, ncol=7, loc="lower center", bbox_to_anchor=(0.5, -0.16),
               frameon=False, handlelength=1.2, columnspacing=1.2, fontsize=9)
    # 线型说明
    ln = [Line2D([], [], color=INK, ls="-", marker="o", mfc="white", ms=5, lw=1.3),
          Line2D([], [], color=INK, ls="--", marker="o", mfc=INK, ms=5, lw=1.3)]
    axes[1].legend(ln, ["基线臂", "最终臂"], loc="lower right", frameon=False, fontsize=9)
    save(fig, "c2_fig2_rd")


# =====================================================================
# D2  三对会话 × 三臂（ATE 均值，误差线 = 种子极差的一半）
# =====================================================================
PAIRS = [  # (标签, 旋转, BE 均值, corr 均值, 未修正 均值, 各自 spread)
    ("配对 1\n(10.56°)", "10.56", 1.6628, 1.8147, 2.9959, 0.1178, 0.0548, 0.2012),
    ("配对 2\n(38.19°)", "38.19", 2.6234, 2.5978, 3.9460, 0.9056, 0.9201, 0.1969),
    ("配对 3\n(44.05°)", "44.05", 1.7046, 1.8158, 3.2806, 0.0, 0.0100, 0.0),
]


def fig_d2_necessity():
    fig, ax = plt.subplots(figsize=(W1 * 0.78, 3.5))
    x = np.arange(len(PAIRS))
    w = 0.26
    series = [("BE", 2, 5), ("corr", 3, 6), ("uncorr", 4, 7)]
    for i, (arm, vi, si) in enumerate(series):
        vals = [p[vi] for p in PAIRS]
        errs = [p[si] / 2 for p in PAIRS]
        ax.bar(x + (i - 1) * w, vals, w, yerr=errs, capsize=3.5, color=ARM[arm],
               edgecolor="#333333", linewidth=0.6, label=ARM_LABEL[arm],
               error_kw=dict(lw=0.9, ecolor="#444444"))
        for xi, v in zip(x + (i - 1) * w, vals):
            ax.text(xi, v + 0.10, f"{v:.2f}", ha="center", va="bottom", fontsize=9, color=INK)
    ax.set_xticks(x)
    ax.set_xticklabels([p[0] for p in PAIRS])
    ax.set_xlabel("测试会话配对（括号内为所需旋转）", labelpad=8)
    ax.set_ylabel("ATE (cm)")
    ax.set_ylim(0, 5.0)
    ax.legend(loc="upper left", frameon=False, ncol=1, fontsize=9)
    ax.grid(axis="y", alpha=0.22, lw=0.6)
    ax.set_axisbelow(True)
    # 误差线含义写在图外，避免压住柱体
    fig.text(0.5, -0.15, "误差线为种子极差的一半；配对 3 的自建臂与未修正臂各只有 1 个种子，不画误差线",
             ha="center", va="top", fontsize=9, color="#555555")
    save(fig, "c3_fig2_necessity")


# =====================================================================
# D3  逐帧 APE 差：全程 50 帧滑动平均 + 前 50 帧原始
# =====================================================================
def fig_d3_transient():
    ev = MONOGS / "research/r3_takeover/evidence_data/coord_design_audit_2026-12-06"
    d = json.loads((ev / "c3_transient_offset_2026-12-11.json").read_text())
    sh = d["pair_shapes"]

    def curve(key):
        v = np.asarray(sh[key]["curve"], dtype=float)
        return v

    fig, (ax, ins) = plt.subplots(1, 2, figsize=(W1, 3.2),
                                  gridspec_kw={"width_ratios": [1.55, 1], "wspace": 0.26})
    for key, label, col, ls in [("pair1", "配对 1（10.56°，n=3）", C["blue"], "-"),
                                ("C3", "配对 3（44.05°，n=2）", C["vermillion"], "--")]:
        if key not in sh:
            continue
        cur = curve(key)
        k = 50
        sm = np.convolve(cur, np.ones(k) / k, mode="valid")
        ax.plot(np.arange(len(sm)) + k // 2, sm, lw=1.6, color=col, ls=ls, label=label)
        ins.plot(np.arange(min(50, len(cur))), cur[:50], lw=1.4, color=col, ls=ls)
    ax.axhline(0, color="#777777", lw=0.9)
    ins.axhline(0, color="#777777", lw=0.9)
    ax.set_xlabel("帧")
    ax.set_ylabel("逐帧 APE 差 (cm)")
    ax.set_title("(a) 全程，50 帧滑动平均", loc="left", fontsize=11)
    ax.grid(alpha=0.22, lw=0.6)
    ins.set_xlabel("帧")
    ins.set_ylabel("逐帧 APE 差 (cm)")
    ins.set_title("(b) 前 50 帧，原始曲线", loc="left", fontsize=11)
    ins.grid(alpha=0.22, lw=0.6)
    h_, l_ = ax.get_legend_handles_labels()
    fig.legend(h_, l_, loc="lower center", bbox_to_anchor=(0.5, -0.13), ncol=2,
               frameon=False, fontsize=9)
    ax.set_axisbelow(True)
    ins.set_axisbelow(True)
    save(fig, "c3_fig3_transient")


# =====================================================================
# D4  谱系构成 + 后代与原生对比
# =====================================================================
def fig_d4_lineage():
    ev = MONOGS / "research/r3_takeover/evidence_data/coord_design_audit_2026-12-06"
    runs = [("配对 1\n(10.56°)", json.loads((ev / "b5_provenance_analysis.json").read_text()))]
    for s in (0, 1):
        runs.append((f"配对 3 s{s}\n(44.05°)",
                     json.loads((ev / f"c3_bx_seed{s}_provenance.json").read_text())))

    def shares(d):
        # 以终图为分母（源字段 frac_of_final）；载入谱系 = 本体存活 + 克隆/分裂后代
        cc = d["class_counts"]
        root = cc["LOADED-root"]["frac_of_final"] * 100
        lin = root + cc["LOADED-desc"]["frac_of_final"] * 100
        return root, lin

    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(W1, 3.0),
                                  gridspec_kw={"width_ratios": [1.35, 1], "wspace": 0.32})
    x = np.arange(len(runs))
    roots = [shares(d)[0] for _, d in runs]
    lin = [shares(d)[1] for _, d in runs]
    ax.bar(x, lin, 0.55, color=C["blue"], edgecolor="#333333", lw=0.6, label="载入谱系（根与后代）")
    ax.bar(x, roots, 0.55, color=C["vermillion"], edgecolor="#333333", lw=0.6, label="仍以根存活")
    for xi, (r, l) in enumerate(zip(roots, lin)):
        ax.text(xi, l - 2.4, f"{l:.1f}%", ha="center", va="top", fontsize=10, color="white")
        ax.text(xi, r + 1.4, f"{r:.2f}%", ha="center", va="bottom", fontsize=9, color="#7A2E00")
    ax.set_xticks(x)
    ax.set_xticklabels([t.split("\n")[0] for t, _ in runs])
    ax.set_ylabel("占终地图的百分比 (%)")
    ax.set_ylim(0, 56)
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), frameon=False, fontsize=9, ncol=2)
    ax.grid(axis="y", alpha=0.22, lw=0.6)
    ax.set_axisbelow(True)
    ax.set_title("(a) 终地图的谱系构成", loc="left", fontsize=11, pad=30)

    # (b) 载入后代与原生基元的不透明度中位数
    keys = [("LOADED-desc", "载入后代", C["grey"]), ("NATIVE", "原生基元", C["sky"])]
    y = np.arange(len(runs))
    h = 0.34
    for i, (k, lab, col) in enumerate(keys):
        vals = [d["class_counts"][k]["opacity_logit"]["p50"] for _, d in runs]
        ax2.barh(y + (0.5 - i) * h, vals, h, color=col, edgecolor="#333333", lw=0.6, label=lab)
        for yi, v in zip(y + (0.5 - i) * h, vals):
            ax2.text(v + 0.08, yi, f"{v:.2f}", va="center", fontsize=9)
    ax2.set_yticks(y)
    ax2.set_yticklabels([t.split("\n")[0] for t, _ in runs], fontsize=9)
    ax2.yaxis.set_label_position("right")
    ax2.spines["left"].set_visible(False)
    ax2.tick_params(axis="y", length=0)
    ax2.set_xlabel("不透明度（logit）中位数")
    ax2.set_xlim(0, 7.2)
    ax2.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), frameon=False, fontsize=9, ncol=2)
    ax2.grid(axis="x", alpha=0.22, lw=0.6)
    ax2.set_axisbelow(True)
    ax2.set_title("(b) 后代与原生基元对比", loc="left", fontsize=11, pad=30)
    save(fig, "c3_fig3_lineage")


EMBED = OUT.parent / "figs_embed"   # 供 docx 单元格内嵌的宽扁版


def _save_embed(fig, name):
    EMBED.mkdir(exist_ok=True)
    fig.savefig(EMBED / f"{name}.png", dpi=330)
    plt.close(fig)
    print("  embed", name)


def embed_b2():
    """宽扁版：只保留三组代表（全关 / 覆盖+可靠性 / 全开），画幅 2.9:1"""
    d = json.loads((ROGS / "results/evidence/wpa_factorial_readout.json").read_text())
    seqs = ["mv_no_box", "mv_no_box2", "pt2", "balloon", "pt1"]
    lab = {"mv_no_box": "纯物体 1", "mv_no_box2": "纯物体 2", "pt2": "困难人 2",
           "balloon": "混合运动", "pt1": "困难人 1"}
    arms = [("K0R0L0", "全关", "#C9D8E8"), ("K0R1L1", "覆盖+可靠性", "#6E97C6"),
            ("K1R1L1", "全开", "#1F4E79")]
    fig, ax = plt.subplots(figsize=(7.2, 2.5))
    x = np.arange(len(seqs)); w = 0.26
    for i, (a, nm, col) in enumerate(arms):
        v = [d["layers"][s][a]["ate_mean"] for s in seqs]
        e = [d["layers"][s][a]["ate_sd"] for s in seqs]
        ax.bar(x + (i - 1) * w, v, w, yerr=e, capsize=2, color=col, edgecolor="#333",
               lw=0.5, label=nm, error_kw=dict(lw=0.7, ecolor="#555"))
    ax.set_xticks(x); ax.set_xticklabels([lab[s] for s in seqs], fontsize=8.5)
    ax.set_ylabel("ATE (cm)", fontsize=9); ax.tick_params(labelsize=8.5)
    ax.set_ylim(0, 62); ax.legend(ncol=3, loc="upper left", frameon=False, fontsize=8.2,
                                  handlelength=1.0, columnspacing=1.0)
    ax.grid(axis="y", alpha=0.22, lw=0.5); ax.set_axisbelow(True)
    _save_embed(fig, "c1_fig2_factorial")


def embed_c2():
    """宽扁版率失真：只画全图 PSNR，7 条曲线"""
    RD = MONOGS / "results/gs_compress/evidence/rd"
    SEQS = ["balloon", "balloon2", "crowd", "crowd2", "crowd3", "person_tracking", "person_tracking2"]
    lab = {"person_tracking": "pt1", "person_tracking2": "pt2"}
    style = {"balloon": ("blue", "o"), "balloon2": ("sky", "s"), "crowd": ("vermillion", "^"),
             "crowd2": ("orange", "v"), "crowd3": ("purple", "D"),
             "person_tracking": ("green", "p"), "person_tracking2": ("black", "*")}
    data = defaultdict(lambda: defaultdict(list))
    for f in sorted(RD.glob("L2_*_rd_table.json")):
        dd = json.loads(f.read_text())
        m = re.match(r"L2_(.+?)_(baseline|final)_s(\d)", dd["tag"])
        if not m or m.group(2) != "baseline":
            continue
        for r in dd["rows"]:
            if r.get("kind") == "baseline" or not r.get("render"):
                continue
            data[m.group(1)][round(r["rate_bytes_per_prim"], 2)].append(r["render"]["mean_psnr"])
    fig, ax = plt.subplots(figsize=(7.2, 2.45))
    for sq in SEQS:
        if sq not in data:
            continue
        ck, mk = style[sq]
        ks = sorted(data[sq])
        ax.plot(ks, [np.mean(data[sq][k]) for k in ks], "-", marker=mk, ms=4,
                color=C[ck], mfc="white", mew=0.8, lw=1.2, label=lab.get(sq, sq))
    ax.set_xlabel("码率 (字节/基元)", fontsize=9); ax.set_ylabel("全图 PSNR (dB)", fontsize=9)
    ax.tick_params(labelsize=8.5)
    ax.legend(ncol=7, loc="lower center", bbox_to_anchor=(0.5, 1.0), frameon=False,
              fontsize=8.2, handlelength=1.1, columnspacing=0.9)
    ax.grid(alpha=0.22, lw=0.5); ax.set_axisbelow(True)
    _save_embed(fig, "c2_fig2_rd")


def embed_d2():
    """宽扁版三对会话三臂"""
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    x = np.arange(len(PAIRS)); w = 0.26
    for i, (arm, vi, si) in enumerate([("BE", 2, 5), ("corr", 3, 6), ("uncorr", 4, 7)]):
        v = [p[vi] for p in PAIRS]; e = [p[si] / 2 for p in PAIRS]
        ax.bar(x + (i - 1) * w, v, w, yerr=e, capsize=2.5, color=ARM[arm], edgecolor="#333",
               lw=0.55, label=ARM_LABEL[arm], error_kw=dict(lw=0.8, ecolor="#444"))
        for xi, vv in zip(x + (i - 1) * w, v):
            ax.text(xi, vv + 0.09, f"{vv:.2f}", ha="center", va="bottom", fontsize=7.8)
    ax.set_xticks(x); ax.set_xticklabels([p[0].replace("\n", " ") for p in PAIRS], fontsize=8.5)
    ax.set_ylabel("ATE (cm)", fontsize=9); ax.set_ylim(0, 4.9); ax.tick_params(labelsize=8.5)
    ax.legend(loc="upper left", frameon=False, fontsize=8.2)
    ax.grid(axis="y", alpha=0.22, lw=0.5); ax.set_axisbelow(True)
    _save_embed(fig, "c3_fig2_necessity")


def embed_d4():
    """宽扁版谱系构成"""
    ev = MONOGS / "research/r3_takeover/evidence_data/coord_design_audit_2026-12-06"
    runs = [("配对 1", json.loads((ev / "b5_provenance_analysis.json").read_text()))]
    for t in (0, 1):
        runs.append((f"配对 3 s{t}", json.loads((ev / f"c3_bx_seed{t}_provenance.json").read_text())))
    def sh(d):
        cc = d["class_counts"]
        root = cc["LOADED-root"]["frac_of_final"] * 100
        return root, root + cc["LOADED-desc"]["frac_of_final"] * 100
    fig, ax = plt.subplots(figsize=(6.4, 2.5))
    x = np.arange(len(runs))
    roots = [sh(d)[0] for _, d in runs]; lin = [sh(d)[1] for _, d in runs]
    ax.bar(x, lin, 0.5, color=C["blue"], edgecolor="#333", lw=0.5, label="载入谱系（根与后代）")
    ax.bar(x, roots, 0.5, color=C["vermillion"], edgecolor="#333", lw=0.5, label="仍以根存活")
    for xi, (r, l) in enumerate(zip(roots, lin)):
        ax.text(xi, l - 2.0, f"{l:.1f}%", ha="center", va="top", fontsize=8.6, color="white")
        ax.text(xi, r + 1.0, f"{r:.2f}%", ha="center", va="bottom", fontsize=8.0, color="#7A2E00")
    ax.set_xticks(x); ax.set_xticklabels([t for t, _ in runs], fontsize=8.5)
    ax.set_ylabel("占终地图 (%)", fontsize=9); ax.set_ylim(0, 56); ax.tick_params(labelsize=8.5)
    ax.legend(loc="upper left", frameon=False, fontsize=8.2, ncol=2, handlelength=1.0)
    ax.grid(axis="y", alpha=0.22, lw=0.5); ax.set_axisbelow(True)
    _save_embed(fig, "c3_fig3_lineage")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    which = sys.argv[1:] or ["b2", "c2", "d2", "d3", "d4"]
    for w in which:
        {"b2": fig_b2_factorial, "c2": fig_c2_rd, "d2": fig_d2_necessity,
         "d3": fig_d3_transient, "d4": fig_d4_lineage,
         "eb2": embed_b2, "ec2": embed_c2, "ed2": embed_d2, "ed4": embed_d4}[w]()
