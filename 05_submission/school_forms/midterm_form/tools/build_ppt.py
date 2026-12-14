#!/usr/bin/env python3
"""中期检查汇报 PPT —— 基于《1-济南大学PPT模板.pptx》重排（27 页）。

内容依据：中期检查报告 v3.6（midterm_check_report.md）与学位论文 ch1–ch5。
版式依据：学院模板的页头菱形、右上校徽、底部校训、角落几何装饰、OPPOSans R。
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
THESIS = ROOT.parents[2]
TPL = ROOT / "1-济南大学PPT模板.pptx"
FIG = ROOT / "figs"
EMB = ROOT / "figs_embed"
OUT = ROOT / "中期检查汇报_10分钟.pptx"
GAP_FIG = THESIS / "03_main" / "figures" / "fig1_gaps.png"

SW, SH = Inches(13.333), Inches(7.5)

# ---- 模板配色 ----
NAVY = RGBColor(0x04, 0x37, 0x91)
INK = RGBColor(0x40, 0x40, 0x40)
DARK = RGBColor(0x25, 0x2A, 0x31)
GREY = RGBColor(0x6B, 0x72, 0x80)
FAINT = RGBColor(0x9E, 0xA4, 0xAD)
LINE = RGBColor(0xD8, 0xDE, 0xE7)
PALE = RGBColor(0xEC, 0xF2, 0xFA)
PALE_G = RGBColor(0xEF, 0xF6, 0xF1)
PALE_O = RGBColor(0xFC, 0xF3, 0xEA)
PALE_N = RGBColor(0xF5, 0xF6, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
C1 = RGBColor(0x1B, 0x4F, 0x8F)
C2 = RGBColor(0x25, 0x6B, 0x52)
C3 = RGBColor(0xA9, 0x5A, 0x1E)
RED = RGBColor(0xA3, 0x2B, 0x2B)

FONT = "OPPOSans R"
M = Inches(0.62)
CW = SW - 2 * M

P_COVER, P_CATALOG = 0, 1
P_SECTION = 2
P_CARDS4 = 3
P_CARDS3 = 4
P_TWOBLOCK = 7
P_IMGTXT = 8
P_ROWS3 = 9
P_BIGPIC = 11
P_END = 20

TEMPLATE_LOGO = []


# --------------------------------------------------------------- 基础工具
def dup(prs, idx):
    src = prs.slides[idx]
    dst = prs.slides.add_slide(prs.slide_layouts[0])
    for shp in src.shapes:
        dst.shapes._spTree.append(copy.deepcopy(shp._element))
    for rel in src.part.rels.values():
        if "image" in rel.reltype:
            dst.part.rels.get_or_add(rel.reltype, rel._target)
    return dst


def wipe(slide):
    for sh in list(slide.shapes):
        sh._element.getparent().remove(sh._element)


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


def _style_run(r, size, color=INK, bold=False, italic=False, baseline=None):
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = FONT
    rPr = r._r.get_or_add_rPr()
    ea = rPr.find(qn("a:ea"))
    if ea is None:
        ea = rPr.makeelement(qn("a:ea"), {})
        rPr.append(ea)
    ea.set("typeface", FONT)
    if baseline is not None:
        rPr.set("baseline", str(baseline))


def st(text, bold=False, color=INK, italic=False, size=None, baseline=None):
    return (text, dict(bold=bold, color=color, italic=italic, size=size, baseline=baseline))


def text_box(slide, x, y, w, h, paras, size=15, color=INK, spacing=1.28,
             gap=6, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    for i, item in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(gap)
        segs = item if isinstance(item, list) else [item]
        for seg in segs:
            if isinstance(seg, str):
                text, sty = seg, {}
            else:
                text, sty = seg
            _style_run(p.add_run(), sty.get("size") or size,
                       sty.get("color") or color,
                       sty.get("bold", False), sty.get("italic", False),
                       sty.get("baseline"))
            p.runs[-1].text = text
    return box


def tb(slide, x, y, w, h, s="", size=15, bold=False, color=INK,
       align=PP_ALIGN.LEFT, spacing=1.28, anchor=MSO_ANCHOR.TOP):
    return text_box(slide, x, y, w, h, [st(s, bold=bold, color=color)],
                    size=size, color=color, spacing=spacing, gap=0, align=align,
                    anchor=anchor)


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
    st_el = s._element.find(qn("p:style"))
    if st_el is not None:
        s._element.remove(st_el)
    spPr = s._element.spPr
    if spPr.find(qn("a:effectLst")) is None:
        spPr.append(spPr.makeelement(qn("a:effectLst"), {}))
    if dash:
        s.line.dash_style = dash
    return s


def band(slide, y, h, fill=PALE, accent=None, x=None, w=None):
    x = M if x is None else x
    w = CW if w is None else w
    rect(slide, x, y, w, h, fill=fill)
    if accent:
        rect(slide, x, y, Pt(3.2), h, fill=accent)


def pic_path(slide, path, x, y, max_w, max_h, halign="left"):
    w, h = Image.open(path).size
    k = min(max_w / w, max_h / h)
    pw, ph = int(w * k), int(h * k)
    left = x + (max_w - pw) // 2 if halign == "center" else x
    top = y + (max_h - ph) // 2
    slide.shapes.add_picture(str(path), left, top, pw, ph)
    return left, top, pw, ph


def pic(slide, name, x, y, max_w, max_h, halign="left", wide=False):
    emb = EMB / f"{name}.png"
    p = emb if (wide and emb.exists()) else FIG / f"{name}.png"
    return pic_path(slide, p, x, y, max_w, max_h, halign=halign)


def fig_caption(slide, x, y, w, s):
    tb(slide, x, y, w, Inches(0.30), s, 14, False, GREY, spacing=1.20)


def page_no(slide, n, total):
    tb(slide, SW - M - Inches(0.94), SH - Inches(0.60), Inches(0.94), Inches(0.26),
       f"{n} / {total}", 10.5, False, FAINT, PP_ALIGN.RIGHT)


def chrome(slide, title, kicker=None):
    rect(slide, M, Inches(0.34), Inches(0.30), Inches(0.30), fill=NAVY,
         shape=MSO_SHAPE.DIAMOND)
    tb(slide, M + Inches(0.46), Inches(0.30), CW - Inches(2.9), Inches(0.44),
       title, 24, True, DARK)
    if kicker:
        tb(slide, M + Inches(0.02), Inches(0.87), CW - Inches(2.9), Inches(0.30),
           kicker, 14, False, GREY)


def logo(slide):
    for sh in TEMPLATE_LOGO:
        slide.shapes._spTree.append(copy.deepcopy(sh))


def motto(slide):
    tb(slide, Inches(0.11), Inches(6.97), Inches(4.2), Inches(0.40),
       "弘毅 博学 求真 至善", 15, False, RGBColor(0x7F, 0x7F, 0x7F))


def load_logo(prs):
    global TEMPLATE_LOGO
    for sh in prs.slides[P_CARDS3].shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.PICTURE and sh.top < Inches(0.4):
            TEMPLATE_LOGO = [sh._element]
            return
    TEMPLATE_LOGO = []


def base(prs, n, total, title, kicker):
    s = dup(prs, P_CARDS3)
    wipe(s)
    chrome(s, title, kicker)
    motto(s); logo(s); page_no(s, n, total)
    return s


def table(slide, x, y, w, h, data, col_widths, font=14,
          header_fill=NAVY, header_color=WHITE, row_fills=None,
          aligns=None, bold_cells=None, color_cells=None):
    rows, cols = len(data), len(data[0])
    shape = slide.shapes.add_table(rows, cols, x, y, w, h)
    tbl = shape.table
    # 关闭默认的斑马纹样式
    for attr in ("first_row", "horz_banding", "last_row", "first_col", "last_col", "vert_banding"):
        try:
            setattr(tbl, attr, False)
        except Exception:
            pass
    for ci, cw in enumerate(col_widths):
        tbl.columns[ci].width = cw
    row_h = int(h / rows)
    for ri in range(rows):
        tbl.rows[ri].height = row_h
        for ci in range(cols):
            cell = tbl.cell(ri, ci)
            cell.margin_left = Inches(0.07)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            fill = None
            if ri == 0:
                fill = header_fill
            elif row_fills and ri in row_fills:
                fill = row_fills[ri]
            if fill is not None:
                cell.fill.solid()
                cell.fill.fore_color.rgb = fill
            else:
                cell.fill.background()
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = (aligns[ci] if aligns else
                           (PP_ALIGN.LEFT if ci == 0 else PP_ALIGN.CENTER))
            r = p.add_run()
            r.text = str(data[ri][ci])
            is_bold = (ri == 0) or (bold_cells and (ri, ci) in bold_cells)
            color = header_color if ri == 0 else INK
            if color_cells and (ri, ci) in color_cells:
                color = color_cells[(ri, ci)]
            _style_run(r, font, color, is_bold)
    return shape


# --------------------------------------------------------------- 封面 / 目录 / 过渡 / 结束
def s_cover(prs):
    s = dup(prs, P_COVER)
    for sh in s.shapes:
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text.strip()
        if "济南大学答辩通用" in t:
            sh.top = Inches(2.42)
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
            r2.text = "鲁棒跟踪、地图压缩与跨会话复用研究"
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
    rect(s, Inches(5.92), Inches(4.94), Inches(1.5), Pt(1.2),
         fill=RGBColor(0x7F, 0xA3, 0xD4))
    text_box(s, Inches(1.6), Inches(5.22), Inches(10.1), Inches(1.10), [
        "汇报人：陈彬　　　学号：202421100478",
        "学科专业：计算机科学与技术　　　指导教师：张菁",
        "培养单位：信息科学与工程学院",
    ], size=14.5, color=RGBColor(0xE4, 0xEC, 0xF8), align=PP_ALIGN.CENTER, spacing=1.55, gap=0)
    tb(s, Inches(1.6), Inches(6.62), Inches(10.1), Inches(0.30),
       "2026 年 12 月 15 日", 14, False, RGBColor(0xC5, 0xD4, 0xEA), PP_ALIGN.CENTER)
    return s


def s_catalog(prs, total):
    s = dup(prs, P_CATALOG)
    items = ["研究背景与现状", "研究内容与进展", "存在的问题", "下一步计划"]
    for sh in walk(s.shapes):
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text.strip()
        if t == "输入标题内容":
            set_text(sh, items.pop(0) if items else "")
        elif "ENTER TITLE" in t:
            sh._element.getparent().remove(sh._element)
    page_no(s, 2, total)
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
    return s


# --------------------------------------------------------------- 内容页
def s_background(prs, total, n):
    s = base(prs, n, total, "研究背景与意义：动态场景下的稠密视觉 SLAM",
             "应用需求 · 问题量级 · 表示选择")
    apps = [
        ("增强现实　", "要求虚实对齐与虚实遮挡：地图须稠密、可渲染，并知道哪些几何此刻可信。"),
        ("移动机器人　", "工作在人与机器共享的高动态场景，动态几何污染地图，直接影响避障与规划安全。"),
        ("数字孪生与内容创建　", "要求显式、可编辑的场景表示，插入、更新与删除以基元为单位。"),
    ]
    y = Inches(1.42)
    for i, (h, b) in enumerate(apps):
        yy = y + i * Inches(0.62)
        rect(s, M, yy + Inches(0.05), Pt(3.2), Inches(0.42),
             fill=[NAVY, C1, C2][i])
        text_box(s, M + Inches(0.22), yy, CW - Inches(0.22), Inches(0.50),
                 [[st(h, bold=True, color=[NAVY, C1, C2][i]), st(b)]], size=15, spacing=1.22)
    band(s, Inches(3.42), Inches(0.58), accent=NAVY)
    text_box(s, M + Inches(0.25), Inches(3.54), CW - Inches(0.45), Inches(0.36),
             [[st("三类应用的共同要求：", bold=True, color=NAVY),
               st("实时、稠密、可渲染、可编辑，并随动态内容在线更新。", bold=True, color=INK)]],
             size=16, spacing=1.20)

    by = Inches(4.25)
    bw = (CW - Inches(0.30)) / 2
    # 左：问题量级
    rect(s, M, by, bw, Inches(2.18), fill=PALE)
    rect(s, M, by, Pt(3.2), Inches(2.18), fill=C1)
    tb(s, M + Inches(0.25), by + Inches(0.14), bw - Inches(0.5), Inches(0.30),
       "问题量级", 15, True, C1)
    tb(s, M + Inches(0.25), by + Inches(0.52), bw - Inches(0.5), Inches(0.46),
       "86.5 / 147.5 cm", 24, True, C1)
    text_box(s, M + Inches(0.25), by + Inches(1.02), bw - Inches(0.5), Inches(0.92),
             [[st("未修改基座在 BONN 人群序列上的漂移；静态场景约 ", color=INK),
               st("1.5 cm", bold=True, color=INK), st("。同一管线误差跳两个数量级，动态内容处理是从实验室到部署的第一道门槛。")]],
             size=14, spacing=1.28, gap=0)
    # 右：表示选择
    rx = M + bw + Inches(0.30)
    rect(s, rx, by, bw, Inches(2.18), fill=PALE_N)
    rect(s, rx, by, Pt(3.2), Inches(2.18), fill=NAVY)
    tb(s, rx + Inches(0.25), by + Inches(0.14), bw - Inches(0.5), Inches(0.30),
       "表示选择：三维高斯泼溅", 15, True, NAVY)
    text_box(s, rx + Inches(0.25), by + Inches(0.52), bw - Inches(0.5), Inches(1.55),
             [[st("• ", bold=True, color=NAVY), st("显式基元支持实时光栅化渲染，渲染损失可进入跟踪与建图。")],
              [st("• ", bold=True, color=NAVY), st("逐基元结构支持插入、剪枝与生命周期管理，动态内容在线增删有落点。")],
              [st("• ", bold=True, color=NAVY), st("代价：参数与账本的状态管理上升为系统能力，引出研究内容三。")]],
             size=14, spacing=1.26, gap=5)
    return s


def thread_block(s, y, h, tag, name, color, bg, bullets):
    rect(s, M, y, Inches(2.05), h, fill=bg)
    rect(s, M, y, Pt(3.2), h, fill=color)
    tb(s, M + Inches(0.18), y + Inches(0.20), Inches(1.75), Inches(0.28),
       tag, 14, True, color)
    tb(s, M + Inches(0.18), y + Inches(0.54), Inches(1.75), Inches(0.62),
       name, 17, True, INK, spacing=1.18)
    tx = M + Inches(2.25)
    tw = SW - M - tx
    paras = []
    for head, body in bullets:
        paras.append([st("• ", bold=True, color=color),
                      st(head + "　", bold=True, color=INK),
                      st(body)])
    text_box(s, tx, y + Inches(0.14), tw, h - Inches(0.24), paras,
             size=14.5, spacing=1.26, gap=6)


def s_related1(prs, total, n):
    s = base(prs, n, total, "国内外研究现状（一）：动态干扰处理与表示建模",
             "四条技术线索的现状与空缺 · 前两条")
    thread_block(s, Inches(1.36), Inches(2.52), "线索一", "动态干扰处理", C1, PALE, [
        ("二值剔除", "DynaSLAM 用语义分割与多实例跟踪剔除运动像素；掩码出错会一并抹掉真实结构，被剔除区域不再产生地图内容。"),
        ("不确定性降权", "WildGS-SLAM 用预训练特征构造逐像素不确定性，按马氏距离降权，BONN 上 1.55–3.63 cm；依赖外部大模型与动态类别先验。"),
        ("免语义几何一致性", "Dy3DGS-SLAM、GGD-SLAM、GARAD-SLAM 改用几何一致性判别；精度普遍低一档，几何判据在动态占比高时失效，且多数工作只处理跟踪入口。作者此前工作 RoGS-SLAM 把剔除改为有下界的降权。"),
    ])
    thread_block(s, Inches(3.98), Inches(2.52), "线索二", "表示方式与动态建模", C2, PALE_G, [
        ("可微渲染 SLAM", "3DGS 以各向异性基元表示场景；MonoGS、SplaTAM 把位姿与地图放进同一可微渲染循环；Point-SLAM 用神经点云，LiDAR 高斯 SLAM 处理激光点云。"),
        ("显式动态建模", "MEGA、TC-3DGS 压缩时间维；D2NeRF、Flow-NeRF 将静态与动态场解耦，DynaMoN 处理动态场景中的相机定位。"),
        ("空缺与本文选择", "显式动态建模在线增量下难同时守住帧率与精度；本文不进入该路线——动态如何表示与观测是否可信是两个层面。"),
    ])
    return s


def s_related2(prs, total, n):
    s = base(prs, n, total, "国内外研究现状（二）：运行后地图与跨会话状态",
             "四条技术线索的现状与空缺 · 后两条")
    thread_block(s, Inches(1.36), Inches(2.52), "线索三", "运行后地图的压缩与维护", C2, PALE_G, [
        ("压缩与维护", "HAC 用哈希网格上下文熵模型，Compact 3D 用自组织网格削减基元，CG-SLAM 把紧凑表示前移到运行期；大规模有 StitchGS、DiskChunGS、KiloGS。"),
        ("动态与大规模", "TC-3DGS、MEGA 处理时间冗余，分块与稀疏化把作业范围推大；但对象仍是已建好的静态或 4D 模型。"),
        ("空缺", "只处理一张已建好的地图，不分析错误从何而来，也不管这张地图在下一场会话还能不能用。"),
    ])
    thread_block(s, Inches(3.98), Inches(2.52), "线索四", "地图状态的时间连续性", C3, PALE_O, [
        ("会话内", "lineage 生命周期记录每个高斯的来源与代际，使“何时可以提交、何时应当回收”可审计。"),
        ("会话间", "传统 SLAM 在路标与位姿图层面做重定位与融合（因子图、iSAM、LT-mapper）；Chain-SLAM、MAGiC-SLAM、OminiMAG-SLAM 对齐高斯子图。"),
        ("空缺", "默认子图内部逐基元状态自洽，未处理载入时的状态初始化；几何对齐与逐基元状态不能互相替代。"),
    ])
    return s


def s_gaps(prs, total, n):
    s = base(prs, n, total, "现有方法的不足与本文的对应",
             "四条线索 → 留下的空缺 → 三项研究内容")
    l, t, pw, ph = pic_path(s, GAP_FIG, M, Inches(1.40), Inches(6.85), Inches(3.60))
    fig_caption(s, M, t + ph + Inches(0.06), Inches(6.85),
                "图：四条技术线索的空缺与本文的对应（学位论文第 1 章）。")
    x = M + Inches(7.10)
    w = SW - M - x
    tb(s, x, Inches(1.42), w, Inches(0.30), "三条对应", 15, True, NAVY)
    items = [
        ("① 动态干扰处理 → 研究内容一", "空缺：免语义判别在动态占比高时失效（第 3 章）", C1),
        ("② 运行后地图 → 研究内容二", "空缺：不分析错误从何而来，也不管复用（第 4 章）", C2),
        ("③ 地图状态连续性 → 研究内容三", "空缺：载入的图落在错误坐标且不报错（第 5 章）", C3),
    ]
    for i, (a, b, col) in enumerate(items):
        yy = Inches(1.86) + i * Inches(0.86)
        rect(s, x, yy + Inches(0.03), Pt(2.8), Inches(0.62), fill=col)
        tb(s, x + Inches(0.16), yy, w - Inches(0.16), Inches(0.28), a, 14.5, True, col)
        tb(s, x + Inches(0.16), yy + Inches(0.31), w - Inches(0.16), Inches(0.28), b, 14, False, GREY)
    band(s, Inches(5.38), Inches(1.15), accent=NAVY)
    text_box(s, M + Inches(0.25), Inches(5.50), CW - Inches(0.45), Inches(0.92),
             [[st("关于第二行“表示与动态建模”：", bold=True, color=NAVY),
               st("显式动态建模在线增量下难以同时守住帧率与精度，本文不进入这条路线，不设对应工作，留作最远展望。")]],
             size=14, spacing=1.30)
    return s


def s_overview(prs, total, n):
    s = base(prs, n, total, "三项研究内容：同一张地图的三个时刻",
             "进入 → 留存 → 复用 · 研究内容一、二、三依次承接")
    l, t, pw, ph = pic(s, "ov_framework", M, Inches(1.42), Inches(7.20), Inches(3.15))
    fig_caption(s, M, t + ph + Inches(0.06), Inches(7.20),
                "图：三项研究内容在系统流程中的位置；实线为在线，虚线为离线或跨会话。")
    x = M + Inches(7.45)
    w = SW - M - x
    stages = [
        ("① 观测入口 · 地图尚未成形", "问题：哪些观测可以进入跟踪与建图", "研究内容一（第 3 章）", C1),
        ("② 地图本体 · 地图成形之后", "问题：它由什么构成、贵在哪里、能否压缩与修复", "研究内容二（第 4 章）", C2),
        ("③ 跨会话复用 · 地图被再次载入", "问题：能否被正确接受并继续生长", "研究内容三（第 5 章）", C3),
    ]
    for i, (head, body, tag, col) in enumerate(stages):
        yy = Inches(1.46) + i * Inches(1.18)
        rect(s, x, yy + Inches(0.04), Pt(2.8), Inches(0.82), fill=col)
        tb(s, x + Inches(0.16), yy, w - Inches(0.16), Inches(0.28), head, 14.5, True, col)
        tb(s, x + Inches(0.16), yy + Inches(0.31), w - Inches(0.16), Inches(0.30), body, 14, False, INK)
        tb(s, x + Inches(0.16), yy + Inches(0.62), w - Inches(0.16), Inches(0.26), tag, 14, False, GREY)
    band(s, Inches(5.28), Inches(1.28), accent=NAVY)
    text_box(s, M + Inches(0.25), Inches(5.40), CW - Inches(0.45), Inches(1.05),
             [[st("数据链：", bold=True, color=NAVY),
               st("研究内容二用的地图由研究内容一系统在 BONN 序列上产出；研究内容三载入的先验地图同样出自这套系统。")],
              [st("前一环未处理好的误差会随观测沉淀进下一环。", bold=True, color=INK)]],
             size=14.5, spacing=1.30, gap=4)
    return s


# --------------------------------------------------------------- 研究内容一
def s_c1_problem(prs, total, n):
    s = base(prs, n, total, "研究内容一 · 研究问题：动态观测的可信度判据",
             "MMM 2027 已录用 · 动态场景鲁棒跟踪")
    bw = (CW - Inches(0.30)) / 2
    by = Inches(1.40)
    bh = Inches(3.62)
    rect(s, M, by, bw, bh, fill=PALE_N)
    rect(s, M, by, Pt(3.2), bh, fill=GREY)
    tb(s, M + Inches(0.25), by + Inches(0.14), bw - Inches(0.5), Inches(0.30),
       "已有做法与代表工作", 15, True, GREY)
    text_box(s, M + Inches(0.25), by + Inches(0.54), bw - Inches(0.5), bh - Inches(0.70), [
        [st("• ", bold=True, color=GREY), st("先分割、后剔除：", bold=True), st("DynaSLAM 以语义分割与多实例跟踪圈出运动像素，直接从数据关联去掉，再补绘被遮挡背景。")],
        [st("• ", bold=True, color=GREY), st("不确定性降权：", bold=True), st("WildGS-SLAM 用预训练特征构造逐像素不确定性，按马氏距离降权，不做硬判断。")],
        [st("• ", bold=True, color=GREY), st("免语义几何一致性：", bold=True), st("Dy3DGS-SLAM、GGD-SLAM、GARAD-SLAM 用几何一致性替代类别标签。")],
    ], size=14.5, spacing=1.28, gap=8)

    rx = M + bw + Inches(0.30)
    rect(s, rx, by, bw, bh, fill=PALE)
    rect(s, rx, by, Pt(3.2), bh, fill=C1)
    tb(s, rx + Inches(0.25), by + Inches(0.14), bw - Inches(0.5), Inches(0.30),
       "代价与留下的缺口", 15, True, C1)
    text_box(s, rx + Inches(0.25), by + Inches(0.54), bw - Inches(0.5), bh - Inches(0.70), [
        [st("• ", bold=True, color=C1), st("二值开关：", bold=True), st("掩码出错会一并抹掉真实结构，被剔除区域不再产生地图内容，误差不可恢复。")],
        [st("• ", bold=True, color=C1), st("外部先验：", bold=True), st("WildGS-SLAM 依赖外部大模型与动态类别先验，换数据集需要重新验证。")],
        [st("• ", bold=True, color=C1), st("几何判据有噪声：", bold=True), st("遮挡边界与深度误差会抬高判据值，动态占比高时失效；多数工作只处理跟踪入口。")],
    ], size=14.5, spacing=1.28, gap=8)

    band(s, Inches(5.18), Inches(1.12), accent=C1)
    text_box(s, M + Inches(0.25), Inches(5.28), CW - Inches(0.45), Inches(0.94), [
        [st("要回答的问题：", bold=True, color=C1),
         st("① 不依赖语义类别，一个观测是否可信能否由一致性本身给出？")],
        [st("② 在这个构造里，哪些组件在哪些场景下是必要的？　③ 方法的适用边界在哪里？")],
    ], size=14.5, spacing=1.26, gap=4)
    return s


def s_c1_method(prs, total, n):
    s = base(prs, n, total, "研究内容一 · 方法：可靠性引导的连续降权",
             "免类别先验 · 只降不升 · 观测永不删除")
    lw = Inches(6.35)
    text_box(s, M, Inches(1.40), lw, Inches(1.85), [
        [st("1 两条流之差　", bold=True, color=C1),
         st("冻结光流网络给出观测流 f", italic=True), st("obs", size=11, baseline=-25000),
         st("；当前深度与自运动重投影得到刚体流 f", italic=True), st("static", size=11, baseline=-25000),
         st("；两者之差衡量观测偏离刚体假设的程度。")],
        [st("2 稳健归一化　", bold=True, color=C1),
         st("以本帧分布的中位数与 MAD 归一（地板 2.0 像素），吸收遮挡边界与光流误差；与深度残差线索融合为静态置信度 s。")],
    ], size=14.5, spacing=1.28, gap=8)

    fy = Inches(3.28)
    rect(s, M, fy, lw, Inches(1.28), fill=PALE)
    rect(s, M, fy, Pt(3.2), Inches(1.28), fill=C1)
    text_box(s, M + Inches(0.22), fy + Inches(0.12), lw - Inches(0.44), Inches(1.06), [
        [st("w", bold=True, italic=True), st("rel", size=12, baseline=-25000), st(" = 1 / (1 + (d/τ)"),
         st("2", size=12, baseline=30000), st(")")],
        [st("τ = median(d) + 1.4826·MAD(d) + ε，　d = 1 − s")],
    ], size=18, spacing=1.25, gap=2)

    text_box(s, M, Inches(4.72), lw, Inches(1.55), [
        [st("3 连续降权　", bold=True, color=C1),
         st("权重取 Cauchy 型，下界 max(w", italic=True), st("rel", size=11, baseline=-25000),
         st(", 0.10)：一个像素最多被衰减十倍，观测永远不会被移除。")],
        [st("4 消费与边界　", bold=True, color=C1),
         st("权重同时进入跟踪残差与候选基元确认；语义掩码是组合配置的可选组件，不单独承担判断。")],
    ], size=14.5, spacing=1.28, gap=8)

    rx = M + lw + Inches(0.30)
    rw = SW - M - rx
    l, t, pw, ph = pic(s, "c1_fig4_weight", rx, Inches(1.44), rw, Inches(2.65))
    fig_caption(s, rx, t + ph + Inches(0.06), rw,
                "图：跟踪权重随动态分数 d=1−s 的变化；虚线为二值掩码，实线为连续降权。")
    text_box(s, rx, Inches(4.66), rw, Inches(1.50), [
        [st("• ", bold=True, color=C1), st("d = τ 时 w = 0.5；权重随 d 增大连续下降，不截断。")],
        [st("• ", bold=True, color=C1), st("二值掩码在阈值处直接归零，观测被移除；连续降权保留观测。")],
        [st("• ", bold=True, color=C1), st("语义掩码（可选）与连续可靠性权重是两条独立通路。")],
    ], size=14, spacing=1.26, gap=6)
    return s


def s_c1_result(prs, total, n):
    s = base(prs, n, total, "研究内容一 · 实验结果：动态观测不再直接计入位姿",
             "BONN 动态数据集 · 全轨迹 ATE RMSE（cm）· 3 种子均值 · 同一复现协议")
    data = [
        ["方法", "crowd", "crowd2", "mv_no_box", "person_tracking2"],
        ["MonoGS（未修改）", "86.5", "147.5", "15.3", "43.8"],
        ["DynaGSLAM", "23.8", "13.7", "12.1", "13.7"],
        ["WildGS-SLAM（单目）", "1.55", "2.17", "1.6", "3.1"],
        ["本文 · 无掩码臂", "34.9", "45.9", "3.1", "9.3"],
        ["本文 · 组合臂", "2.3", "2.2", "2.7", "10.4"],
    ]
    cw = [Inches(4.10), Inches(1.95), Inches(1.95), Inches(1.95), Inches(2.08)]
    table(s, M, Inches(1.42), CW, Inches(2.28), data, cw, font=14,
          header_fill=NAVY, header_color=WHITE,
          row_fills={5: PALE},
          bold_cells={(5, 0), (5, 1), (5, 2), (5, 3), (5, 4)},
          color_cells={(5, 1): C1, (5, 2): C1, (4, 1): GREY, (4, 2): GREY})
    tb(s, M, Inches(3.76), CW, Inches(0.30),
       "注：3 种子均值，单位 cm；组合臂含语义掩码，无掩码臂不含；每行均为同一复现协议下的复现，完整 ± 标准差见中期检查报告表 2。",
       14, False, GREY)
    text_box(s, M, Inches(4.22), CW, Inches(2.20), [
        [st("• ", bold=True, color=C1), st("人群场景　", bold=True),
         st("未修改基线 86.5 / 147.5 cm，组合臂 2.3 / 2.2 cm，差距接近两个数量级。")],
        [st("• ", bold=True, color=C1), st("纯物体　", bold=True),
         st("DynaGSLAM 为 12.1 cm；组合臂 2.7 cm。")],
        [st("• ", bold=True, color=C1), st("最弱一格　", bold=True),
         st("person_tracking2 上 10.4 cm；使用外部单目信号的 WildGS-SLAM 为 3.1 cm。")],
        [st("• ", bold=True, color=C1), st("组件分工　", bold=True),
         st("无掩码臂在人群上 34.9 / 45.9 cm，语义掩码的增益集中在人群场景；受控对照中同一冻结光流的连续加权在 4 条序列全部改善，阈值硬掩码仅 2 条。")],
    ], size=14.5, spacing=1.26, gap=6)
    return s


def s_c1_conclusion(prs, total, n):
    s = base(prs, n, total, "研究内容一 · 结论与边界：组件必要性随场景变化",
             "预注册析因实验 · 8 组合 × 5 序列 × 3 种子 = 120 次")
    l, t, pw, ph = pic(s, "c1_fig2_factorial", M, Inches(1.42), Inches(6.45), Inches(3.05))
    fig_caption(s, M, t + ph + Inches(0.06), Inches(6.45),
                "图：三因子析因实验的逐序列 ATE；柱高为种子均值，误差线为标准差。")
    rx = M + Inches(6.75)
    rw = SW - M - rx
    text_box(s, rx, Inches(1.44), rw, Inches(3.30), [
        [st("• ", bold=True, color=C1), st("可靠性信号　", bold=True),
         st("唯一在全部五个序列上都不为负的组件。")],
        [st("• ", bold=True, color=C1), st("关键帧覆盖　", bold=True),
         st("较易序列移除后退化（对数比 +0.25～+0.72），balloon 上移除反而更好（−0.18）。")],
        [st("• ", bold=True, color=C1), st("鲁棒重加权　", bold=True),
         st("较易序列近乎无效，balloon +0.78、person_tracking +0.41。")],
        [st("• ", bold=True, color=C1), st("结论　", bold=True),
         st("没有一组组件在所有场景都必要；使用前需先判断场景有多动态。")],
    ], size=14, spacing=1.24, gap=7)
    band(s, Inches(4.98), Inches(1.58), accent=C1)
    text_box(s, M + Inches(0.25), Inches(5.08), CW - Inches(0.45), Inches(1.40), [
        [st("边界　", bold=True, color=C1),
         st("person_tracking2 上 10.4 cm，使用外部单目信号的 WildGS-SLAM 为 3.1 cm；静态序列 f3_st_hf 上动态防御开满 29.4 cm（未修改基线 2.8 cm）。")],
        [st("语义掩码是组合配置的可选组件，与连续可靠性权重是两条独立通路；方法需要先判断场景的动态程度。")],
    ], size=14.5, spacing=1.28, gap=4)
    return s


# --------------------------------------------------------------- 研究内容二
def s_c2_problem(prs, total, n):
    s = base(prs, n, total, "研究内容二 · 研究问题：运行后地图是什么、贵在哪里",
             "CVM 2027 已投稿 · 高斯地图压缩与离线修复")
    bw = (CW - Inches(0.30)) / 2
    by = Inches(1.40)
    bh = Inches(3.40)
    rect(s, M, by, bw, bh, fill=PALE_N)
    rect(s, M, by, Pt(3.2), bh, fill=GREY)
    tb(s, M + Inches(0.25), by + Inches(0.14), bw - Inches(0.5), Inches(0.30),
       "已有工作的缺口", 15, True, GREY)
    text_box(s, M + Inches(0.25), by + Inches(0.54), bw - Inches(0.5), bh - Inches(0.70), [
        [st("• ", bold=True, color=GREY), st("评价只看轨迹　", bold=True),
         st("动态场景 SLAM 的评价几乎只看轨迹误差；系统真正存盘、交付与再次载入的是高斯地图。")],
        [st("• ", bold=True, color=GREY), st("压缩以静态/4D 模型为输入　", bold=True),
         st("HAC、Compact 3D、CG-SLAM 等以训练好的模型为对象，SLAM 运行时写出的地图尚未被刻画。")],
        [st("• ", bold=True, color=GREY), st("动态处理在运行期　", bold=True),
         st("误判会沉淀进地图，事后无人纠正；被抹掉的动态内容也不再产生地图内容。")],
    ], size=14.5, spacing=1.28, gap=8)

    rx = M + bw + Inches(0.30)
    rect(s, rx, by, bw, bh, fill=PALE_G)
    rect(s, rx, by, Pt(3.2), bh, fill=C2)
    tb(s, rx + Inches(0.25), by + Inches(0.14), bw - Inches(0.5), Inches(0.30),
       "要回答的四个问题", 15, True, C2)
    text_box(s, rx + Inches(0.25), by + Inches(0.54), bw - Inches(0.5), bh - Inches(0.70), [
        [st("1. 存了什么？　", bold=True, color=INK),
         st("字节构成、近各向同性基元与长尾分布。")],
        [st("2. 能压到多小？　", bold=True, color=INK),
         st("从无损到有损的率失真曲线与工作点。")],
        [st("3. 代价有多大？　", bold=True, color=INK),
         st("冻结地图插入探针，量出被抹掉内容的天花板。")],
        [st("4. 能否补回？　", bold=True, color=INK),
         st("离线修复能找回多少。")],
    ], size=14.5, spacing=1.24, gap=7)
    band(s, Inches(5.02), Inches(1.55), fill=PALE_G, accent=C2)
    text_box(s, M + Inches(0.25), Inches(5.13), CW - Inches(0.45), Inches(1.36), [
        [st("量级　", bold=True, color=C2),
         st("每个基元 80 字节中，24 字节（30%）是光栅化器从不读取的记账字段；动态地图中 78%–92% 的基元接近各向同性（静态序列 52%–76%）；")],
        [st("被反动态范式抹掉的动态内容，在冻结地图上值 17.9–22.2 dB。")],
    ], size=14.5, spacing=1.30, gap=4)
    return s


def s_c2_method(prs, total, n):
    s = base(prs, n, total, "研究内容二 · 方法：冻结地图的离线编解码与修复",
             "静态层逐位不动 · 离线处理")
    l, t, pw, ph = pic(s, "c2_fig1_pipeline", M, Inches(1.42), Inches(6.50), Inches(3.10))
    fig_caption(s, M, t + ph + Inches(0.06), Inches(6.50),
                "图：在线产生地图，离线压缩与修复；虚线以下为本文工作。")
    rx = M + Inches(6.80)
    rw = SW - M - rx
    text_box(s, rx, Inches(1.44), rw, Inches(4.55), [
        [st("• ", bold=True, color=C2), st("可比底图　", bold=True),
         st("11 个可复现系统在同一批序列、同一指标、同一对齐下产图横比，分开系统差异与动态内容本身的开销。")],
        [st("• ", bold=True, color=C2), st("离线压缩　", bold=True),
         st("逐图范围的均匀量化 + 剪枝 + zlib 熵编码，无学习参数；三档位宽 16/8/8/8/8、10/6/6/6/6、8/4/4/4/4。")],
        [st("• ", bold=True, color=C2), st("保留全范围　", bold=True),
         st("量化按该图自身范围取均匀步长（两端写入文件头）；少数长尾基元撑开范围且承重，收缩范围会掉质量，因此只调位宽、不收缩。")],
        [st("• ", bold=True, color=C2), st("离线修复　", bold=True),
         st("把 DynaGSLAM 式动态高斯管理搬到离线；静态层逐位不动，只重建腾空区；输出为层序列。")],
    ], size=14, spacing=1.26, gap=7)
    band(s, Inches(5.04), Inches(1.50), fill=PALE_G, accent=C2)
    text_box(s, M + Inches(0.25), Inches(5.15), CW - Inches(0.45), Inches(1.28), [
        [st("共同纪律：", bold=True, color=C2),
         st("压缩只处理冻结地图，修复只重建腾空区；静态层逐位不变，输出为按时间的层序列。")],
        [st("机制归属：修复机制本体属 DynaGSLAM；本文增量是放置方式、静态冻结隔离与时间放置对照。")],
    ], size=14.5, spacing=1.28, gap=4)
    return s


def s_c2_result(prs, total, n):
    s = base(prs, n, total, "研究内容二 · 实验结果：压缩工作点与离线修复",
             "42 张地图 · 7 条 BONN 序列 · 3 种子均值 · 码率与渲染质量权衡")
    l, t, pw, ph = pic(s, "c2_fig2_rd", M, Inches(1.42), Inches(7.05), Inches(3.05))
    fig_caption(s, M, t + ph + Inches(0.06), Inches(7.05),
                "图：七条 BONN 序列率失真曲线；实线为基线臂，虚线为最终臂。")
    rx = M + Inches(7.35)
    rw = SW - M - rx
    stats = [
        ("5.96×", "近无损工作点", "ΔPSNR −0.01 dB"),
        ("8.77×", "中等工作点", "ΔPSNR −0.06 dB"),
        ("15.11×", "激进工作点", "ΔPSNR −0.64 dB"),
    ]
    for i, (big, name, sub) in enumerate(stats):
        yy = Inches(1.50) + i * Inches(0.76)
        tb(s, rx, yy, Inches(1.45), Inches(0.46), big, 24, True, C2)
        tb(s, rx + Inches(1.52), yy + Inches(0.02), rw - Inches(1.52), Inches(0.28),
           name, 14.5, True, INK)
        tb(s, rx + Inches(1.52), yy + Inches(0.32), rw - Inches(1.52), Inches(0.26),
           sub, 14, False, GREY)
    tb(s, rx, Inches(3.92), rw, Inches(0.60),
       "无损通用压缩器上限 1.62×；学习型压缩器相对本文近无损点的额外收益 <10%。",
       14, False, INK, spacing=1.24)
    band(s, Inches(4.98), Inches(1.58), fill=PALE_G, accent=C2)
    text_box(s, M + Inches(0.25), Inches(5.08), CW - Inches(0.45), Inches(1.40), [
        [st("反动态代价　", bold=True, color=C2),
         st("被抹掉的动态内容在冻结地图上值 17.9–22.2 dB。")],
        [st("离线修复　", bold=True, color=C2),
         st("7 序列 × 3 种子 21/21 过门，动态区恢复 5.49–8.95 dB，静态区变化在 ±0.25 dB 内，代价 0.11–0.30×。")],
        [st("同一机制放线上（仅两条序列）　", bold=True, color=C2),
         st("逐帧建图开销 +88.6%–95.1%，损伤静态区，未通过判据；该对照为描述性，非单变量归因。")],
    ], size=14, spacing=1.24, gap=4)
    return s


def s_c2_conclusion(prs, total, n):
    s = base(prs, n, total, "研究内容二 · 结论与边界：字节账与修复的边界",
             "80 字节/基元 · 静态层逐位不动 · 离线事后成立")
    l, t, pw, ph = pic(s, "c2_fig4_bytes", M, Inches(1.44), Inches(6.40), Inches(2.10))
    fig_caption(s, M, t + ph + Inches(0.06), Inches(6.40),
                "图：一个高斯基元的 80 字节构成（灰色为记账字段）。")
    rx = M + Inches(6.72)
    rw = SW - M - rx
    text_box(s, rx, Inches(1.44), rw, Inches(3.35), [
        [st("• ", bold=True, color=C2), st("字节账　", bold=True),
         st("80 字节中 56 字节为渲染器读取字段，24 字节（30%）为记账字段；对全部 20 字段与渲染器读取的 14 字段编码，码率只差 1.04 倍。")],
        [st("• ", bold=True, color=C2), st("收益来源　", bold=True),
         st("渲染字段的量化方式；无学习参数的均匀量化 + zlib 拿到大部分收益，学习型额外收益 <10%。")],
        [st("• ", bold=True, color=C2), st("修复的保护　", bold=True),
         st("静态层冻结与生命周期管理缺一不可：两者同时去掉，静态区掉 11.7–16.7 dB，图层规模涨到约 100 倍。")],
        [st("• ", bold=True, color=C2), st("保留率　", bold=True),
         st("被抹除区域的动态基元保留率：无运动组 0.80–0.93，冻结组 0.10–0.39——大半渲染质量靠几何保留挽回。")],
    ], size=14, spacing=1.24, gap=7)
    band(s, Inches(4.96), Inches(1.60), fill=PALE_G, accent=C2)
    text_box(s, M + Inches(0.25), Inches(5.06), CW - Inches(0.45), Inches(1.42), [
        [st("边界　", bold=True, color=C2),
         st("结论只在离线事后成立，不改善在线跟踪，也不减少在线建图开销；输出为层序列，不能直接替换合并后的单文件地图；")],
        [st("修复机制本体属 DynaGSLAM，本文增量是放置方式、静态冻结隔离与时间放置对照；证据限于同一系统产生的 RGB-D 地图，修复质量依赖跟踪环节的掩码。")],
    ], size=14, spacing=1.30, gap=4)
    return s


# --------------------------------------------------------------- 研究内容三
def s_c3_problem(prs, total, n):
    s = base(prs, n, total, "研究内容三 · 研究问题：跨会话接管的两种失效",
             "初稿完成，打磨后投期刊 · 跨会话地图接管的坐标修正")
    l, t, pw, ph = pic(s, "c3_fig1_failure", M, Inches(1.42), Inches(7.20), Inches(2.50),
                       wide=True)
    fig_caption(s, M, t + ph + Inches(0.06), Inches(7.20),
                "图：跨会话接管的两类失效——(a) 状态失效，(b) 坐标失效。")
    rx = M + Inches(7.45)
    rw = SW - M - rx
    tb(s, rx, Inches(1.42), rw, Inches(0.30), "两类失效", 15, True, C3)
    text_box(s, rx, Inches(1.82), rw, Inches(2.15), [
        [st("状态失效　", bold=True, color=C3),
         st("载入替换了参数与账本，优化器状态未随迁；第一次参数变异就产生长度不匹配，被运行期一致性校验拦下。")],
        [st("坐标失效　", bold=True, color=RED),
         st("两会话各自锚定在首帧相机位姿，载入地图内部自洽却落在另一个位置；不报错，只让误差从 1.7 cm 量级升至 3.3 cm 量级。")],
    ], size=14, spacing=1.26, gap=8)
    band(s, Inches(4.36), Inches(1.82), fill=PALE_O, accent=C3)
    text_box(s, M + Inches(0.25), Inches(4.46), CW - Inches(0.45), Inches(1.66), [
        [st("已有工作　", bold=True, color=C3),
         st("多会话与多智能体高斯 SLAM（Chain-SLAM、MAGiC-SLAM、OminiMAG-SLAM）对齐位姿或子图，默认子图内部逐基元状态自洽；")],
        [st("传统 SLAM 的因子图、iSAM、LT-mapper 只管位姿，逐基元的参数与账本不进入因子图。")],
        [st("要回答的问题　", bold=True, color=C3),
         st("会话边界上有几类失效？各自缺了什么？补上之后还剩多少代价？")],
    ], size=14.5, spacing=1.28, gap=5)
    return s


def s_c3_method(prs, total, n):
    s = base(prs, n, total, "研究内容三 · 方法：坐标修正与状态一致性前提",
             "首帧真值位姿是协议输入条件 · 只用公开量计算刚体变换")
    lw = Inches(6.65)
    text_box(s, M, Inches(1.40), lw, Inches(4.95), [
        [st("1 状态一致性（使能条件）　", bold=True, color=C3),
         st("参数张量、账本张量、优化器统计量三族基数在任意时刻相等；追加、收缩、载入三条路径同一规则；运行期校验加负对照回归。不作为贡献。")],
        [st("2 坐标修正　", bold=True, color=C3),
         st("载入时对每个基元施加单个刚体变换，作用于位置与朝向；不透明度、尺度与生命周期账本不随位姿变化。")],
        [st("3 变换来源　", bold=True, color=C3),
         st("只用公开量：官方 sensor-to-metric 矩阵、固定轴映射矩阵、每会话首帧真值位姿；不拟合系统估计轨迹，不针对测试序列优化。")],
        [st("4 输入条件　", bold=True, color=C3),
         st("每会话一个首帧真值位姿是真实输入要求，协议不是纯在线定位方法；当前配置为零阶球谐，旋转朝向与旋转位置严格等价。")],
        [st("5 载入协议　", bold=True, color=C3),
         st("变换后按一等几何体接纳：锚定当前关键帧、观测清零、无谱系、优化器重建。")],
    ], size=14, spacing=1.26, gap=8)

    rx = M + lw + Inches(0.30)
    rw = SW - M - rx
    rect(s, rx, Inches(1.44), rw, Inches(1.88), fill=PALE_O)
    rect(s, rx, Inches(1.44), Pt(3.2), Inches(1.88), fill=C3)
    text_box(s, rx + Inches(0.22), Inches(1.56), rw - Inches(0.44), Inches(1.64), [
        [st("x′ = R x + t", bold=True, italic=True, size=20)],
        [st("q′ = q", bold=True, italic=True, size=20), st("R", italic=True, size=14, baseline=-25000),
         st(" ∘ q", bold=True, italic=True, size=20)],
        [st("det R = +1", size=16)],
        [st("R 为正旋转，t 为平移；协方差随朝向旋转，尺度张量不变。")],
    ], size=14, spacing=1.22, gap=2)
    ry = Inches(3.58)
    rect(s, rx, ry, rw, Inches(2.72), fill=PALE_N)
    tb(s, rx + Inches(0.22), ry + Inches(0.14), rw - Inches(0.44), Inches(0.30),
       "两套坐标系为何不同", 15, True, C3)
    text_box(s, rx + Inches(0.22), ry + Inches(0.54), rw - Inches(0.44), Inches(2.04), [
        [st("每一会话的世界坐标系锚定在该会话首帧相机位姿上；RGB-D 载入器读取逐帧位姿文件，不是米制传感器轨迹。")],
        [st("同一房间的两次录制可差数十度旋转与米级平移，两者各自都是正确的；差异只在会话边界出现，且不报错。")],
    ], size=14, spacing=1.30, gap=6)
    return s


def s_c3_result(prs, total, n):
    s = base(prs, n, total, "研究内容三 · 实验结果：未修正的代价与有界残余",
             "Bonn RGB-D Dynamic 同一房间 · 三对会话 · 自建 / 修正 / 未修正三臂 · 跑满 854 帧")
    l, t, pw, ph = pic(s, "c3_fig2_necessity", M, Inches(1.42), Inches(5.25), Inches(3.00),
                       wide=True)
    fig_caption(s, M, t + ph + Inches(0.06), Inches(5.25),
                "图：三对会话上三个臂的 ATE；柱高为种子均值，括号内为所需旋转。")
    rx = M + Inches(5.60)
    rw = SW - M - rx
    text_box(s, rx, Inches(1.44), rw, Inches(3.45), [
        [st("• ", bold=True, color=C3), st("未修正的代价　", bold=True),
         st("三个配对未修正比修正高 1.18–1.46 cm（所需旋转 10.6°–44.1°）；接管跑完全程不报错，失败是静默的。")],
        [st("• ", bold=True, color=C3), st("修正后的残余　", bold=True),
         st("crowd3 上 0.13–0.15 cm，与自建参考的种子极差同量级（1.1–1.3 倍）。")],
        [st("• ", bold=True, color=C3), st("crowd 会话　", bold=True),
         st("残余逐种子变号，被自建自身的种子极差淹没，不可分辨。")],
        [st("• ", bold=True, color=C3), st("重叠　", bold=True),
         st("crowd3 内重叠 83.6% → 28.6%，修正接管 ATE 仅变化 0.0012 cm，只报告未检出额外退化。")],
    ], size=14, spacing=1.24, gap=7)
    band(s, Inches(4.96), Inches(1.38), fill=PALE_O, accent=C3)
    text_box(s, M + Inches(0.25), Inches(5.06), CW - Inches(0.45), Inches(1.18), [
        [st("时间结构　", bold=True, color=C3),
         st("前 50 帧的超出量是其余帧的 1.99× 与 4.05×，其余帧仍为正。")],
        [st("逐帧误差另有慢摆动，两臂各自幅度更大，摆动的来源尚未定位；修正后的残余只与同一会话自建参考的种子波动相比。")],
    ], size=14, spacing=1.28, gap=4)
    return s


def s_c3_conclusion(prs, total, n):
    s = base(prs, n, total, "研究内容三 · 结论与边界：载入的是材料，不是成品",
             "逐基元谱系追踪 · 三对会话 · 两种测试会话")
    l, t, pw, ph = pic(s, "c3_fig3_lineage", M, Inches(1.42), Inches(6.40), Inches(2.52),
                       wide=True)
    fig_caption(s, M, t + ph + Inches(0.06), Inches(6.40),
                "图：终地图的谱系构成（a）与后代/原生基元对比（b）。")
    rx = M + Inches(6.72)
    rw = SW - M - rx
    text_box(s, rx, Inches(1.44), rw, Inches(2.60), [
        [st("• ", bold=True, color=C3), st("谱系去向　", bold=True),
         st("载入基元以原样存活不到 0.5%，连同后代却占终地图的 43.5%–46.5%。")],
        [st("• ", bold=True, color=C3), st("读法　", bold=True),
         st("载入的地图起材料作用，不是可直接沿用的成品。")],
        [st("• ", bold=True, color=C3), st("两类失效分开处理　", bold=True),
         st("修好状态不消除坐标失效；坐标失效不报错，只让误差变大。")],
    ], size=14, spacing=1.24, gap=8)
    band(s, Inches(4.46), Inches(2.10), fill=PALE_O, accent=C3)
    text_box(s, M + Inches(0.25), Inches(4.56), CW - Inches(0.45), Inches(1.92), [
        [st("边界　", bold=True, color=C3),
         st("每会话一个首帧真值位姿是输入条件；实验限于同一房间同一数据集的三对会话，低重叠只到 28.6%；零阶球谐；")],
        [st("crowd 上残余被种子波动淹没、不可分辨；先验误差的传播路径与逐帧慢摆动来源尚未定位；")],
        [st("状态一致性契约只修实现特定的记账缺陷，不作为贡献。")],
    ], size=14, spacing=1.28, gap=4)
    return s


# --------------------------------------------------------------- 问题 / 计划 / 论文
def s_problems(prs, total, n):
    s = base(prs, n, total, "存在的问题", "均为研究内容本身的边界，不是进度问题")
    blocks = [
        ("内容一", C1, [
            ("精度：", "person_tracking2 上 10.4 cm，使用外部单目信号的 WildGS-SLAM 为 3.1 cm。"),
            ("配置：", "120 次析因实验中组件必要性随场景类型变化，目前给不出一组对所有场景都合适的配置。"),
            ("边界：", "静态序列 f3_st_hf 上动态防御开满 29.4 cm（未修改基线 2.8 cm），场景无动态内容时存在误降权风险。"),
        ]),
        ("内容二", C2, [
            ("修复只收回一部分：", "排除动态内容的代价 17.9–22.2 dB，离线修复恢复 5.5–9.0 dB。"),
            ("只在离线成立：", "不改善在线跟踪与建图开销；同一机制在线开销 +88.6%–95.1%，未过判据。"),
            ("外推有限：", "读数来自同一系统产生的地图，证据限于 RGB-D；层序列与单文件编解码不联动。"),
        ]),
        ("内容三", C3, [
            ("硬性输入：", "每会话一个首帧真值位姿必须外部给定，协议不是纯在线定位；扰动敏感性未测。"),
            ("覆盖有限：", "同一房间三对会话；低重叠只到 28.6%。"),
            ("样本量与未定位：", "低重叠未修正臂仅 1 个种子；先验误差传播路径与慢摆动来源未定位；仅零阶球谐。"),
        ]),
    ]
    y0 = Inches(1.36)
    bh = Inches(1.66)
    gap = Inches(0.10)
    for bi, (name, col, items) in enumerate(blocks):
        y = y0 + bi * (bh + gap)
        rect(s, M, y, Inches(1.55), bh, fill=[PALE, PALE_G, PALE_O][bi])
        rect(s, M, y, Pt(3.4), bh, fill=col)
        tb(s, M + Inches(0.18), y + Inches(0.62), Inches(1.25), Inches(0.40),
           name, 16, True, col)
        paras = []
        for ii, (head, body) in enumerate(items, 1):
            paras.append([st(f"{ii}. ", bold=True, color=col),
                          st(head, bold=True, color=INK), st(body)])
        text_box(s, M + Inches(1.72), y + Inches(0.10), CW - Inches(1.85), bh - Inches(0.16),
                 paras, size=14.5, spacing=1.20, gap=5)
    return s


def s_plan(prs, total, n):
    s = base(prs, n, total, "下一步计划",
             "2026 年 12 月 — 2027 年 4 月 · 研究内容三投出与第 5 章写作")
    l, t, pw, ph = pic(s, "plan_gantt", M, Inches(1.44), Inches(7.40), Inches(3.15))
    fig_caption(s, M, t + ph + Inches(0.06), Inches(7.40),
                "图：2026 年 12 月至 2027 年 4 月的工作安排；红色虚线为四个节点。")
    rx = M + Inches(7.70)
    rw = SW - M - rx
    items = [
        ("1 月", "研究内容三论文投出", "核对正文数字与原始数据，整理源文件、图件与投稿材料。"),
        ("2–3 月", "第 5 章写作与三项补充实验", "未修正臂补种子、首帧位姿加扰动、crowd 会话补种子。"),
        ("3 月", "全文统稿与口径统一", "题目、实验批次标注、图表编号与交叉引用、排版。"),
        ("4 月", "送审与答辩准备", "查重、送审、答辩申请，整理代码与复现说明。"),
    ]
    for i, (when, what, how) in enumerate(items):
        yy = Inches(1.50) + i * Inches(1.02)
        tb(s, rx, yy, Inches(0.95), Inches(0.28), when, 14, True, C2)
        tb(s, rx + Inches(1.00), yy, rw - Inches(1.00), Inches(0.28), what, 14.5, True, INK)
        tb(s, rx + Inches(1.00), yy + Inches(0.31), rw - Inches(1.00), Inches(0.60),
           how, 14, False, GREY, spacing=1.22)
    band(s, Inches(5.62), Inches(0.66), accent=NAVY)
    tb(s, M + Inches(0.25), Inches(5.78), CW - Inches(0.45), Inches(0.30),
       "研究内容二若在此前收到审稿意见，按意见修改并同步到学位论文第 4 章。",
       14, False, INK)
    return s


def s_thesis(prs, total, n):
    s = base(prs, n, total, "学位论文与阶段性成果",
             "三项内容对应学位论文第 3、4、5 章 · 状态截至 2026 年 12 月 13 日")
    data = [
        ["研究内容", "小论文", "状态", "学位论文"],
        ["研究内容一　动态场景鲁棒跟踪", "MMM 2027", "已录用", "第 3 章（已定稿）"],
        ["研究内容二　高斯地图压缩与离线修复", "CVM 2027", "已投稿", "第 4 章（已定稿）"],
        ["研究内容三　跨会话地图接管的坐标一致性", "初稿完成", "未投稿", "第 5 章（继续写作）"],
    ]
    cw = [Inches(4.60), Inches(2.35), Inches(2.20), Inches(2.94)]
    table(s, M, Inches(1.42), CW, Inches(2.10), data, cw, font=14,
          header_fill=NAVY, header_color=WHITE,
          row_fills={1: PALE, 2: PALE_G, 3: PALE_O},
          bold_cells={(1, 0), (2, 0), (3, 0)})
    tb(s, M, Inches(3.68), CW, Inches(0.30),
       "注：研究内容一、二对应第 3、4 章，已完成并定稿；研究内容三对应第 5 章，随论文打磨继续写作。",
       14, False, GREY)
    bw = (CW - Inches(0.30)) / 2
    by = Inches(4.18)
    rect(s, M, by, bw, Inches(2.05), fill=PALE_N)
    rect(s, M, by, Pt(3.2), Inches(2.05), fill=NAVY)
    tb(s, M + Inches(0.25), by + Inches(0.14), bw - Inches(0.5), Inches(0.30),
       "学位论文进度", 15, True, NAVY)
    text_box(s, M + Inches(0.25), by + Inches(0.54), bw - Inches(0.5), Inches(1.36), [
        [st("• ", bold=True, color=NAVY), st("第 3、4 章对应研究内容一、二，已完成并定稿。")],
        [st("• ", bold=True, color=NAVY), st("第 5 章对应研究内容三，随论文打磨继续写作。")],
        [st("• ", bold=True, color=NAVY), st("第 1、2、6 章随三项内容同步复核。")],
    ], size=14, spacing=1.24, gap=5)

    rx = M + bw + Inches(0.30)
    rect(s, rx, by, bw, Inches(2.05), fill=PALE_N)
    rect(s, rx, by, Pt(3.2), Inches(2.05), fill=C2)
    tb(s, rx + Inches(0.25), by + Inches(0.14), bw - Inches(0.5), Inches(0.30),
       "成果与代码", 15, True, C2)
    text_box(s, rx + Inches(0.25), by + Inches(0.54), bw - Inches(0.5), Inches(1.36), [
        [st("• ", bold=True, color=C2), st("MMM 2027 已录用，camera-ready 终稿已交付；CVM 2027 已投稿；研究内容三初稿完成，打磨后投期刊。")],
        [st("• ", bold=True, color=C2), st("每项内容一个独立代码仓（RoGS-SLAM、RoGS-Map、RoGS-Takeover），带说明文档、环境配置与复现脚本。")],
    ], size=14, spacing=1.24, gap=5)
    return s


def s_end(prs, total, n):
    s = dup(prs, P_END)
    page_no(s, n, total)
    lines = [
        ("内容一", "人群序列 86.5 cm → 2.3 cm，已录用"),
        ("内容二", "离线压缩 6–15 倍；离线修复 21/21 过门"),
        ("内容三", "拆出两类失效；crowd3 残余 0.13–0.15 cm"),
    ]
    for i, (a, b) in enumerate(lines):
        y = Inches(5.16) + i * Inches(0.42)
        tb(s, Inches(4.62), y, Inches(1.30), Inches(0.26), a, 14, True,
           RGBColor(0x9F, 0xC4, 0xF0))
        tb(s, Inches(5.98), y, Inches(5.40), Inches(0.26), b, 14, False,
           RGBColor(0xEF, 0xF4, 0xFC))
    return s


# --------------------------------------------------------------- 装配
def build():
    prs = Presentation(str(TPL))
    load_logo(prs)
    plan = [
        (s_cover, None),
        (s_catalog, None),
        (s_section, ("ONE", "研究背景与现状")),
        (s_background, None),
        (s_related1, None),
        (s_related2, None),
        (s_gaps, None),
        (s_section, ("TWO", "研究内容与进展")),
        (s_overview, None),
        (s_c1_problem, None), (s_c1_method, None), (s_c1_result, None), (s_c1_conclusion, None),
        (s_c2_problem, None), (s_c2_method, None), (s_c2_result, None), (s_c2_conclusion, None),
        (s_c3_problem, None), (s_c3_method, None), (s_c3_result, None), (s_c3_conclusion, None),
        (s_section, ("THREE", "存在的问题")),
        (s_problems, None),
        (s_section, ("FOUR", "下一步计划")),
        (s_plan, None),
        (s_thesis, None),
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
    # 删除模板原有 21 页
    for _ in range(len(prs.slides) - total):
        sid = prs.slides._sldIdLst[0]
        rId = sid.get(qn("r:id"))
        prs.part.drop_rel(rId)
        prs.slides._sldIdLst.remove(sid)
    prs.save(str(OUT))
    print("written", OUT, len(prs.slides), "slides")


if __name__ == "__main__":
    build()
