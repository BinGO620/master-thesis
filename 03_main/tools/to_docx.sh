#!/bin/bash
# 把大论文导成 docx，用于交学校（学校要求 .doc/.docx）。
#
# 思路：LaTeX 负责内容与版本管理，docx 只做交付排版。
# 步骤：flatten.py 展开 \input → pandoc 转 docx → 人工套学校模板。
#
# 用法：
#   ./tools/to_docx.sh
# 产物：
#   build/thesis.docx
#
# ⚠ 已知损失：公式、交叉引用编号、复杂表格在转换里会有偏差。
#    导出的 docx 必须人工过一遍，不要当成定稿直接交。
set -euo pipefail
cd "$(dirname "$0")/.."

PANDOC="${PANDOC:-/data/conda_envs/tex/bin/pandoc}"
OUT="build/thesis.docx"
FLAT="build/flat.tex"

mkdir -p build

# 先确保源文件能编译通过，避免拿一份本身就坏的稿子去转。
# 每次都重编：main.aux 里的交叉引用编号必须与当前源同步，否则 docx 里的
# 「表 3.1」可能指向旧编号。build.sh 用 --keep-intermediates 保留 aux。
echo "编译（同时产出 main.aux 供交叉引用解析）……"
./build.sh >/dev/null || { echo "❌ LaTeX 编译失败，先修源文件" >&2; exit 1; }
[ -f build/main.aux ] || { echo "❌ 缺 build/main.aux，交叉引用无法解析" >&2; exit 1; }

# pandoc 会把 .pdf 图原样塞进 docx（Word 打不开内嵌 PDF，显示空白）。
# flatten.py 的做法是：同目录有同名 .png 就改用 png。
# ⇒ PNG 必须**先于** flatten 生成，否则 flatten 看到的还是「没有 png」的状态。
# 2026-11-28 增补：此前靠人工记得转换，实测漏了 8 张，质量门才抓到；改成自动后
# 第一次仍因顺序颠倒失败（PNG 生在 flatten 之后），故在此明确顺序依赖。
PY_PNG="${PY_PNG:-/data/conda_envs/monogs-ours/bin/python}"
"$PY_PNG" tools/make_docx_pngs.py || { echo "❌ PNG 生成失败" >&2; exit 1; }

# pandoc 不展开 \input，必须先拍平；aux 用于把 \ref 换成真实编号
python3 tools/flatten.py main.tex "$FLAT" build/main.aux

# 注意 reader 必须是 latex，不能加 raw_tex 扩展：
# raw_tex 会把 titlepage 里的排版命令整块当原始 TeX 丢弃，封面会整个消失（实测踩过）。
"$PANDOC" "$FLAT" \
    --from latex \
    --to docx \
    --resource-path=.:figures:refs \
    --output "$OUT"

[ -f "$OUT" ] || { echo "❌ 没有产出 docx" >&2; exit 1; }

# 内容非空检查：转出空文档是这种流程最常见的静默失败
PARAS=$(unzip -p "$OUT" word/document.xml 2>/dev/null | grep -o '<w:t' | wc -l)
if [ "$PARAS" -lt 50 ]; then
    echo "❌ docx 内容过少（$PARAS 个文本节点），转换可能失败" >&2
    exit 1
fi

# 交付质量门（2026-11-28 增补）。每一项都对应一次实测踩过的坑：
#   ① 图必须是 PNG——pandoc 会把 .pdf 原样塞进 docx，Word 显示空白
#   ② 交叉引用不能留 ??——pandoc 静默丢弃 \ref，正文只剩「表 」+ 空白
#   ③ 不能残留 LaTeX 命令
python3 tools/check_docx.py "$OUT" || exit 1

echo "✅ 导出完成：$OUT（$PARAS 个文本节点）"
echo "⚠ 记得在 Word 里套学校模板、更新目录、核对公式与图表编号。"
ls -lh "$OUT"
