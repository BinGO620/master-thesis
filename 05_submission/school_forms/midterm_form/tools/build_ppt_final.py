#!/usr/bin/env python3
"""中期检查汇报 PPT —— 用户改过版后的最终版本
按三点要求重做：
1. 字体太小 → 全部放大到最小 14pt，正文主要 16-18pt
2. PPT 要能照着读 → 把讲稿内容写到页面上，你看着讲就行
3. 研究内容三不说"重写" → 改为"准备投 C 类期刊"、"完善毕业论文第 5 章"
"""
from pptx import Presentation
from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE_TYPE
from PIL import Image
from pathlib import Path
import copy

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
FIG = ROOT / "figs"
EMB = ROOT / "figs_embed"
OUT = ROOT / "中期检查汇报_10分钟.pptx"

SW, SH = Inches(13.333), Inches(7.5)
M = Inches(0.62)
CW = SW - 2 * M

# 配色
NAVY = RGBColor(0x04, 0x37, 0x91)
INK = RGBColor(0x2A, 0x2A, 0x2A)
GREY = RGBColor(0x66, 0x66, 0x66)
FAINT = RGBColor(0x9E, 0xA4, 0xAD)
LINE = RGBColor(0xD8, 0xDE, 0xE7)
PALE = RGBColor(0xEC, 0xF2, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C1 = RGBColor(0x1B, 0x4F, 0x8F)
C2 = RGBColor(0x25, 0x6B, 0x52)
C3 = RGBColor(0xA9, 0x5A, 0x1E)
RED = RGBColor(0xA3, 0x2B, 0x2B)

FONT = "OPPOSans R"


def tb(slide, x, y, w, h, s="", size=16, bold=False, color=INK,
       align=PP_ALIGN.LEFT, spacing=1.3, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    for i, line in enumerate(s.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = FONT
    return box


def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0,
         shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, x, y, w, h)
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    s.shadow.inherit = False
    from pptx.oxml.ns import qn
    st = s._element.find(qn("p:style"))
    if st is not None:
        s._element.remove(st)
    return s


def pic(slide, name, x, y, max_w, max_h, wide=False, halign="center"):
    emb = EMB / f"{name}.png"
    p = emb if (wide and emb.exists()) else FIG / f"{name}.png"
    w, h = Image.open(p).size
    k = min(max_w / w, max_h / h)
    pw, ph = int(w * k), int(h * k)
    left = x + (max_w - pw) // 2 if halign == "center" else x
    top = y + (max_h - ph) // 2
    slide.shapes.add_picture(str(p), left, top, pw, ph)
    return left, top, pw, ph


def chrome(slide, title, kicker=None):
    rect(slide, M, Inches(0.34), Inches(0.30), Inches(0.30), fill=NAVY, shape=MSO_SHAPE.DIAMOND)
    tb(slide, M + Inches(0.46), Inches(0.30), CW - Inches(2.9), Inches(0.44),
       title, 22, True, INK)
    if kicker:
        tb(slide, M + Inches(0.02), Inches(0.82), CW - Inches(2.9), Inches(0.28),
           kicker, 14, False, FAINT)


def page_no(slide, n, total):
    tb(slide, SW - M - Inches(0.94), SH - Inches(0.58), Inches(0.94), Inches(0.26),
       f"{n} / {total}", 12, False, FAINT, PP_ALIGN.RIGHT)


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def walk(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(sh.shapes)


def set_text(sh, s):
    tf = sh.text_frame
    p0 = tf.paragraphs[0]
    for r in list(p0.runs)[1:]:
        r._r.getparent().remove(r._r)
    if p0.runs:
        p0.runs[0].text = s
    else:
        p0.add_run().text = s
    for extra in list(tf.paragraphs)[1:]:
        extra._p.getparent().remove(extra._p)


def wipe(slide):
    for sh in list(slide.shapes):
        sh._element.getparent().remove(sh._element)
