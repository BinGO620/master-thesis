# master-thesis

硕士学位论文写作区 + 论文史档案。

**《面向动态场景的三维高斯泼溅 SLAM 地图可靠构建与复用研究》**
（2026-12-21 题目定稿；系统改题申请待提交，中期报告 Word 待同步新题目，见文末「待决」）

## 项目定位与约束

- 作者：陈彬；导师：苏洁；专业：计算机科学与技术；方向：视觉 SLAM。
- 学术型硕士，大论文要求**三个研究内容**；**系统本身不作为研究内容**。
- 写作约束以 `03_main/WRITING_RULES.md` 为最高规则，动笔前必读。
- 禁止在开头、中间、结尾反复重申同一论述，不为「严谨」做公式化重复。
- 会议论文不直接搬入大论文（改写纪律见 `03_main/OUTLINE.md` 六）。

## 当前状态（2027-01-01，v012）

| 项 | 数值 |
|---|---|
| 页数 | 71 页（A4，真实字体 SimSun/SimHei/KaiTi/Times New Roman；v012 压缩，原 v011 为 95 页） |
| 正文 | 约 3.2 万汉字（`check_style.py` 六章合计约 31,700 字） |
| 图 | 20 张 |
| 表 | 27 张 |
| 参考文献 | 77 条，**全部被正文引用**（零僵尸条目） |
| 编译 | 零 error、零 undefined 引用、**零 overfull box**、bibtex 零 warning |
| 交付物 | `03_main/build/main.pdf`、`03_main/build/thesis.docx`（质量门通过） |
| 版本归档 | git tag `thesis-v001`…`thesis-v010` + `05_submission/builds/INDEX.md`（一版一行）。看某版用 `git worktree add /tmp/x thesis-vNNN`，比较两版用 `git diff thesis-vA thesis-vB -- 03_main/` |
| 进度 | 题目定稿、致谢定稿、附录整理（v006）；目录学术化（v007）；英文扉页与封面字段对齐官方模板、声明合并同页（v008）；题目改为「面向动态场景的三维高斯泼溅 SLAM 地图可靠构建与复用研究」（v010）；2027-01-01 按定稿目录重组全书 + 第 5 章同步论文三 v010 + 第 6 章压成 3 节（v011，95 页）；**2027-01-01 全文压缩至 71 页（v012）**：第 1/2/6 章重写压缩、三条研究内容只删重复段落与讨论/小结复述、删表 1.1（与图 1.1 重复）、图表题注收紧、浮动体与参考文献间距收紧；方法/公式/结果表/结论未删 |

## 三项研究内容 ↔ 四个代码仓

论文的三项研究内容各对应一篇会议/期刊论文，各有一个公开的发布快照仓
（快照仓只收已判据确认的成果，实验一律在主仓 `monogs-ours` 做）。

| 章 | 研究内容 | 层 | 小论文 | 状态 | 代码仓 |
|---|---|---|---|---|---|
| 第 3 章 | 动态场景下的可靠性引导观测处理 | 观测层 | MMM 2027 | **已录用**（camera-ready 已交付） | [RoGS-SLAM](https://github.com/BinGO620/RoGS-SLAM) |
| 第 4 章 | 动态场景高斯地图的表示、压缩与离线修复 | 地图层 | CVM 2027 | **在投** | [RoGS-Map](https://github.com/BinGO620/RoGS-Map) |
| 第 5 章 | 跨会话地图接管的坐标修正与代价界 | 状态层 | MVA（主选） | **v010 可投，待投稿**（`monogs-ours/research/r3_takeover/paper/rewrite/`，2026-12-31；23 页 / 7 图 / 9 表）；TVC v049 于 2026-12-05 编辑评估退稿，未附外审意见 | [RoGS-Takeover](https://github.com/BinGO620/RoGS-Takeover) |

### 已停线（不构成本论文的研究内容）

| 仓 | 内容 | 状态 |
|---|---|---|
| [RoGS-Densify](https://github.com/BinGO620/RoGS-Densify) | 时间感知致密化（早期研究内容三） | **2026-11-27 停线**：装置自差 96.8%（关确定性）/ 65.3%（开确定性）高于待测效应量，该轴上厘米级臂间差不可判。仓保留作探索记录 |

> 早于 2026-11-28 的任何文档若把研究内容三写成「时间感知致密化」或把第 5 章
> 指向 RoGS-Densify，均为过期描述。旧第 5 章全文已归档到
> `04_archive/ch5_densification_2026-11-28/`。
>
> **2026-12-13 起**：研究内容三再次换线（TVC 拒稿后），第 5 章改为「坐标修正与
> 代价界」。旧契约主线归档 `04_archive/ch5_contract_2026-12-13/`。凡把第 5 章写成
> 「契约主线」的文档均为过期描述。

### 本地目录约定（2026-11-30 起）

`/data/` 下五个仓并列，前四个是长期维护对象，第五个是实验大本营：

| 路径 | 角色 | 维护方式 |
|---|---|---|
| `/data/RoGS-SLAM` | 研究内容一（MMM 2027 已录用） | **独立可复现**，本地 ↔ GitHub 双向 |
| `/data/RoGS-Map` | 研究内容二（CVM 2027 在投） | 同上 |
| `/data/RoGS-Takeover` | 研究内容三（发布快照；现行稿 v010 拟投 MVA，快照未同步） | 同上 |
| `/data/master-thesis` | 毕业论文 | 同上 |
| `/data/monogs-ours` | **实验大本营**（唯一做实验的地方） | 按需取用与查阅；不作发布仓 |

**独立可复现的含义**：三个研究内容仓各自带代码、配置、回归测试与复现文档
（`README.md` + `REPRODUCING.md` + `PROVENANCE.md`），可以在不访问
`monogs-ours` 的前提下 clone、建环境、跑出论文主张对应的读数。

**已知的非自足部分**（如实登记，不视为缺陷）：

| 项 | 说明 |
|---|---|
| 逐 run 原始数据 | 三个仓均不含 `results/**`（体量 10–20 GB 级）。跑批数据在 `monogs-ours/results/`，按 `PROVENANCE.md` 的路径指针回查 |
| 内部研究记录 | 判决件、预注册件、账本、会话笔记留在 `monogs-ours`，属研究过程记录，不进发布仓；TVC 的逐帧轨迹另作 Online Resource 1 随稿提交 |
| CUDA 子模块 | `diff-gaussian-rasterization` 与 `simple-knn` 不 vendor，按 `REPRODUCING.md` 从上游 clone |
| 数据集 | Bonn RGB-D Dynamic / TUM RGB-D 由用户自行下载，仓内只留 `datasets/` 链接位 |

> 因此「独立可复现」指**代码与协议层自足**（读论文主张所需的一切都能在仓内找到
> 入口），不指**产出层自足**（重新产出全部原始读数需要 `monogs-ours` 的数据）。

### 继承关系

```
RoGS-SLAM（可靠观测）→ RoGS-Map（地图表示与维护）→ RoGS-Takeover（地图复用/跨会话接管）
```

- RoGS-Map 的 baseline 臂 = RoGS-SLAM 的完整方法。
- RoGS-Takeover 的实验臂继承同一方法平台。
- 三环是**同一张地图在三个时刻**的处理：成形之前的输入、成形之后的形态、被复用时如何被接受。

## 目录（真身 vs 副本）

| 路径 | 身份 | 说明 |
|---|---|---|
| `03_main/` | **唯一真身** | 大论文：`main.tex` + `chapters/`（六章）、`OUTLINE.md`、`WRITING_RULES.md`、`TERMS.md`、`ASSETS.md`、`figures/`、`tables/`、`figure_src/` |
| `01_small_papers/MMM2027/` | **唯一真身** | 论文一 camera-ready 工作区（编译/图/交付物/evidence）；代码复现见 RoGS-SLAM |
| `01_small_papers/CVM2027/` | **冻结副本** | 论文二源已迁至 **RoGS-Map `papers/paper2/`**（唯一真身），本目录只读，勿改 |
| `02_resources/` | 参考资料 | 审稿分析、学校模板、资产副本（`assets_figures` / `assets_tables` / `assets_numbers`）、三篇论文原始 bib。⚠ `assets_tables` 与 `assets_figures` 是早期快照，**数字真身是 `03_main/tables` 与 `03_main/figures`**，两处已不同步，引用以 `03_main` 为准 |
| `05_submission/` | **唯一真身**（2026-11-10 建） | 学位流程提交件：`school_forms/` = 中期检查材料；`builds/` = 论文版本索引（INDEX.md，一版一行；版本内容在 git tag 里，不存二进制） |
| `04_archive/` | 历史快照 | 两篇小论文的 v0–v6 版本链、旧第 5 章两代（致密化、契约）、Markdown 时代写作区、已废止的会话交接件（只增不改） |

根目录的 `README.md`（本文件）是唯一总入口；`WORKFLOW.md` 是仓库分工与发布仓同步说明（2026-12-17 更新）。

## 各章 ↔ 证据链

每章的数字与判据件在对应代码仓库内（`results/` + `evidence/`）。大论文引用时按
`03_main/OUTLINE.md` 的口径纪律注明批次与来源仓，不把数字搬进本仓。

| 章 | 权威源 | 说明 |
|---|---|---|
| 第 3 章 | `/data/RoGS-SLAM/results/evidence/` | `table1_18seq_ate.csv`（18 序列）由 `verify_table1.py` 重算核对；因子消融见 `wpa_factorial_*` |
| 第 4 章 | `/data/RoGS-Map/results/` + `papers/paper2/tables/` | R33 主表 / R-D / 修复 L3 的单一事实源；基线库聚合见 `monogs-ours/results/paper2_fulltable/evidence/` |
| 第 5 章 | `monogs-ours/research/r3_takeover/paper/rewrite/` + `results/paper3_probe/` | `CLAIMS.md` F0–F12 为唯一主张源；9 表由 `gen_rewrite_tables.py` 直出；7 图由 `gen_rewrite_figures.py` 直出并带 sha256 provenance |

**跨章数字纪律**：第 3 章（MMM 批次，4 场景）与第 4 章（CVM 批次，7 序列）的读数
不可直接并列；第 5 章的残余读数只与同会话自建的种子极差相比，不与第 3、4 章的数字并列。批次差异在结论章（`ch6`）
有显式交代。

## 编译与导出

```bash
cd 03_main && ./build.sh          # 大论文 → build/main.pdf
cd 03_main && ./tools/to_docx.sh  # → build/thesis.docx（含质量门）
cd 03_main && ./tools/snapshot.sh "备注"          # 打 tag thesis-vNNN + 追加 INDEX 一行

# 论文一 camera-ready
cd 01_small_papers/MMM2027/paper_rev1_camera_ready && \
  TECTONIC=/data/conda_envs/tex/bin/tectonic ./build.sh
```

`tectonic` 与 `pandoc` 不在 PATH，路径为 `/data/conda_envs/tex/bin/`。
本机 `~/.fonts/` 已装 SimSun（`simsun.ttc`）、SimHei（`SimHei.ttf`）、KaiTi（`simkai.ttf`）
与 Times New Roman，编译自动采用这些真字体；`ujnthsis.sty` 的 zhsong 字族也已指向
SimSun，封面、页眉、题注、目录等显式 `\songti` 处不再回退 FandolSong。

**docx→PDF（WPS 版式）**：LibreOffice 已卸载（分页与 Word/WPS 不一致）。
中期检查报告等 docx/doc 的 PDF 导出用 `wps2pdf`（WPS RPC 无界面转换，版式以 WPS 为准）：

```bash
wps2pdf 05_submission/school_forms/midterm_form/陈彬-中期检查报告.doc -o /tmp/out
```

安装位置、依赖与踩坑记录见 `/data/tools/wps2pdf/README.md`。

## 提交约定

提交粒度沿用 `monogs-ours/DISCIPLINE.md` 的「最小单元原则」：写完一节、定稿一张图、
收口一个阶段，就是一个 commit，不攒批。**一律用 `git add <显式路径>`，禁用 `git add -A`。**

| 做完什么 | 提交什么 |
|---|---|
| 大论文写完一节 | `03_main/chapters/` + 同步改过的 `OUTLINE.md` / `refs` |
| 小论文改到里程碑 | `01_small_papers/<篇名>/` 下改动的源、图、交付物 |
| 版本收口 | 先 commit，再跑 `snapshot.sh`（它要求工作区干净），然后 `git push origin HEAD --tags` |
| 新增参考文献 | `03_main/refs/references.bib` + `ASSETS.md` 登记 |

**什么不进 git**：`build.sh` 一条命令即可重建的中间件（`.gitignore` 有完整规则）——
LaTeX 的 `aux/log/blg/out/toc`、`build/`、`__pycache__`、`figure_src/` 下 matplotlib
顺带导出的 `png/svg`。例外：`main.bbl` 入库（期刊源码包要求）；
`01_small_papers/MMM2027/figure_src/fig2_renders/` 的原始渲染图入库（脚本跑不出来，
须重跑实验才能再生）。判据一句：删了能否只用本目录 + `build.sh` 复原。

## 纪律

- 两篇小论文的会议源与大论文章节的关系见 `03_main/OUTLINE.md` §六（会议论文不直接搬入）。
- 数字零手抄：正文每个实验数字都要能追到具体工件（`WRITING_RULES.md` 六）。
- `04_archive/` 只增不改：每到一个里程碑整份冻结快照。
- 论文版本链以 **git tag + INDEX** 为准（2026-12-13 起）：`git tag -l 'thesis-*'` 列出版本，
  `05_submission/builds/INDEX.md` 一版一行；不再保存 PDF/DOCX 副本，需要时由 commit 重建。
- MMM2027 camera-ready 硬截止 2026-11-01，交付后不动 `deliverable/`。

## 待决

| 事项 | 现状 |
|---|---|
| **题目变更流程** | 已定稿为「面向动态场景的三维高斯泼溅 SLAM 地图可靠构建与复用研究」，与开题题目**不同**。中期报告 Word 仍为旧题名，待作者在 Word 中同步栏① 题目、栏③ 变更原因末句与栏⑤ 方向表述；系统改题申请待提交（英文题名：*Research on Reliable Map Construction and Reuse for 3D Gaussian Splatting SLAM in Dynamic Scenes*；5 个关键词不变） |
| **英文扉页** | 已按官方模板补出整页（`03_main/frontmatter/en_title.tex`，九个段落齐全）。英文题目已按 2026-12-21 新题名改为 *Research on Reliable Map Construction and Reuse for 3D Gaussian Splatting SLAM in Dynamic Scenes* |
| **封面三个空值** | 分类号、合作导师、答辩时间留空，集中在 `cover.tex` 文件头的 `\newcommand`；填值后中文封面与英文扉页同步生效 |
| **Word 套模板** | `thesis.docx` 是 pandoc 转换稿，须在 Word 里套官方模板、更新目录、核对公式与图表编号 |
| **签名与查重** | 声明页签名、导师签字、正式查重、答辩申请，均属学校流程 |
| **研究内容三投稿** | 目标 MVA（Machine Vision and Applications）。现行稿 **v010**（2026-12-31，23 页，摘要 247 词，源提交 `89f94b975`，指纹 `7021175a8182`）已可投；投稿件在 `monogs-ours/research/r3_takeover/evidence_data/submission/`；**未投**（待作者在 EM 完成上传与声明） |
| **附录第二篇署名** | 论文二 CVM 2027 为匿名投稿件，作者列表无法核实，现为「陈彬，苏洁」；若张菁为共同作者需补 |
| **第 5 章同步论文三 v010** | ✅ 已完成（2027-01-01）：第 5 章按 v010 重写，9 表 8 图齐全，n=5、残余 0.09–0.14、代价 1.17–1.42 等已入稿 |
