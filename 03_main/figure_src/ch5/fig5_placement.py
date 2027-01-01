#!/usr/bin/env python3
"""fig5_placement.py — 图 5.3：估计相机中心到第 0 帧位置的距离随帧变化

数据源（真实工件）：三对 × 三臂的 plot/trj_full_final.json（trj_est 相机中心）。
线为 seed 均值，带为 seed 范围（多于一个 seed 时）。未修正臂全程偏离，
修正臂与同会话自建臂几乎重合。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch5/fig5_placement.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import json

import numpy as np

from thesis_style import (C, FS_SMALL, apply_style, new_fig, save, tidy)
from _ch5_data import PAIRS, REPO

apply_style()

COL = {"BE": C["grey"], "corrected": C["blue"], "uncorrected": C["vermillion"]}
LS = {"BE": "-", "corrected": "-", "uncorrected": "--"}
NAME = {"BE": "自建", "corrected": "修正接管", "uncorrected": "未修正接管"}


def centres(path):
    j = json.load(open(REPO / path / "plot/trj_full_final.json", encoding="utf-8"))
    arr = np.asarray(j["trj_est"], dtype=np.float64)
    return arr[:, :3, 3]


fig, axes = new_fig(6.6, nrows=1, ncols=3, sharey=True)
for ax, (name, arms) in zip(axes, PAIRS.items()):
    for arm in ("BE", "uncorrected", "corrected"):
        curves = []
        for d in arms[arm]:
            P = centres(d)
            curves.append(np.linalg.norm(P - P[0], axis=1) * 100.0)
        Cc = np.asarray(curves)
        m = Cc.mean(0)
        ax.plot(np.arange(len(m)), m, color=COL[arm], ls=LS[arm], lw=1.0,
                label=NAME[arm])
        if len(Cc) > 1:
            ax.fill_between(np.arange(len(m)), Cc.min(0), Cc.max(0),
                            color=COL[arm], alpha=0.13, lw=0)
    ax.set_title(name, fontsize=FS_SMALL)
    ax.set_xlabel("帧序号")
    ax.set_ylim(0, 62)
    tidy(ax)
axes[0].set_ylabel("距第 0 帧相机中心的距离（cm）")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=3, frameon=False,
           bbox_to_anchor=(0.5, 1.03), fontsize=FS_SMALL, handlelength=1.8)
fig.tight_layout(rect=(0, 0, 1, 0.94))
save(fig, "ch5_fig5_placement")
