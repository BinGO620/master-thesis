# 旧第 5 章归档：生命周期一致性契约主线（2026-12-13）

## 为什么归档

第 5 章原主线是「生命周期状态一致性契约与跨会话地图接管」，权威源为
`monogs-ours/papers/paper3/` 的 TVC 投稿件 v049（19 页）。

2026-12-05 该稿被 The Visual Computer **编辑评估拒稿**（未附外审意见，
Submission ID `3b9c76e3-4779-42b4-bf3e-9f99be20f688`）。拒稿三条意见：
(a) 契约主要是通过重建优化器修复**实现特定的记账缺陷**；
(b) **账本一致不等于几何一致**；
(c) 轨迹误差分析对**先验误差如何传播**洞见有限。

此后研究内容三经 S1→S2→C1→C3→C4 系列实验转入新主线，新稿建立在
`monogs-ours/papers/paper3_rewrite/`（8 章 / 5 表 / 4 图 / `CLAIMS.md` F0–F8），
题目 = *Coordinate Correction for Cross-Session 3DGS Map Takeover*。

**关键定性变化**：契约从「第一贡献」**降为使能件，不进贡献栏**（拒稿意见 a）。
主贡献改为双失效源分解、坐标修正协议与接管代价的界。

## 归档内容

| 文件 | 说明 |
|---|---|
| `ch5_study3_contract_mainline.tex` | 旧第 5 章全文（11,465 汉字，6 图 8 表） |
| `ch5_study3_snapshot_2026-12-13.tex.bak` | 同日快照副本（含 TVC 退稿注记那两行） |
| `tab_takeover.tex` / `tab_gates.tex` / `tab_transient.tex` / `tab_map_composition.tex` | 旧章 4 张外置表 |
| `ch5_*.pdf` / `ch5_*.png` | 旧章 4 张图（契约架构 / 守卫接管 / 代价瞬态 / 地图外观） |

## 旧章哪条口径被证伪（重要，勿再引用）

旧章把 `BX` 臂称为「载入**位置正确**的先验图」。2026-12-06 的坐标设计审查
（`paper3/results/evidence/coord_design_audit_2026-12-06/COORD_DESIGN_REVIEW.md`）
证明：`BX` 实际**未施加坐标修正**（`rigid_T` 为 null）。

旧表 `tab_takeover.tex` 的 BX 读数 3.0202 / 2.8831 / 3.0843，与新稿
`tab_rw_crossarm` 的 **uncorrected** 臂 3.020 / 2.883 / 3.084 是同一组数字。
⇒ 旧章的「接管代价」当时量到的主要是**未修正坐标**的代价，不是契约或接管的固有代价。

因此旧章的以下表述不得在新章沿用：
- 「载入位置正确」的 BX 定义
- 以 BX−BE 作为「接管代价」的读法
- 会话级 ATE 增量 1.3～1.6 cm 这一组数（那是 BX−BE，属未修正臂）

## 可继续使用的内容

- 契约形式化（三族张量基数相等、三条变异路径、三层执行机制）→ 新章作为**使能件**保留，篇幅压到约一小节
- 载入路径缺陷的脱机重放（S0–S3 基数链：20408 / 5822 / 25503）→ 新章作为「状态失效」的证据保留
- 一致性校验零触发、计数修复为零 → 仍成立，作为「状态层已排除」的前置
- 图 `ch5_guard_takeover.pdf` 的 (a) 分图（缺陷重放）→ 可复用
- 图 `ch5_contract_architecture.pdf` → 可复用，作为使能件示意

## 不再使用

- `tab_gates.tex`（C-J1/J3/J4/J5 门判定）→ 判据体系属旧叙事
- `tab_transient.tex`（IQR 与 min–max 的旧口径）→ 新稿 `tab_rw_transient` 取代
- `tab_map_composition.tex` → 新稿谱系表取代
- 图 `ch5_cost_transient.pdf`、`ch5_map_appearance.pdf` → 新稿 fig3/fig4 取代
- 探针级位移对照（C-J4）与 0.6 m 口径 → 新叙事不再以此为主判据

## 旧致密化章

更早的致密化主线已在 `04_archive/ch5_densification_2026-11-28/`，与本次归档无关。
