#!/usr/bin/env python3
"""docx 交付质量门。

每次 to_docx.sh 导出后自动跑。检查项都对应一次实测踩过的坑：

① 图必须内嵌为 PNG/JPEG —— pandoc 会把 .pdf 原样塞进 docx
   （实测 word/media/rIdNN.pdf），Word 打不开这种内嵌 PDF，显示空白。
   由 flatten.py 换扩展名 + 同目录备 .png 解决；本门防回归。
② 交叉引用不能留 `??` 或空编号 —— pandoc 遇到 \\ref{} 静默丢弃，
   正文会只剩「表 」后面什么也没有。由 flatten.py 读 main.aux 替换解决。
③ 不能残留 LaTeX 命令（\\ref{ / \\cite{ / \\zihao{ …）。
④ 结构下限：段落、公式、表格数量要与当前稿量相称。

用法：
    python3 tools/check_docx.py build/thesis.docx
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

# 结构下限（当前 39 页稿的实测值打了余量；章节增删后按需调）
MIN_PARAGRAPHS = 200
MIN_FORMULAS = 50
MIN_TABLES = 5

ALLOWED_IMG = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tiff", ".emf", ".wmf")


def visible_text(xml: str) -> str:
    """取 docx 可见文本，\xa0（Word 的不间断空格）归一成普通空格。"""
    t = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", xml))
    return t.replace("\xa0", " ")


def main() -> int:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else "build/thesis.docx")
    if not path.exists():
        print(f"❌ 找不到 {path}", file=sys.stderr)
        return 1

    z = zipfile.ZipFile(path)
    names = z.namelist()
    xml = z.read("word/document.xml").decode("utf-8")
    text = visible_text(xml)

    fails: list[str] = []
    warns: list[str] = []

    # ① 图片格式
    media = [n for n in names if "/media/" in n]
    bad_media = [n for n in media if not n.lower().endswith(ALLOWED_IMG)]
    if bad_media:
        fails.append(
            f"内嵌图格式 Word 不支持：{bad_media}。"
            "pandoc 把 .pdf 原样塞了进来；flatten.py 的 PNG 替换没生效"
            "（检查 figures/ 下是否有同名 .png）"
        )

    # ② 交叉引用
    if "??" in text:
        n = text.count("??")
        fails.append(f"存在 {n} 处未解析交叉引用（??）——检查 main.aux 是否覆盖全部 label")

    n_refs = len(re.findall(r"[图表]\s*\d+\.\d+", text))
    n_chaps = len(re.findall(r"第\s*\d+\s*章", text))
    if n_refs == 0:
        fails.append("全文没有任何「图 x.y / 表 x.y」编号——\\ref 很可能被 pandoc 丢弃了")
    elif n_refs < 5:
        warns.append(f"交叉引用只有 {n_refs} 处，确认是否漏解析")

    # ③ 残留 LaTeX
    leftovers = re.findall(r"\\(ref|cref|Cref|cite|label|zihao|heiti|includegraphics|"
                           r"textbf|emph|begin|end)\b", xml)
    if leftovers:
        from collections import Counter
        fails.append(f"残留 LaTeX 命令：{dict(Counter(leftovers))}")

    # ④ 结构下限
    n_paras = len(re.findall(r"<w:p[ >]", xml))
    n_math = len(re.findall(r"<m:oMath", xml))
    n_tables = len(re.findall(r"<w:tbl>", xml))
    if n_paras < MIN_PARAGRAPHS:
        fails.append(f"段落数 {n_paras} < {MIN_PARAGRAPHS}，疑似转换不全")
    if n_math < MIN_FORMULAS:
        warns.append(f"公式数 {n_math} < {MIN_FORMULAS}，确认公式是否丢失（本稿实测 126）")
    if n_tables < MIN_TABLES:
        fails.append(f"表格数 {n_tables} < {MIN_TABLES}，疑似表格转换失败")

    print("\n=== docx 交付质量门 ===")
    print(f"  段落 {n_paras} | 公式 {n_math} | 表格 {n_tables} | "
          f"图 {len(media)} | 交叉引用 {n_refs}（含章引用 {n_chaps}）| 文本 {len(text)} 字")
    for w in warns:
        print(f"  ⚠ {w}")
    if fails:
        for f in fails:
            print(f"  ❌ {f}", file=sys.stderr)
        print("❌ 质量门未过", file=sys.stderr)
        return 1
    print("  ✅ 质量门通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
