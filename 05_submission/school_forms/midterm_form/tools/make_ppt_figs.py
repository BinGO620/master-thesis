#!/usr/bin/env python3
"""生成只给 PPT 用的图。数字取自报告读数，不另造。

报告里内容一的主结果是表 B1，PPT 需要一张能把“两个数量级”直接看出来的对比图。
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
import matplotlib.font_manager as fm

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "figs"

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


if __name__ == "__main__":
    c1_main()
