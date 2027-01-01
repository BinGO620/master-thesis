#!/usr/bin/env python3
"""fig3_map_appearance.py — 图 3.3：各配置在最终地图里留下了什么

五联图，素材来自 MMM 2027 camera-ready 的渲染素材
（01_small_papers/MMM2027/figure_src/fig2_renders/*.png，640x480），按毕业论文统一
风格重排：宽度=版心宽、面板标题用中文宋体、字号 9 pt。

序列：balloon（办公室，行人离开后第 400 帧）；前两格为观测画面（第 80 帧有人、
第 400 帧人已离开），后三格为各臂终图按自身位姿在第 400 帧的渲染。
后两格标注的 ATE 是 balloon 序列的值（表 3.4：组合臂 3.06±0.14，无掩码臂
12.11±2.33），与 MMM 2027 原图一致。

复跑：/data/conda_envs/monogs-ours/bin/python figure_src/ch3/fig3_map_appearance.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))

import matplotlib.pyplot as plt

from thesis_style import (C, FS_LABEL, FS_SMALL, WIDTH_IN, apply_style, save)

apply_style()

RENDERS = pathlib.Path(
    "/data/master-thesis/01_small_papers/MMM2027/figure_src/fig2_renders")

# 五格：(文件, 主标题, 副标题, 边框色, 粗体)
PANELS = [
    ("input_f80.png",   "第 80 帧",  "行人在场", C["muted"], False),
    ("input_f400.png",  "第 400 帧", "行人离开", C["muted"], False),
    ("vanilla_f400.png", "未修改基座", "终图残影", C["vermillion"], False),
    ("maskfree_f400.png", "无掩码臂", "ATE 12.1 cm", C["blue"], True),
    ("combined_f400.png", "组合臂", "ATE 3.1 cm", C["blue"], True),
]

N = len(PANELS)
W_CM = WIDTH_IN * 2.54
# 面板宽 = (版心宽 − 左右边距 − 间隙) / 5；高 = 图宽 × 3/4 + 标题带
M_CM, G_CM = 0.0, 0.28
PW = (W_CM - 2 * M_CM - (N - 1) * G_CM) / N
IMG_H = PW * 0.75
TITLE_PT = 2 * FS_SMALL * 1.42 + 7.0
H_CM = IMG_H + TITLE_PT * 2.54 / 72

fig = plt.figure(figsize=(WIDTH_IN, H_CM / 2.54))
fig.subplots_adjust(left=0, right=1, bottom=0, top=1, wspace=0, hspace=0)

for i, (name, l1, l2, ec, bold) in enumerate(PANELS):
    x = (M_CM + i * (PW + G_CM)) / W_CM
    ax = fig.add_axes([x, 0.0, PW / W_CM, IMG_H / H_CM])
    ax.imshow(plt.imread(RENDERS / name), aspect="auto", interpolation="lanczos")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_linewidth(0.8)
        sp.set_color(ec)
    ax.set_title(f"{l1}\n{l2}", fontsize=FS_SMALL, color=C["ink"], pad=3.0,
                 linespacing=1.42, fontweight="bold" if bold else "normal")

save(fig, "ch3_map_appearance")
