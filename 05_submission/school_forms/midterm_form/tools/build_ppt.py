#!/usr/bin/env python3
"""中期检查汇报 PPT（10 分钟）。

版式按每一页要讲的东西来定，不套模板：
  总览用框架图，问题用对照，结果用数据图，边界用三栏，计划用甘特图。
配色：三项内容各一色（蓝 / 墨绿 / 赭橙），全篇只用于区分类别，不做装饰。
数字与报告一致，不另造。图片取自 ../figs/，301 dpi PNG。
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "figs"
ASSETS = HERE.parent / "assets"
OUT = HERE.parent / "中期检查汇报_10分钟.pptx"

INK = RGBColor(0x1A, 0x1D, 0x21)
GREY = RGBColor(0x6B, 0x71, 0x78)
FAINT = RGBColor(0x9A, 0xA0, 0xA6)
LINE = RGBColor(0xDD, 0xE1, 0xE6)
PALE = RGBColor(0xF5, 0xF7, 0xFA)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

BLUE = RGBColor(0x1F, 0x4E, 0x79)
GREEN = RGBColor(0x2E, 0x6E, 0x4E)
ORANGE = RGBColor(0xB0, 0x5A, 0x1E)
RED = RGBColor(0xA8, 0x2A, 0x2A)

SW, SH = Inches(13.333), Inches(7.5)
M = Inches(0.70)                      # 左右边距
CW = SW - 2 * M                       # 内容宽度 11.93 in

FONT = "微软雅黑"


# ------------------------------------------------------------------ 基础件
def tb(slide, x, y, w, h, text="", size=16, bold=False, color=INK,
       align=PP_ALIGN.LEFT, spacing=1.3, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    for i, line in enumerate(text.split("\n")):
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


def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.RECTANGLE,
         radius=None):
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
    # 去掉 <p:style>：其中的 effectRef idx="2" 会强制套一层主题阴影，
    # 光写 <a:effectLst/> 压不住它。删掉 style 后形状只按 spPr 渲染。
    from pptx.oxml.ns import qn
    st = s._element.find(qn("p:style"))
    if st is not None:
        s._element.remove(st)
    spPr = s._element.spPr
    if spPr.find(qn("a:effectLst")) is None:
        spPr.append(spPr.makeelement(qn("a:effectLst"), {}))
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    return s


def head(slide, main, kicker=None, accent=BLUE, y=Inches(0.52)):
    """页标题：上方小字（可选）+ 主标题 + 一条短色带。"""
    if kicker:
        tb(slide, M, y - Inches(0.30), CW, Inches(0.28), kicker, 12.5, False, FAINT)
    tb(slide, M, y, CW, Inches(0.62), main, 27, True, INK)
    rect(slide, M, y + Inches(0.72), Inches(0.72), Pt(3.2), fill=accent)


def page(slide, n, total, label=""):
    tb(slide, SW - M - Inches(1.1), SH - Inches(0.48), Inches(1.1), Inches(0.26),
       f"{n} / {total}", 10.5, False, FAINT, PP_ALIGN.RIGHT)
    if label:
        tb(slide, M, SH - Inches(0.48), Inches(6.0), Inches(0.26), label, 10.5, False, FAINT)


def pic(slide, name, x, y, max_w, max_h, align="center", wide=False):
    """按原始比例缩放放进给定框，不拉伸。

    wide=True 时优先用 figs_embed/ 的横版重绘件（字更大、正文更短），
    适合 PPT 这种缩得很小的场景；没有横版就退回 figs/。
    """
    emb = HERE.parent / "figs_embed" / f"{name}.png"
    p = emb if (wide and emb.exists()) else FIG / f"{name}.png"
    w, h = Image.open(p).size
    k = min(max_w / w, max_h / h)
    pw, ph = int(w * k), int(h * k)
    left = x + (max_w - pw) // 2 if align == "center" else x
    top = y + (max_h - ph) // 2 if align == "center" else y
    slide.shapes.add_picture(str(p), left, top, pw, ph)
    return left, top, pw, ph


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def bullets(slide, x, y, w, h, items, size=15, gap=10, spacing=1.35):
    """items: [(加粗小标, 说明)]，小标可为空。"""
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
            r2.text = ("　" if h1 else "") + body
            r2.font.size = Pt(size)
            r2.font.color.rgb = GREY if h1 else INK
            r2.font.name = FONT
    return box


# ------------------------------------------------------------------ 各页
def s_cover(prs):
    s = blank(prs)
    rect(s, 0, 0, SW, SH, fill=WHITE)
    # 左侧竖向色带，三条细线对应三项内容
    for i, c in enumerate((BLUE, GREEN, ORANGE)):
        rect(s, 0, Inches(2.05 + i * 1.15), Pt(5.5), Inches(0.78), fill=c)

    logo = ASSETS / "ujn_logo_842.png"   # 842×265，投影下比 557×65 清晰
    if logo.exists():
        w, h = Image.open(logo).size
        lw = Inches(2.30)
        s.shapes.add_picture(str(logo), M + Inches(0.12), Inches(0.62), lw, int(lw * h / w))

    tb(s, M + Inches(0.12), Inches(2.00), CW, Inches(0.34),
       "硕士学位论文 · 中期检查汇报", 13.5, False, FAINT)
    tb(s, M + Inches(0.12), Inches(2.52), CW - Inches(0.2), Inches(1.75),
       "动态场景三维高斯泼溅 SLAM 的\n鲁棒跟踪、地图压缩与跨会话复用", 32.5, True, INK, spacing=1.42)

    rect(s, M + Inches(0.12), Inches(4.52), Inches(0.9), Pt(3), fill=BLUE)

    tb(s, M + Inches(0.12), Inches(4.85), CW, Inches(0.95),
       "陈彬　　学号 202421100478　　计算机科学与技术\n指导教师：苏洁　　信息科学与工程学院", 14, False, GREY, spacing=1.55)
    tb(s, M + Inches(0.12), SH - Inches(0.92), CW, Inches(0.3), "2026 年 12 月 15 日", 12.5, False, FAINT)
    notes(s, "各位老师好。我汇报的题目是《动态场景三维高斯泼溅 SLAM 的鲁棒跟踪、地图压缩与跨会话复用》。"
             "三项研究工作分别对应一次运行之前、之后和下一次复用，我按这个顺序讲，最后说存在的问题和下一步安排。")


def s_chain(prs):
    """总览：同一张地图的三个时刻。用一条时间轴串起来，而不是硬套模板的四宫格。"""
    s = blank(prs)
    head(s, "三项工作处理的是同一张地图的三个时刻", "开题后研究方向调整，研究内容收敛为三项，各对应一篇小论文")

    y0 = Inches(2.28)
    # 时间轴
    rect(s, M + Inches(0.9), y0 + Inches(1.28), CW - Inches(1.8), Pt(1.6), fill=LINE)

    stages = [
        ("①", "观测入口", "地图还没成形", "哪些观测可以进来", BLUE, "MMM 2027　已录用"),
        ("②", "地图本体", "地图成形之后", "它是什么、能不能压小与修好", GREEN, "CVM 2027　在审"),
        ("③", "跨会话复用", "地图被再次载入", "能不能被正确接受", ORANGE, "初稿完成　未投"),
    ]
    cw = (CW - Inches(0.4)) / 3
    for i, (num, name, when, what, color, status) in enumerate(stages):
        x = M + i * (cw + Inches(0.2))
        # 节点
        dot = rect(s, x + cw / 2 - Inches(0.19), y0 + Inches(1.28) - Inches(0.17),
                   Inches(0.38), Inches(0.38), fill=color, shape=MSO_SHAPE.OVAL)
        tb(s, x, y0 - Inches(0.10), cw, Inches(0.34), num + "　" + name, 17.5, True, color, PP_ALIGN.CENTER)
        tb(s, x, y0 + Inches(0.30), cw, Inches(0.30), when, 12.5, False, FAINT, PP_ALIGN.CENTER)
        tb(s, x, y0 + Inches(0.78), cw, Inches(0.42), what, 14.5, False, INK, PP_ALIGN.CENTER)
        # 状态
        by = y0 + Inches(1.96)
        box = rect(s, x + Inches(0.35), by, cw - Inches(0.7), Inches(0.40), fill=PALE)
        tb(s, x + Inches(0.35), by + Inches(0.07), cw - Inches(0.7), Inches(0.28),
           status, 11.5, False, color, PP_ALIGN.CENTER)

    # 底部一句：链是接起来的
    rect(s, M, Inches(5.36), CW, Inches(0.95), fill=PALE)
    rect(s, M, Inches(5.36), Pt(3.5), Inches(0.95), fill=BLUE)
    tb(s, M + Inches(0.34), Inches(5.55), CW - Inches(0.6), Inches(0.62),
       "链在数据上也是接起来的：内容二用的地图是内容一在 BONN 上跑出来的，内容三载入的先验地图同样出自这套系统。"
       "前一环没处理好的东西会原样进入下一环。", 13.5, False, INK, spacing=1.42)

    page(s, 2, 13, "研究内容之间的关系")
    notes(s, "先用一页说明三项工作的关系。它们不是三个并列的改进点，而是同一张地图在三个时刻上的状态："
             "建图之前，哪些观测能进来；建完之后，这张地图是什么、贵在哪里、能不能压小修好；"
             "被下一次会话载入时，能不能被正确接受。这三项在数据上也是串起来的，第二项用的地图就是第一项的系统跑出来的。")


def s_c1_idea(prs):
    """内容一 上半：问题与做法。左右对照，左边旧路线，右边本文入口。"""
    s = blank(prs)
    head(s, "内容一　不判断像素属于哪一类，只判断它此刻值不值得信",
         "MMM 2027　已录用", BLUE)

    # 旧路线
    lw = Inches(5.35)
    rect(s, M, Inches(1.86), lw, Inches(2.62), fill=PALE)
    tb(s, M + Inches(0.30), Inches(2.02), lw - Inches(0.6), Inches(0.3),
       "已有做法：先检测、再剔除", 14, True, GREY)
    tb(s, M + Inches(0.30), Inches(2.48), lw - Inches(0.6), Inches(1.85),
       "用语义分割划出动态区域，整体丢掉。\n"
       "代价：动态判断变成逐帧的分类，\n判断一旦出错就不可恢复。", 14, False, INK, spacing=1.5)

    # 箭头
    tb(s, M + lw + Inches(0.06), Inches(2.85), Inches(0.5), Inches(0.4), "→", 26, False, FAINT, PP_ALIGN.CENTER)

    # 本文
    rx = M + lw + Inches(0.62)
    rw = SW - M - rx
    rect(s, rx, Inches(1.86), rw, Inches(2.62), fill=None, line=BLUE, lw=1.4)
    tb(s, rx + Inches(0.30), Inches(2.02), rw - Inches(0.6), Inches(0.3),
       "本文：连续权重，不做开关", 14, True, BLUE)
    tb(s, rx + Inches(0.30), Inches(2.48), rw - Inches(0.6), Inches(1.85),
       "观测光流 −（当前深度与自运动推出的刚性光流）\n"
       "＝ 观测偏离刚体假设的程度\n"
       "→ 稳健归一化 → 权重（0.10 到 1，最多衰减十倍）", 13.5, False, INK, spacing=1.55)

    # 三个要点
    keys = [
        ("观测永不被移除", "权重有 0.10 的下界，这是与掩码最尖锐的差别"),
        ("不用跨场景调参", "阈值取自本帧自己的分布，崩溃点 50%"),
        ("一个信号两处用", "同时进入跟踪残差与候选基元的确认环节"),
    ]
    kw = (CW - Inches(0.5)) / 3
    for i, (h1, b1) in enumerate(keys):
        x = M + i * (kw + Inches(0.25))
        y = Inches(4.74)
        rect(s, x, y, Pt(2.6), Inches(0.86), fill=BLUE)
        tb(s, x + Inches(0.20), y - Inches(0.03), kw - Inches(0.2), Inches(0.30), h1, 14.5, True, INK)
        tb(s, x + Inches(0.20), y + Inches(0.31), kw - Inches(0.2), Inches(0.66), b1, 12, False, GREY, spacing=1.32)

    page(s, 3, 13, "研究内容一")
    notes(s, "第一项工作。动态场景最大的困难是运动物体破坏了静态假设。常规做法是用语义分割把动态像素挑出来整体丢掉，"
             "问题是判断变成逐帧的分类，一旦分错误差就进了位姿，而且不可恢复。"
             "我们换了入口：不去分它是什么，而是判断它此刻值不值得信，写成 0.10 到 1 的连续权重。"
             "权重有下界，所以观测永远不被移除，这是和掩码最本质的区别。这个信号同时用在两处：位姿求解的残差，和候选基元的确认。")


def s_c1_result(prs):
    """内容一 下半：结果。左边数据图，右边读数与结论。"""
    s = blank(prs)
    head(s, "内容一　人群场景的差距接近两个数量级", "BONN 动态数据集，全轨迹 ATE RMSE，3 种子均值", BLUE)

    pic(s, "ppt_c1_main", M, Inches(1.80), Inches(6.55), Inches(4.05), align="left")

    x = M + Inches(6.95)
    w = SW - M - x
    rows = [
        ("人群序列", "86.5 → 2.3", "cm", "147.5 → 2.2 cm"),
        ("纯物体", "15.3 → 2.7", "cm", ""),
        ("纯人（最难）", "43.8 → 10.4", "cm", "四格里最弱的一格"),
    ]
    y = Inches(1.92)
    for i, (name, v1, unit, v2) in enumerate(rows):
        yy = y + i * Inches(0.92)
        tb(s, x, yy, w, Inches(0.26), name, 12, False, FAINT)
        tb(s, x, yy + Inches(0.26), w, Inches(0.34), v1 + "  " + unit, 17, True, BLUE)
        if v2:
            tb(s, x, yy + Inches(0.60), w, Inches(0.26), v2, 11.5, False, GREY)

    rect(s, x, Inches(4.86), w, Inches(1.38), fill=PALE)
    tb(s, x + Inches(0.22), Inches(4.98), w - Inches(0.44), Inches(1.15),
       "研究结果：增益来自权重形式本身，不只是多拿了信息。\n"
       "同样一份冻结光流，换成朴素硬掩码，4 条序列只有 2 条稳定改善；加权 4 条全部改善。",
       11.5, False, INK, spacing=1.42)

    page(s, 4, 13, "研究内容一")
    notes(s, "结果上，人群场景从 86.5 和 147.5 厘米降到 2.3 和 2.2 厘米，接近两个数量级。"
             "纯物体从 15.3 降到 2.7。最难的纯人序列是 10.4 厘米，这一格我们没有回避，它是四项里最弱的。"
             "需要说明增益从哪里来：同样一份冻结光流，换成朴素的硬掩码，四条序列里只有两条稳定改善，而我们的加权四条全部改善。"
             "所以增益来自权重的形式本身，不只是多拿了一份光流信息。")


def s_c1_fact(prs):
    """内容一 第三页：组件必要性与边界。这是老师最可能追问的地方。"""
    s = blank(prs)
    head(s, "内容一　没有任何一组组件在所有场景都必要", "预注册析因实验，120 次（8 组合 × 5 序列 × 3 种子）", BLUE)

    pic(s, "c1_fig2_factorial", M, Inches(1.78), Inches(6.30), Inches(3.55), align="left")

    x = M + Inches(6.70)
    w = SW - M - x
    tb(s, x, Inches(1.86), w, Inches(0.3), "三条组件的作用并不一样", 14, True, INK)
    items = [
        ("关键帧覆盖", "较易场景上最大的杠杆，但在混合运动上反而变差"),
        ("鲁棒重加权", "易场景近乎无效，困难场景的防线"),
        ("可靠性信号", "唯一在全部五个序列上都不为负"),
    ]
    yy = Inches(2.26)
    for i, (h1, b1) in enumerate(items):
        y = yy + i * Inches(0.86)
        rect(s, x, y + Inches(0.06), Pt(2.4), Inches(0.56), fill=BLUE)
        tb(s, x + Inches(0.18), y, w - Inches(0.18), Inches(0.28), h1, 12.5, True, INK)
        tb(s, x + Inches(0.18), y + Inches(0.30), w - Inches(0.18), Inches(0.48), b1, 11.5, False, GREY, spacing=1.3)

    rect(s, x, Inches(5.02), w, Inches(1.18), fill=None, line=LINE, lw=1.0)
    tb(s, x + Inches(0.20), Inches(5.14), w - Inches(0.40), Inches(0.96),
       "使用前提：先知道场景有多动态。\n静态序列上把防御开满，反而会把正常观测错误降权。",
       11.5, False, INK, spacing=1.42)

    page(s, 5, 13, "研究内容一")
    notes(s, "这一页是我们自己拆自己。120 次析因实验，结论是没有任何一条序列上三个组件同时必要。"
             "三个组件的作用并不一样：关键帧覆盖在容易的场景上是最大的杠杆，但在混合运动上移除它反而更好；"
             "鲁棒重加权在容易的场景几乎无效，它的价值在困难场景；只有可靠性信号在五个序列上都不为负。"
             "所以方法是有效的，但有一个使用前提：得先知道场景有多动态。静态场景上把防御开满，会把正常观测错误降权，"
             "这是我们自己在 TUM 静坐序列上测出来的反面结果。")


def s_c2_idea(prs):
    """内容二 上半：把地图当对象。四步流程，横向排。"""
    s = blank(prs)
    head(s, "内容二　把运行后留下的地图，当作一个独立对象来读", "CVM 2027　已投稿，暂无审稿消息", GREEN)

    tb(s, M, Inches(1.78), CW, Inches(0.30),
       "已有压缩都以训练好的静态或 4D 模型为输入；SLAM 运行时写出的地图，还没有被当作一类输入刻画过。",
       13.5, False, GREY)

    steps = [
        ("① 解剖", "里面存了什么", "20 个字段里的冗余在哪里"),
        ("② 压缩", "能压到多小", "均匀量化 + 熵编码"),
        ("③ 代价", "排除动态内容贵在哪", "被擦除区域 17.9–22.2 dB"),
        ("④ 修复", "排除的能否补回", "离线装回，5.5–9.0 dB"),
    ]
    n = len(steps)
    cw = (CW - Inches(0.30) * (n - 1)) / n
    for i, (name, q, how) in enumerate(steps):
        x = M + i * (cw + Inches(0.30))
        y = Inches(2.30)
        rect(s, x, y, cw, Inches(2.05), fill=PALE)
        rect(s, x, y, cw, Pt(3), fill=GREEN)
        tb(s, x + Inches(0.24), y + Inches(0.24), cw - Inches(0.48), Inches(0.34), name, 15.5, True, GREEN)
        tb(s, x + Inches(0.24), y + Inches(0.72), cw - Inches(0.48), Inches(0.62), q, 14, False, INK, spacing=1.35)
        tb(s, x + Inches(0.24), y + Inches(1.48), cw - Inches(0.48), Inches(0.46), how, 11.5, False, GREY, spacing=1.3)

    # 解剖的四条
    tb(s, M, Inches(4.66), CW, Inches(0.30), "解剖给出的四条", 14, True, INK)
    four = [
        ("三成字节是记账字段", "光栅化器从不读取，但它们不能白拿"),
        ("四元数偏离单位范数", "四个参数编码三个自由度，本就多一维"),
        ("多数基元接近各向同性", "三个尺度分量几乎相等"),
        ("少数极端基元承重", "把数值范围撑开，不能简单截掉"),
    ]
    fw = (CW - Inches(0.45)) / 2
    for i, (h1, b1) in enumerate(four):
        col, row = i % 2, i // 2
        x = M + col * (fw + Inches(0.45))
        y = Inches(5.04) + row * Inches(0.76)
        tb(s, x, y, fw, Inches(0.28), "·  " + h1, 12.5, True, INK)
        tb(s, x + Inches(0.22), y + Inches(0.30), fw - Inches(0.22), Inches(0.30), b1, 11.5, False, GREY)

    page(s, 6, 13, "研究内容二")
    notes(s, "第二项工作研究的是地图本身。以往动态 SLAM 只看轨迹误差，但系统真正存盘、交付、再载入的是地图。"
             "已有的高斯地图压缩都是针对训练好的模型，SLAM 运行时写出来的地图没有被刻画过。我们分四步：解剖、压缩、量化代价、离线修复。"
             "解剖有四个发现，其中一个要特别说明：每个基元的字节里有三成是光栅化器不读取的记账字段，"
             "但这一项不是压缩收益的来源——它们是常量，第一遍通用熵编码就把冗余消掉了。"
             "真正可利用的冗余在渲染器读取的字段里：四元数普遍偏离单位范数，多数基元接近各向同性。")


def s_c2_result(prs):
    """内容二 下半：结果 + 放置位置的对照。"""
    s = blank(prs)
    head(s, "内容二　简单的编解码器拿到大部分收益，但只能放在离线", "42 张地图；7 条 BONN 序列，3 种子", GREEN)

    pic(s, "c2_fig2_rd", M, Inches(1.72), Inches(5.95), Inches(3.12), align="left")

    # 关键读数
    x = M + Inches(6.30)
    w = SW - M - x
    stats = [
        ("5.96×", "近无损工作点", "全图 PSNR 仅 −0.01 dB"),
        ("15.1×", "激进工作点", "−0.64 dB"),
        ("< 10%", "学习型压缩器的额外收益", "与本文近无损点相比"),
    ]
    for i, (big, name, sub) in enumerate(stats):
        y = Inches(1.86) + i * Inches(1.20)
        tb(s, x, y, Inches(1.55), Inches(0.52), big, 24, True, GREEN)
        tb(s, x + Inches(1.62), y + Inches(0.02), w - Inches(1.62), Inches(0.30), name, 12.5, True, INK)
        tb(s, x + Inches(1.62), y + Inches(0.32), w - Inches(1.62), Inches(0.42), sub, 11, False, GREY, spacing=1.3)

    # 在线 vs 离线
    y0 = Inches(5.42)
    tb(s, M, y0 - Inches(0.30), CW, Inches(0.26),
       "同一个修复机制，放在线还是放离线——这是本文最直接的一个对照", 12.5, False, FAINT)
    cards = [
        ("放在线", RED, "开销 +95.1% / +88.6%", "还损伤静态区，未通过判据"),
        ("放离线", GREEN, "开销 0.11–0.30×", "动态区恢复 5.5–9.0 dB，21 格全部通过"),
    ]
    cw2 = (CW - Inches(0.35)) / 2
    for i, (name, color, big, sub) in enumerate(cards):
        x2 = M + i * (cw2 + Inches(0.35))
        rect(s, x2, y0, cw2, Inches(0.92), fill=PALE)
        rect(s, x2, y0, Pt(3), Inches(0.92), fill=color)
        tb(s, x2 + Inches(0.24), y0 + Inches(0.10), Inches(1.5), Inches(0.28), name, 12, True, color)
        tb(s, x2 + Inches(1.65), y0 + Inches(0.08), cw2 - Inches(1.9), Inches(0.30), big, 14, True, INK)
        tb(s, x2 + Inches(1.65), y0 + Inches(0.42), cw2 - Inches(1.9), Inches(0.42), sub, 11, False, GREY, spacing=1.3)

    page(s, 7, 13, "研究内容二")
    notes(s, "压缩结果：近无损点是 5.96 倍，全图 PSNR 只掉 0.01 分贝；激进一点可以到 15 倍。"
             "我们还和后训练的学习型压缩器比过，它的额外收益不到一成，说明可压缩性内在于地图的统计结构。"
             "这一页下面这个对照更值得说：同一个修复机制，放在在线环路里开销增加约九成，还损伤静态区，没有通过判据；"
             "放到离线，开销降到原运行时间的三成以内，21 格全部通过。差距来自放在哪里，不是实现效率。")


def s_c3_idea(prs):
    """内容三 上半：两类失效。"""
    s = blank(prs)
    head(s, "内容三　接管有两类失效，修好一类不等于修好另一类", "初稿完成，尚未投稿", ORANGE)

    pic(s, "c3_fig1_failure", M, Inches(1.80), Inches(7.05), Inches(2.40), align="left", wide=True)

    x = M + Inches(7.50)
    w = SW - M - x
    items = [
        ("状态失效", "参数到了，维护它的优化器与生命周期账本没有跟着迁移", ORANGE),
        ("坐标失效", "状态修好之后它仍然在，未处理时不报任何错误", RED),
    ]
    for i, (h1, b1, color) in enumerate(items):
        y = Inches(1.86) + i * Inches(1.28)
        rect(s, x, y + Inches(0.04), Pt(2.6), Inches(0.94), fill=color)
        tb(s, x + Inches(0.20), y, w - Inches(0.2), Inches(0.30), h1, 14, True, color)
        tb(s, x + Inches(0.20), y + Inches(0.34), w - Inches(0.2), Inches(0.62), b1, 11.5, False, GREY, spacing=1.35)

    # 坐标差的来源与修正
    y2 = Inches(4.66)
    tb(s, M, y2 - Inches(0.02), CW, Inches(0.28), "坐标为什么会差，以及怎么修", 13.5, True, INK)
    boxes = [
        ("为什么差", "每个会话的世界坐标系锚在自己的首帧相机位姿上；载入器读的是逐帧位姿文件，"
                    "不是米制传感器轨迹。同一房间的两次录制可以相差数十度旋转与米级平移，两者各自都是对的。"),
        ("怎么修", "取单个刚体变换，在载入时作用于每个基元的位置与朝向。变换由公开量算出："
                  "传感器到米制矩阵、固定轴映射矩阵、每个会话首帧的真值位姿。不向系统估计的轨迹拟合。"),
    ]
    bw = (CW - Inches(0.40)) / 2
    for i, (h1, b1) in enumerate(boxes):
        x2 = M + i * (bw + Inches(0.40))
        rect(s, x2, y2 + Inches(0.32), bw, Inches(1.42), fill=PALE)
        tb(s, x2 + Inches(0.22), y2 + Inches(0.44), bw - Inches(0.44), Inches(0.28), h1, 12, True, ORANGE)
        tb(s, x2 + Inches(0.22), y2 + Inches(0.76), bw - Inches(0.44), Inches(0.92), b1, 11, False, INK, spacing=1.38)

    page(s, 8, 13, "研究内容三")
    notes(s, "第三项处理跨会话接管。一次会话建好的地图，载入另一次会话继续建图，会出错，而且错得不报错。"
             "我们把失败拆成两类。一类是状态失效：载入的参数到了，但维护它的优化器和生命周期账本没有跟着迁移。"
             "另一类是坐标失效：状态修好之后它仍然在，而且未处理时不报任何错误。"
             "原因是每个会话的坐标系锚在自己的首帧相机位姿上，而载入器读的是逐帧位姿文件，不是米制轨迹，"
             "所以同一房间的两次录制可以差几十度旋转和米级平移，两者各自都是对的。修正是取一个刚体变换，只用公开量和首帧真值位姿算，不拟合系统估计的轨迹。")


def s_c3_result(prs):
    """内容三 下半：结果 + 谱系。"""
    s = blank(prs)
    head(s, "内容三　修正是必要的；残余在一个会话上有界，在另一个上检不出", "Bonn RGB-D Dynamic，同一房间的三对会话", ORANGE)

    pic(s, "c3_fig2_necessity", M, Inches(1.74), Inches(5.05), Inches(3.22), align="left")
    pic(s, "c3_fig3_lineage", M + Inches(5.25), Inches(1.74), Inches(6.35), Inches(3.22), align="left")

    rows = [
        ("必要性", "未修正比修正高 1.18–1.46 cm。三个配对所需旋转不同、种子数不同，只陈述幅度，不读成随角度单调变化。"),
        ("残余", "crowd3 上 0.13–0.15 cm，与种子波动同量级；另一个会话从头建图自身的种子极差就有 0.91 cm，残余被淹没。"),
        ("载入基元的去向", "以原样存活不到 0.5%，连同后代却占 43.5%–46.5%。载入的地图是材料，不是成品。"),
    ]
    y = Inches(5.06)
    for i, (h1, b1) in enumerate(rows):
        yy = y + i * Inches(0.60)
        tb(s, M, yy, Inches(1.55), Inches(0.28), h1, 11.5, True, ORANGE)
        tb(s, M + Inches(1.65), yy, CW - Inches(1.65), Inches(0.52), b1, 11.5, False, INK, spacing=1.3)

    page(s, 9, 13, "研究内容三")
    notes(s, "结果上，不修正的代价是 1.18 到 1.46 厘米。这三个配对所需旋转各不相同、种子数也不一样，"
             "所以我们只陈述幅度，不把它读成随错位角单调变化的关系。"
             "修正之后残余在 crowd3 上是 0.13 到 0.15 厘米，和种子间波动同量级；在另一个会话上，那个会话自身从头建图的种子极差就有 0.91 厘米，"
             "残余被淹没，检不出。右边这张图是载入基元的去向：以原样存活下来的不到 0.5%，但连同它们的后代占了 43.5% 到 46.5%。"
             "这说明存档地图在新会话里是材料，不是成品。")


def s_problems(prs):
    """问题：三栏，但每栏给一句“这说明了什么”，避免变成清单。"""
    s = blank(prs)
    head(s, "三项内容各自剩下的问题", "都是研究内容本身的边界，不是进度问题", GREY)

    cols = [
        ("内容一", BLUE, [
            ("最弱的一格", "person_tracking2 上 10.4 cm，落后于用外部单目信号的系统"),
            ("写法上的边界", "给不出一组对所有场景都合适的组件配置"),
            ("反面结果", "静态场景下防御开满，会把正常观测错误降权"),
        ]),
        ("内容二", GREEN, [
            ("只收回一部分", "17.9–22.2 dB 的代价只找回 5.5–9.0 dB"),
            ("只在离线成立", "不改善在线跟踪，也不减少在线建图开销"),
            ("外推有限", "读数只来自同一系统的地图，且限于 RGB-D 数据"),
        ]),
        ("内容三", ORANGE, [
            ("硬性输入", "首帧真值位姿必须外部给定，不是纯在线定位方法"),
            ("样本量小", "三对会话都在同一房间；低重叠那一对的未修正臂仅 1 个种子"),
            ("尚未定位", "先验误差经由哪条路径传播进来，还没有回答"),
        ]),
    ]
    cw = (CW - Inches(0.40) * 2) / 3
    for i, (name, color, items) in enumerate(cols):
        x = M + i * (cw + Inches(0.40))
        tb(s, x, Inches(1.86), cw, Inches(0.36), name, 16, True, color)
        rect(s, x, Inches(2.26), cw, Pt(2.2), fill=color)
        for j, (h1, b1) in enumerate(items):
            y = Inches(2.48) + j * Inches(1.42)
            tb(s, x, y, cw, Inches(0.28), h1, 12.5, True, INK)
            tb(s, x, y + Inches(0.32), cw, Inches(0.80), b1, 11.5, False, GREY, spacing=1.38)

    page(s, 10, 13, "存在的问题")
    notes(s, "下面说问题。这三项都是研究内容本身的边界，不是进度问题。"
             "内容一最弱的是 pure-person 序列，差距来自信息源；而且组件配置随场景而变，给不出一组通用配置。"
             "内容二修复只收回一部分，而且结论都是离线的，不改善在线跟踪；读数只来自同一系统的地图，只到 RGB-D。"
             "内容三首帧真值位姿是硬性输入；三对会话在同一个房间，低重叠那一对的未修正臂只有一个种子；"
             "先验误差的传播路径还没有定位。这一条我们没有把未解决的写成结论。")


def s_plan(prs):
    s = blank(prs)
    head(s, "下一步：把第三项投出去，把第 5 章重写完", "2026 年 12 月 — 2027 年 4 月", GREEN)

    pic(s, "plan_gantt", M, Inches(1.80), Inches(7.85), Inches(3.05), align="left")

    x = M + Inches(8.15)
    w = SW - M - x
    items = [
        ("1 月", "第三项论文投出", "摘要压到 250 词以内，数字逐项核对"),
        ("2–3 月", "第 5 章整体重写", "补三项实验：未修正臂补种子、首帧位姿加扰动、crowd 补种子"),
        ("3 月", "全文统稿", "题目与口径统一，图表编号与交叉引用"),
        ("4 月", "送审与答辩准备", "查重、送审、答辩报告"),
    ]
    for i, (when, what, how) in enumerate(items):
        y = Inches(1.90) + i * Inches(1.18)
        tb(s, x, y, Inches(0.92), Inches(0.30), when, 13, True, GREEN)
        tb(s, x + Inches(1.02), y, w - Inches(1.02), Inches(0.28), what, 12.5, True, INK)
        tb(s, x + Inches(1.02), y + Inches(0.30), w - Inches(1.02), Inches(0.66), how, 10.5, False, GREY, spacing=1.32)

    page(s, 11, 13, "工作计划")
    notes(s, "下一步安排。一月把第三项投出去，同时把摘要压到 250 词以内、正文数字逐项核对。"
             "二月到三月重写学位论文第 5 章，同时补三项实验：低重叠那一对的未修正臂补到三个种子、首帧位姿加扰动、crowd 会话补种子。"
             "三月统稿，四月送审。")


def s_thesis(prs):
    """学位论文进度。用一条横条表示六章，比表格更直观。"""
    s = blank(prs)
    head(s, "学位论文：六章成文，第 5 章在按现行方案重写", "2026 年 12 月 5 日定稿的全文 100 页，正文约 5.0 万字，18 幅图", BLUE)

    chapters = [
        ("第 1 章", "绪论", 6512, "成文", None),
        ("第 2 章", "相关工作", 7454, "成文", None),
        ("第 3 章", "研究内容一", 9232, "成文", BLUE),
        ("第 4 章", "研究内容二", 9862, "成文", GREEN),
        ("第 5 章", "研究内容三", 11465, "重写中", ORANGE),
        ("第 6 章", "结论与展望", 5441, "成文", None),
    ]
    total_chars = 49966
    bar_x, bar_w = M, CW
    y = Inches(2.30)
    acc = 0
    for i, (num, name, chars, state, color) in enumerate(chapters):
        seg = bar_w * chars / total_chars
        fill = color if color else RGBColor(0xC8, 0xCE, 0xD6)
        rect(s, bar_x + acc, y, seg, Inches(0.46), fill=fill)
        # 章号在条内
        if seg > Inches(0.45):
            tb(s, bar_x + acc, y + Inches(0.09), seg, Inches(0.28), num, 10.5, True, WHITE, PP_ALIGN.CENTER)
        acc += seg

    # 说明
    tb(s, M, y + Inches(0.62), CW, Inches(0.26), "条宽按正文字数，合计 49,966 字", 10.5, False, FAINT)

    # 三项与章节的对应
    y2 = Inches(3.62)
    note = [
        ("第 3 章 / 第 4 章", "分别对应研究内容一、二，已定稿", BLUE),
        ("第 5 章", "现有稿子按研究内容三的早期思路写成，整体替换，不修补", ORANGE),
        ("第 1、2、6 章", "涉及研究内容三的表述同步修改", GREY),
    ]
    for i, (a, b, color) in enumerate(note):
        yy = y2 + i * Inches(0.72)
        rect(s, M, yy + Inches(0.08), Pt(2.6), Inches(0.44), fill=color)
        tb(s, M + Inches(0.22), yy, Inches(2.55), Inches(0.30), a, 13, True, INK)
        tb(s, M + Inches(2.85), yy, CW - Inches(2.85), Inches(0.30), b, 12.5, False, GREY)

    # 小论文
    y3 = Inches(6.02)
    rect(s, M, y3 - Inches(0.12), CW, Inches(0.72), fill=PALE)
    tb(s, M + Inches(0.24), y3 + Inches(0.04), CW - Inches(0.5), Inches(0.44),
       "三篇小论文均已成稿　　MMM 2027 已录用　·　CVM 2027 在审　·　研究内容三初稿完成，计划 2027 年 1 月投出",
       12.5, False, INK, spacing=1.3)

    page(s, 12, 13, "学位论文进度")
    notes(s, "学位论文整体情况。六章全部成文，定稿的全文一百页、正文约五万字、十八幅图。"
             "第 3 章和第 4 章已经定稿，分别对应前两项研究内容。第 5 章的现有稿子还是按早期思路写的，"
             "约一万一千字、六图八表，要整体替换而不是修补，同时第 1、2、6 章里相关的表述也要一起改。这是工作量最大的一项。"
             "三篇小论文都已成稿，一篇已录用，一篇在审，第三篇初稿完成。")


def s_end(prs):
    s = blank(prs)
    rect(s, M, Inches(2.55), Inches(0.9), Pt(3.2), fill=BLUE)
    tb(s, M, Inches(2.82), CW, Inches(0.70), "请各位老师批评指正", 30, True, INK)
    tb(s, M, Inches(3.72), CW, Inches(0.40), "谢谢", 15, False, FAINT)

    # 三句回顾
    lines = [
        ("内容一", "人群场景从 86.5 cm 降到 2.3 cm，已录用", BLUE),
        ("内容二", "6 倍压缩几乎无损；同一修复机制放离线才负担得起", GREEN),
        ("内容三", "拆出状态与坐标两类失效；修正是必要的，残余在一个会话上有界", ORANGE),
    ]
    for i, (a, b, color) in enumerate(lines):
        y = Inches(4.72) + i * Inches(0.62)
        tb(s, M, y, Inches(1.45), Inches(0.28), a, 12, True, color)
        tb(s, M + Inches(1.55), y, CW - Inches(1.55), Inches(0.28), b, 12.5, False, GREY)
    page(s, 13, 13)
    notes(s, "汇报到这里。三项工作分别处理同一张地图的观测入口、地图形态和复用状态，各有各的边界，"
             "边界都写在报告里。下一步是一月投出第三项，二到三月重写第 5 章，四月送审。请各位老师批评指正。")


def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = SW, SH
    for fn in (s_cover, s_chain, s_c1_idea, s_c1_result, s_c1_fact,
               s_c2_idea, s_c2_result, s_c3_idea, s_c3_result,
               s_problems, s_plan, s_thesis, s_end):
        fn(prs)
    prs.save(OUT)
    print("written", OUT, len(prs.slides.__iter__.__self__._sldIdLst), "slides")


if __name__ == "__main__":
    build()
