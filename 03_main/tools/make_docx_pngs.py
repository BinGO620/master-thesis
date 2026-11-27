#!/usr/bin/env python3
"""为 figures/*.pdf 补齐同名 .png，供 pandoc 转 docx 使用。

为什么需要这一步：pandoc 会把 .pdf 图原样塞进 docx（word/media/rIdNN.pdf），
Word 打不开内嵌 PDF，显示为空白。flatten.py 的策略是「同目录有同名 .png 就
改用 png」，因此本脚本负责把 png 造出来。

规则：
- 每个 figures/*.pdf 生成 figures/<same>.png；已存在且比 pdf 新的跳过。
- 渲染宽度按图的内容类型定：图注/示意图 2000px，照片拼图 900px（控体积，
  在 Word 里约 15cm 宽时仍有 150dpi）。
- 全部用 pymupdf 渲染，不依赖 ImageMagick / ghostscript。

用法：
    python3 tools/make_docx_pngs.py            # 补齐
    python3 tools/make_docx_pngs.py --force    # 全部重生成
"""
from __future__ import annotations

import sys
import pathlib

# 系统 python3 (3.8) 没装 pymupdf；项目 conda 环境里有。允许用环境变量覆盖。
try:
    import pymupdf
except ModuleNotFoundError:
    alt = "/data/conda_envs/monogs-ours/bin/python"
    print(
        "❌ 当前解释器没有 pymupdf。请用 conda 环境跑：\n"
        f"    {alt} tools/make_docx_pngs.py\n"
        "  或设环境变量 PYTHON 指向该解释器（to_docx.sh 已支持）。",
        file=sys.stderr,
    )
    sys.exit(2)

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIGDIR = ROOT / "figures"

# 目标渲染宽度（px）。照片拼图类压到 900 以控体积；其余 2000。
WIDE = 2000
PHOTO_LIKE = 900
PHOTO_HINTS = ("map_appearance", "render")


def target_width(name: str) -> int:
    low = name.lower()
    return PHOTO_LIKE if any(h in low for h in PHOTO_HINTS) else WIDE


def main() -> int:
    force = "--force" in sys.argv
    if not FIGDIR.is_dir():
        print(f"❌ 找不到 {FIGDIR}", file=sys.stderr)
        return 1

    pdfs = sorted(FIGDIR.glob("*.pdf"))
    if not pdfs:
        print("⚠ figures/ 下没有 pdf")
        return 0

    made = skipped = 0
    for pdf in pdfs:
        png = pdf.with_suffix(".png")
        if not force and png.exists() and png.stat().st_mtime >= pdf.stat().st_mtime:
            skipped += 1
            continue
        doc = pymupdf.open(pdf)
        if doc.page_count == 0:
            print(f"⚠ {pdf.name} 无页面，跳过", file=sys.stderr)
            continue
        page = doc[0]
        w = target_width(pdf.stem)
        scale = w / page.rect.width
        pix = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale))
        pix.save(png)
        print(f"  {png.name}: {pix.width}x{pix.height} {png.stat().st_size / 1024:.0f}KB")
        made += 1

    print(f"PNG 就绪（新生成 {made}，跳过 {skipped}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
