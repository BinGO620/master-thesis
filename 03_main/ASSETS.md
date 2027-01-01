# 资产索引（ASSETS）

> 本文件是毕业论文所有图、表、关键数字的**可追溯索引**。每一行必须能按
> 「源 → 生成器 → 数据」三点走通：任取一张图，能指出它由哪个脚本、哪份工件产出，
> 或者从哪个仓复制而来（见 §2.2a 的 8 张跨仓/裁切图）。
>
> 状态：**六章全部成文并已打磨**（2026-11-30）；第 3、4、5 章图表均已建立。
> 现行：21 图 27 表中（2027-01-02 插图统一重画并新增图 1.3 论文组织结构），第 5 章的 8 图 9 表由生成器可复跑
> （另 1 张为契约示意图），其余为跨仓复制、PDF 裁切或本仓 `figure_src/` 脚本产出（详见 §三）。
>
> 数字零手抄纪律（`WORKFLOW.md` 铁律 2）：本索引里的数字一律指出自哪个
> 工件文件，不复制数值本体——数值本体在源工件里，避免两处维护。

## 一、第 5 章资产（来源仓 = `monogs-ours/research/r3_takeover/paper/rewrite/`，2026-12-13 起；现行 v010）

**主线变更说明**：第 5 章原主线为「生命周期状态一致性契约与跨会话地图接管」，权威源是
TVC 投稿件 v049。该稿于 2026-12-05 编辑评估退稿（未附外审意见），拒稿意见 (a) 指出
契约主要是修复实现特定的记账缺陷。此后研究内容三转入新主线，新权威源是
`monogs-ours/research/r3_takeover/paper/rewrite/`，题目 *Coordinate Correction for Cross-Session 3DGS Map
Takeover*，`CLAIMS.md` F0–F12 为唯一主张源（现行稿 v010，2026-12-31，23 页 / 9 表 / 7 图）。
旧章与其图表已归档 `04_archive/ch5_contract_2026-12-13/`（含被证伪口径的说明）。

> ✅ **2027-01-01：第 5 章已同步论文三 v010**（n=5、渲染评价/理想位姿、放置与地图几何、
> 先验规模、同会话载入/误差扫描/链式三会话、CI/MDE、先验混杂）；9 表 8 图全部为 v010 源。

### 1.1 图（8 张，全部来自 v010）

| 图 | 本仓文件 | 源文件（`monogs-ours/research/r3_takeover/paper/rewrite/figs/`） | 生成器 | 数据源 |
|---|---|---|---|---|
| 图 5.1 两种失效 | `figures/ch5_fig1_failure_modes.pdf` | `fig1_failure_modes.pdf` | `research/r3_takeover/scripts/gen_rewrite_figures.py` | 无（示意图） |
| 图 5.2 契约形态 | `figures/ch5_contract_architecture.pdf` | 旧章复用（TVC v049 的 `contract_architecture.pdf`） | `research/r3_takeover/scripts/fig_contract_architecture.py` | 契约预注册件 §1 |
| 图 5.3 必要性 | `figures/ch5_fig2_necessity.pdf` | `fig2_necessity.pdf` | `gen_rewrite_figures.py`（同上目录） | 三对场景三臂的 `trj_full_final.json`（清单见源 `figs/PROVENANCE.md`） |
| 图 5.4 瞬态 | `figures/ch5_fig3_transient.pdf` | `fig3_transient.pdf` | 同上 | `per_frame_ape.csv`（BE×3 / pair1 修正×3 / C3 修正×2） |
| 图 5.5 谱系 | `figures/ch5_fig4_lineage.pdf` | `fig4_lineage.pdf` | 同上 | `*_provenance.json`（P1 s0 + P3 s0、s1） |
| 图 5.6 放置 | `figures/ch5_fig5_placement.pdf` | `fig5_placement.pdf` | 同上 | 三对配对全臂 `trj_full_final.json` |
| 图 5.7 地图几何 | `figures/ch5_fig6_map_geometry.pdf` | `fig6_map_geometry.pdf` | 同上 | 终图对官方房间模型 `map_level_p3_2026-12-22.json` 等 |
| 图 5.8 振荡 | `figures/ch5_fig7_oscillation.pdf` | `fig7_oscillation.pdf` | 同上 | `c3_oscillation_2026-12-27.json` |

> **图号与文件名的对应不按数字走**：图 5.2 复用旧章的契约示意图（文件名
> `ch5_contract_architecture`），图 5.3–5.5 对应新稿的 `fig2`–`fig4`。这是有意
> 保留的混用（用户 2026-12-13 决定「旧的能用就用」）。

`figs/PROVENANCE.md` 对每张图记录源文件路径与 sha256 前 12 位。本仓副本是该文件的
逐字节复制，未改动。

### 1.2 表（9 张，全部来自 v010）

| 表 | 本仓文件 | 源（`research/r3_takeover/paper/rewrite/sections/tables/`） | 内容 |
|---|---|---|---|
| 表 5.1 C3 矩阵 | `tables/ch5_tab_rw_c3_matrix.tex` | `tab_rw_c3_matrix.tex` | 自建 / 修正 / 未修正三臂，含 KF-ATE 与 RPE |
| 表 5.2 全部臂 | `tables/ch5_tab_rw_crossarm.tex` | `tab_rw_crossarm.tex` | 三对场景 × 三臂 × 逐种子，含基线与残余 |
| 表 5.3 时间结构 | `tables/ch5_tab_rw_transient.tex` | `tab_rw_transient.tex` | 前 50 帧与其余帧的 ΔAPE |
| 表 5.4 先验交叉 | `tables/ch5_tab_rw_prior_grid.tex` | `tab_rw_prior_grid.tex` | 两张先验 × 接管种子 + 自建（A/自建 n=5，B n=3） |
| 表 5.5 谱系构成 | `tables/ch5_tab_rw_lineage.tex` | `tab_rw_lineage.tex` | 载入根与谱系占终图的份额 |
| 表 5.6 离线渲染 | `tables/ch5_tab_rw_render.tex` | `tab_rw_render.tex` | 自位姿/理想位姿 PSNR 与静态 PSNR |
| 表 5.7 先验规模 | `tables/ch5_tab_rw_prior_sub.tex` | `tab_rw_prior_sub.tex` | 先验 A 子采样 50/25/10% 的 ATE |
| 表 5.8 控制实验 | `tables/ch5_tab_rw_followup.tex` | `tab_rw_followup.tex` | 同会话载入 + 四档 T 误差扫描 |
| 表 5.9 链式接管 | `tables/ch5_tab_rw_chain.tex` | `tab_rw_chain.tex` | 链式修正三 seed 与未修正对照 |

全部由 `research/r3_takeover/scripts/gen_rewrite_tables.py` 单脚本生成，带 fail-closed 断言
（ATE 复算须等于 tracking_raw、三分类须相加等于终图）。本仓副本保留源文件的全部
provenance 注释（含逐文件 sha256），仅把列名与行名中文化，**数值零改动**。

### 1.3 关键数字 → 工件路径

| 数字 | 值 | 工件 |
|---|---|---|
| 未修正臂 ATE（C3） | 3.2806 cm | `results/paper3_probe/c3_nofix_crowd3_BX/seed_0/` |
| 修正臂 ATE（C3） | 1.8108 / 1.8208 cm | `results/paper3_probe/c3_coordfix_crowd3_BX_seed{0,1}/` |
| 自建 ATE（crowd3） | 1.7046 / 1.5868 / 1.6971 cm | `results/paper3_probe/probeBprime_crowd3_BE/` |
| crowd3 残余 | +0.1518 / +0.1530 / +0.1320 cm | `tab_rw_crossarm` + `c3_recheck_2026-12-11.json` + `C4_PRIOR2_VERDICT_2026-12-11.md` |
| crowd 残余 | −0.0256 cm（逐种子异号） | `tab_rw_crossarm` |
| 载入根占终图 | 0.451 / 0.255 / 0.200 % | `tab_rw_lineage` + 三份 `*_provenance.json` |
| 谱系占终图 | 46.458 / 44.296 / 43.505 % | 同上 |
| BE 重跑逐位复现 | ΔATE = 0.000000 cm | `results/paper3_probe/c3_be_rerun/` |

### 1.4 主张与红线

主张的唯一来源是 `research/r3_takeover/paper/rewrite/CLAIMS.md`（F0–F12；第 5 章已消费至 F12）。写第 5 章时必须遵守
其 §4 红线：禁写 constant cost / invariant / independent of pair or session /
at or below seed-level variation / statistically indistinguishable / null result /
三重逐位复现 / 差值幅度算术预测。平坦性只写「未检出」。不写「精度保持」。

### 1.5 旧章资产的处置

旧章的 4 图 4 表随旧主线归档，不再进正文：
`04_archive/ch5_contract_2026-12-13/`。其中 `tab_gates`、`tab_transient`、
`tab_map_composition` 及 `ch5_cost_transient`、`ch5_map_appearance` 两张图由新稿
对应件取代。**特别提示**：旧 `tab_takeover.tex` 的 BX 臂读数（3.0202/2.8831/3.0843）
就是新稿的未修正（uncorrected）臂，旧章「载入位置正确」的定义已被坐标审计证伪。

## 二、第 3、4 章资产（2026-11-28 建立）

### 2.1 第 3 章图（4 张）

| 图 | 源 | 生成方式 |
|---|---|---|
| 图 3.1 可靠性信号通路 | MMM2027 camera-ready PDF 第 5 页，Fig. 2 区域 | 从 PDF 裁切渲染为 220dpi PDF（`figures/ch3_reliability_signal.pdf`） |
| 图 3.2 因子消融 | `figure_src/ch3_figs.py::fig_factorial` | 读 `RoGS-SLAM/results/evidence/wpa_factorial_readout.json` |
| 图 3.3 各配置的最终地图 | 同上，第 6 页 Fig. 3 区域 | 从 PDF 裁切渲染为 300dpi PDF（`figures/ch3_map_appearance.pdf`） |
| 图 3.4 TUM 动态序列分布 | `figure_src/ch3_figs.py::fig_tum_dynamic` | 读 `resources/baselines/baselines_result/*/tracking_raw.csv` |

**说明**：论文一的图是 TikZ 矢量绘图，源仓 `RoGS-SLAM/` 内没有独立图文件，
`01_small_papers/MMM2027/paper_rev1_camera_ready/body.tex` 里是绘图代码。
因此采用「从 camera-ready PDF 高分辨率裁切」的方式取图，不是从数据重绘。
两张图都不是数据图（一张是通路示意，一张是渲染对比），裁切不影响数字可追溯性。
矢量原件在 `01_small_papers/MMM2027/figures/`（`fig2_reliability.pdf`、
`fig3_map_comparison.pdf`），可直接替换当前栅格版。

### 2.2 第 4 章图（6 张）

| 图 | 源 | 生成器 |
|---|---|---|
| 图 4.1 五个属性通道的范围膨胀比 | `figure_src/ch4_figs.py::fig_tail` | 读 `anatomy_census.json` + `tail_census.json` |
| 图 4.2 基元的字节构成 | `figure_src/ch4_figs.py::fig_bytes` | 硬编码 80 字节结构（无外部数据） |
| 图 4.3 地图几何统计 | `figure_src/ch4_figs.py::fig_anatomy` | 读 `anatomy_census.json` |
| 图 4.4 率失真曲线 | `RoGS-Map/papers/paper2/figs/fig_rd_curves.pdf` | 跨仓复制；源生成器 `scripts/gs_compress/make_figs.py` |
| 图 4.5 TUM 静态序列分布 | `figure_src/ch4_figs.py::fig_tum_static` | 读 `resources/baselines/baselines_result/*/tracking_raw.csv` |
| 图 4.6 反动态代价逐序列 | `RoGS-Map/papers/paper2/figs/fig8_dyn_cost.pdf` | 跨仓复制；源 `scripts/02_analysis/paper2_new_figs_2026_10_12.py` |

### 2.2a 无本仓生成器的图（7 张）

`ch3_reliability_signal`、`ch3_map_appearance`（MMM2027 PDF 裁切）、
`ch4_rd_curves`、`ch4_dyn_cost`、`ch5_contract_architecture`（旧章复用，跨仓复制），
以及新第 5 章的 `ch5_fig1_failure_modes`、`ch5_fig2_necessity`、`ch5_fig3_transient`、
`ch5_fig4_lineage`、`ch5_fig5_placement`、`ch5_fig6_map_geometry`、`ch5_fig7_oscillation` 的生成器在 `monogs-ours/research/r3_takeover/scripts/gen_rewrite_figures.py`，
本仓不存生成器、只存产物。

这些图的源头分别是 `/data/RoGS-SLAM`、`/data/RoGS-Map`、
`monogs-ours/research/r3_takeover/paper/rewrite/figs/`。矢量原件：第 3 章两张在
`01_small_papers/MMM2027/figures/` 下可直接替换。

### 2.3a 基线指标总库（★ 全项目最大的单一资产）

**位置**：`monogs-ours/resources/baselines/baselines_result/`

**规模**：11 方法 × 18 序列 × 3 种子 = 594 条记录（每方法 54 行 × 3 个 CSV）。
方法 = Co-SLAM / DG-SLAM / DynaGSLAM / DynaSLAM / MonoGS / NGD-SLAM /
ORB-SLAM3 / RGD-SLAM / RoDyn-SLAM / SplaTAM / WildGS-SLAM。
序列 = BONN 8（balloon/balloon2/crowd/crowd2/mv_no_box/mv_no_box2/person_t/person_t2）
+ TUM 10（f1_desk/f2_xyz/f3_office/f2_person/f3_wk_*/f3_st_*）。

**每方法三个 CSV 的字段**：

| 文件 | 字段 |
|---|---|
| `tracking_raw.csv` | `ate_rmse_cm`、`ate_error_std_cm`、`rpe_trans_rmse_cm`、`path_length_ratio`、`success_by_threshold`、`success_threshold_cm`、`keyframe_ate_rmse_cm` |
| `mapping_raw.csv` | `psnr`、`ssim`、`lpips`、`depth_l1_cm`、`accuracy_cm`、`mask_type`、`method_raw_completion_cm/ratio` |
| `efficiency_raw.csv` | `fps_end_to_end`、`tracking_fps`、`mapping_fps`、`tracking_time_ms`、`mapping_time_ms`、`gpu_memory_gb`、`num_gaussians` |

每方法另有 4 个 Excel（`main_results.xlsx` 等）作人类可读版。

**已消费的下游**：
- 第 4 章表 4.1（ATE 横比）← `results/paper2_fulltable/evidence/baseline_compare.json`
- 第 4 章表 4.2–4.6（PSNR/SSIM/LPIPS/Depth-L1/FPS/显存/基元数）← 本库直读聚合
- 论文一表 1（18 序列 × 4 方法）← `/data/RoGS-SLAM/results/evidence/table1_18seq_ate.csv`
- `results/paper2_fulltable/evidence/latex/` 9 张机生成表

**入表前必须处理的口径（`05-coverage_report_2026-10-10.md` §5）**：
1. 序列集不一致：基线有 `mv_no_box/mv_no_box2`，本文 stack 有 `crowd3`；公共集只有 6 条。
2. mask 口径：**DG-SLAM 是 `static` 口径，其余是 `full`**，不可并列（实测差 4–5 dB）。
3. 关键点方法（ORB-SLAM3/DynaSLAM/NGD-SLAM）无 mapping/显存/基元数字段，属方法不支持。
4. `Sim(3)` 尺度列**已撤回不得使用**（`verdict_sim3_scale.md`）。
5. DynaGSLAM 跟踪外包给 DynoSAM，3 seed 逐位相同，std=0 以单值呈现。

### 2.3 第 3、4 章表（16 张：第 3 章 5 + 第 4 章 11）

| 章 | 表 | 源 |
|---|---|---|
| 3 | 表 3.1 四场景轨迹精度 | `RoGS-SLAM/results/evidence/table1_18seq_ate.csv` + MMM2027 camera-ready Table 1 |
| 3 | 表 3.2 因子消融 | `wpa_factorial_verdict.md`（120 run） |
| 3 | 表 3.3 线索拆解 | `p7_cuesplit_verdict.md`（48 run） |
| 4 | 表 4.1 公共序列基线 | `RoGS-Map/papers/paper2/tables/*.tex`（程序化提取，239 处逐格核验） |
| 4 | 表 4.2 压缩率与质量 | 同上（`tab_rd`） |
| 4 | 表 4.3 反动态代价 | 同上（`tab_dyncost_seq`） |
| 4 | 表 4.4 在线/离线放置对照 | 同上（`tab_dynport`） |

第 3、4 章的表目前是**手写嵌在章节 tex 里**，不像第 5 章那样由生成器输出。
数字来自源仓的程序化提取件，`RoGS-Map/PROVENANCE.md` 记录了逐格核验。
若要达到第 5 章那种「生成器可复跑」的标准，需要把生成器搬进来——**待办**。

### 2.4 第 1 章图（2 张）

| 图 | 生成器 |
|---|---|
| 图 1.1 四条线索的空缺与三项工作的对应 | `03_main/figure_src/ch1/fig1_gaps.py`（示意图） |
| 图 1.2 三研究内容的系统定位 | `03_main/figure_src/ch1/fig1_architecture.py`（示意图） |
| 图 1.3 论文组织结构与三项研究内容的对应 | `03_main/figure_src/ch1/fig1_structure.py`（示意图） |

2026-11-28 修正：图内标签曾与现役工作不符（研究内容二写成 SWBA、三写成致密化），
已按第 1 章 §1.3 重写并与正文/摘要/结论逐字对齐。

### 2.5 图生成器清单（本仓 5 个脚本，覆盖 10 张图）

| 脚本 | 产出 |
|---|---|
| `fig1_gaps.py` | 图 1.1 |
| `fig1_architecture.py` | 图 1.2 |
| `ch3_figs.py` | 图 3.2、3.4 |
| `ch4_figs.py` | 图 4.1、4.2、4.3、4.5 |

`ch5_figs.py` 已随旧第 5 章归档（`04_archive/ch5_contract_2026-12-13/` 的图
由 paper3 的 `fig_*.py` 产出，不在本仓）。新第 5 章四张图由
`monogs-ours/research/r3_takeover/scripts/gen_rewrite_figures.py` 生成，本仓只存产物。

其余见 §2.2a，无本仓生成器。

## 三、抽检记录（2026-11-28 实测）

对 paper3 来源的 5 张图与 8 张表执行「重跑生成器、比对文本」抽检，全部通过：

| 抽检项 | 操作 | 结果 |
|---|---|---|
| 5 张图重生成 | 逐个跑 `fig_*.py` | 全部正常产出；provenance JSON **逐字节不变**；PDF 仅元数据时间戳不同（字节数相同），`pdftotext` 抽出的文本**逐字相同** |
| 8 张表重生成 | 跑 `gen_eval_tables.py` | 全部正常产出；仅 `[sens]` 注释行 sha256 变化，数字行零改动 |

本仓 `figure_src/` 的 5 个脚本（覆盖 10 张图）未做同等严格抽检；
其中 `ch3_figs.py`、`ch4_figs.py` 依赖 `/data/RoGS-SLAM`、`/data/RoGS-Map`
与 `resources/baselines/` 的路径，跨机复跑前需先确认这些路径存在。

复跑命令（**历史：v049 旧稿时代的旧脚本，现行稿已改用 `research/r3_takeover/scripts/gen_rewrite_{tables,figures}.py`**；保留仅作记录）：

```bash
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/fig_intro_teaser.py
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/fig_guard_takeover.py
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/fig_contract_architecture.py
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/fig_map_appearance.py
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/fig_cost_transient.py
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/gen_eval_tables.py
```

注意：重跑会改写 `monogs-ours` 工作区（PDF 时间戳 / 表注释）。旧路径 `papers/paper3/` 已归档，勿再执行；抽检只用现行脚本并 `git checkout -- research/r3_takeover/paper/rewrite/` 还原。
