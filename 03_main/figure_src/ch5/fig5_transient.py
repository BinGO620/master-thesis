#!/usr/bin/env python3
"""fig5_transient.py — 图 5.6：相对自建 seed 平均的逐帧 APE 差（两次 crowd3 配对）

数据源（真实工件）：
  monogs-ours/research/r3_takeover/evidence_data/coord_design_audit_2026-12-06/
  c3_transient_offset_2026-12-27.json 的 pair_shapes.*.curve（n=5 种子均值）
  (a) 全序列，50 帧滑动平均（使帧尺度振荡可见）；(b) 前 50 帧原始值。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch5/fig5_transient.py
"""
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import numpy as np

from thesis_style import (C, FS_LABEL, FS_SMALL, apply_style, new_fig, save, tidy)

apply_style()

EV = pathlib.Path("/data/monogs-ours/research/r3_takeover/evidence_data/"
                  "coord_design_audit_2026-12-06")
d = json.loads((EV / "c3_transient_offset_2026-12-27.json").read_text())

fig, (ax, ins) = new_fig(6.8, nrows=1, ncols=2,
                         gridspec_kw={"width_ratios": [1.55, 1]})
STYLE = {
    "pair1": dict(color=C["blue"], ls="-", label="P1（10.6°，n=5）"),
    "C3": dict(color=C["orange"], ls="--", label="P3（44.1°，n=5）"),
}
for grp, st in STYLE.items():
    cur = np.asarray(d["pair_shapes"][grp]["curve"], dtype=float)
    k = 50
    sm = np.convolve(cur, np.ones(k) / k, mode="valid")
    ax.plot(np.arange(len(sm)) + k // 2, sm, lw=1.1, color=st["color"],
            ls=st["ls"], label=st["label"])
    ins.plot(np.arange(50), cur[:50], lw=1.0, color=st["color"], ls=st["ls"])

ax.axhline(0, color=C["muted"], lw=0.6)
ax.set_xlabel("帧序号")
ax.set_ylabel("逐帧 APE 差（cm）")
ax.legend(frameon=False, loc="upper right", fontsize=FS_SMALL)
tidy(ax)
ax.text(0.0, 1.02, "(a) 全序列，50 帧滑动平均", transform=ax.transAxes,
        ha="left", va="bottom", fontsize=FS_LABEL, color=C["ink"])

ins.axhline(0, color=C["muted"], lw=0.6)
ins.set_xlabel("帧序号")
ins.set_ylabel("逐帧 APE 差（cm）")
tidy(ins)
ins.text(0.0, 1.02, "(b) 前 50 帧原始值", transform=ins.transAxes,
         ha="left", va="bottom", fontsize=FS_LABEL, color=C["ink"])

fig.tight_layout()
save(fig, "ch5_fig3_transient")
