#!/usr/bin/env python3
"""fig5_necessity.py — 图 5.5：三次配对上的全部三个臂（ATE，cm）

数据源（真实工件，与论文三 v010 同一批）：
  results/paper3_probe/**/plot/trj_full_final.json（三对 × 三臂逐 seed）
  柱为 seed 均值，误差线为种子极差的一半；单次运行处没有误差线。
  数值由 _ch5_data.ate() 复算（自由刚体对齐后的平移 RMSE）。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch5/fig5_necessity.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import numpy as np

from thesis_style import (ARM, ARM_BG, C, FS_SMALL, apply_style, new_fig,
                          save, tidy)
from _ch5_data import pair_stats

apply_style()

vals = pair_stats()
names = list(vals.keys())
ARMS = [("BE", "自建", "BE"), ("uncorrected", "未修正接管", "uncorr"),
        ("corrected", "修正接管", "corr")]

fig, ax = new_fig(6.8)
x = np.arange(len(names))
w = 0.26
for j, (arm, lab, key) in enumerate(ARMS):
    means, errs = [], []
    for k in names:
        v = vals[k][arm]
        means.append(float(np.mean(v)))
        errs.append((max(v) - min(v)) / 2 if len(v) > 1 else 0.0)
    ax.bar(x + (j - 1) * w, means, w, yerr=errs, label=lab,
           color=ARM_BG[key], edgecolor=ARM[key], linewidth=0.8,
           error_kw={"elinewidth": 0.7, "ecolor": C["edge"], "capsize": 1.8})

ax.set_xticks(x)
ax.set_xticklabels(names)
ax.set_ylabel("ATE（cm）")
ax.set_ylim(0, 4.6)
tidy(ax)
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.14),
          fontsize=FS_SMALL, handlelength=1.4, columnspacing=1.4)
fig.tight_layout()
save(fig, "ch5_fig2_necessity")
