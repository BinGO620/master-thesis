# 中期检查报告版本索引（append-only；最新版 = 末行）

> **归档方式**：一版 = 一次 git 提交加一个标签，不另存拷贝。演化记录就是提交历史，任何一版都能取回或逐行比较。
> 只提交本目录，不用 `git add -A`。
>
> **稿子怎么改**：`midterm_check_report.md` 自 v1 起直接手改，它是唯一可编辑的文件。
> `tools/build_md.py` 只用于最初建稿，目标文件存在时一律拒绝覆盖（要覆盖须显式 `--force`），手改不会丢。
>
> **每改一轮做四件事**：改稿子首行的稿次和日期；提交；打标签；在下表追加一行。

```bash
cd /data/master-thesis
git add 05_submission/school_forms/midterm_form
git commit -m "midterm vN：这一版改了什么" -- 05_submission/school_forms/midterm_form
git tag midterm-vN

# 看演化
git log --oneline -- 05_submission/school_forms/midterm_form
# 比较任意两版
git diff midterm-v1 midterm-v2 -- 05_submission/school_forms/midterm_form/midterm_check_report.md
# 取回某一版的稿子
git show midterm-v1:05_submission/school_forms/midterm_form/midterm_check_report.md > /tmp/midterm_v1.md
```

| 版本 | 日期 | 改了什么 | 标签 |
|---|---|---|---|
| v1.8 | 2026-12-14 | 删去开头“需要说明的是…这不是保守…最差的那一格”那段自我辩护式的说明，换成一句平实的交代；边界本来就在三项内容里写着 | `midterm-v1.8` |
| v1.7 | 2026-12-14 | 给“三个时刻”那段补一个长句（前一环的误差会沉淀进下一环），长短句平衡 | `midterm-v1.7` |
| v1.6 | 2026-12-14 | 把“三个时刻”那一句拆成短句，读起来不那么堵 | `midterm-v1.6` |
| v1.5 | 2026-12-14 | 栏④开头三段重写为叙述口吻（原写法是填表口吻：“各对应一篇小论文”“所以下面报告的是”）；内容与数字未变 | `midterm-v1.5` |
| v1.4 | 2026-12-14 | 栏④按字段含义重排：开头补研究定位（不以刷高指标为目标，以给定条件下结论能否成立为判据）；新增“总体进展”小节，原“学位论文撰写进度”上移并入；每项内容按“已有做法与要回答的问题、做法、进展与结果、阶段性结论与成果形式”重写，每项开头给出已有做法的缺口。正文实质数字由 104 个减到 54 个，其余交给图表。图表与栏⑤⑥⑦未动 | `midterm-v1.4` |
| v1.3 | 2026-12-14 | 栏④加深表述：开头补三项内容的组织线索（同一张地图的三个时刻）与继承关系；研究内容一补权重形式、稳健尺度、受控对照；研究内容二补解剖四条、学习型压缩器对照、为何放离线、修复机制、理论对照、适用范围；研究内容三补三句解读。新增 25 个数字均已在源文件逐条核对。同时更正图 B2 图例（K=关键帧覆盖、R=鲁棒重加权、L=可靠性信号），柱高不变。正文与表格未动 | `midterm-v1.3` |
| v1.2 | 2026-12-14 | 11 张图全部重画：示意图（A1、B1、C1、D1、E1）用中文重绘；数据图（B2、C2、D2、D3、D4）从源 JSON 重画；两张渲染对比（B3、C3）拆面板重排。每张图同时输出 png（300 dpi）/ pdf（矢量）/ svg（PPT 用）。脚本见 tools/redraw_figs.py、tools/draw_schematics.py，源数据写在脚本头部。正文与表格未动 | `midterm-v1.2` |
| v1.1 | 2026-12-14 | 中期题目改为新题目、栏②填开题题目；栏⑤标题改用官方表措辞；检查日期按 12 月 15 日。目录改名 midterm_form，归档移到 school_forms 之外 | `midterm-v1.1` |
| v1 | 2026-12-13 | 首个完整稿。栏①至栏⑦正文，11 图 13 表，三项研究内容各 3 图；数据表由源文件转出并逐表做过数字对源。中期题目定为“动态场景三维高斯泼溅 SLAM 的鲁棒跟踪、地图压缩与跨会话复用研究” | `midterm-v1` |
