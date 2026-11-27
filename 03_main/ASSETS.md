# 资产索引（ASSETS）

> 本文件是毕业论文所有图、表、关键数字的**可追溯索引**。每一行必须能按
> 「源 → 生成器 → 数据」三点走通：任取一张图，用生成器脚本能重新生成，
> 且抽出的文本与入库版本一致。
>
> 状态：**第 5 章（研究内容三）已完成**（2026-11-28）；第 3、4 章待建。
>
> 数字零手抄纪律（`WORKFLOW.md` 铁律 2）：本索引里的数字一律指出自哪个
> 工件文件，不复制数值本体——数值本体在源工件里，避免两处维护。

## 一、第 5 章资产（来源仓 = `monogs-ours`，对应 TVC 论文 v049）

章归属说明：第 5 章改写为「生命周期状态一致性契约与跨会话地图接管」，
以 `papers/paper3/`（TVC 投稿件 v049）为权威源。下表 5 图 8 表**全部**归第 5 章。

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

## 二、待建部分（第 3、4 章）

| 章 | 权威源 | 状态 |
|---|---|---|
| 第 3 章 | `/data/RoGS-SLAM`（MMM 2027 录用） | 图/表索引**未建** |
| 第 4 章 | `/data/RoGS-Map/papers/paper2/`（CVM 2027 在投） | 图/表索引**未建** |

第 4 章现有表 4.1~4.4 是手写嵌在 `chapters/ch4_study2.tex` 里的（数字来自
`RoGS-Map/papers/paper2/tables/*.tex` 的程序化提取）。按本索引纪律，后续应把
生成器与源工件登记进来——**待办**。

## 三、抽检记录（2026-11-28 实测）

按方案验收标准「任取一张图能用脚本重新生成且文本一致」执行，全部通过：

| 抽检项 | 操作 | 结果 |
|---|---|---|
| 5 张图重生成 | 逐个跑 `fig_*.py` | 全部正常产出；provenance JSON **逐字节不变**；PDF 仅元数据时间戳不同（字节数相同），`pdftotext` 抽出的文本**逐字相同** |
| 8 张表重生成 | 跑 `gen_eval_tables.py` | 全部正常产出；仅 `[sens]` 注释行 sha256 变化，数字行零改动 |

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
