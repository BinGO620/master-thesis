#!/bin/bash
# 把当前编译产物封成一个不可覆盖的版本快照，并登记进 INDEX.md。
#
# 背景：build/main.pdf 与 build/thesis.docx 被 .gitignore 排除，
# 每次 ./build.sh 与 ./tools/to_docx.sh 都会直接覆盖它们。今天编十次就有
# 九版被抹掉，无法对比「改之前 / 改之后」的版面。本脚本给交付件补上版本链。
#
# 范式照搬 /home/cb/data/monogs-ours/papers/paper3/builds/：
#   thesis_vNNN_YYYY-MM-DD_<commit8>.pdf   ← 命名含源 commit，可精确重建
#   INDEX.md                               ← append-only，最新版在末行
#
# 用法：
#   ./tools/snapshot.sh              封一个新版本（自动递增 vNNN）
#   ./tools/snapshot.sh "备注文字"    同上，并把备注写进 INDEX
#   ./tools/snapshot.sh --check      只做前置检查，不封版
#
# 前置条件（不满足即拒绝，避免归档出「无法由任何 commit 重建」的孤儿版）：
#   ① 工作区必须干净——有未提交改动就封版，日后按 INDEX 里的 commit 重建
#      会得到与归档 PDF 不一致的文本（paper3 INDEX 记载过这个坑）；
#   ② build/main.pdf 与 build/thesis.docx 必须比源码新——否则封进去的是
#      上一次编译的旧产物；
#   ③ 两者都必须存在。
set -euo pipefail

cd "$(dirname "$0")/.."          # → 03_main/
ROOT="$(cd .. && pwd)"           # → 仓库根
ARCH="$ROOT/05_submission/builds"
INDEX="$ARCH/INDEX.md"
PDF="build/main.pdf"
DOCX="build/thesis.docx"

CHECK_ONLY=0
NOTE=""
case "${1:-}" in
    --check) CHECK_ONLY=1 ;;
    "") ;;
    *) NOTE="$1"; CHECK_ONLY=0 ;;
esac

fail() { echo "❌ $*" >&2; exit 1; }

# ---------------------------------------------------------------- 前置检查
[ -f "$PDF" ]  || fail "缺 $PDF，先跑 ./build.sh"
[ -f "$DOCX" ] || fail "缺 $DOCX，先跑 ./tools/to_docx.sh"

DIRTY=$(cd "$ROOT" && git status --porcelain | wc -l)
if [ "$DIRTY" -ne 0 ]; then
    echo "❌ 工作区有 $DIRTY 个未提交改动，拒绝封版。" >&2
    echo "   原因：归档 PDF 必须能由 INDEX 里记录的 commit 精确重建；" >&2
    echo "   带着未提交改动编译，那个 commit 里没有这些文本。" >&2
    echo "   处理：先 commit，再重新 ./build.sh && ./tools/to_docx.sh，然后封版。" >&2
    (cd "$ROOT" && git status --short | head -10) >&2
    exit 1
fi

# 产物须不旧于最新的源文件
NEWEST_SRC=$(find chapters frontmatter figures tables refs main.tex ujnthsis.sty \
    -type f \( -name '*.tex' -o -name '*.sty' -o -name '*.pdf' -o -name '*.bib' \) \
    -newer "$PDF" 2>/dev/null | head -5)
if [ -n "$NEWEST_SRC" ]; then
    echo "❌ $PDF 比下列源文件旧，封进去会是过期产物：" >&2
    echo "$NEWEST_SRC" | sed 's/^/     /' >&2
    echo "   处理：重新 ./build.sh && ./tools/to_docx.sh" >&2
    exit 1
fi

NEWEST_SRC_D=$(find chapters frontmatter figures tables refs main.tex ujnthsis.sty \
    -type f \( -name '*.tex' -o -name '*.sty' -o -name '*.pdf' -o -name '*.bib' \) \
    -newer "$DOCX" 2>/dev/null | head -5)
if [ -n "$NEWEST_SRC_D" ]; then
    echo "❌ $DOCX 比下列源文件旧，封进去会是过期产物：" >&2
    echo "$NEWEST_SRC_D" | sed 's/^/     /' >&2
    echo "   处理：重新 ./tools/to_docx.sh" >&2
    exit 1
fi

COMMIT=$(cd "$ROOT" && git rev-parse --short=8 HEAD)
DATE=$(date +%Y-%m-%d)
PAGES=$(pdfinfo "$PDF" 2>/dev/null | awk '/^Pages/{print $2}')
PAGES=${PAGES:-?}
MD5_PDF=$(md5sum "$PDF"  | cut -c1-8)
MD5_DOCX=$(md5sum "$DOCX" | cut -c1-8)

echo "前置检查通过："
echo "  工作区     干净"
echo "  源 commit  $COMMIT"
echo "  日期       $DATE"
echo "  PDF        $PAGES 页，md5 ${MD5_PDF}"
echo "  DOCX       md5 ${MD5_DOCX}"

if [ "$CHECK_ONLY" -eq 1 ]; then
    echo "（--check 模式，未封版）"
    exit 0
fi

# ---------------------------------------------------------------- 递增版本号
mkdir -p "$ARCH"
if [ -f "$INDEX" ]; then
    LAST=$(grep -oE '^\| v[0-9]{3} ' "$INDEX" | tail -1 | tr -dc '0-9')
    N=$((10#${LAST:-0} + 1))
else
    N=1
fi
V=$(printf 'v%03d' "$N")

BASE="thesis_${V}_${DATE}_${COMMIT}"
OUT_PDF="$ARCH/${BASE}.pdf"
OUT_DOCX="$ARCH/${BASE}.docx"

[ -e "$OUT_PDF" ]  && fail "$OUT_PDF 已存在，拒绝覆盖（版本号重复？）"
[ -e "$OUT_DOCX" ] && fail "$OUT_DOCX 已存在，拒绝覆盖（版本号重复？）"

cp "$PDF"  "$OUT_PDF"
cp "$DOCX" "$OUT_DOCX"

# ---------------------------------------------------------------- 写 INDEX
if [ ! -f "$INDEX" ]; then
    cat > "$INDEX" <<'HDR'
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
HDR
fi

printf '| %s | %s | %s | %s | %s | %s | %s |\n' \
    "$V" "$DATE" "$COMMIT" "$PAGES" "$MD5_PDF" "$MD5_DOCX" "${NOTE:-—}" >> "$INDEX"

echo
echo "✅ 已封版 $V"
echo "   $OUT_PDF"
echo "   $OUT_DOCX"
echo "   索引已更新：$INDEX"
echo
echo "提醒：归档目录需要一并 commit，否则 push 后 GitHub 上看不到。"
echo "      git add 05_submission/builds && git commit"
