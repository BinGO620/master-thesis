# 资产索引（ASSETS）

> 本文件是毕业论文所有图、表、关键数字的**可追溯索引**。每一行必须能按
> 「源 → 生成器 → 数据」三点走通：任取一张图，能指出它由哪个脚本、哪份工件产出，
> 或者从哪个仓复制而来（见 §2.2a 的 8 张跨仓/裁切图）。
>
> 状态：**六章全部成文并已打磨**（2026-11-30）；第 3、4、5 章图表均已建立。
> 18 图 27 表中，第 5 章的 5 图 4 表由生成器可复跑，其余为跨仓复制、
> PDF 裁切或本仓 `figure_src/` 脚本产出（详见 §三）。
>
> 数字零手抄纪律（`WORKFLOW.md` 铁律 2）：本索引里的数字一律指出自哪个
> 工件文件，不复制数值本体——数值本体在源工件里，避免两处维护。

## 一、第 5 章资产（来源仓 = `monogs-ours`，对应 TVC 论文 v049；该稿 2026-12-05 编辑评估退稿，未附外审意见）

章归属说明：第 5 章改写为「生命周期状态一致性契约与跨会话地图接管」，
以 `papers/paper3/`（TVC 投稿件 v049；2026-12-05 退稿，正文数字不变、仍为第 5 章权威源）为权威源。下表 5 图 8 表来源仓为 paper3；
毕业论文实际采用其中 4 图（guard_takeover、contract_architecture、cost_transient、
map_appearance）与 4 表（takeover、gates、transient、map_composition），
`intro_teaser` 未进论文，`tab_baselines`/`tab_rootcause`/`tab_efficiency` 改由
论文内联手写或另源聚合。

### 1.1 图（5 张）

| 图 | 源文件（`monogs-ours/`） | 生成器 | 数据源 | sha256[:12] |
|---|---|---|---|---|
| 引言定位图 | `papers/paper3/figs/intro_teaser.pdf` | `scripts/paper3_bpw/fig_intro_teaser.py` | 两判读 JSON 的 integrity + C-J3 | `eccc3988d852` |
| 守卫/接管 | `papers/paper3/figs/guard_takeover.pdf` | `scripts/paper3_bpw/fig_guard_takeover.py` | `contract_w1_repro/` + 两判读 JSON + `probeBprime_blocked_verdict` + `probeBp_BX3.log` | `b5fa0d34996f` |
| 契约架构 | `papers/paper3/figs/contract_architecture.pdf` | `scripts/paper3_bpw/fig_contract_architecture.py` | `prereg_lifecycle_contract_2026-11-14.md`（§1 逐字锚点） | `d9a7a956c9db` |
| 地图外观 | `papers/paper3/figs/map_appearance.pdf` | `scripts/paper3_bpw/fig_map_appearance.py` | `render_metrics_seed0/png/{be,bx}/cmp_f*.png` | `d096576e7b4b` |
| 收敛瞬态 | `papers/paper3/figs/cost_transient.pdf` | `scripts/paper3_bpw/fig_cost_transient.py` | 6 份 `per_frame_ape.csv`（BE/BX × 3 seed） | `af49537b5e1f` |

每张图另有 provenance 快照，落在 `monogs-ours/paper3/results/evidence/`：

| 图 | provenance JSON |
|---|---|
| intro_teaser | `fig_intro_teaser_sources_2026-11-25.json` |
| guard_takeover | `fig_guard_takeover_sources_2026-11-15.json` |
| contract_architecture | `fig_contract_architecture_sources_2026-11-15.json` |
| map_appearance | `fig_map_appearance_sources_2026-11-17.json` |
| cost_transient | `fig_cost_transient_sources_2026-11-15.json` |

### 1.2 表（8 张）

全部由 `scripts/paper3_bpw/gen_eval_tables.py` 单脚本生成，输出到
`papers/paper3/sections/tables/`。生成器带 fail-closed：源缺键、同 seed 双读数
冲突、契约清单漂移（prereg 字段表 vs 守卫 enumeration）任一发生即抛错不写文件。
门禁测试 = `tests/paper3_bpw/test_eval_tables.py`。

| 表 | 文件 | 内容 | 主要数据源 |
|---|---|---|---|
| 基线对比 | `tab_baselines.tex` | 13 方法 × 3 属性 | 外部复现读数（本章不复用，见下节） |
| 契约状态 | `tab_contract_state.tex` | P/L/O 三族状态与守卫张量 | `prereg_lifecycle_contract_2026-11-14.md` + `gaussian_model.py` |
| 单行根因 | `tab_rootcause.tex` | W1 根因复现 | `contract_w1_repro/repro_ledger_desync_2026-11-14.json` |
| 效率 | `tab_efficiency.tex` | 9 run 逐值 | 9 份 `efficiency_raw.csv` |
| 接管 | `tab_takeover.tex` | 两对场景 × 三 seed | `contract_full_judge_2026-11-14.json` + `contract_pair2_judge_2026-11-15.json` |
| 门禁 | `tab_gates.tex` | 两 judge JSON 的门判定 | 同上两份 judge JSON |
| 瞬态 | `tab_transient.tex` | IQR 与 min–max 列 | `transient_sensitivity_2026-11-25.json` |
| 地图构成 | `tab_map_composition.tex` | 地图组成分解 | `contract_cost_analysis_2026-11-15.json`（h2） |

**表内 provenance 头**：每张 `.tex` 前若干行是生成器写入的源路径 + sha256 短哈希，
`do not edit by hand`。判读这些表时以表头 sha256 为准。

### 1.3 已知 provenance 陈旧项（★ 交付前须处置）

**2026-11-28 资产索引核查发现**：全部 8 张表的 provenance 头里，`[sens]` 一项记录的
sha256 是 `a11532f2d976`，但磁盘（及 HEAD）上的
`paper3/results/evidence/transient_sensitivity_2026-11-25.json` 实际 sha256 是
`35b63a5cdd1c`。

- **成因**：表在 `0bb6bde04`（2026-11-25 16:52）生成；之后该 JSON 在 `fa972be5d`
  （同日 21:46，「敏感性 JSON 增效应量段」）被改写，表未随之重新生成。
- **影响面**：重新跑生成器后逐文件 diff 实测，8 张表**各只有 1 行注释变化**，
  **表格数字零改动**（`git diff` 逐行核对）。
- **处置**：论文三 v049 已投稿（硬约束 ⑩），**不改动论文三源文件**。在毕业论文里
  引用这 8 张表时，provenance 以本索引 + 实际 JSON 的 sha256 为准，并在第 5 章
  首次引用处加一条脚注说明。若审稿人要求重新生成，跑一次
  `python scripts/paper3_bpw/gen_eval_tables.py` 即可，数字不变。

### 1.4 第 5 章的关键数字 → 工件路径

| 数字 | 值 | 工件 |
|---|---|---|
| 装置自差（确定性关） | +96.8% | `paper3/results/evidence/device_floor_3090_2026-11-05.md` |
| 装置自差（确定性全开） | +65.3% | `paper3/results/evidence/device_gate_probe_3090_2026-11-05.md` |
| 接管场景对 | pair1 = crowd2→crowd3（854 帧）；pair2 = crowd2→crowd（928 帧） | `contract_full_judge_2026-11-14.json` + `contract_pair2_judge_2026-11-15.json` |
| 前置守卫触发次数 | 0 | 同上（`gates.integrity` 段） |
| 帧数锚 | 854（crowd3）/ 928（crowd）/ 895（crowd2 建图件） | 逐 run `per_frame_ape.csv` 行数实测 |

详细口径与读法见 `02_resources/assets_numbers/README.md`。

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

### 2.2a 无本仓生成器的图（8 张）

`ch3_reliability_signal`、`ch3_map_appearance`（MMM2027 PDF 裁切）、
`ch4_rd_curves`、`ch4_dyn_cost`、`ch5_guard_takeover`、`ch5_contract_architecture`、
`ch5_cost_transient`、`ch5_map_appearance`（跨仓复制）。
这 8 张图在毕业论文仓内无法一键重生成，源头分别是
`/data/RoGS-SLAM`、`/data/RoGS-Map`、`monogs-ours/papers/paper3/figs/`。
矢量原件：第 3 章两张在 `01_small_papers/MMM2027/figures/` 下可直接替换。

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
| 图 1.1 四条线索的空缺与三项工作的对应 | `03_main/figure_src/fig1_gaps.py`（matplotlib 框图，非数据图） |
| 图 1.2 三研究内容的系统定位 | `03_main/figure_src/fig1_architecture.py`（matplotlib 框图，非数据图） |

2026-11-28 修正：图内标签曾与现役工作不符（研究内容二写成 SWBA、三写成致密化），
已按第 1 章 §1.3 重写并与正文/摘要/结论逐字对齐。

### 2.5 图生成器清单（本仓 5 个脚本，覆盖 10 张图）

| 脚本 | 产出 |
|---|---|
| `fig1_gaps.py` | 图 1.1 |
| `fig1_architecture.py` | 图 1.2 |
| `ch3_figs.py` | 图 3.2、3.4 |
| `ch4_figs.py` | 图 4.1、4.2、4.3、4.5 |
| `ch5_figs.py` | 图 5.3、5.5 |

其余 8 张见 §2.2a，无本仓生成器。

## 三、抽检记录（2026-11-28 实测）

对 paper3 来源的 5 张图与 8 张表执行「重跑生成器、比对文本」抽检，全部通过：

| 抽检项 | 操作 | 结果 |
|---|---|---|
| 5 张图重生成 | 逐个跑 `fig_*.py` | 全部正常产出；provenance JSON **逐字节不变**；PDF 仅元数据时间戳不同（字节数相同），`pdftotext` 抽出的文本**逐字相同** |
| 8 张表重生成 | 跑 `gen_eval_tables.py` | 全部正常产出；仅 `[sens]` 注释行 sha256 变化，数字行零改动 |

本仓 `figure_src/` 的 5 个脚本（覆盖 10 张图）未做同等严格抽检；
其中 `ch3_figs.py`、`ch4_figs.py` 依赖 `/data/RoGS-SLAM`、`/data/RoGS-Map`
与 `resources/baselines/` 的路径，跨机复跑前需先确认这些路径存在。

复跑命令（在 `monogs-ours/` 根目录）：

```bash
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/fig_intro_teaser.py
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/fig_guard_takeover.py
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/fig_contract_architecture.py
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/fig_map_appearance.py
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/fig_cost_transient.py
/data/conda_envs/monogs-ours/bin/python scripts/paper3_bpw/gen_eval_tables.py
```

注意：重跑会改写 `monogs-ours` 工作区（PDF 时间戳 / 表注释）。抽检完须
`git checkout -- papers/paper3/` 还原，保持论文三 v049 提交状态干净。
