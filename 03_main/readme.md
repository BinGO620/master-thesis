# 大论文主工作区（03_main）

## 索引

| 路径 | 做什么 |
|---|---|
| `WRITING_RULES.md` | **动笔前必读**。降 AI 率的硬规则，最高写作约束 |
| `OUTLINE.md` | 论文大纲与研究内容规划。三项研究内容已定稿，见其中 §三 |
| `ASSETS.md` | 图、表、关键数字的可追溯索引（源 → 生成器 → 数据） |
| `TERMS.md` | 术语表。同一概念全文只用一种译法，新术语先加表再用 |
| `THESIS_PLAN_2026-11-28.md` | 2026-11-28 的资产整理方案（历史决策件） |
| `main.tex` | 主文件，串起所有章节 |
| `ujnthsis.sty` | 版式定义，参数抄自学校硕士模板 |
| `build.sh` | 编译，产物在 `build/` |
| `tools/snapshot.sh` | 封一版：打 git tag `thesis-vNNN` + 往 `05_submission/builds/INDEX.md` 追加一行 |
| `chapters/` | 正文章节，一章一文件 |
| `frontmatter/` | 封面、声明、摘要、参考文献、致谢、附录 |
| `refs/` | 文献库 `references.bib` + 国标样式 |
| `figures/` | 图（pdf 排版用，同名 png 供 docx） |
| `figure_src/` | 图生成器（5 个脚本，覆盖 20 张图中的 10 张） |
| `tables/` | 第 5 章表生成器产出的独立表文件 |

## 当前状态

六章全部成文并已定稿打磨：**71 页（真实字体）、20 图、27 表、77 条参考文献（零僵尸条目）**、
正文约 3.2 万汉字（`check_style.py` 六章合计约 31,700 字）。2027-01-01 v012 压缩自 95 页（v011）。编译零 error、零 undefined
引用、零 overfull box。第 5 章按论文三 v010 重写（2027-01-01），9 表 8 图齐全；第 6 章按定稿目录压成 3 节；
全书目录已按 2027-01-01 定稿版重组。
版本归档见 `../05_submission/builds/INDEX.md`：一版一行（版本/tag/日期/提交/页数/改了什么），
内容在 git tag 里。看某版 `git worktree add /tmp/x thesis-v012`，比较两版用 `git diff`。

## 常用命令

```bash
./build.sh                      # 编译，产物 build/main.pdf
./build.sh clean                # 清理

python3 tools/check_style.py chapters/     # 写作风格自检（标点/套话/句长）
./tools/to_docx.sh                         # 导出 docx（含质量门）
./tools/snapshot.sh "备注"                  # 打 tag thesis-vNNN 并追加 INDEX 一行
```

## 写作流程（建议）

1. 先读 `WRITING_RULES.md` 和 `OUTLINE.md`
2. 一节一节推进，每节写之前先用一句话说清这节要说什么
3. 写完跑一次 `check_style.py`
4. 每章完成后 commit 一次

## 环境

- 编译器：`/data/conda_envs/tex/bin/tectonic`（0.17.0，xelatex 系，中文可用）
- 字体：`~/.fonts/` 已装 SimSun、SimHei、KaiTi 与 Times New Roman，编译自动使用真字体。
- 导出 docx：`./tools/to_docx.sh`（含质量门：图必须是 PNG、交叉引用不留 `??`、不残留 LaTeX 命令）
