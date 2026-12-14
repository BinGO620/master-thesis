#!/usr/bin/env python3
"""生成只给 PPT 用的图。数字取自报告读数，不另造。

报告里内容一的主结果是表 B1，PPT 需要一张能把“两个数量级”直接看出来的对比图。
"""
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
import matplotlib.font_manager as fm

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figs"
MONOGS = Path("/home/cb/data/monogs-ours")

# 直接登记字体文件：conda 环境的 matplotlib 缓存里没有 Noto CJK 的家族名
for cand in ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
             "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"):
    if Path(cand).exists():
        fm.fontManager.addfont(cand)
CJK = "Noto Sans CJK SC"
if CJK not in {f.name for f in fm.fontManager.ttflist}:
    CJK = next((f.name for f in fm.fontManager.ttflist if "CJK" in f.name), "DejaVu Sans")

INK = "#222222"
GREY = "#9AA0A6"
BASE = "#C2C8D0"
BLUE = "#1F4E79"

rcParams.update({
    "font.family": [CJK, "DejaVu Sans"],
    "font.size": 10,
    "axes.edgecolor": "#CDD3DA",
    "axes.linewidth": 0.8,
    "text.color": INK,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK,
    "svg.fonttype": "none",
    "pdf.fonttype": 42,
})

# 表 B1：四个 BONN 场景，本文（组合臂）与未修改基线（MonoGS），ATE RMSE，cm
DATA = [
    ("人群 1", 2.3, 86.5),
    ("人群 2", 2.2, 147.5),
    ("纯物体", 2.7, 15.3),
    ("纯人（最难）", 10.4, 43.8),
]


def c1_main():
    fig, ax = plt.subplots(figsize=(6.5, 3.45))
    ys = list(range(len(DATA)))[::-1]
    h = 0.33
    for y, (name, ours, base) in zip(ys, DATA):
        ax.barh(y + h / 2 + 0.02, base, height=h, color=BASE, edgecolor="none", zorder=3)
        ax.barh(y - h / 2 - 0.02, ours, height=h, color=BLUE, edgecolor="none", zorder=3)
        ax.text(base * 1.09, y + h / 2 + 0.02, f"{base:.1f}", va="center", ha="left",
                fontsize=9.6, color="#6B7178")
        ax.text(ours * 1.09, y - h / 2 - 0.02, f"{ours:.1f}", va="center", ha="left",
                fontsize=9.6, color=BLUE, fontweight="bold")

    ax.set_xscale("log")
    ax.set_xlim(1.3, 430)
    ax.set_yticks(ys)
    ax.set_yticklabels([d[0] for d in DATA], fontsize=10.5)
    ax.set_xlabel("ATE RMSE（cm，对数轴）", fontsize=10, labelpad=6)
    ax.set_xticks([1, 10, 100])
    ax.set_xticklabels(["1", "10", "100"])
    ax.grid(axis="x", color="#E8EBEF", lw=0.8, zorder=0)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.tick_params(axis="x", length=3)

    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BASE, label="未修改基线（MonoGS）"),
                       Patch(color=BLUE, label="本文（组合臂）")],
              loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=2,
              frameon=False, fontsize=9.8, handlelength=1.1, columnspacing=1.8,
              handletextpad=0.5)

    fig.tight_layout(pad=0.35)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"ppt_c1_main.{ext}", dpi=300 if ext == "png" else None,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  wrote ppt_c1_main")


# =====================================================================
# PPT 专用放大版图（只给 PPT 用，不动报告 figs/ 的标准件）
# =====================================================================
def ppt_figures():
    """为第 11/16/20 页生成轴标、图例、关键标注更大的 PPT 专用图。"""
    import re as _re
    from collections import defaultdict
    import numpy as np

    INK2 = "#222222"
    ORANGE2 = "#E8933A"

    rcParams.update({
        "font.family": [CJK, "DejaVu Sans"],
        "font.size": 11,
        "axes.labelsize": 11.5,
        "xtick.labelsize": 10.5,
        "ytick.labelsize": 10.5,
        "legend.fontsize": 10,
        "axes.linewidth": 1.0,
        "axes.edgecolor": INK2,
        "axes.labelcolor": INK2,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "text.color": INK2,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
    })

    # ---- 第 11 页：权重曲线（横轴为归一化动态分数 d/τ） ----
    fig, ax = plt.subplots(figsize=(5.44, 2.72))
    fig.subplots_adjust(left=0.145, right=0.985, top=0.985, bottom=0.255)
    x = np.linspace(0, 4, 600)
    w0 = 0.10
    w = np.maximum(1 / (1 + x ** 2), w0)
    mask = np.where(x < 1.0, 1.0, 0.0)
    ax.step(x, mask, where="post", color="#8C8C8C", lw=1.8, ls=(0, (4, 2)), zorder=3,
            label="二值掩码：过阈值即归零")
    ax.plot(x, w, color=ORANGE2, lw=2.4, zorder=4,
            label="连续降权：下界 0.10")
    ax.axhline(w0, color=ORANGE2, lw=0.9, ls=(0, (1, 3)), alpha=0.7, zorder=1)
    ax.axvline(1.0, color="#CCCCCC", lw=0.9, zorder=1)
    ax.plot([1.0], [0.5], "o", ms=5.5, color=ORANGE2, zorder=5)
    ax.annotate("$d/\\tau=1$ 时 $w=0.5$", xy=(1.05, 0.5), xytext=(1.32, 0.64),
                fontsize=10.5, color=INK2,
                arrowprops={"arrowstyle": "-", "lw": 0.8, "color": "#777777"})
    ax.annotate("地板 0.10", xy=(2.95, w0), xytext=(2.22, 0.31),
                fontsize=10.5, color="#8A4B1E",
                arrowprops={"arrowstyle": "-", "lw": 0.8, "color": ORANGE2})
    ax.set_xlim(0, 4); ax.set_ylim(-0.03, 1.14)
    ax.set_xlabel("归一化动态分数 $d/\\tau$（$d=1-s$）", labelpad=4)
    ax.set_ylabel("跟踪权重 $w$", labelpad=3)
    ax.set_xticks([0, 1, 2, 3, 4]); ax.set_yticks([0, 0.10, 0.5, 1.0])
    ax.set_yticklabels(["0", "0.10", "0.5", "1.0"])
    ax.grid(alpha=0.18, lw=0.6); ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=9.6, loc="upper right", handlelength=1.6,
              borderaxespad=0.1, labelspacing=0.25)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"ppt_c1_weight.{ext}", dpi=300 if ext == "png" else None,
                    facecolor="white")
    plt.close(fig)
    print("  wrote ppt_c1_weight")

    # ---- 第 16 页：率失真曲线（全图 PSNR，放大轴标/图例） ----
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
        m = _re.match(r"L2_(.+)_(baseline|final)_s(\d+)", dd["tag"])
        if not m:
            continue
        seq, arm = m.group(1), m.group(2)
        for r in dd["rows"]:
            if r.get("kind") == "baseline" or not r.get("render"):
                continue
            k = round(r["rate_bytes_per_prim"], 2)
            data[(seq, arm)][k][0].append(r["render"]["mean_psnr"])
            data[(seq, arm)][k][1].append(r["render"]["mean_static_psnr"])
    fig, ax = plt.subplots(figsize=(7.05, 3.05))
    fig.subplots_adjust(left=0.105, right=0.985, top=0.77, bottom=0.20)
    for seq in SEQS:
        ck, mk = style[seq]
        if (seq, "baseline") not in data:
            continue
        pts = data[(seq, "baseline")]
        rates = sorted(pts)
        ax.plot(rates, [np.mean(pts[k][0]) for k in rates], "-", marker=mk, ms=4.0,
                color=C[ck], mfc="white", mew=0.9, lw=1.3, label=lab.get(seq, seq))
        if (seq, "final") in data:
            pts2 = data[(seq, "final")]
            rates2 = sorted(pts2)
            ax.plot(rates2, [np.mean(pts2[k][0]) for k in rates2], "--", marker=mk, ms=4.0,
                    color=C[ck], mfc=C[ck], mew=0.7, lw=1.2)
    ax.set_xlabel("码率（字节/基元）", labelpad=3)
    ax.set_ylabel("全图 PSNR（dB）", labelpad=3)
    ax.grid(alpha=0.22, lw=0.6); ax.set_axisbelow(True)
    ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.005),
              frameon=False, fontsize=9.6, handlelength=1.1, columnspacing=0.9,
              labelspacing=0.25)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"ppt_c2_rd.{ext}", dpi=300 if ext == "png" else None,
                    facecolor="white")
    plt.close(fig)
    print("  wrote ppt_c2_rd")

    # ---- 第 20 页：三对会话三臂（数值与 final_figs.PAIRS 一致） ----
    PAIRS = [
        ("配对 1\n(10.56°)", 1.6628, 1.8147, 2.9959, 0.1178, 0.0548, 0.2012),
        ("配对 2\n(38.19°)", 2.6234, 2.5978, 3.9460, 0.9056, 0.9201, 0.1969),
        ("配对 3\n(44.05°)", 1.7046, 1.8158, 3.2806, 0.0, 0.0100, 0.0),
    ]
    ARM = {"BE": "#8A8A8A", "corr": "#0072B2", "uncorr": "#D55E00"}
    ARM_LABEL = {"BE": "从头建图", "corr": "修正接管", "uncorr": "未修正接管"}
    fig, ax = plt.subplots(figsize=(5.25, 3.05))
    fig.subplots_adjust(left=0.125, right=0.985, top=0.985, bottom=0.235)
    x = np.arange(len(PAIRS)); w = 0.26
    for i, (arm, vi, si) in enumerate([("BE", 1, 4), ("corr", 2, 5), ("uncorr", 3, 6)]):
        vals = [p[vi] for p in PAIRS]; errs = [p[si] / 2 for p in PAIRS]
        ax.bar(x + (i - 1) * w, vals, w, yerr=errs, capsize=2.5, color=ARM[arm],
               edgecolor="#333333", linewidth=0.45, label=ARM_LABEL[arm],
               error_kw=dict(lw=0.8, ecolor="#444444"))
        for xi, v in zip(x + (i - 1) * w, vals):
            ax.text(xi, v + 0.08, f"{v:.2f}", ha="center", va="bottom", fontsize=9.2, color=INK2)
    ax.set_xticks(x); ax.set_xticklabels([p[0] for p in PAIRS], fontsize=10)
    ax.set_xlabel("测试会话配对（括号为所需旋转）", labelpad=3)
    ax.set_ylabel("ATE（cm）", labelpad=3); ax.set_ylim(0, 5.3)
    ax.legend(loc="upper left", frameon=False, fontsize=9.6)
    ax.grid(axis="y", alpha=0.22, lw=0.6); ax.set_axisbelow(True)
    for ext in ("png", "pdf"):
        fig.savefig(OUT / f"ppt_c3_necessity.{ext}", dpi=300 if ext == "png" else None,
                    facecolor="white")
    plt.close(fig)
    print("  wrote ppt_c3_necessity")


if __name__ == "__main__":
    c1_main()
    ppt_figures()
