# 录音指引 — MMM 2027 MPV（Paper 826, RoGS-SLAM）

旁白由你本人录制（英文，约 295 词）。我这里负责画面、字幕、剪辑、混音与合成。

## 一、要录什么

按 `NARRATION.md` 的 **8 段**，**每段录一个文件**，放到 `audio/`：

```
audio/seg01.wav
audio/seg02.wav
...
audio/seg08.wav
```

- 也可以整段一次录完——存成 `audio/full.wav`（或 .m4a/.mp3）即可，我按稿子里的句子切分；
  但**分段更稳**：哪段念错只重录哪段。
- 格式不必纠结：**48 kHz 单声道 WAV 最好**；手机语音备忘录的 `.m4a` / `.mp3` 我也能读，
  脚本用 ffmpeg 解码。**每段录完别剪辑**，首尾多留 0.5 秒静音就行。
- 结束后检查 `audio/` 里 8 个文件都在。

## 二、怎么录

- **环境**：安静房间，关窗、关空调/风扇；手机放桌上或手持距嘴 ~20 cm；避免对着墙壁对面吹气。
- **设备**：手机自带「语音备忘录」即可（iPhone 选"无损"更好）；电脑+耳麦也可以。
- **语速**：正常、平稳，像给同行讲自己的工作；目标 ~140 词/分钟。
  **不用卡秒数**——每段实际多长我按录音排分镜（总片长 2:00–2:10 即可）。
- **发音**：看 `NARRATION.md` 顶部的「How to read」（RoGS-SLAM 读作“rogs-slam”，
  pt2 = “P-T-two”，office0 = “office zero”，0.0806 逐位读，BinGO620 逐字母）。
- **念法**：一次念完一句，句号处稍停；破折号 `—` 停半秒。**不用刻意加重每个数字**，
  自然读清即可（数字在屏幕上同时出现）。
- **重录**：某句磕巴就整段重录一遍，覆盖同名文件。

## 三、录完告诉我什么

回一句「录好了」即可（或贴出缺哪段）。我会：

1. 自动按每段录音长度重排分镜（字幕按词数比例切分，与语音同步）；
2. 去首尾静音、整体响度归一到约 −18 dBFS、峰值限幅；
3. 合成 `out/826_MPV.mp4`（1920×1080, 30 fps, H.264 + AAC，faststart）；
4. 跑 `ffprobe` 质检 + contact sheet + 音频报告 `review/audio_report.md`，你完整看一遍确认。

## 四、常见问题

| 问题 | 处理 |
|---|---|
| 录错了 | 直接覆盖 `audio/segNN.wav` 重录 |
| 只有手机 m4a | 直接放到 `audio/segNN.m4a`，脚本会认 |
| 忘了留前后静音 | 无所谓，脚本自动裁掉首尾静音并加 0.12 s 缓冲 |
| 某段比目标长/短很多 | 没关系；总时长超 2:10 脚本会警告，到时把该段语速稍提或我裁字幕 |
| 不想念网址 | 可跳过最后一句，留字幕即可（跟我说一声） |
| 想先看画面再录 | 先打开 `out/preview_silent.mp4`（按目标时长排的无声预览）对稿 |
| 重录整条 | 放 `audio/full.wav` 并告诉我「用 full」 |

## 五、命令（我这边跑，你不用管）

```bash
cd /home/cb/data/master-thesis/01_small_papers/MMM2027/mpv
PY=/data/conda_envs/monogs-ours/bin/python

$PY build_mpv.py --write-narration     # 改了稿子后重生成 NARRATION.md
$PY build_mpv.py --mode silent         # 无声预览 out/preview_silent.mp4
$PY build_mpv.py --mode final          # 需 audio/seg01..seg08 齐全，出 out/826_MPV.mp4
```

`--mode final` 若缺段会**拒绝出片**并列出缺哪些 `segNN`（退出码 2），不会默默降级。
