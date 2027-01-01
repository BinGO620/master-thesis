# 毕业论文版本索引（append-only；最新版 = 末行）

> **本文件只记索引，不存文件。** 每一版都对应一个 git tag `thesis-vNNN` 和一个源
> commit，正文、图、表都在那个 commit 里。要看某一版，checkout 出来重新编译即可；
> 要比较两版，直接用 `git diff`。不再保存 PDF / DOCX 副本——它们能由 commit 重建，
> 而 PDF 内嵌创建时间戳、本身不可逐位复现，存副本没有比较价值。
>
> 封版入口 = `03_main/tools/snapshot.sh`。它要求工作区干净且能编译通过，
> 然后打 tag 并往本文件追加一行。

## 怎么用

**看某一版**（不切当前工作区，推荐）：

```bash
git worktree add /tmp/v7 thesis-v007
cd /tmp/v7/03_main && ./build.sh        # → /tmp/v7/03_main/build/main.pdf
# 用完删掉：git worktree remove /tmp/v7
```

要切换当前工作区的话：

```bash
git checkout thesis-v007                # 看历史版
git checkout main                       # 回到主线
```

**比较两版**——看源码级差异：

```bash
git diff thesis-v006 thesis-v007 -- 03_main/          # 该版全部改动
git diff thesis-v006 thesis-v007 -- 03_main/chapters/ # 只看正文
git diff thesis-v006 thesis-v007 --stat               # 只看改了哪些文件、增删行数
```

**看某一版改了什么**（tag 消息里有一段摘要）：

```bash
git show thesis-v007 --stat             # 该版提交涉及的文件
git tag -n99 -l 'thesis-*'              # 列出所有版本及摘要
```

**比较两版之间隔了哪些提交**：

```bash
git log --oneline thesis-v006..thesis-v007
git range-diff thesis-v006..thesis-v007  # 若中间有 rebase/amend，用它对照
```

## 版本表

| 版本 | tag | 日期 | 提交 | 页数 | 改了什么 |
|---|---|---|---|---|---|
| v001 | `thesis-v001` | 2026-12-01 | b86075a2 | 102 | 六章成文并完成文本打磨：星号事故清除、摘要五段式重构、1.3 与第 6 章因果推导式改写、三章引言承接句润色；18 图 27 表、86 条文献零僵尸 |
| v002 | `thesis-v002` | 2026-12-01 | ccfabec2 | 102 | 页眉根因修复（`\@evenhead` 残留）+ 守卫改一致性校验并加定义 + 删致密化辩护段 + 图 1.1 图注去说明书腔 + 摘要因果串接 |
| v003 | `thesis-v003` | 2026-12-01 | e486fa34 | 102 | 摘要改国标三段式（目的与方法／结果／结论），中英各占一页 |
| v004 | `thesis-v004` | 2026-12-04 | 02840e3e | 101 | 第一批机械修错（四问／主语／图注轴与数量级／五通道／SAM2／序列名／交叉引用 8 处／Umeyama 统一／表 5.8 中文化）+ 文献合并 86→78 + 摘要最小 diff |
| v005 | `thesis-v005` | 2026-12-04 | 0731743f | 100 | 两处硬伤修复（图 5.3 图注反、ch6 口径失言）+ 摘要中英同步重写并压回单页 + 文献 77 条（DGS 合并、arXiv 元数据补全）+ 表 6.1 对齐／中文表头 + 目录与参考文献寡页消除 + 式(5.1) 恢复三元组 |
| v006 | `thesis-v006` | 2026-12-04 | a97efad1 | 100 | 定稿项：题目定稿、封面学号／学院／日期补齐、致谢本人定稿（落款 2026-12-15）、附录基金项填入并删获奖空节 |
| v007 | `thesis-v007` | 2026-12-04 | c3d475a3 | 100 | 目录学术化：14 处口语／疑问式节标题改为名词短语，6.2.1 提升为平级 6.3 消除孤立单子节，两个同名表题同步 |
| v008 | `thesis-v008` | 2026-12-05 | 438a4119 | 100 | 英文扉页按官方模板补出整页 + 封面六字段对齐模板 + 声明合并同页 + 目录补摘要／Abstract + 第 5 章冒号 3.9→2.3、第 3 章 3.03→2.9（六章全在上限内）+ 中期报告重写 + 数字漂移修正 |
| v009 | `thesis-v009` | 2026-12-13 | — | 98 | 研究内容三换线：第 5 章整章重写为「跨会话地图接管的坐标修正与代价界」（旧契约主线归档）；题目改为「动态场景三维高斯泼溅 SLAM 的鲁棒跟踪、地图压缩与跨会话复用研究」；全书一致性审查（第 2 章 §2.4/§2.7 重写、清除旧口径残留、图 1.1／1.2 重出）；17 图 24 表 |
| v010 | `thesis-v010` | 2026-12-21 | 844c5e2 | 99 | 题目改为「面向动态场景的三维高斯泼溅 SLAM 地图可靠构建与复用研究」（可靠构建=第3/4章，复用=第5章；不带顿号三项并列）；英文题名同步为 *Research on Reliable Map Construction and Reuse for 3D Gaussian Splatting SLAM in Dynamic Scenes*；绪论 §1.3 与中英文摘要补「可靠构建与复用」阶段界定；TERMS 新增 Reliable map construction；封面/英文扉页/README/03_main readme 同步 |

## 说明

**为什么不存 PDF/DOCX。** 早期版本（v001–v008）在 `05_submission/builds/` 下存了
PDF 与 DOCX 副本，共 37MB 入库。这些文件能由对应 commit 用 `./build.sh` 与
`./tools/to_docx.sh` 重建；而 PDF 内嵌创建时间戳，同一份源码两次编译的字节不同，
所以副本既不可逐位比对、又占空间。v009 起停止保存副本，历史副本按需从 git 历史取回。

**v001–v008 的副本在哪。** 仍在 git 历史里（`05_submission/builds/*.pdf|docx`）。
若需要某一份，`git log --diff-filter=A -- 05_submission/builds/` 找到对应提交后
`git show <commit>:05_submission/builds/<文件名> > /tmp/x.pdf` 取出即可。

**DOCX 已弃用（2027-01-01）。** 用户决定不再维护 docx：`03_main/build/thesis.docx`、`03_main/tools/to_docx.sh` 等导出工具与 `03_main/figures/*.png` 均已删除；历史 DOCX 副本仍在 git 历史里，按需取回。

**与 `midterm-v1` 的关系。** 那个 tag 标的是中期报告的一个版本，与本表的论文版本
序列独立。
| v011 | `thesis-v011` | 2027-01-01 | f79e254d | 95 | 按定稿目录重组全书 + 第 5 章同步论文三 v010 + 第 6 章压成 3 节（95 页 / 20 图 / 28 表） |
| v012 | `thesis-v012` | 2027-01-01 | 136123a4 | 71 | 全文压缩至 71 页（95→71） |
| v013 | `thesis-v013` | 2027-01-02 | f5bd6ae6 | 74 | 插图统一重画（风格模块 thesis_style + 按章分目录 + 新增图 1.3 论文组织结构）、48 条题注改中英双语、表格统一 9 pt 三线表去 resizebox、正文去口语化与单位统一；74 页 21 图 27 表，0 overfull |
