# WORKFLOW — 仓库分工与同步方式（2026-11-01 定稿；2026-12-17 更新）

## 一句话

**monogs-ours 永远是唯一做实验的地方；三个发布仓（RoGS-SLAM / RoGS-Map / RoGS-Takeover）是"发布快照"——里程碑到点才同步，平时不碰；master-thesis 只做学位论文与学校提交件。**

```
日常研究（论文3 等）          里程碑触发                    发布快照
┌─────────────────┐   ┌──────────────────────┐   ┌──────────────────┐
│  monogs-ours     │──▶│ 从对应 commit 同步      │──▶│ RoGS-SLAM        │
│  research/r3_    │   │ 代码/配置/测试/复现文档  │   │ RoGS-Map         │
│  takeover/ 等    │   └──────────────────────┘   │ RoGS-Takeover    │
└─────────────────┘                              └──────────────────┘
```

## 仓库分工（2026-12-17 现行）

| 路径 | 角色 | 状态 / 说明 |
|---|---|---|
| `/data/monogs-ours` | **实验主仓**：代码、配置、results、research/、全部历史 | 唯一做实验的地方；不作发布仓 |
| `/data/RoGS-SLAM` | 研究内容一发布快照 | MMM 2027 已录用（camera-ready 已交付） |
| `/data/RoGS-Map` | 研究内容二发布快照 | CVM 2027 在审；论文二源唯一真身在 `papers/paper2/` |
| `/data/RoGS-Takeover` | 研究内容三发布快照 | 现行稿拟投 MVA。**快照尚未同步到现行 rewrite 代码**（见下方「已知缺口」），同步前暂不可称可复现代码包 |
| `/data/master-thesis` | 学位论文（LaTeX）+ 学校提交件 | 大论文在 `03_main/`；中期检查报告 Word 在 `05_submission/school_forms/midterm_form/` |
| 已归档 | RoGS-Densify（早期研究内容三·时间感知致密化） | **2026-11-27 停线**；仓已移出 `/data/`，在 `/data/archive/02_retired_projects/RoGS-Densify_2026-12-13/` |

**论文源归属**：论文一（MMM 2027）在 master-thesis `01_small_papers/MMM2027/`；论文二（CVM 2027）的源唯一真身在 RoGS-Map `papers/paper2/`（master-thesis 的 `01_small_papers/CVM2027/` 是冻结副本，只读）；论文三（跨会话地图接管，拟投 MVA）在 monogs-ours `research/r3_takeover/paper/rewrite/`（发布仓只含代码复现）。

三项研究内容的 `research/` 目录：`r1_mmm2027/`（RoGS-SLAM）、`r2_cvm2027/`（RoGS-Map）、`r3_takeover/`（RoGS-Takeover）。

## 平时（论文三照旧）

在 monogs-ours：`research/r3_takeover/work/NEXT_SESSION.md` 进门 → 预注册先行 → 账本登记
（`research/r3_takeover/work/DECISIONS.md`）；写作入口 = `research/r3_takeover/paper/rewrite/CLAIMS.md`
（现行稿 **v010**，2026-12-31，23 页 / 7 图 / 9 表，源提交 `89f94b975`，指纹 `7021175a8182`）。发布仓平时不动。

## 三类触发时机（才动发布仓）

| 时机 | 目标仓 | 动作 |
|---|---|---|
| 论文三阶段成果（判决落地 / 投稿 / 返修） | **RoGS-Takeover** | 从 monogs-ours 同步快照（见下）；同步前先补已知缺口 |
| 论文二审稿返修 | RoGS-Map | **直接在仓内改**：论文源唯一真身 = `RoGS-Map/papers/paper2/`；改后重跑表生成器 + 门禁；若需新实验 → 回 monogs-ours 跑，结果经同步进入 |
| 写大论文某章 | master-thesis | 数字从对应仓 `results/*/evidence/` 取（各章来源见其 README）；里程碑冻 `04_archive/` |

> ⚠ 2026-11-27 起，**RoGS-Densify 已停线**，不再作为论文三（研究内容三）的同步目标；
> 现行目标仓是 **RoGS-Takeover**。任何把论文三指向 RoGS-Densify 的文字均为过期描述。

## 同步怎么做（四步；2026-12-17 现行）

**旧工具已退役**：原 `/data/monogs-export/` 的 manifest 拷贝流水线
（`copy_by_manifest.py` / `gate.sh` / `manifests/*.yaml`）已停用并整体归档到
`/data/archive/02_retired_projects/monogs-export_2026-12-14/`（RoGS-Densify 已停线、
RoGS-Map 已定稿）。**不要再去执行 `manifests/rogs_densify.yaml`。**

**保留在版本管理里的同源机检**：`monogs-ours/scripts/config_parity_check.py`
（配置逐字节同源 + 主干代码同源），当前覆盖 **RoGS-SLAM / RoGS-Map**；
**不含 RoGS-Takeover**（缺口登记在 `DISCIPLINE.md`「独立研究仓复现性」）。

现行发布仓同步（里程碑触发，手工四步）：

```bash
# 1. 从 monogs-ours 对应 commit 按清单拷代码/配置/测试/复现文档到发布仓
#    （严禁未登记裁剪的覆盖式重灌；主干有真实改动时，先按该仓 PROVENANCE.md
#     的裁剪表重放手术，再拷）
# 2. 过闸（三件必跑）：
python /data/monogs-ours/scripts/config_parity_check.py   # 若该仓在覆盖内（目前 SLAM/MAP）
cd <发布仓> && pytest tests/ -q                           # 该仓门禁基线
#    + 一次 40 帧冒烟，数字对上仓内 evidence
# 3. 更新该仓 PROVENANCE.md：源 commit、裁剪清单、同步记录
# 4. commit → push
```

**RoGS-Takeover 已知缺口**（同步前必须补，登记在 `DISCIPLINE.md`
「独立研究仓复现性」）：其 PROVENANCE 记录的源 commit `3d9cfb6e5` 早于现行 rewrite
的 `rigid_T` / `apply_rigid_transform`；仓内缺 `scripts/`、`submodules/`、
`datasets/`、`setup_env.sh`；`config_parity_check.py` 未覆盖。

## 三条铁律

1. **发布仓里不做实验**——所有实验回 monogs-ours；发布仓只收"已判据确认"的成果。
2. **数字零手抄**——大论文引用数字一律出自对应仓 evidence/manifest，注明批次。
3. **每次同步/重拷后必跑同源检查与门禁**——覆盖式复制会复原手工删除/修改
   （2026-11-01 RoGS-Map 事故教训，见其 PROVENANCE「事故记录」）；不在 parity
   覆盖内的仓（如 RoGS-Takeover）以该仓 pytest 门禁 + 与源 commit 对比为准。

## 复现性现状（2026-12-17 核对）

- RoGS-SLAM：Table 1 逐位重算 32/72 命中（maskfree 列 18/18）；余 35 格为外部方法列
  （结构性无工件）+ 5 格 BONN combined 待查 3090 工件。
- RoGS-Map：论文 PDF 8 表 239/239 数字全命中；284 门禁全绿。
- RoGS-Takeover：快照停在 2026-12-10 commit `49dd2bf`（源 commit `3d9cfb6e5`，早于
  现行 rewrite 的 `rigid_T`），未同步现行代码；同步前不可称可复现代码包。
- 配置同源（`config_parity_check.py` 实测 2026-12-17）：RoGS-SLAM 47/47 YAML 一致、
  RoGS-Map 347/347 一致；两仓 `combined_prune/method.yaml` 一致；主干差异 6 个全部
  在预期白名单内。
- RoGS-Densify：2026-11-27 停线，2026-12-13 归档；不再参与对账（`PARITY_INCLUDE_DENSIFY=1`
  仅考古用）。

## master-thesis 备注

大论文 `03_main/`（LaTeX，99 页，真字体）；中期检查报告只维护 Word
`05_submission/school_forms/midterm_form/陈彬-中期检查报告.doc`（学校官方 .doc 模板版；md 内容稿已退役），
docx→PDF 用 `wps2pdf`（`/data/tools/wps2pdf/README.md`）。
