#!/usr/bin/env python3
"""fig3_factorial.py — 图 3.2：三组件全因子消融的完整读数（8 组合 × 5 序列）

数据源（真实工件）：
  /data/RoGS-SLAM/results/evidence/wpa_factorial_readout.json
  每格 3 seed，画均值与标准差。
组件：K = 关键帧覆盖，R = 鲁棒重加权，L = 可靠性信号（生命周期在析因中不变动）。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch3/fig3_factorial.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np
from thesis_style import (C, FS_SMALL, apply_style, new_fig, save, tidy)

apply_style()

FACTORIAL = pathlib.Path("/data/RoGS-SLAM/results/evidence/wpa_factorial_readout.json")

d = json.loads(FACTORIAL.read_text())
layers = d["layers"]

SEQS = ["mv_no_box", "mv_no_box2", "pt2", "balloon", "pt1"]
SEQ_LABEL = {
    "mv_no_box": "mv_no_box\n纯物体",
    "mv_no_box2": "mv_no_box2\n纯物体",
    "pt2": "pt2\n纯人",
    "balloon": "balloon\n混合运动",
    "pt1": "pt1\n困难人",
}
COMBOS = ["K0R0L0", "K1R0L0", "K0R1L0", "K0R0L1",
          "K1R1L0", "K1R0L1", "K0R1L1", "K1R1L1"]
LABEL = {
    "K0R0L0": "全关", "K1R0L0": "仅覆盖", "K0R1L0": "仅重加权",
    "K0R0L1": "仅可靠性", "K1R1L0": "覆盖+重加权", "K1R0L1": "覆盖+可靠性",
    "K0R1L1": "重加权+可靠性", "K1R1L1": "全开",
}
# 六种部分组合用同一色系由浅到深（开关越多越深）；全关/全开独立色
PARTIAL = ["#DCE8F4", "#B9D2EA", "#93B9DD", "#6C9FCE", "#4783BC", "#2A66A3"]

fig, ax = new_fig(6.9)
x = np.arange(len(SEQS))
w = 0.104
for i, combo in enumerate(COMBOS):
    means = [layers[s][combo]["ate_mean"] for s in SEQS]
    errs = [layers[s][combo]["ate_sd"] for s in SEQS]
    off = (i - (len(COMBOS) - 1) / 2) * w
    if combo == "K1R1L1":
        color, ec = C["blue"], C["blue"]
    elif combo == "K0R0L0":
        color, ec = C["vermillion"], C["vermillion"]
    else:
        color, ec = PARTIAL[COMBOS.index(combo) - 1], "#4D4D4D"
    ax.bar(x + off, means, w, yerr=errs, label=LABEL[combo], color=color,
           edgecolor=ec, linewidth=0.4, capsize=1.5,
           error_kw={"elinewidth": 0.6, "ecolor": "#555555", "capsize": 1.5})

ax.set_xticks(x)
ax.set_xticklabels([SEQ_LABEL[s] for s in SEQS])
ax.set_ylabel("ATE RMSE（cm）")
ax.set_ylim(0, 24)
tidy(ax)
ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.19),
          fontsize=FS_SMALL, handlelength=1.4, columnspacing=1.2)

fig.tight_layout()
save(fig, "fig3_factorial")
