# 中期检查报告版本索引（append-only；最新版 = 末行）

> **归档方式**：一版 = 一次 git 提交加一个标签，不另存拷贝。演化记录就是提交历史，任何一版都能取回或逐行比较。
> 只提交本目录，不用 `git add -A`。
>
> **稿子怎么改**：`midterm_check_report.md` 自 v1 起直接手改，它是唯一可编辑的文件。
> `tools/build_md.py` 是 v1 的生成器，发现稿子被手改过就拒绝覆盖，所以手改不会丢。
> 确实需要重新生成时，先提交当前稿子，再运行 `python3 tools/build_md.py --force`（会盖掉手改）。
>
> **每改一轮做四件事**：改稿子首行的稿次和日期；提交；打标签；在下表追加一行。

```bash
cd /data/master-thesis
git add 05_submission/school_forms/midterm_2026-12-14
git commit -m "midterm vN：这一版改了什么" -- 05_submission/school_forms/midterm_2026-12-14
git tag midterm-vN

# 看演化
git log --oneline -- 05_submission/school_forms/midterm_2026-12-14
# 比较任意两版
git diff midterm-v1 midterm-v2 -- 05_submission/school_forms/midterm_2026-12-14/midterm_check_report.md
# 取回某一版的稿子
git show midterm-v1:05_submission/school_forms/midterm_2026-12-14/midterm_check_report.md > /tmp/midterm_v1.md
```

| 版本 | 日期 | 改了什么 | 标签 |
|---|---|---|---|
| v1 | 2026-12-13 | 首个完整稿。栏①至栏⑦正文，11 图 13 表，三项研究内容各 3 图；数据表由源文件转出并逐表做过数字对源。中期题目定为“动态场景三维高斯泼溅 SLAM 的鲁棒跟踪、地图压缩与跨会话复用研究” | `midterm-v1` |
