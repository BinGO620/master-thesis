# 关键数字 → 工件路径对照

> 纪律（`WORKFLOW.md` 铁律 2 + `WRITING_RULES.md` 六）：论文正文每个实验数字
> 都要能回答「它来自哪条命令 / 哪个文件 / 哪一列」。本文件是这张对照表。
>
> 用法：写正文时先把数字记在这里（连同工件路径与口径），再从本表抄进正文；
> 正文数字与本表不一致即为错误。**本表只记路径与口径，不复制完整读数表**。

## 第 5 章（研究内容三，源仓 `monogs-ours`）

### 5.1 装置可判性（为什么不做臂间精细对比）

| 数字 | 值 | 工件 | 口径 |
|---|---|---|---|
| 同 config 同 seed 重跑自差（确定性关闭） | +96.8% | `paper3/results/evidence/device_floor_3090_2026-11-05.md` | online 高斯数极差，3090 |
| 同 config 同 seed 重跑自差（确定性全开） | +65.3% | `paper3/results/evidence/device_gate_probe_3090_2026-11-05.md` | 同上，R2 = 丙坐实 |
| 装置门带宽与自差的关系 | 门带宽 << 自差 | `paper3/results/evidence/prereg_device_gate_2026-11-05.md` Part A | ⇒「自差内不可判」 |

**口径红线**：这两个数字是**装置分辨率的证据**，不是本文方法的成绩。写入
第 5 章时只能出现在「为什么不做那类对比」的边界说明里，不得进贡献栏。

### 5.2 跨会话接管

两对场景的**先验→续行**结构（2026-11-28 逐 run 目录核实）：

| 对 | 先验地图 | 续行序列 | 帧数 | 判读 JSON |
|---|---|---|---|---|
| pair1 | crowd2（建图件） | crowd3 | 854 | `contract_full_judge_2026-11-14.json` |
| pair2 | crowd2 | crowd | 928 | `contract_pair2_judge_2026-11-15.json` |

| 数字 | 值 | 工件 | 口径 |
|---|---|---|---|
| 接管 run 数 | 每对 3 seed | 两份 judge JSON 的 `runs` 段 | BE/BX/BCneg 三臂 |
| 守卫触发次数 | 0 | 同上 `gates.integrity` 段 | 前置守卫 |
| 帧数锚 | 854（crowd3）/ 928（crowd）/ 895（crowd2 建图件） | 逐 run `per_frame_ape.csv` 行数实测 | 三序列全长 |

**帧数须按序列读，不可按表序推断**：854 = crowd3、928 = crowd、895 = crowd2。
判读器各自带 `--expect-frames` 锚（如 pair2 的 `--expect-frames 928`），
见 `contract_pair2_verdict_2026-11-15.md` §四.4。

## 第 3 章（研究内容一，源仓 `RoGS-SLAM`）

状态：**待建**。权威源 `/data/RoGS-SLAM`（MMM 2027 录用，4 个 BONN 动态场景）。
建表时要写明批次，且**不得与第 4 章的 7 序列数字混排**（`OUTLINE.md` §二）。

## 第 4 章（研究内容二，源仓 `RoGS-Map/papers/paper2/`）

状态：**待建**。权威源 = `/data/RoGS-Map/papers/paper2/`（CVM 2027 在投，
7 个 BONN 序列）。现有 `chapters/ch4_study2.tex` 里的表 4.1~4.4 数字来自
`RoGS-Map/papers/paper2/tables/*.tex` 的程序化提取，逐格核验记录见
`RoGS-Map/PROVENANCE.md`。

## 写作时的三条自检

1. **口径**：这个数字是仪器口径还是部署 async 口径？两者永不混引（`DISCIPLINE.md`
   「测量口径」6 + `P3-D2-030`）。
2. **跨机**：绝对值是否跨机并列？跨机差随序列长度放大 84×（`P3-D2-032`），禁并列。
3. **分母与样本量**：比较两个方法时写清分母和 n（`WRITING_RULES.md` 六）。
