#!/usr/bin/env python3
"""中期检查汇报 PPT —— 基于《1-济南大学PPT模板.pptx》重排。

做法：模板的页头（菱形图标 + 标题）、右上校徽、底部校训、角落几何装饰全部保留，
在此基础上清掉模板自带的占位内容（校园照、毕业照、学位帽图标、示例文本框），
再按每页要讲的东西放自己的内容。

模板的视觉语言：
  · 主色 043791（深蓝），标题字 404040，字体 OPPOSans R
  · 页头 y=0.28 处一个菱形 + 标题；右上 y=0.19 处横版校徽
  · 页底左侧“弘毅 博学 求真 至善”
  · 两侧角落的细线菱形装饰
"""
from __future__ import annotations

import copy
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_SHAPE, MSO_SHAPE_TYPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TPL = ROOT / "1-济南大学PPT模板.pptx"
FIG = ROOT / "figs"
EMB = ROOT / "figs_embed"
OUT = ROOT / "中期检查汇报_10分钟.pptx"

SW, SH = Inches(13.333), Inches(7.5)

# ---- 模板配色 ----
NAVY = RGBColor(0x04, 0x37, 0x91)      # 主题 accent1
INK = RGBColor(0x40, 0x40, 0x40)       # 模板标题字色
GREY = RGBColor(0x76, 0x7C, 0x85)
FAINT = RGBColor(0x9E, 0xA4, 0xAD)
LINE = RGBColor(0xD8, 0xDE, 0xE7)
PALE = RGBColor(0xEC, 0xF2, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C1 = RGBColor(0x1B, 0x4F, 0x8F)
C2 = RGBColor(0x25, 0x6B, 0x52)
C3 = RGBColor(0xA9, 0x5A, 0x1E)
RED = RGBColor(0xA3, 0x2B, 0x2B)

FONT = "OPPOSans R"
M = Inches(0.62)
CW = SW - 2 * M

# 模板页索引（0 基）
NOTES_SECTION = {
    "ONE": "先交代背景：开题后方向调整为三维高斯泼溅，研究内容收敛为三项。",
    "TWO": "下面是三项内容各自的进展与结果，每项先说做法、再说读数。",
    "THREE": "然后说问题。这部分都是研究内容本身的边界，不是进度问题。",
    "FOUR": "最后是下一步安排和学位论文的整体进度。",
}

P_COVER, P_CATALOG = 0, 1
P_SECTION = 2          # ONE 过渡页
P_CARDS4 = 3           # 四宫格图文
P_CARDS3 = 4           # 三卡流程
P_TWOBLOCK = 7         # 左右两块图文
P_IMGTXT = 8           # 左大图右文
P_ROWS3 = 9            # 三行序号
P_BIGPIC = 11          # 整幅图 + 四列文字
P_END = 20


# --------------------------------------------------------------- 工具
def dup(prs, idx):
    """把模板页整体复制成一页新 slide（含图片关系）。"""
    src = prs.slides[idx]
    dst = prs.slides.add_slide(prs.slide_layouts[0])
    for shp in src.shapes:
        dst.shapes._spTree.append(copy.deepcopy(shp._element))
    for rel in src.part.rels.values():
        if "image" in rel.reltype:
            dst.part.rels.get_or_add(rel.reltype, rel._target)
    return dst


def wipe(slide, keep_pics=False):
    """清空一页的所有形状；keep_pics 时留下图片（用于整幅图版式）。"""
    for sh in list(slide.shapes):
        sh._element.getparent().remove(sh._element)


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
         shape=MSO_SHAPE.RECTANGLE, dash=None):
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
    st = s._element.find(qn("p:style"))
    if st is not None:
        s._element.remove(st)
    spPr = s._element.spPr
    if spPr.find(qn("a:effectLst")) is None:
        spPr.append(spPr.makeelement(qn("a:effectLst"), {}))
    if dash:
        s.line.dash_style = dash
    return s


def pic(slide, name, x, y, max_w, max_h, wide=False, halign="center", figref=True):
    emb = EMB / f"{name}.png"
    p = emb if (wide and emb.exists()) else FIG / f"{name}.png"
    w, h = Image.open(p).size
    k = min(max_w / w, max_h / h)
    pw, ph = int(w * k), int(h * k)
    left = x + (max_w - pw) // 2 if halign == "center" else x
    top = y + (max_h - ph) // 2
    slide.shapes.add_picture(str(p), left, top, pw, ph)

    return left, top, pw, ph


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def page_no(slide, n, total):
    tb(slide, SW - M - Inches(0.94), SH - Inches(0.60), Inches(0.94), Inches(0.26),
       f"{n} / {total}", 10.5, False, FAINT, PP_ALIGN.RIGHT)


def bullets(slide, x, y, w, h, items, size=14.5, gap=9, spacing=1.35):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0)
    for i, (h1, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = spacing
        if h1:
            r = p.add_run()
            r.text = h1
            r.font.size = Pt(size)
            r.font.bold = True
            r.font.color.rgb = INK
            r.font.name = FONT
        if body:
            r2 = p.add_run()
            r2.text = ("  " if h1 else "") + body
            r2.font.size = Pt(size)
            r2.font.color.rgb = GREY if h1 else INK
            r2.font.name = FONT
    return box


def walk(shapes):
    """递归遍历形状（模板大量使用组合）。"""
    for sh in shapes:
        yield sh
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(sh.shapes)


def replace_text(slide, pairs):
    """按 (旧文字片段 -> 新文字) 批量替换，递归进入组合。新值为 "" 则隐藏。"""
    for sh in walk(slide.shapes):
        if not sh.has_text_frame:
            continue
        cur = sh.text_frame.text.strip()
        if not cur:
            continue
        for old, new in pairs:
            if old in cur:
                if new == "":
                    sh._element.getparent().remove(sh._element)
                else:
                    set_text(sh, new)
                break


# --------------------------------------------------------------- 页头 / 页脚
def chrome(slide, title, kicker=None):
    """页头：菱形图标 + 标题（复刻模板样式），可选小字副题。"""
    rect(slide, M, Inches(0.34), Inches(0.30), Inches(0.30), fill=NAVY,
         shape=MSO_SHAPE.DIAMOND)
    tb(slide, M + Inches(0.46), Inches(0.30), CW - Inches(2.9), Inches(0.44),
       title, 24, True, INK)
    if kicker:
        tb(slide, M + Inches(0.02), Inches(0.86), CW - Inches(2.9), Inches(0.30),
           kicker, 12.5, False, FAINT)


def logo(slide):
    """右上校徽：从模板页复制过来的一张 PNG。"""
    for sh in TEMPLATE_LOGO:
        slide.shapes._spTree.append(copy.deepcopy(sh))


def motto(slide):
    tb(slide, Inches(0.11), Inches(6.97), Inches(4.2), Inches(0.40),
       "弘毅 博学 求真 至善", 15, False, RGBColor(0x7F, 0x7F, 0x7F))


def deco(slide, which="bl"):
    """角落几何装饰：两组菱形细线，位置取自模板。"""
    spots = {"bl": (Inches(-3.24), Inches(5.98)),
             "tr": (Inches(10.09), Inches(-2.75)),
             "br": (Inches(11.38), Inches(-3.37))}
    x, y = spots[which]
    for k, sz in enumerate((Inches(8.64), Inches(7.30))):
        d = rect(slide, x + Inches(0.67) * k, y + Inches(0.38) * k, sz, sz,
                 fill=None, line=RGBColor(0xDD, 0xE4, 0xEE), lw=0.75,
                 shape=MSO_SHAPE.DIAMOND)
        d.rotation = 45


TEMPLATE_LOGO = []


def load_logo(prs):
    """把模板里的校徽图片元素抓出来，供每页复用。"""
    global TEMPLATE_LOGO
    for sh in prs.slides[P_CARDS3].shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.PICTURE and sh.top < Inches(0.4):
            TEMPLATE_LOGO = [sh._element]
            return
    TEMPLATE_LOGO = []


# --------------------------------------------------------------- 各页
def s_cover(prs):
    """封面：沿用模板的主标题框，只换文字，不另加框，避免叠字。"""
    s = dup(prs, P_COVER)
    # 模板的主标题是一个框，单段；换成两行靠 \n 实现
    for sh in s.shapes:
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text.strip()
        if "济南大学答辩通用" in t:
            sh.top = Inches(2.42)          # 主标题上移，给副题留出间距
            tf = sh.text_frame
            tf.word_wrap = True
            p0 = tf.paragraphs[0]
            for r in list(p0.runs)[1:]:
                r._r.getparent().remove(r._r)
            run = p0.runs[0] if p0.runs else p0.add_run()
            run.text = "动态场景三维高斯泼溅 SLAM"
            p0.line_spacing = 1.30
            p2 = tf.add_paragraph()
            p2.alignment = p0.alignment
            p2.line_spacing = 1.30
            r2 = p2.add_run()
            r2.text = "鲁棒跟踪、地图压缩与跨会话复用"
            for r in (run, r2):
                r.font.size = Pt(30)
                r.font.bold = True
                r.font.color.rgb = WHITE
                r.font.name = FONT
        elif "GRADUATION DEFENSE" in t:
            sh.top = Inches(4.42)
            set_text(sh, "硕士学位论文中期检查")
            for para in sh.text_frame.paragraphs:
                para.alignment = PP_ALIGN.CENTER
                for r in para.runs:
                    r.font.size = Pt(15)
                    r.font.color.rgb = RGBColor(0xBF, 0xD3, 0xEE)
    # 细分隔线，把标题区与信息区分开
    rect(s, Inches(5.92), Inches(4.94), Inches(1.5), Pt(1.2),
         fill=RGBColor(0x7F, 0xA3, 0xD4))
    # 信息块：三行居中，字段名统一加浅色前缀
    tb(s, Inches(1.6), Inches(5.22), Inches(10.1), Inches(1.10),
       "汇报人：陈彬　　　学号：202421100478\n"
       "学科专业：计算机科学与技术　　　指导教师：张菁\n"
       "培养单位：信息科学与工程学院",
       14.5, False, RGBColor(0xE4, 0xEC, 0xF8), PP_ALIGN.CENTER, spacing=1.55)
    tb(s, Inches(1.6), Inches(6.62), Inches(10.1), Inches(0.30),
       "2026 年 12 月 15 日", 13, False, RGBColor(0xC5, 0xD4, 0xEA), PP_ALIGN.CENTER)
    notes(s, "各位老师好。我汇报的是硕士学位论文的中期检查，题目是动态场景三维高斯泼溅 SLAM 的鲁棒跟踪、地图压缩与跨会话复用。")
    return s


def s_catalog(prs, total):
    s = dup(prs, P_CATALOG)
    items = ["研究背景与内容", "研究进展与结果", "存在的问题", "下一步计划"]
    for sh in walk(s.shapes):
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text.strip()
        if t == "输入标题内容":
            set_text(sh, items.pop(0) if items else "")
        elif "ENTER TITLE" in t:
            sh._element.getparent().remove(sh._element)
    page_no(s, 2, total)
    notes(s, "汇报分四部分：先说背景和三项研究内容的关系，再说各项的进展与结果，然后是存在的问题，最后是下一步计划。")
    return s


def s_section(prs, label, cn, total, num):
    s = dup(prs, P_SECTION)
    for sh in walk(s.shapes):
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text.strip()
        if t in ("ONE", "TWO", "THREE", "FOUR"):
            set_text(sh, label)
        elif t == "输入标题内容":
            set_text(sh, cn)
        elif "ENTER TITLE" in t:
            sh._element.getparent().remove(sh._element)
    page_no(s, num, total)
    notes(s, NOTES_SECTION.get(label, ""))
    return s




# --------------------------------------------------------------- 内容页
def band(slide, y, h, fill=PALE, accent=None, x=None, w=None):
    """浅底色横带；accent 给左侧竖条。x/w 可指定局部宽度（左右对照时用）。"""
    x = M if x is None else x
    w = CW if w is None else w
    rect(slide, x, y, w, h, fill=fill)
    if accent:
        rect(slide, x, y, Pt(3), h, fill=accent)


def s_overview(prs, total, n):
    """研究内容总览：同一张地图的三个时刻，用一条时间轴串起来。"""
    s = dup(prs, P_CARDS3)
    wipe(s)
    chrome(s, "三项工作处理的是同一张地图的三个时刻",
           "开题后研究方向调整为三维高斯泼溅，研究内容收敛为三项，各对应一篇小论文")
    motto(s); logo(s); page_no(s, n, total)

    y0 = Inches(2.34)
    rect(s, M + Inches(0.9), y0 + Inches(1.20), CW - Inches(1.8), Pt(1.4), fill=LINE)

    stages = [
        ("①", "观测入口", "地图还没成形", "哪些观测可以进来", C1, "MMM 2027　已录用"),
        ("②", "地图本体", "地图成形之后", "它是什么、能不能压小与修好", C2, "CVM 2027　在审"),
        ("③", "跨会话复用", "地图被再次载入", "能不能被正确接受", C3, "初稿完成　打磨后投期刊"),
    ]
    cw = (CW - Inches(0.5)) / 3
    for i, (num, name, when, what, color, status) in enumerate(stages):
        x = M + i * (cw + Inches(0.25))
        rect(s, x + cw / 2 - Inches(0.135), y0 + Inches(1.20) - Inches(0.135),
             Inches(0.27), Inches(0.27), fill=color, shape=MSO_SHAPE.OVAL)
        tb(s, x, y0 - Inches(0.16), cw, Inches(0.36),
           f"{num}　{name}", 17.5, True, color, PP_ALIGN.CENTER)
        tb(s, x, y0 + Inches(0.24), cw, Inches(0.28), when, 12, False, FAINT, PP_ALIGN.CENTER)
        tb(s, x, y0 + Inches(0.62), cw, Inches(0.32), what, 15, False, INK, PP_ALIGN.CENTER)
        by = y0 + Inches(1.76)
        rect(s, x + Inches(0.30), by, cw - Inches(0.60), Inches(0.44), fill=PALE)
        tb(s, x + Inches(0.30), by + Inches(0.09), cw - Inches(0.60), Inches(0.28),
           status, 11, False, color, PP_ALIGN.CENTER)

    band(s, Inches(5.42), Inches(0.92), accent=NAVY)
    tb(s, M + Inches(0.30), Inches(5.58), CW - Inches(0.5), Inches(0.62),
       "链在数据上也是接起来的：内容二用的地图是内容一在 BONN 上跑出来的，"
       "内容三载入的先验地图同样出自这套系统。前一环没处理好的东西会原样进入下一环。",
       13, False, INK, spacing=1.40)
    notes(s, "三项工作不是三个并列的改进点，而是同一张地图在三个时刻上的状态："
             "建图之前哪些观测能进来；建完之后这张地图是什么、贵在哪、能不能压小修好；"
             "被下一次会话载入时能不能被正确接受。三项在数据上也是串起来的。")
    return s


def s_c1_idea(prs, total, n):
    """内容一 · 做法：左右对照。"""
    s = dup(prs, P_TWOBLOCK)
    wipe(s)
    chrome(s, "内容一　不判断像素属于哪一类，只判断它此刻值不值得信",
           "MMM 2027　已录用　·　动态场景鲁棒跟踪")
    motto(s); logo(s); page_no(s, n, total)

    lw = Inches(5.30)
    band(s, Inches(1.62), Inches(3.02), fill=RGBColor(0xF5, 0xF6, 0xF8),
         accent=RGBColor(0xB8, 0xBE, 0xC6), x=M, w=Inches(5.30))
    tb(s, M + Inches(0.30), Inches(1.80), lw - Inches(0.6), Inches(0.30),
       "已有做法：先检测、再剔除", 14, True, GREY)
    tb(s, M + Inches(0.30), Inches(2.22), lw - Inches(0.6), Inches(2.3),
       "用语义分割把动态区域划出来，整体丢掉。\n"
       "代价是动态判断变成逐帧的分类，\n"
       "判断一旦出错就不可恢复，\n"
       "误差直接进入位姿。",
       14, False, INK, spacing=1.5)

    tb(s, M + lw + Inches(0.02), Inches(2.80), Inches(0.52), Inches(0.40),
       "→", 24, False, RGBColor(0xB0, 0xB8, 0xC2), PP_ALIGN.CENTER)

    rx = M + lw + Inches(0.64)
    rw = SW - M - rx
    band(s, Inches(1.62), Inches(3.02), fill=RGBColor(0xF2, 0xF6, 0xFC), accent=C1,
         x=rx, w=rw)
    tb(s, rx + Inches(0.30), Inches(1.80), rw - Inches(0.6), Inches(0.30),
       "本文：连续权重，不做开关", 14, True, C1)
    tb(s, rx + Inches(0.30), Inches(2.22), rw - Inches(0.6), Inches(2.3),
       "观测光流减去按当前深度与自运动\n"
       "重投影推出的刚性光流，\n"
       "两者之差衡量观测偏离刚体假设的程度。\n"
       "经稳健归一化后转成 0.10 到 1 的权重，\n"
       "一个像素对位姿的贡献随残差增大而衰减。",
       13, False, INK, spacing=1.42)

    keys = [
        ("观测永不被移除", "权重有 0.10 的下界，这是与掩码最尖锐的差别"),
        ("不用跨场景调参", "阈值取自本帧自己的分布，崩溃点 50%"),
        ("一个信号两处用", "同时进入跟踪残差与候选基元的确认环节"),
    ]
    kw = (CW - Inches(0.50)) / 3
    for i, (h1, b1) in enumerate(keys):
        x = M + i * (kw + Inches(0.25))
        rect(s, x, Inches(4.90), Pt(2.6), Inches(0.84), fill=C1)
        tb(s, x + Inches(0.18), Inches(4.88), kw - Inches(0.2), Inches(0.30), h1, 13.5, True, INK)
        tb(s, x + Inches(0.18), Inches(5.20), kw - Inches(0.2), Inches(0.62), b1, 11.5, False, GREY, spacing=1.32)
    notes(s, "第一项工作。常规做法是用语义分割把动态像素挑出来丢掉，问题是判断变成逐帧的分类，"
             "一旦分错误差就进了位姿，而且不可恢复。我们换了入口：判断它此刻值不值得信，写成 0.10 到 1 的连续权重。"
             "权重有下界，观测永远不被移除，这是和掩码最本质的区别。")
    return s


def s_c1_result(prs, total, n):
    s = dup(prs, P_IMGTXT)
    wipe(s)
    chrome(s, "内容一　人群场景的差距接近两个数量级",
           "BONN 动态数据集　·　全轨迹 ATE RMSE　·　3 种子均值")
    motto(s); logo(s); page_no(s, n, total)

    pic(s, "ppt_c1_main", M, Inches(1.66), Inches(6.75), Inches(4.10), halign="left")

    x = M + Inches(7.12)
    w = SW - M - x
    rows = [("人群序列", "86.5 → 2.3", "147.5 → 2.2 cm"),
            ("纯物体", "15.3 → 2.7", ""),
            ("纯人（最难）", "43.8 → 10.4", "四格里最弱的一格")]
    for i, (name, v1, v2) in enumerate(rows):
        yy = Inches(1.78) + i * Inches(0.94)
        tb(s, x, yy, w, Inches(0.24), name, 11.5, False, FAINT)
        tb(s, x, yy + Inches(0.24), w, Inches(0.34), v1 + "  cm", 16.5, True, C1)
        if v2:
            tb(s, x, yy + Inches(0.58), w, Inches(0.24), v2, 11, False, GREY)

    band(s, Inches(4.78), Inches(1.42), accent=C1, x=x, w=w)
    tb(s, x + Inches(0.24), Inches(4.88), w - Inches(0.3), Inches(1.26),
       "增益来自权重形式本身，不只是多拿了信息。\n"
       "同一份冻结光流换成朴素阈值掩码，\n"
       "4 条序列只有 2 条稳定改善；\n"
       "改成加权，4 条全部改善。",
       13.5, False, INK, spacing=1.36)
    notes(s, "人群场景从 86.5 和 147.5 厘米降到 2.3 和 2.2 厘米，接近两个数量级。"
             "最难的纯人序列 10.4 厘米，这一格我们不回避。"
             "左下这张图是对数轴，两个数量级的差距直接看得出来。")
    return s


def s_c1_fact(prs, total, n):
    s = dup(prs, P_IMGTXT)
    wipe(s)
    chrome(s, "内容一　没有任何一组组件在所有场景都必要",
           "预注册析因实验　120 次（8 组合 × 5 序列 × 3 种子）")
    motto(s); logo(s); page_no(s, n, total)

    pic(s, "c1_fig2_factorial", M, Inches(1.62), Inches(6.35), Inches(3.72), halign="left")

    x = M + Inches(6.72)
    w = SW - M - x
    tb(s, x, Inches(1.64), w, Inches(0.28), "三条组件的作用并不一样", 13.5, True, INK)
    items = [("关键帧覆盖", "较易场景上最大的杠杆；\n混合运动上移除反而更好"),
             ("鲁棒重加权", "易场景上近乎无效，\n是困难场景的防线"),
             ("可靠性信号", "唯一在全部五个序列\n上都不为负的组件")]
    for i, (h1, b1) in enumerate(items):
        y = Inches(2.04) + i * Inches(0.92)
        rect(s, x, y + Inches(0.04), Pt(2.4), Inches(0.66), fill=C1)
        tb(s, x + Inches(0.18), y, w - Inches(0.18), Inches(0.26), h1, 12, True, INK)
        tb(s, x + Inches(0.18), y + Inches(0.30), w - Inches(0.18), Inches(0.44), b1, 11, False, GREY, spacing=1.30)

    band(s, Inches(5.00), Inches(1.30), accent=RGBColor(0xB0, 0x50, 0x20), x=x, w=w)
    tb(s, x + Inches(0.24), Inches(5.10), w - Inches(0.3), Inches(1.14),
       "所以方法有一个使用前提：\n"
       "先知道场景有多动态。\n"
       "静态序列上把防御开满，\n"
       "会把正常观测错误降权。",
       12.5, False, INK, spacing=1.32)
    notes(s, "这一页是我们自己拆自己。120 次析因实验，结论是没有任何一条序列上三个组件同时必要。"
             "关键帧覆盖在容易场景上是最大的杠杆，但混合运动上移除反而更好；鲁棒重加权的价值在困难场景；"
             "只有可靠性信号在五个序列上都不为负。所以有使用前提：得先知道场景有多动态。")
    return s


def s_c2_idea(prs, total, n):
    s = dup(prs, P_CARDS4)
    wipe(s)
    chrome(s, "内容二　把运行后留下的地图，当作一个独立对象来读",
           "CVM 2027　已投稿，暂无审稿消息　·　高斯地图压缩与离线修复")
    motto(s); logo(s); page_no(s, n, total)

    tb(s, M, Inches(1.56), CW, Inches(0.28),
       "已有压缩都以训练好的静态或 4D 模型为输入；SLAM 运行时写出的地图，还没有被当作一类输入刻画过。",
       12.5, False, GREY)

    steps = [("① 解剖", "里面存了什么", "读出四类可利用的冗余"),
             ("② 压缩", "能压到多小", "均匀量化加熵编码，分三档"),
             ("③ 代价", "排除动态内容贵在哪", "擦除区域少 17.9–22.2 dB"),
             ("④ 修复", "排除的能否补回", "离线装回，找回 5.5–9.0 dB")]
    cw = (CW - Inches(0.24) * 3) / 4
    for i, (name, q, how) in enumerate(steps):
        x = M + i * (cw + Inches(0.24))
        y = Inches(2.08)
        rect(s, x, y, cw, Inches(2.06), fill=RGBColor(0xF2, 0xF7, 0xF4))
        rect(s, x, y, cw, Pt(2.8), fill=C2)
        tb(s, x + Inches(0.20), y + Inches(0.22), cw - Inches(0.4), Inches(0.30), name, 14.5, True, C2)
        tb(s, x + Inches(0.20), y + Inches(0.68), cw - Inches(0.4), Inches(0.58), q, 13.5, False, INK, spacing=1.32)
        tb(s, x + Inches(0.20), y + Inches(1.48), cw - Inches(0.4), Inches(0.42), how, 10.5, False, GREY, spacing=1.28)

    tb(s, M, Inches(4.42), CW, Inches(0.28), "解剖给出的四条", 13.5, True, INK)
    four = [("三成字节是记账字段", "光栅化器从不读取，但它们不能白拿"),
            ("四元数偏离单位范数", "四个参数编码三个自由度，本就多一维"),
            ("多数基元接近各向同性", "三个尺度分量几乎相等"),
            ("少数极端基元承重", "把数值范围撑开，不能简单截掉")]
    fw = (CW - Inches(0.46)) / 2
    for i, (h1, b1) in enumerate(four):
        col, row = i % 2, i // 2
        x = M + col * (fw + Inches(0.46))
        y = Inches(4.80) + row * Inches(0.80)
        tb(s, x, y, fw, Inches(0.26), "·  " + h1, 12, True, INK)
        tb(s, x + Inches(0.20), y + Inches(0.29), fw - Inches(0.20), Inches(0.28), b1, 11, False, GREY)
    notes(s, "第二项研究的是地图本身。已有压缩都针对训练好的模型，SLAM 运行时写出的地图没有被刻画过。"
             "解剖四个发现里有一个要特别说明：三成字节是光栅化器不读的记账字段，但这一项不是压缩收益的来源，"
             "它们是常量，第一遍熵编码就把冗余消掉了。可压缩性在渲染器读取的字段里。")
    return s


def s_c2_result(prs, total, n):
    s = dup(prs, P_IMGTXT)
    wipe(s)
    chrome(s, "内容二　简单的编解码器拿到大部分收益，但只能放在离线",
           "42 张地图　·　7 条 BONN 序列　·　3 种子")
    motto(s); logo(s); page_no(s, n, total)

    pic(s, "c2_fig2_rd", M, Inches(1.56), Inches(5.95), Inches(2.86), halign="left")

    x = M + Inches(6.58)
    w = SW - M - x
    stats = [("5.96×", "近无损工作点", "全图 PSNR 仅 −0.01 dB"),
             ("15.1×", "激进工作点", "−0.64 dB"),
             ("< 10%", "学习型压缩器的额外收益", "与本文近无损点相比")]
    for i, (big, name, sub) in enumerate(stats):
        y = Inches(1.72) + i * Inches(1.16)
        tb(s, x, y, Inches(1.45), Inches(0.50), big, 22, True, C2)
        tb(s, x + Inches(1.52), y + Inches(0.02), w - Inches(1.52), Inches(0.26), name, 12, True, INK)
        tb(s, x + Inches(1.52), y + Inches(0.30), w - Inches(1.52), Inches(0.34), sub, 10.5, False, GREY)

    tb(s, M, Inches(4.96), CW, Inches(0.28),
       "同一个修复机制，放在线还是放离线，这是本文最直接的一个对照：", 13.5, False, INK)
    cards = [("放在线", RED, "开销 +95.1% / +88.6%", "还损伤静态区，未通过判据"),
             ("放离线", C2, "开销 0.11–0.30×", "动态区恢复 5.5–9.0 dB，21 格全部通过")]
    cw2 = (CW - Inches(0.36)) / 2
    for i, (name, color, big, sub) in enumerate(cards):
        x2 = M + i * (cw2 + Inches(0.36))
        y0 = Inches(5.30)
        rect(s, x2, y0, cw2, Inches(0.86), fill=PALE)
        rect(s, x2, y0, Pt(3), Inches(0.86), fill=color)
        tb(s, x2 + Inches(0.22), y0 + Inches(0.08), Inches(1.35), Inches(0.28), name, 13, True, color)
        tb(s, x2 + Inches(1.55), y0 + Inches(0.08), cw2 - Inches(1.8), Inches(0.28), big, 13.5, True, INK)
        tb(s, x2 + Inches(0.22), y0 + Inches(0.42), cw2 - Inches(0.44), Inches(0.42), sub, 12, False, GREY, spacing=1.28)

    notes(s, "近无损点 5.96 倍，PSNR 只掉 0.01 分贝；激进可以到 15 倍。学习型压缩器的额外收益不到一成。"
             "下面这个对照更值得说：同一个修复机制放离线，开销降到三成以内、21 格全部通过；放在线增加约九成还损伤静态区。"
             "差距来自放在哪里，不是实现效率。")
    return s


def s_c3_idea(prs, total, n):
    s = dup(prs, P_TWOBLOCK)
    wipe(s)
    chrome(s, "内容三　接管有两类失效，修好一类不等于修好另一类",
           "初稿完成，打磨后投期刊　·　跨会话地图接管的坐标一致性")
    motto(s); logo(s); page_no(s, n, total)

    pic(s, "c3_fig1_failure", M, Inches(1.58), Inches(7.10), Inches(2.28), wide=True, halign="left")

    x = M + Inches(7.44)
    w = SW - M - x
    items = [("状态失效", "参数到了，维护它的优化器与生命周期账本没有跟着迁移", C3),
             ("坐标失效", "状态修好之后它仍然在，未处理时不报任何错误", RED)]
    for i, (h1, b1, color) in enumerate(items):
        y = Inches(1.62) + i * Inches(1.22)
        rect(s, x, y + Inches(0.04), Pt(2.6), Inches(0.96), fill=color)
        tb(s, x + Inches(0.18), y, w - Inches(0.18), Inches(0.30), h1, 13.5, True, color)
        tb(s, x + Inches(0.18), y + Inches(0.34), w - Inches(0.18), Inches(0.66), b1, 11, False, GREY, spacing=1.34)

    tb(s, M, Inches(4.12), CW, Inches(0.28), "坐标为什么会差，以及怎么修", 13.5, True, INK)
    boxes = [("为什么差", "每个会话的世界坐标系锚在自己的首帧相机位姿上，"
                        "而载入器读的是逐帧位姿文件，不是米制传感器轨迹。"
                        "同一房间的两次录制可以相差数十度旋转与米级平移，两者各自都是对的。"),
             ("怎么修", "取单个刚体变换，载入时作用于每个基元的位置与朝向。"
                      "变换由公开量算出：米制矩阵、轴映射矩阵、首帧真值位姿，"
                      "不向系统自己估计的轨迹拟合。")]
    bw = (CW - Inches(0.40)) / 2
    for i, (h1, b1) in enumerate(boxes):
        x2 = M + i * (bw + Inches(0.40))
        rect(s, x2, Inches(4.50), bw, Inches(1.46), fill=PALE)
        tb(s, x2 + Inches(0.22), Inches(4.62), bw - Inches(0.44), Inches(0.26), h1, 11.5, True, C3)
        tb(s, x2 + Inches(0.22), Inches(4.94), bw - Inches(0.44), Inches(0.94), b1, 10.5, False, INK, spacing=1.34)
    notes(s, "第三项处理跨会话接管。失败拆成两类：状态失效是参数到了、优化器和账本没跟着迁移；"
             "坐标失效是状态修好之后仍然存在，而且不报错。原因是每个会话锚在自己的首帧位姿上，"
             "而载入器读的是逐帧位姿文件，不是米制轨迹。")
    return s


def s_c3_result(prs, total, n):
    s = dup(prs, P_IMGTXT)
    wipe(s)
    chrome(s, "内容三　修正是必要的，省掉它有可以量化的代价",
           "Bonn RGB-D Dynamic　·　同一房间的三对会话")
    motto(s); logo(s); page_no(s, n, total)

    pic(s, "c3_fig2_necessity", M, Inches(1.58), Inches(4.95), Inches(3.05), wide=True, halign="left")
    pic(s, "c3_fig3_lineage", M + Inches(5.10), Inches(1.58), Inches(6.35), Inches(3.05), wide=True, halign="left")

    rows = [("必要性", "不做修正，接管跑完全程不报任何错，ATE 比修正后高 1.18–1.46 cm，失败是静默的。"),
            ("残余", "修正后相对从头建图的残余，在 crowd3 上 0.13–0.15 cm；"
                   "在 crowd 会话上被它自身 0.91 cm 的种子波动淹没，检不出。"),
            ("基元去向", "载入基元以原样存活不到 0.5%，连同后代却占终地图的 43.5%–46.5%。"
                     "载入的地图是材料，不是成品。")]
    for i, (h1, b1) in enumerate(rows):
        yy = Inches(4.86) + i * Inches(0.62)
        tb(s, M, yy, Inches(1.52), Inches(0.26), h1, 11, True, C3)
        tb(s, M + Inches(1.62), yy, CW - Inches(1.62), Inches(0.50), b1, 11, False, INK, spacing=1.28)
    notes(s, "不修正的代价 1.18 到 1.46 厘米。修正后残余在 crowd3 上 0.13 到 0.15 厘米，与种子波动同量级；"
             "另一个会话自身种子极差 0.91 厘米，残余被淹没。右图是载入基元的去向：原样存活不到 0.5%，"
             "连同后代占 43.5% 到 46.5%——载入的地图是材料，不是成品。")
    return s


def s_problems(prs, total, n):
    s = dup(prs, P_CARDS4)
    wipe(s)
    chrome(s, "三项内容各自剩下的问题", "都是研究内容本身的边界，不是进度问题")
    motto(s); logo(s); page_no(s, n, total)

    cols = [("内容一", C1, [("最弱的一格", "纯人序列 10.4 cm，落后于用外部单目信号的系统，差距来自信息源"),
                          ("配置的边界", "组件必要性随场景而变，给不出一组对所有场景都合适的配置"),
                          ("反面结果", "静态场景下把防御开满，会把正常观测错误降权")]),
            ("内容二", C2, [("只收回一部分", "排除的代价 17.9–22.2 dB，修复找回 5.5–9.0 dB，不是全部"),
                          ("只在离线成立", "结论都是事后成立的，不改善在线跟踪与建图开销"),
                          ("外推有限", "读数只来自同一系统的地图，证据限于 RGB-D")]),
            ("内容三", C3, [("硬性输入", "首帧真值位姿必须外部给定，协议不是纯在线定位"),
                          ("样本量小", "三对会话同一房间，低重叠那对的未修正臂只有一个种子"),
                          ("尚未定位", "先验误差经由哪条路径传播进来，还没有回答")])]
    cw = (CW - Inches(0.42) * 2) / 3
    for i, (name, color, items) in enumerate(cols):
        x = M + i * (cw + Inches(0.42))
        tb(s, x, Inches(1.66), cw, Inches(0.34), name, 15, True, color)
        rect(s, x, Inches(2.04), cw, Pt(2.2), fill=color)
        for j, (h1, b1) in enumerate(items):
            y = Inches(2.26) + j * Inches(1.44)
            tb(s, x, y, cw, Inches(0.28), h1, 14, True, INK)
            tb(s, x, y + Inches(0.32), cw, Inches(0.82), b1, 13, False, GREY, spacing=1.32)
    notes(s, "三项都是研究内容本身的边界。内容一最弱的是纯人序列，差距来自信息源，且给不出一组通用配置；"
             "内容二只收回一部分、只在离线成立、外推有限；内容三首帧位姿是硬性输入，样本量小，传播路径未定位。")
    return s


def s_plan(prs, total, n):
    s = dup(prs, P_IMGTXT)
    wipe(s)
    chrome(s, "下一步：把第三项投出去，第 5 章接着写",
           "2026 年 12 月 — 2027 年 4 月")
    motto(s); logo(s); page_no(s, n, total)

    pic(s, "plan_gantt", M, Inches(1.64), Inches(7.70), Inches(3.20), halign="left")

    x = M + Inches(8.02)
    w = SW - M - x
    items = [("1 月", "完善第三项论文并投出", "正文数字与实验数据逐项核对，按目标期刊要求整理投稿材料"),
             ("2–3 月", "第 5 章写作", "补三项实验；第 1、2、6 章相关表述一起修改"),
             ("3 月", "全文统稿", "题目与口径统一，图表编号与交叉引用检查一遍"),
             ("4 月", "送审与答辩准备", "查重、送审、答辩申请，整理代码与复现说明")]
    for i, (when, what, how) in enumerate(items):
        y = Inches(1.76) + i * Inches(1.14)
        tb(s, x, y, Inches(0.88), Inches(0.28), when, 12.5, True, C2)
        tb(s, x + Inches(0.96), y, w - Inches(0.96), Inches(0.26), what, 12, True, INK)
        tb(s, x + Inches(0.96), y + Inches(0.28), w - Inches(0.96), Inches(0.62), how, 10, False, GREY, spacing=1.30)
    notes(s, "一月把第三项论文完善后投出，目标是 C 类期刊；二月到三月写毕业论文第 5 章，同时补三项实验："
             "未修正臂补种子、首帧位姿加扰动、crowd 会话补种子；三月统稿；四月送审。")
    return s


def s_thesis(prs, total, n):
    s = dup(prs, P_ROWS3)
    wipe(s)
    chrome(s, "学位论文：前两项对应的两章已定稿，其余继续写",
           "六章成文，研究内容一、二对应第 3、4 章已定稿")
    motto(s); logo(s); page_no(s, n, total)

    chapters = [("第 1 章", "绪论", 6512, None), ("第 2 章", "相关工作", 7454, None),
                ("第 3 章", "研究内容一", 9232, C1), ("第 4 章", "研究内容二", 9862, C2),
                ("第 5 章", "研究内容三", 11465, C3), ("第 6 章", "结论与展望", 5441, None)]
    total_chars = 49966
    acc = 0
    y = Inches(1.92)
    for num, name, chars, color in chapters:
        seg = CW * chars / total_chars
        rect(s, M + acc, y, seg, Inches(0.50), fill=color if color else RGBColor(0xC9, 0xCF, 0xD8))
        if seg > Inches(0.42):
            tb(s, M + acc, y + Inches(0.11), seg, Inches(0.26), num, 10, True, WHITE, PP_ALIGN.CENTER)
        acc += seg
    tb(s, M, y + Inches(0.58), CW, Inches(0.26), "条宽按正文字数，合计 49,966 字", 13, False, FAINT)

    note = [("第 3 章 / 第 4 章", "对应研究内容一、二，已完成并定稿", C1),
            ("第 5 章", "对应研究内容三，随论文打磨继续写作", C3),
            ("第 1、2、6 章", "绪论、相关工作、结论，随三项内容同步复核", None)]
    for i, (a, b, color) in enumerate(note):
        yy = Inches(3.52) + i * Inches(0.66)
        rect(s, M, yy + Inches(0.07), Pt(2.6), Inches(0.40),
             fill=color if color else RGBColor(0xC9, 0xCF, 0xD8))
        tb(s, M + Inches(0.22), yy, Inches(2.50), Inches(0.28), a, 12, True, INK)
        tb(s, M + Inches(2.80), yy, CW - Inches(2.80), Inches(0.28), b, 11.5, False, GREY)

    band(s, Inches(5.62), Inches(0.72), accent=NAVY)
    tb(s, M + Inches(0.28), Inches(5.76), CW - Inches(0.5), Inches(0.44),
       "三篇小论文均已成稿　　MMM 2027 已录用　·　CVM 2027 在审　·　研究内容三初稿完成，打磨后投期刊",
       11.5, False, INK)
    notes(s, "六章全部成文。第 3、4 章对应前两项内容，已经完成并定稿；第 5 章对应研究内容三，"
             "随论文打磨继续写作。第 5 章之外其余各章的细节在这一轮一起复核。三篇小论文都已成稿。")
    return s


def s_end(prs, total, n):
    s = dup(prs, P_END)
    page_no(s, n, total)
    # 模板结束页是"感谢聆听"，保留；补三句回顾
    lines = [("内容一", "人群场景从 86.5 cm 降到 2.3 cm，已录用"),
             ("内容二", "6 倍压缩几乎无损；同一修复机制放离线才负担得起"),
             ("内容三", "拆出状态与坐标两类失效；残余在一个会话上有界")]
    for i, (a, b) in enumerate(lines):
        y = Inches(5.16) + i * Inches(0.42)
        tb(s, Inches(4.62), y, Inches(1.30), Inches(0.26), a, 11, True,
           RGBColor(0x9F, 0xC4, 0xF0))
        tb(s, Inches(5.90), y, Inches(4.60), Inches(0.26), b, 11, False,
           RGBColor(0xEF, 0xF4, 0xFC))
    notes(s, "汇报到这里。三项工作各有各的边界，边界都写在报告里。请各位老师批评指正。")
    return s


# --------------------------------------------------------------- 字号下限
# 投屏要求：除页码 / 角落标注外，一切文字不低于 14pt
SIZE_FLOOR = {10: 14, 10.5: 14, 11: 14.5, 11.5: 15, 12: 15, 12.5: 15.5,
              13: 16, 13.5: 16, 14: 16.5, 14.5: 17, 15: 17, 16: 17.5,
              16.5: 18, 17.5: 18}


def bump_all_fonts(prs):
    """按 SIZE_FLOOR 抬升正文与小标题字号；页码、校名徽标不动。"""
    for sl in prs.slides:
        for sh in walk(sl.shapes):
            if not sh.has_text_frame:
                continue
            if sh.top is not None and sh.top > Inches(6.8):
                continue                     # 页码行保持小字
            for para in sh.text_frame.paragraphs:
                for r in para.runs:
                    if r.font.size:
                        old = r.font.size.pt
                        if old in SIZE_FLOOR:
                            r.font.size = Pt(SIZE_FLOOR[old])


# --------------------------------------------------------------- 装配
def build():
    prs = Presentation(str(TPL))
    load_logo(prs)
    plan = [
        (s_cover, None),
        (s_catalog, None),
        (s_section, ("ONE", "研究背景与内容")),
        (s_overview, None),
        (s_section, ("TWO", "研究进展与结果")),
        (s_c1_idea, None), (s_c1_result, None), (s_c1_fact, None),
        (s_c2_idea, None), (s_c2_result, None),
        (s_c3_idea, None), (s_c3_result, None),
        (s_section, ("THREE", "存在的问题")),
        (s_problems, None),
        (s_section, ("FOUR", "下一步计划")),
        (s_plan, None), (s_thesis, None),
        (s_end, None),
    ]
    total = len(plan)
    for i, (fn, arg) in enumerate(plan, start=1):
        if fn is s_cover:
            fn(prs)
        elif fn is s_catalog:
            fn(prs, total)
        elif fn is s_section:
            fn(prs, *arg, total, i)
        else:
            fn(prs, total, i)
    # 删掉模板原有的 21 页
    for _ in range(len(prs.slides) - total):
        sid = prs.slides._sldIdLst[0]
        rId = sid.get(qn("r:id"))
        prs.part.drop_rel(rId)
        prs.slides._sldIdLst.remove(sid)
    bump_all_fonts(prs)
    prs.save(str(OUT))
    print("written", OUT, len(prs.slides), "slides")


if __name__ == "__main__":
    build()
