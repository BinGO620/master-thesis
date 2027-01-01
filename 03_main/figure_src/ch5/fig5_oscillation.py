#!/usr/bin/env python3
"""fig5_oscillation.py — 图 5.7：自建臂与修正接管臂的 seed 平均逐帧平移误差

数据源（真实工件）：per_frame_ape.csv（BE×5、P1 修正×5、P3 修正×5），路径与
论文三 v010 的 gen_rewrite_figures.py fig7 完全一致。
两面板：P1（10.6°）与 P3（44.1°）；灰 = 自建 5 seed 均值，黑 = 修正接管 seed 均值，
浅灰 = 两者之差（即图 5.6 所拆分的对象）。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch5/fig5_oscillation.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import numpy as np

from thesis_style import (C, FS_LABEL, FS_SMALL, apply_style, new_fig, save, tidy)
from _ch5_data import B, per_frame_ape

apply_style()

BE = [f"{B}/probeBprime_crowd3_BE/datasets_bonn/contract_full_crowd3_BE/seed_{s}/{d}/per_frame_ape.csv"
      for s, d in ((0, "2026-11-14-15-36-57"), (1, "2026-11-14-16-32-46"), (2, "2026-11-14-17-29-14"))] + [
      f"{B}/p3_followup_20261226/BE/datasets_bonn/contract_full_crowd3_BE/seed_3/2026-12-27-02-26-00/per_frame_ape.csv",
      f"{B}/p3_followup_20261226/BE/datasets_bonn/contract_full_crowd3_BE/seed_4/2026-12-27-02-26-08/per_frame_ape.csv"]
P1 = [f"{B}/coordfix_lab_crowd3_BX/datasets_bonn/contract_full_crowd3_BX/seed_{s}/{d}/per_frame_ape.csv"
      for s, d in ((0, "2026-12-06-19-41-25"), (1, "2026-12-06-21-43-44"), (2, "2026-12-06-22-34-57"))] + [
      f"{B}/p3_followup_20261226/P1corr/datasets_bonn/contract_full_crowd3_BX/seed_3/2026-12-26-23-50-29/per_frame_ape.csv",
      f"{B}/p3_followup_20261226/P1corr/datasets_bonn/contract_full_crowd3_BX/seed_4/2026-12-27-01-08-42/per_frame_ape.csv"]
P3 = [f"{B}/c3_coordfix_crowd3_BX_seed0/per_frame_ape.csv",
      f"{B}/c3_coordfix_crowd3_BX_seed1/per_frame_ape.csv",
      f"{B}/p3_followup_20261222/c3_coordfix_sym/datasets_bonn/"
      f"contract_full_crowd3_BX/seed_2/2026-12-22-07-29-01/per_frame_ape.csv",
      f"{B}/p3_followup_20261226/P3corr/datasets_bonn/contract_full_crowd3_BX/seed_3/2026-12-26-23-50-24/per_frame_ape.csv",
      f"{B}/p3_followup_20261226/P3corr/datasets_bonn/contract_full_crowd3_BX/seed_4/2026-12-27-01-08-34/per_frame_ape.csv"]

be_arr = np.asarray([per_frame_ape(p) for p in BE])
be_m = be_arr.mean(0)

fig, axes = new_fig(6.6, nrows=1, ncols=2, sharey=True)
for ax, paths, title in ((axes[0], P1, "P1（10.6°）"), (axes[1], P3, "P3（44.1°）")):
    arr = np.asarray([per_frame_ape(p) for p in paths])
    m = arr.mean(0)
    ax.plot(np.arange(len(be_m)), be_m, color=C["grey"], lw=0.9,
            label="自建臂（5 seed 均值）")
    ax.plot(np.arange(len(m)), m, color=C["ink"], lw=0.9,
            label="修正接管臂（5 seed 均值）")
    ax.plot(np.arange(len(m)), m - be_m, color=C["blue"], lw=0.7, alpha=0.75,
            label="两者之差")
    ax.text(0.0, 1.02, title, transform=ax.transAxes, ha="left", va="bottom",
            fontsize=FS_LABEL, color=C["ink"])
    ax.set_xlabel("帧序号")
    ax.set_xlim(0, len(be_m) - 1)
    tidy(ax)
axes[0].set_ylabel("逐帧平移误差（cm）")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=3, frameon=False,
           bbox_to_anchor=(0.5, 1.03), fontsize=FS_SMALL, handlelength=1.8)
fig.tight_layout(rect=(0, 0, 1, 0.94))
save(fig, "ch5_fig7_oscillation")
