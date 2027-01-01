# figure_src — 插图生成器（按章分目录）

所有插图共用 `thesis_style.py`（字体、字号、配色、线宽、画布宽、审计）。改风格只改这个文件。

| 目录 | 脚本 | 产出 |
|---|---|---|
| `ch1/` | `fig1_gaps.py` | 图 1.1 四条线索的空缺与三项工作的对应 |
| `ch1/` | `fig1_architecture.py` | 图 1.2 三研究内容的系统定位 |
| `ch1/` | `fig1_structure.py` | 图 1.3 论文组织结构与三项研究内容的对应 |
| `ch3/` | `fig3_reliability_signal.py` | 图 3.1 可靠性信号的完整通路（示意图） |
| `ch3/` | `fig3_factorial.py` | 图 3.2 三组件全因子消融 |
| `ch3/` | `fig3_map_appearance.py` | 图 3.3 各配置在最终地图中的残留（渲染拼图） |
| `ch3/` | `fig3_tum_dynamic.py` | 图 3.4 TUM 动态序列 ATE 分布 |
| `ch4/` | `fig4_tail.py` | 图 4.1 五个属性通道的范围膨胀比 |
| `ch4/` | `fig4_bytes.py` | 图 4.2 一个高斯基元的 80 字节构成 |
| `ch4/` | `fig4_anatomy.py` | 图 4.3 动态地图的几何统计与外部系统对照 |
| `ch4/` | `fig4_rd_curves.py` | 图 4.4 七条 BONN 序列上的率失真曲线 |
| `ch4/` | `fig4_tum_static.py` | 图 4.5 TUM 静态序列 ATE 分布 |
| `ch4/` | `fig4_dyn_cost.py` | 图 4.6 反动态代价的逐序列读数 |
| `ch5/` | `fig5_failure_modes.py` | 图 5.1 会话边界暴露的两种失效（示意图） |
| `ch5/` | `fig5_contract_architecture.py` | 图 5.2 三条变异路径在契约下的形态（示意图） |
| `ch5/` | `fig5_placement.py` | 图 5.3 估计相机中心到第 0 帧位置的距离 |
| `ch5/` | `fig5_map_geometry.py` | 图 5.4 终图到官方房间模型的最近点距离 |
| `ch5/` | `fig5_necessity.py` | 图 5.5 三次配对上的全部三个臂 |
| `ch5/` | `fig5_transient.py` | 图 5.6 相对自建 seed 平均的逐帧 APE 差 |
| `ch5/` | `fig5_oscillation.py` | 图 5.7 自建臂与修正接管臂的逐帧平移误差 |
| `ch5/` | `fig5_lineage.py` | 图 5.8 终图的谱系构成与后代属性 |
| `ch5/` | `_ch5_data.py` | 第 5 章数据装载（与论文三 v010 同一批工件，不画图） |

## 风格约定（`thesis_style.py`）

- 字体：西文 Times New Roman，中文宋体（SimSun）。
- 字号：轴标签、图内标题、分图标号 10.5 pt；刻度、图例、注释 9 pt；任何印出的字不小于 8 pt。
- 画布宽 = 版心宽 15.56 cm；正文一律 `width=\textwidth` 插入，缩放系数 1.0。
- 保存前 `audit()` 自检：字号下限、文字互压、文字越界、线穿文字，不过即不出图。
- 配色按角色取（`C` / `ARM` / `SEQ_STYLE`），同一角色全文同色。

## 复跑

```bash
cd 03_main
for f in figure_src/ch*/*.py; do case "$f" in *_ch5_data.py) ;; *) /data/conda_envs/monogs-ours/bin/python "$f";; esac; done
```

`ch3/fig3_map_appearance.py` 读 MMM 2027 的渲染素材；其余读各仓 results/evidence 或 RoGS-MAP 的 rd 表。
第 3 章图 3.1 与第 5 章图 5.1/5.2 为示意图，无数据源。
