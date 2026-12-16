# 术语表

同一概念全文只用一种译法。新术语先加到这里再用，避免同一篇论文里
「动态物体」「运动目标」「移动对象」混着写。

## 核心术语

| 英文 | 中文 | 说明 |
|---|---|---|
| SLAM | 同时定位与地图构建 | 首次出现给全称，之后用 SLAM |
| 3D Gaussian Splatting (3DGS) | 三维高斯泼溅 | 首次给全称 |
| Gaussian map | 高斯地图 | 指 SLAM 运行时或运行后存下来的那个高斯表示 |
| Dynamic scene | 动态场景 | 不写「动态环境」，全文统一 |
| Rigid scene flow | 刚性场景流 | 与「观测光流」相对 |
| Optical flow | 光流 | |
| Reliability weight | 可靠性权重 | 不写「可信度权重」 |
| Keyframe | 关键帧 | |
| Tracking | 跟踪 | 与 localization 区分：localization 译「定位」 |
| Mapping | 建图 | 不写「地图构建」（首次全称里已用） |
| Densification | 致密化 | |
| Pruning | 剪枝 | |
| Primitive | 基元 | 高斯地图中的单个高斯；章内不写「点」「高斯」（可数单个体时） |
| Densification dose | 剂量 | 梯度阈值决定的单轮致密化新增量，2026-11-08 ch5 用 |
| Churn (turnover ratio) | 周转率 | 剪枝删除量与致密化新增量之比，2026-11-08 ch5 用 |
| Clone / split | 克隆 / 分裂 | 致密化算子，章内用中文 |
| Lifecycle | 生命周期 | 指高斯的产生与删除过程 |
| Ledger | 账本 | 逐基元的状态字段集合（关键帧归属、观测计数、生命周期归属、静态字段），2026-11-14 ch5 用；与 5.2/5.4 旧义的「记账」（剪枝/新增比）区分，2026-11-14 关卡② 消歧 |
| Guard | 守卫 | 运行期基数不变量检查，不一致即报错终止（fail-loud），2026-11-14 ch5 用 |
| Session | 会话 | 一次连续运行的 SLAM 过程；跨会话指两次独立运行之间，2026-11-14 ch5 用。多会话与跨会话同义，题目与关键词用「多会话」 |
| Map maintenance | 地图维护 | 一次会话内地图成形之后对既有地图的再加工，包括形态分析、压缩与离线修复；不指运行期持续吸收新观测的地图更新（2026-12-16 题目口径） |
| Multi-session map reuse / takeover | 多会话（跨会话）地图复用与接管 | 新会话载入旧会话保存的地图并按新会话坐标系继续建图；区别于路标点或位姿图层面的重定位与回环，后者不处理逐基元状态与地图坐标系（2026-12-16 题目与关键词口径） |
| Lineage | 谱系 | ① `lineage_id`：单个基元的来源标记，决定它是否作为候选（见「生命周期」节）；② 「参数谱系 / 账本谱系」：某族张量在多次变异之后的版本沿革。**两个含义必须靠上下文区分**，第 5 章讨论缺陷时一律写成「参数谱系」「账本谱系」，不单独用「谱系」 |
| Session boundary / takeover | 会话边界 / 接管 | 接管 = 新会话载入旧会话地图并继续建图，2026-11-28 ch5 用 |
| Pose | 位姿 | |
| Trajectory | 轨迹 | |
| ATE (Absolute Trajectory Error) | 绝对轨迹误差 | |
| RPE (Relative Pose Error) | 相对位姿误差 | |
| Ablation | 消融 | |
| Baseline | 基线 | 不写「基准」，基准指 benchmark |
| Benchmark | 基准 / 评测集 | 看语境 |
| Protocol | 协议 | 指实验协议 |
| Seed | 随机种子 | |
| Run | 跑批 / 一次运行 | |
| Regime | 场景类型 / 情形 | ⚠ 这个词的中文不好定，见下 |

## 需要留意的几个

**Regime。** 小论文里指「场景的难易类型」，如纯物体、混合移动体、人群。
直接译「机制」是错的（那是 mechanism）。译「场景类型」或「情形」都可，
但全文只能选一个。暂定「场景类型」。

**Mask-free。** 小论文的核心卖点之一，「不使用语义分割掩码」。
译「无掩码」或「不依赖语义掩码」。暂定「无掩码」，首次出现时加一句解释。

**Bundle / Combined configuration。** 指把几个组件组合在一起的配置。
译「组合配置」。

## 机构与数据集

| 英文 | 写法 |
|---|---|
| BONN RGB-D Dynamic | BONN 动态数据集 |
| TUM RGB-D | TUM RGB-D 数据集 |
| Replica | Replica 数据集 |
| MonoGS | 保留英文，指 Matsuki 等的方法与本仓库基座 |
| RoGS-SLAM | 保留英文，指本人第一篇小论文的方法 |
| RGD-SLAM / SplaTAM / Co-SLAM 等 | 保留英文原名 |
