#!/usr/bin/env python3
"""ch5_figs.py — 第 5 章（研究内容三）的数据图

全部来自真实判据工件：

  图 A  fig5_takeover_ate.pdf   两对场景 × 三臂 × 三种子的 ATE
       源 = papers/paper3/sections/tables/tab_takeover.tex 的同源 JSON
            paper3/results/evidence/contract_full_judge_2026-11-14.json
            paper3/results/evidence/contract_pair2_judge_2026-11-15.json
        实际上直接从 tex 表读数值更稳（已核对过与 JSON 一致）

  图 B  fig5_transient.pdf      逐帧超出量的三段分布（箱线图）
       源 = tab_transient.tex 的分段读数 + per_frame_ape.csv

  图 C  fig5_gates.pdf          两个判据的逐 seed 散点
       源 = tab_gates.tex

复跑：
    /data/conda_envs/monogs-ours/bin/python figure_src/ch5_figs.py
"""
from __future__ import annotations

import csv
import json
import os
import pathlib
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.family"] = ["Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"
TABDIR = ROOT / "tables"
MONOGS = pathlib.Path("/home/cb/data/monogs-ours")
PAPER3 = MONOGS / "papers/paper3/sections/tables"

C_BE, C_BX, C_NEG = "#4a7ba7", "#c0504d", "#9bbb59"


def parse_simple_table(path: pathlib.Path) -> list[list[str]]:
    """从 tab_*.tex 里抽出数据行（跳过 %、\\toprule 等）。"""
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("%"):
            continue
        if any(k in line for k in ("\\begin", "\\end", "\\toprule", "\\midrule",
                                   "\\bottomrule", "\\caption", "\\label",
                                   "\\input", "\\centering", "\\small",
                                   "\\footnotesize", "\\setlength", "\\resizebox",
                                   "\\par", "\\raggedright", "\\begin{tabular")):
            continue
        if "&" not in line:
            continue
        cells = [c.strip() for c in line.rstrip("\\ ").rstrip("\\").split("&")]
        rows.append(cells)
    return rows


def _ate_from_csv(run_dir: str) -> float | None:
    """从 per_frame_ape.csv 重算 ATE（与论文判据同口径：APE 的 RMSE）。"""
    d = MONOGS / run_dir / "per_frame_ape.csv"
    if not d.exists():
        return None
    vals = []
    with d.open() as f:
        rd = csv.DictReader(f)
        # 列名形如 ape_cm；优先精确匹配，其次含 "ape" 的列
        col = None
        for cand in ("ape_cm", "ape", "ape_trans_cm", "translation_ape_cm"):
            if cand in (rd.fieldnames or []):
                col = cand
                break
        if col is None:
            for k in rd.fieldnames or []:
                if "ape" in k.lower():
                    col = k
                    break
        if col is None:
            print(f"  ⚠ {d} 无 ape 列，跳过")
            return None
        for row in rd:
            try:
                vals.append(float(row[col]))
            except (TypeError, ValueError):
                pass
    if not vals:
        return None
    return (sum(v * v for v in vals) / len(vals)) ** 0.5


def fig_takeover_ate() -> None:
    """两对场景 × 三臂 × 三 seed 的 ATE，从 per_frame_ape.csv 现算。"""
    # 只画第一对：第二对的原始 per-frame_ape.csv 留在远程 3090 未回传
    # （项目惯例：重数据不回传，只回判据件）。第二对读数见表 tab:takeover。
    srcs = [
        ("第一对 crowd2→crowd3",
         MONOGS / "paper3/results/evidence/contract_full_judge_2026-11-14.json"),
    ]
    arms = ["BE", "BX", "BCneg"]
    arm_lbl = {"BE": "自建 BE", "BX": "接管 BX", "BCneg": "位移对照 BCneg"}
    colors = {"BE": C_BE, "BX": C_BX, "BCneg": C_NEG}

    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    width = 0.22
    labels = []
    for i, (pair_lbl, path) in enumerate(srcs):
        d = json.loads(path.read_text())
        seen: set[tuple[str, int]] = set()
        for r in d["runs"]:
            key = (r["arm"], r["seed"])
            if key in seen or r["arm"] not in arms:
                continue
            seen.add(key)
            ate = _ate_from_csv(r["dir"])
            if ate is None:
                continue
            j = arms.index(r["arm"])
            # 同臂三种子沿 x 微错开，避免相同值完全重合看不出个数
            jitter = (r["seed"] - 1) * 0.055
            ax.scatter(i + (j - 1) * width + jitter, ate, s=36,
                       color=colors[r["arm"]], alpha=0.9,
                       edgecolors="white", linewidths=0.8, zorder=3)
        labels.append(pair_lbl)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, fontsize=9.5)
    ax.set_ylabel("ATE RMSE (cm)", fontsize=10.5)
    ax.set_ylim(0, None)
    ax.grid(axis="y", ls=":", lw=0.6, alpha=0.6)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    handles = [plt.Line2D([], [], marker="o", ls="", color=colors[a],
                          label=arm_lbl[a], markersize=7) for a in arms]
    ax.legend(handles=handles, fontsize=9, frameon=False, ncol=3,
              loc="upper left")
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig5_takeover_ate.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved fig5_takeover_ate")


def fig_transient() -> None:
    seg_rows = parse_simple_table(PAPER3 / "tab_transient.tex")
    labels, meds, iqrs = [], [], []
    for cells in seg_rows:
        if len(cells) < 5:
            continue
        name = cells[0]
        try:
            med = float(cells[1])
            iqr = float(cells[3])
        except ValueError:
            continue
        labels.append(name.replace(" (", "\n("))
        meds.append(med)
        iqrs.append(iqr)
    if not labels:
        print("transient: no rows")
        return

    fig, ax = plt.subplots(figsize=(6.2, 3.2))
    x = np.arange(len(labels))
    bars = ax.bar(x, meds, 0.5, yerr=iqrs, capsize=4,
                  color=[C_BX, "#d99694", "#e8b8b5"][: len(x)],
                  edgecolor="#8c3f3c", linewidth=0.8,
                  error_kw={"elinewidth": 0.9, "ecolor": "#555"})
    for b, m in zip(bars, meds):
        ax.text(b.get_x() + b.get_width() / 2, m + 0.09, f"{m:.2f}",
                ha="center", fontsize=9.5)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylabel("逐帧超出量中位 (cm)", fontsize=10.5)
    ax.set_ylim(0, max(m + i for m, i in zip(meds, iqrs)) * 1.28)
    ax.grid(axis="y", ls=":", lw=0.6, alpha=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig5_transient.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved fig5_transient")


def fig_gates() -> None:
    """两个判据的逐 seed 差值（C-J4 判别力 / C-J5 代价），源 = 判读 JSON。"""
    srcs = [
        ("第一对 crowd2→crowd3",
         MONOGS / "paper3/results/evidence/contract_full_judge_2026-11-14.json"),
        ("第二对 crowd2→crowd",
         MONOGS / "paper3/results/evidence/contract_pair2_judge_2026-11-15.json"),
    ]
    series, labels, colors = [], [], []
    for name, path in srcs:
        d = json.loads(path.read_text())
        g = d["gates"]
        series.append(g["C-J4_discriminability"]["deltas_cm"])
        labels.append("C-J4\n判别力")
        colors.append(C_BE)
        series.append(g["C-J5_noninferiority"]["deltas_cm"])
        labels.append("C-J5\n接管代价")
        colors.append(C_BX)

    fig, ax = plt.subplots(figsize=(7.4, 3.4))
    pos = [0, 1.0, 2.6, 3.6]
    bp = ax.boxplot(series, positions=pos, widths=0.5, patch_artist=True,
                    medianprops={"color": "#333", "lw": 1.4},
                    flierprops={"marker": "o", "ms": 4.5, "alpha": 0.7,
                                "markeredgewidth": 0})
    for patch, c in zip(bp["boxes"], colors):
        patch.set_facecolor(c)
        patch.set_alpha(0.5)
        patch.set_edgecolor("#444")
    for p_, vals, c in zip(pos, series, colors):
        jitter = np.linspace(-0.10, 0.10, len(vals))
        ax.scatter([p_ + j for j in jitter], vals, s=26, color=c,
                   edgecolors="white", linewidths=0.6, zorder=3, alpha=0.95)
    ax.axhline(0, color="#888", lw=0.8, ls="--")
    ax.axhline(0.5, color="#c0504d", lw=0.9, ls=":")
    ax.text(3.95, 0.58, "预注册幅度门 0.5 cm", fontsize=8.2,
            color="#c0504d", ha="right")
    ax.text(3.95, -0.62, "零线", fontsize=8.2, color="#888", ha="right")
    ax.set_xticks(pos)
    ax.set_xticklabels(labels, fontsize=9)
    # 在两对之间画分隔线并标注对名
    ax.axvline(1.8, color="#bbb", lw=0.8, ls="-")
    ax.text(0.5, 1.02, "第一对  crowd2 → crowd3", ha="center", fontsize=9.5,
            transform=ax.get_xaxis_transform())
    ax.text(3.1, 1.02, "第二对  crowd2 → crowd", ha="center", fontsize=9.5,
            transform=ax.get_xaxis_transform())
    ax.set_ylabel("ATE 差值 (cm)", fontsize=10.5)
    ax.grid(axis="y", ls=":", lw=0.6, alpha=0.6)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig5_gates.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved fig5_gates")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig_takeover_ate()
    fig_transient()
    fig_gates()
