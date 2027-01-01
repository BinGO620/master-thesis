# 毕业论文资产整理方案（2026-11-28 立项，用户拍板 A）

> **载体定位（用户 2026-11-28 明确）**：LaTeX 只作**写作与版本控制载体**，
> 供 AI 写作、编译看效果；最终由**用户自己在 Word 排版交付**，从编译出的 PDF
> 复制文字与图片。因此模板以「写起来顺手、编译稳定」为准，不追求与学校 .doc 逐像素一致。

## 零、两个已定前提

| 事项 | 决定 |
|---|---|
| 模板 | **保留现有 LaTeX**（`ctexbook` + `ujnthsis.sty`，照学校官方 .doc 抄参数，已能编译 42 页） |
| 第五章 | **改写为「生命周期状态一致性契约与跨会话地图接管」**，以现役论文三（TVC v049）为准；原致密化章归档 |

## 一、三个研究内容的定稿映射

| 章 | 研究内容 | 权威源 | 状态 |
|---|---|---|---|
| 第 3 章 | 可靠性引导的动态观测处理 | `/data/RoGS-SLAM`（MMM 2027 录用） | 章节已写 243 行 |
| 第 4 章 | 高斯地图的表示、压缩与离线修复 | `/data/RoGS-Map/papers/paper2/`（CVM 2027 在投，**源真身**） | 章节已写 275 行 |
| 第 5 章 | **生命周期状态一致性契约与跨会话接管** | `monogs-ours/papers/paper3/`（TVC v049） | **需改写**：现有 359 行是致密化，归档 |

**第 5 章的旧内容处置**：`ch5_study3.tex`（359 行，致密化实证表征）整体移入
`04_archive/ch5_densification_2026-11-28/`，**不删**。唯一保留进新第 5 章的素材是
「测量下限」一小节：同 config 同 seed 重跑 +96.8%、确定性套件全开仍 +65.3%
⇒ 该硬件上 cm 级臂间差不可测。它作为**为什么不做那类对比**的依据，
证据在 `monogs-ours/paper3/results/evidence/device_floor_3090_2026-11-05.md` 与
`device_gate_probe_3090_2026-11-05.md`。

## 二、目标资产结构

```
master-thesis/
├── 03_main/                      ← 只放"要编译进论文的东西"
│   ├── chapters/                 ch1..ch6，一章一文件
│   ├── figures/                  ★只放定稿图（pdf，按章前缀命名）
│   ├── tables/                   ★新增：表 tex（按章前缀命名）
│   ├── refs/references.bib       ★合并三篇论文去重后的并集（估算 89 条）
│   ├── ASSETS.md                 ★新增：每个图/表的来源、生成器、数据、归属章
│   └── OUTLINE.md                更新：三章定稿映射 + 第五章改写说明
├── 02_resources/
│   ├── assets_figures/           ★图 + 生成脚本副本 + provenance 快照
│   ├── assets_tables/            ★表生成器 + 输入判据件
│   ├── assets_numbers/           ★关键数字 → 工件路径对照表
│   └── refs_pool/                ★三篇论文原始 bib（不合并，留档）
└── 04_archive/                   旧版论文、markdown 时代、致密化章
```

## 三、四步执行顺序

### 第 1 步：修模板 warning（半天内）

`build.sh` 编译时报 `Maybe incorrect paper size specified`。查 `ujnthsis.sty` 的
`\geometry` / `\paperwidth` 设置，与学校 .doc 的 A4（21×29.7cm）核对后修正。
验收：`./build.sh` 零 warning，42 页。

### 第 2 步：建资产索引（核心，1–2 天）

**先做论文三部分**（它与章节归属无关，可立即开工）：

| 资产 | 源 | 生成器 | 数据 |
|---|---|---|---|
| Fig. 1 teaser | `papers/paper3/figs/intro_teaser.pdf` | `scripts/paper3_bpw/fig_intro_teaser.py` | 两份判读 JSON 的 integrity 段 |
| Fig. 2 guard/takeover | `guard_takeover.pdf` | `fig_guard_takeover.py` | `contract_w1_repro/` + 两判读 JSON |
| Fig. 3 architecture | `contract_architecture.pdf` | `fig_contract_architecture.py` | prereg §1 逐字锚点 |
| Fig. 4 appearance | `map_appearance.pdf` | `fig_map_appearance.py` | `render_metrics_seed0/` |
| Fig. 5 transient | `cost_transient.pdf` | `fig_cost_transient.py` | `contract_cost_analysis_*.json` |
| Table 1 baselines | `sections/tables/tab_baselines.tex` | `gen_eval_tables.py` | 13 方法 × 3 属性 |
| Table 4 efficiency | `tab_efficiency.tex` | 同上 | 9 份 `efficiency_raw.csv` |
| Table 5 takeover | `tab_takeover.tex` | 同上 | `contract_full_judge_*.json` |
| Table 6 gates | `tab_gates.tex` | 同上 | 两 judge JSON |
| Table 7 transient | `tab_transient.tex` | 同上 | `transient_sensitivity_*.json` |
| Table 8 mapcomp | `tab_map_composition.tex` | 同上 | `contract_cost_analysis_*.json` h2 |

**验收**：`ASSETS.md` 里每一行都能按「源 → 生成器 → 数据」三点走通，
任取一张图能用脚本重新生成且文本一致。

### 第 3 步：合并参考文献（半天）

三个 bib：论文三 30 条 / 论文二 31 条 / 大论文现有 63 条。按 key 去重后约 89 条。
**规则**：key 冲突时以**出版页核实过的那份**为准（论文三的 bib 有 Crossref 核实注释）；
GB/T 7714 样式由 `refs/gbt7714-numeric.bst` 负责，不需改 bib 格式。
原始三份全部存 `02_resources/refs_pool/` 留档。

### 第 4 步：第五章改写（主体工作，3–5 天）

**新第 5 章结构**（对齐 TVC 论文的 §3–§5）：

```
5.1 引言：从"地图如何在会话间存活"切入
5.2 生命周期状态一致性契约
    5.2.1 契约状态（P/L/O 三族）
    5.2.2 三条变异路径（append / prune / load）
    5.2.3 三层执行（守卫 / 回归套件 / 计数自愈）
5.3 缺陷定位与修复（单行根因 + 一等公民化）
5.4 跨会话接管实验（两对场景、三 seed、零守卫触发）
5.5 代价分析（ATE 增量 + 收敛瞬态）
5.6 边界与可判性（含致密化线的测量下限一小节）
5.7 小结
```

**改写纪律**（沿用 `OUTLINE.md` §六）：不翻译粘贴英文、数字重新核对工件、
单序列结果不推广、边界条件展开写。

### 第 5 步：理顺 to_docx（用户交付用）

> 2027-01-01：用户决定不再维护 docx，导出工具 `tools/to_docx.sh`、`flatten.py`、`check_docx.py`、`make_docx_pngs.py` 已删除，本节仅作历史记录。

`03_main/tools/to_docx.sh` 现有流程需实测一遍：pandoc 转 docx 时公式、图表、
交叉引用能否保留。目标不是完美还原，而是**给用户一个可复制的基线**——
用户最终在 Word 里手工排版，工具只需保证文字与图片完整搬过去。

## 四、版本控制约定

- 每章一个 commit，commit message 写清「章节 + 做了什么 + 数字来源」
- 大改（如第五章重写）开分支 `ch5-contract`，完成后合 main
- 归档一律 `git mv` 到 `04_archive/{语义}_{YYYY-MM-DD}/`，**不删**
- 归档目录需有自己的 `readme.md` 说明冻结范围与替代物

## 五、验收清单

| 项 | 判据 |
|---|---|
| 编译 | `./build.sh` 零 warning，页数稳定 |
| 资产可追溯 | `ASSETS.md` 每行三点齐全，抽检 3 张图能重生成 |
| bib | 合并后无重复 key，GB/T 7714 渲染正常，引用无 undefined |
| 第 5 章 | 与 TVC v049 数字逐一对应，无致密化旧内容残留 |
| 归档 | 旧 ch5 与 markdown 时代内容已在 `04_archive/`，有 readme |

## 六、数据是否足够

用户要求「数据尽量完整，不够就补实验」。当前判断：

| 章 | 数据充足度 | 缺什么 |
|---|---|---|
| 第 3 章 | 充足 | —（MMM 2027 已录用，4 场景） |
| 第 4 章 | 充足 | —（CVM 2027 在投，7 序列） |
| 第 5 章 | **基本充足** | 可选补强：「先验质量→瞬态」因果实验（约半天 GPU）。**注意方向**：必须用**提高**建图迭代数造"低质量先验"，不能用降低——本仓 itr 扫描判决已证降迭代数反而使 ATE 更低（同机 itr 50/150/300 的 ATE 严格递增 10.66→13.59→18.91） |

**建议**：先按现有数据完成第 5 章改写；若审稿意见要求因果证据，再补那个实验，
届时新数据同时进论文与毕业论文。
