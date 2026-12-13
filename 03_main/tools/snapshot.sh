#!/bin/bash
# 给当前状态封一个论文版本：打 git tag + 往 INDEX.md 追加一行。
#
# 设计（2026-12-13 重构）：
#   旧做法 = 拷 PDF/DOCX 副本入库。37MB，且 PDF 内嵌创建时间戳、不可逐位复现，
#            副本既不能逐位比对、又占空间。
#   新做法 = 只打 tag。版本的全部内容（正文、图、表、样式）都在那个 commit 里，
#            要看就 checkout 出来重新编译，要比较就 git diff。
#            产物不进库，INDEX 只记「版本/日期/提交/页数/改了什么」。
#
# 用法：
#   ./tools/snapshot.sh "vNNN：备注"   打 tag thesis-vNNN 并追加 INDEX
#   ./tools/snapshot.sh --check       只做前置检查，不封版
#
# 前置条件（不满足即拒绝，避免封出「无法重建」的孤儿版）：
#   ① 工作区必须干净——带未提交改动封版，那个 commit 里没有这些文本，
#      日后 checkout 出来重建会与当前所见不一致；
#   ② 必须能编译通过且有 build/main.pdf——封版前先确认这一版是能出的。
set -euo pipefail

cd "$(dirname "$0")/.."          # → 03_main/
ROOT="$(cd .. && pwd)"           # → 仓库根
ARCH="$ROOT/05_submission/builds"
INDEX="$ARCH/INDEX.md"
PDF="build/main.pdf"
TAG_PREFIX="thesis-"

CHECK_ONLY=0
NOTE=""
case "${1:-}" in
    --check) CHECK_ONLY=1 ;;
    "") NOTE="" ;;
    *) NOTE="$1" ;;
esac

fail() { echo "❌ $*" >&2; exit 1; }

# ---------------------------------------------------------------- 前置检查
[ -f "$INDEX" ] || fail "缺 $INDEX"
[ -f "$PDF" ]   || fail "缺 $PDF，先跑 ./build.sh"

DIRTY=$(cd "$ROOT" && git status --porcelain | wc -l)
if [ "$DIRTY" -ne 0 ]; then
    echo "❌ 工作区有 $DIRTY 个未提交改动，拒绝封版。" >&2
    echo "   原因：版本由 commit 定义，未提交的改动不在任何 commit 里。" >&2
    echo "   处理：先 commit，再封版。" >&2
    (cd "$ROOT" && git status --short | head -10) >&2
    exit 1
fi

COMMIT=$(cd "$ROOT" && git rev-parse --short=8 HEAD)
DATE=$(date +%Y-%m-%d)
PAGES=$(pdfinfo "$PDF" 2>/dev/null | awk '/^Pages/{print $2}')
PAGES=${PAGES:-?}

# 递增版本号：读 INDEX 表里最后一行的 vNNN
LAST=$(grep -oE '^\| v[0-9]{3} ' "$INDEX" | tail -1 | tr -dc '0-9')
N=$((10#${LAST:-0} + 1))
V=$(printf 'v%03d' "$N")
TAG="${TAG_PREFIX}${V}"

echo "前置检查通过："
echo "  工作区     干净"
echo "  源 commit  $COMMIT"
echo "  日期       $DATE"
echo "  PDF        $PAGES 页"
echo "  新版本     $V（tag: $TAG）"

if [ "$CHECK_ONLY" -eq 1 ]; then
    echo "（--check 模式，未封版）"
    exit 0
fi

# ---------------------------------------------------------------- 打 tag
if git rev-parse -q --verify "refs/tags/$TAG" >/dev/null; then
    fail "tag $TAG 已存在，拒绝覆盖（版本号重复？）"
fi

MSG="${NOTE:-$V}"
git tag -a "$TAG" "$COMMIT" -m "$MSG"
echo "✅ 已打 tag：$TAG → $COMMIT"

# ---------------------------------------------------------------- 写 INDEX
# 备注里若写了「vNNN：」，去掉重复的前缀
CLEAN_NOTE=$(printf '%s' "$NOTE" | sed -E 's/^v[0-9]{3}[:：][[:space:]]*//')
printf '| %s | `%s` | %s | %s | %s | %s |\n' \
    "$V" "$TAG" "$DATE" "$COMMIT" "$PAGES" "${CLEAN_NOTE:-—}" >> "$INDEX"

echo "   索引已追加：$INDEX"
echo
echo "推送时记得带上 tag："
echo "   git push origin HEAD && git push origin $TAG"
