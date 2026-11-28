#!/usr/bin/env python3
"""ch4_figs.py — 第 4 章（研究内容二）的数据图

全部来自真实工件：

  图 A  fig4_anatomy.pdf       地图解剖：各向同性比例、四元数偏离、记账字段
       源 = results/gs_compress/evidence/anatomy_census.json
       逐序列测得的 14 张动态地图的统计，按面板分组

  图 B  fig4_tum_static.pdf    TUM 静态序列上 10 方法的 ATE
       源 = resources/baselines/baselines_result/*/tracking_raw.csv
       用来展示「静态场景下各方法都收敛到 1-3 厘米」这件事，
       与第 3 章的动态序列图形成对照

  图 C  fig4_bytes.pdf         基元的字节构成
       源 = anatomy_census.json 的字段 + 论文二的 80 字节口径
       画成堆叠条形：哪些字节被光栅化器读取，哪些是记账

复跑：
    /data/conda_envs/monogs-ours/bin/python figure_src/ch4_figs.py
"""
from __future__ import annotations

import csv
import json
import os
import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.family"] = ["Noto Sans CJK JP", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "figures"
MONOGS = pathlib.Path("/home/cb/data/monogs-ours")
CENSUS = MONOGS / "results/gs_compress/evidence/anatomy_census.json"
BASE = MONOGS / "resources/baselines/baselines_result"

C_DYN, C_STA, C_BOOK = "#c0504d", "#4a7ba7", "#bfbfbf"


def fig_anatomy() -> None:
    """各向同性比例：本文栈、held-out、DynaGSLAM 三组对比。"""
    rows = json.loads(CENSUS.read_text())
    groups: dict[str, list] = {}
    for r in rows:
        groups.setdefault(r.get("panel", "other"), []).append(r)

    # 每组的基元占比按序列取均值（同序列多臂时平均），再画组内分布
    series = []
    for panel, label in [("ours_dynamic", "本文栈\n动态序列"),
                         ("ours_heldout", "held-out\n序列"),
                         ("dynagslam", "DynaGSLAM\n对照")]:
        vals: dict[str, list[float]] = {}
        for r in groups.get(panel, []):
            vals.setdefault(r["seq"], []).append(r["iso_frac"] * 100)
        for seq, v in vals.items():
            series.append({"panel": label, "seq": seq, "iso": sum(v) / len(v),
                           "rot": sum(x["rot_dev_frac"] for x in groups[panel]
                                      if x["seq"] == seq) / len(
                                          [x for x in groups[panel] if x["seq"] == seq]) * 100})

    panels = ["本文栈\n动态序列", "held-out\n序列", "DynaGSLAM\n对照"]
    data, rot_data, labels = [], [], []
    for pn in panels:
        vals = [s["iso"] for s in series if s["panel"] == pn]
        rv = [s["rot"] for s in series if s["panel"] == pn]
        if vals:
            data.append(vals)
            rot_data.append(rv)
            labels.append(f"{pn}\n({len(vals)} 序列)")
    print("  anatomy 各组中位:", [(round(float(np.median(v)), 2) if v else None) for v in data])

    fig, (ax, ax2) = plt.subplots(
        1, 2, figsize=(7.4, 3.4), gridspec_kw={"width_ratios": [1.55, 1]})

    # 左：本文栈与 held-out 的箱线图
    two = [data[0], data[1]] if len(data) >= 2 else data
    two_lbl = [labels[0], labels[1]] if len(labels) >= 2 else labels
    bp = ax.boxplot(two, tick_labels=two_lbl, patch_artist=True, widths=0.42,
                    medianprops={"color": "#333", "lw": 1.4},
                    flierprops={"marker": "o", "ms": 3.5, "alpha": 0.6,
                                "markerfacecolor": C_DYN, "markeredgewidth": 0})
    for patch in bp["boxes"]:
        patch.set_facecolor("#e8b8b5")
        patch.set_edgecolor("#a5554f")
    ax.set_ylabel("接近各向同性的基元占比 (%)", fontsize=10)
    ax.set_ylim(55, 100)
    ax.tick_params(axis="x", labelsize=9)
    ax.grid(axis="y", ls=":", lw=0.6, alpha=0.6)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)

    # 右：三组中位数对比（对数轴，因 DynaGSLAM 低三个数量级）
    meds = [float(np.median(v)) if v else 0.0 for v in data]
    names = ["本文栈", "held-out", "DynaGSLAM"]
    colors = ["#c0504d", "#d99694", "#7f7f7f"]
    bars = ax2.bar(range(len(meds)), [max(m, 0.01) for m in meds],
                   color=colors, width=0.6)
    for i, (b, m) in enumerate(zip(bars, meds)):
        ax2.text(b.get_x() + b.get_width() / 2, max(m, 0.01) * 1.35,
                 f"{m:.1f}%" if m >= 1 else f"{m:.3f}%",
                 ha="center", fontsize=9)
    ax2.set_yscale("log")
    ax2.set_ylim(0.005, 200)
    ax2.set_xticks(range(len(meds)))
    ax2.set_xticklabels(names, fontsize=9)
    ax2.set_ylabel("中位占比 (%，对数轴)", fontsize=10)
    ax2.grid(axis="y", ls=":", lw=0.6, alpha=0.6)
    ax2.set_axisbelow(True)
    for sp in ("top", "right"):
        ax2.spines[sp].set_visible(False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig4_anatomy.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved fig4_anatomy")


def fig_tum_static() -> None:
    """TUM 三条静态序列上各方法的 ATE。"""
    SEQS = ["f1_desk", "f2_xyz", "f3_office"]
    ORDER = ["WildGS-SLAM", "DynaSLAM", "NGD-SLAM", "RGD-SLAM", "DG-SLAM",
             "RoDyn-SLAM", "MonoGS", "ORB_SLAM3", "SplaTAM", "Co-SLAM"]
    data, labels = [], []
    for m in ORDER:
        p = BASE / m / "tracking_raw.csv"
        if not p.exists():
            continue
        rows = list(csv.DictReader(p.open()))
        vals = []
        for s in SEQS:
            for r in rows:
                if r["sequence"] == s and r["status"] == "OK":
                    try:
                        v = float(r["ate_rmse_cm"])
                    except (TypeError, ValueError):
                        continue
                    if v < 100:
                        vals.append(v)
        if len(vals) >= 3:
            data.append(vals)
            labels.append(m)

    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    bp = ax.boxplot(data, tick_labels=labels, patch_artist=True, widths=0.56,
                    showfliers=True,
                    flierprops={"marker": "o", "ms": 3, "alpha": 0.5,
                                "markerfacecolor": C_DYN, "markeredgewidth": 0},
                    medianprops={"color": "#333", "lw": 1.3})
    for patch in bp["boxes"]:
        patch.set_facecolor("#cfe0ee")
        patch.set_edgecolor("#5b7d9a")
    ax.set_ylabel("ATE RMSE (cm)", fontsize=10.5)
    ax.tick_params(axis="x", rotation=30, labelsize=9.5)
    ax.grid(axis="y", ls=":", lw=0.6, alpha=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig4_tum_static.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved fig4_tum_static")


def fig_bytes() -> None:
    """一个基元 80 字节的构成（论文二的口径）。"""
    # 字段: (名称, 字节数, 光栅化器是否读取)
    fields = [
        ("位置 xyz", 12, True),
        ("不透明度", 4, True),
        ("尺度", 12, True),
        ("旋转", 16, True),
        ("直流颜色", 12, True),
        ("记账字段 ×6", 24, False),
    ]
    total = sum(f[1] for f in fields)
    assert total == 80, total

    fig, ax = plt.subplots(figsize=(7.2, 2.1))
    left = 0
    for name, nbytes, used in fields:
        color = "#4a7ba7" if used else C_BOOK
        ax.barh(0, nbytes, left=left, height=0.5, color=color,
                edgecolor="white", linewidth=1.2)
        if nbytes >= 12:
            ax.text(left + nbytes / 2, 0, name, ha="center", va="center",
                    fontsize=9, color="white" if used else "#333")
        else:
            # 4 字节的窄格放不下标签，用引线标到上方
            ax.annotate(name, xy=(left + nbytes / 2, 0.26),
                        xytext=(left + nbytes / 2, 0.62),
                        ha="center", fontsize=8.5, color="#2d5a7a",
                        arrowprops={"arrowstyle": "-", "lw": 0.7,
                                    "color": "#2d5a7a"})
        left += nbytes
    ax.text(left + 1, 0, f"{total} 字节", va="center", fontsize=10)
    ax.set_xlim(0, total + 14)
    ax.set_ylim(-0.85, 0.8)
    ax.axis("off")
    ax.text(0, -0.62, "蓝色：光栅化器读取的 14 个字段，共 56 字节；"
            "灰色：渲染器从不读取的 6 个记账字段，共 24 字节，占 30%",
            fontsize=9, color="#333", ha="left")

    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig4_bytes.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved fig4_bytes")


def fig_tail() -> None:
    """取值范围膨胀比：全范围 vs 去尾稳健范围（14 张地图，逐通道）。"""
    d = json.loads((MONOGS / "results/gs_compress/evidence/tail_census.json").read_text())
    chans = {"xyz": "位置", "scale": "尺度", "rot3": "旋转", "f_dc": "直流色",
             "opacity": "不透明度"}
    names, xyz_v, sc_v = [], [], []
    for key, label in chans.items():
        vals = [m["groups"][key]["q0.1"]["inflation"] for m in d["maps"]
                if key in m.get("groups", {})]
        if vals:
            names.append(label)
            xyz_v.append(vals)

    fig, ax = plt.subplots(figsize=(6.6, 3.2))
    bp = ax.boxplot(xyz_v, tick_labels=names, patch_artist=True, widths=0.5,
                    medianprops={"color": "#333", "lw": 1.4},
                    flierprops={"marker": "o", "ms": 3.5, "alpha": 0.6,
                                "markeredgewidth": 0})
    for patch in bp["boxes"]:
        patch.set_facecolor("#cfe0ee")
        patch.set_edgecolor("#5b7d9a")
    ax.axhline(1.0, color="#888", lw=0.8, ls="--")
    ax.set_ylabel("范围膨胀比 ρ = 全范围 / 稳健范围", fontsize=10)
    ax.tick_params(axis="x", labelsize=9.5)
    ax.grid(axis="y", ls=":", lw=0.6, alpha=0.6)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(OUT / f"fig4_tail.{ext}", dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("saved fig4_tail")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig_anatomy()
    fig_tum_static()
    fig_bytes()
    fig_tail()
