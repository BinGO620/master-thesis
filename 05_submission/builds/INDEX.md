# 毕业论文构建版本索引（append-only；最新版 = 末行）

> 每一版都对应一个**源 commit**，且该 commit 已包含该版正文。
> 重建方式：`git worktree add /tmp/x <commit> && cd /tmp/x/03_main && ./build.sh`，
> 产出的 PDF 应与本目录同名归档件的 `pdftotext` 输出一致。
>
> 封版入口 = `03_main/tools/snapshot.sh`。它强制工作区干净且产物不旧于源码，
> 因此每条记录都满足上面的可重建条件。
>
> 归档件含 PDF 与 DOCX 两份：PDF 是排版真身，DOCX 是交付底稿（pandoc 每次
> 转换的 XML 与时间戳都会变，不可由 PDF 反推）。

| 版本 | 封版日期 | 源 commit | 页数 | PDF md5 | DOCX md5 | 备注 |
|---|---|---|---|---|---|---|
| v001 | 2026-12-01 | b86075a2 | 102 | 02970521 | 1d92b7e2 | v001 封版：六章成文并完成文本打磨（星号事故清除、摘要五段式重构、1.3 与第 6 章因果推导式改写、三章引言承接句润色）；102 页、18 图 27 表、86 条文献零僵尸、零 error/undefined/overfull |
