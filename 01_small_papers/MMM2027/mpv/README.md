# MMM 2027 MPV — Paper 826 (RoGS-SLAM)

MMM 2027 首次要求每篇录用论文交一条约 2 分钟的 HD 多媒体展示视频（MPV）。
官方：**不是录播口头报告**，是用图示/动画/屏幕文字讲清核心思路的剪辑短片；
MP4（H.264 + AAC）、1920×1080、文件名 `PaperID_MPV.mp4`。
**截止 2026-12-18 23:59 AoE = 北京时间 12 月 19 日 19:59。**

- 官方页：https://mmm2027.net/mpv.html
- 提交（Option A，Gmail 直传）：https://forms.gle/DXPq8CyDs28dQBga6 （`bin25981@gmail.com`）
- ConfTool paper ID：**826**
- Presentation mode：**Online**
- 论文标题：*RoGS-SLAM: Robust Gaussian Splatting SLAM in Dynamic Environments via Reliability-Guided Weighting*
- 通讯作者（上传前与作者确认用哪一位）：Jie Su `ise_suj@ujn.edu.cn` 或 Jing Zhang `ise_zhangjing@ujn.edu.cn`

## 状态（2026-12-17）

| 项 | 状态 |
|---|---|
| 旁白稿 `NARRATION.md` | ✅ 8 段，295 词（preview 用目标时长；终版时长由用户音频决定） |
| 用户音频 `audio/seg01..seg08.mp3` | ✅ 已提供（音色克隆合成，8 段 mp3 24 kHz 单声道，原始合计 155.7 s） |
| `build_mpv.py` | ✅ 终版：**AUDIO_TEMPO=1.18**（保音高）把 2:35 压到 2:12；**字幕边界对齐录音停顿**；段间滑动转场 / 段内斜切擦除；其余动画同前 |
| **终版 `out/826_MPV.mp4`** | ✅ 已生成 —— **131.86 s (2:12)**，23.8 MB，1920×1080, 30 fps, h264 yuv420p, AAC 48k 单声道, faststart，8 项 ffprobe 全过；平均响度 −18.0 dB，峰值 −3.9 dB |
| 无声预览 `out/preview_silent.mp4` | ✅ 已重建（121.0 s, 20.2 MB，同终版转场） |
| 提交 Option A 表单 | ✅ 已提交并获组委会确认（提交 2026-12-18 11:30 CST = 03:30 UTC，早于 23:59 AoE 截止；paper ID 826，Online，`826_MPV.mp4`） |

## 目录

```
mpv/
├── README.md              本文件
├── NARRATION.md           英文旁白稿（8 段 + 发音提示 + 屏幕内容）
├── RECORDING.md           录音指引（历史；已按音色克隆音频出片）
├── build_mpv.py           动画分镜/字幕/音频/编码/质检，一体化
├── audio/                 seg01..seg08.mp3（用户音色克隆旁白，保持原样）
├── assets/                （预留）
├── out/
│   ├── preview_silent.mp4   无声预览（目标时长 121 s）
│   └── 826_MPV.mp4          **提交件**（2:12，带旁白）
└── review/
    ├── contact_826_MPV.jpg / ffprobe_826_MPV.json / audio_report.md
    └── contact_preview_silent.jpg / ffprobe_preview_silent.json
```

## 命令

```bash
cd /home/cb/data/master-thesis/01_small_papers/MMM2027/mpv
PY=/data/conda_envs/monogs-ours/bin/python

$PY build_mpv.py --write-narration   # 改稿后重生成 NARRATION.md
$PY build_mpv.py --mode silent       # 无声预览 → out/preview_silent.mp4（~80 s）
$PY build_mpv.py --mode final        # 需 audio/seg01..seg08 齐全 → out/826_MPV.mp4
$PY build_mpv.py --stills 12,48,90   # 抽任意秒数的单帧到 review/stills/ 目检
```

`--mode final` 缺段会列出缺失段并以退出码 2 拒绝出片。总时长不在 110–135 s 打印 WARNING。
**音频处理链**：ffmpeg 解码→`atempo=1.18`（保音高加速）→裁首尾静音（留 0.12 s）→段 RMS 归一到 −22 dBFS→
整轨归一到 −18 dBFS RMS、峰值 ≤0.89→AAC 192 kbps 48 kHz。各段之间留 0.40 s 尾巴。
**字幕计时**：先在段内按词数比例估句子边界，再在 `--mode final` 下吸附到录音里最近的停顿
（`detect_pauses`/`snap_cue_bounds`，容差 0.9 s）。终版吸附结果（段内秒）：
seg1 5.42→4.76；seg2 6.75→7.05、13.5→12.91；seg3 7.46→7.03；seg4 10.74→11.45；
seg7 5.56→5.53、13.25→13.7；seg8 5.08→4.84、11.08→11.34、13.38→13.47。

## 终版时间轴（826_MPV.mp4，2:12）

| 段 | 起止 (s) | 时长 | 句界（段内 s） |
|---|---|---|---|
| 1 | 0.00–14.34 | 14.3 | 4.76（全屏视频→标题卡） |
| 2 | 14.34–29.51 | 15.2 | 7.05、12.91 |
| 3 | 29.51–45.72 | 16.2 | 7.03（Fig 1→Fig 2） |
| 4 | 45.72–64.80 | 19.1 | 11.45 |
| 5 | 64.80–80.35 | 15.5 | — |
| 6 | 80.35–96.81 | 16.5 | — |
| 7 | 96.81–113.45 | 16.6 | 5.53、13.70 |
| 8 | 113.45–131.85 | 18.4 | 4.84、11.34、13.47（散点→结尾卡） |

段间为 0.35 s 滑动转场；段内 Fig1→Fig2、散点→结尾卡为斜切擦除；句界处字幕同步吸附。

## 分镜（动画版，与目标时长版相同；句界随录音吸附）

| 段 | 画面动画 |
|---|---|
| 1 | 全屏 BONN balloon 行人视频→标题卡：RoGS-SLAM 左滑入、作者/单位渐显、两张统计磁贴自下弹入并计数（39–147 cm、≈1.5 cm），右侧小窗视频持续播放 |
| 2 | 真实 balloon 帧左右对照：左（detect & discard）动态掩膜橙色淡入→灰色蒙版→整块画叉；右（trust by consistency）RAFT 光流箭头循环流动 + 蓝色软权重脉动；底部两行公式随句出现 |
| 3 | Fig 1 的 K/R/D/L 框依次高亮脉冲→Fig 2 的 obs/rigid/dis/eflow/s 五框依次高亮，末了弹“floor 0.10 · attenuated, never removed”徽章 |
| 4 | Fig 3 五格从左到右擦除式揭示→vanilla 面板放大嵌入（橙框）→撤下→四张数字卡依次上滑并计数（2.2–2.3 cm、86–147 cm、4.0 GB、12.1→3.1） |
| 5 | 从 `wpa_factorial_readout.json` 重画柱状图：5 组逐组生长、误差棒/方向圈到位；“120 runs · 0 of 5”徽章上滑 |
| 6 | 重画同流对照柱状图逐根生长，柱顶数值；pt2 提示框（51.07 vs 45.37）；右栏 2 of 4 / 4 of 4 计数卡带逐序列 ✓/✗ 小票 |
| 7 | 三个终点条自 0 伸展、数值滚动（+0.0806 / −0.0248 / −1.42）；第三句弹横幅“A pose claim must name its endpoint.” |
| 8 | 散点逐点弹出（18+5 held-out）、灰带+τ 线、右栏阈值徽章依次出现→蓝底结尾卡：静态行、claim 句、Thank you 逐行滑入，GitHub 网址打字机式出现 |

## 口径核对（画面/字幕里的每个数字，对照 camera-ready `paper_rev1_camera_ready/body.tex`）

| 片中数字 | 出处 | 备注 |
|---|---|---|
| 39–147 cm / ≈1.5 cm | Intro (line 6), Table 1 | balloon 39.3；crowd/crowd2 86.5/147.5；静态 ≈1.5 |
| 2.2–2.3 cm | Intro (line 12), Table 1 | **combined（带语义 mask）**，crowd/crowd2；片中标题与卡片均标 combined |
| 86–147 cm | 同上 | unmodified MonoGS backbone |
| 4.0 GB | Table 1 (4.0±1.0) | combined；mask-free 3.4 |
| 12.1 vs 3.1 cm | Fig 3 面板（图内标签） | balloon：mask-free 12.1、combined 3.1 |
| 120 runs = 8×5×3 / 0 of 5 | Sec. 5.2 | 逐格数值读 `deliverable/evidence/wpa_factorial_readout.json` |
| 2 of 4 / 51.07 vs 45.37 / 4 of 4 | Sec. 5.4, Fig 5a | 逐 seed 值来自 `make_fig5_controlled_comparison_v6.py`（已转写核对） |
| +0.0806 cm/frame, 1.22× | Sec. 5.6, Fig 6 | per-frame dynamic penalty |
| −0.0248 cm, 1.38× | 同上 | coherent amplitude |
| −1.42 cm, 4.0× | 同上 | full-trajectory ATE（原值 −1.4157） |
| 0.222–1.572 vs 1.717–2.980 | Sec. 5.5, Fig 5b | mask-free RPE 两组不重叠；散点值来自 fig5 脚本转写 |
| 3.82 vs 0.368 cm | Limitations 3, Replica office0 | 静态场景退化 |
| “We claim no state-of-the-art accuracy.” | Intro line 24 / Abstract | 逐字 |

## 制作说明

- 画面：PIL 生成 1920×1080×30 fps。缓动 `ease_out`/`ease_in_out`、`prog`/`window`/`mix` 淡入；
  段间 `slide_transition`（推入 0.35 s）；段内 `blob_transition`（斜切擦除）；字幕 0.18 s 淡入淡出。
- 真实动态素材：BONN balloon `rgb`（438 帧），按 `associations.txt` 把 rgb stem 映射到 depth stem 后读同 stem 的
  `dynamic_mask/*.png` 与 `flow_raft/*.npy`；光流叠加每 10 帧抽一帧预渲染（IDEA_IDX=160 面板，780×585）。
  掩膜为 `build_dynamic_mask.py` 产出的**评估参照**（非方法运行期输入）；片中仅作“哪里是 mover”的示意。
- 图表数据源（不手改数值）：段 5 `wpa_factorial_readout.json`；段 6 `make_fig5_controlled_comparison_v6.py` 的
  `SEED_ATE`；段 7 `make_fig6_pose_endpoints_v5.py` 的 `ENDPOINTS`；段 8 fig5 的 `DEV`/`HELD`/`TAU`/`BAND`。
- 论文原图（只读）：`../figure_src/fig1_pipeline_v7.png`、`fig2_reliability_v6.png`、`fig3_map_comparison_v6.png`
  （md5 与 `../figures/*.pdf` 对齐）；高亮框坐标由填充色连通域审计得出。
- 视频：libx264 CRF 18, preset medium, yuv420p, `-movflags +faststart`。
- 质检：`check_output()` 8 项 check 写 `review/ffprobe_*.json`；`contact_sheet()` 每 4 s 一帧拼 4×8 图；
  `--stills t1,t2` 输出单帧到 `review/stills/`（用完清理）。
- 注意：**字幕/卡片/图表上的数字改动必须同步改 `SEGMENTS` 与对应数据表，并回查 `body.tex`。**

## 提交记录

| 日期 | 事项 |
|---|---|
| 2026-12-17 | 调研官方要求；建 `mpv/`；写 `NARRATION.md`、`RECORDING.md`、`build_mpv.py`；出初版无声预览（静态图文版） |
| 2026-12-17 | 用户反馈“像死板 PPT+字幕”→ 动画化重做（真实光流/掩膜动画、重画生长条形图、逐格揭示、放大嵌入、计数、字幕淡入淡出）；重出无声预览 121 s |
| 2026-12-17 | 收到用户音色克隆旁白 8 段 mp3（原始 155.7 s）→ `AUDIO_TEMPO=1.18` 压到 2:12；字幕边界吸附录音停顿；段间/段内改为滑动/斜切擦除转场；出 **`out/826_MPV.mp4`**（2:12，23.8 MB，ffprobe 8 项全过，响度 −18 dB）；重建 silent preview |
| 2026-12-18 | 用户 11:30 CST（03:30 UTC，AoE 截止前约 32 小时）经 Option A 表单提交 `826_MPV.mp4`（paper ID 826, Online） |
| 2026-12-20 | 组委会回复确认已收到 MPV 提交 → **MPV 流程正式收口**（无需口头报告 / 海报 / 现场活动，注册为 Online） |
