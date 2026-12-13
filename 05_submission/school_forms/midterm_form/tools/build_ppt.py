#!/usr/bin/env python3
"""中期检查汇报 PPT（10 分钟，12 页）。

图片一律复用 ../figs/ 下的 300dpi PNG；数字与报告中一致，不另造。
版面：16:9，白底，深灰字，蓝/橙/绿三色区分三项研究内容。
"""
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Emu, Inches, Pt
from PIL import Image

HERE = Path(__file__).resolve().parent
FIG = HERE.parent / "figs"
OUT = HERE.parent / "中期检查汇报_10分钟.pptx"

INK = RGBColor(0x22, 0x22, 0x22)
GREY = RGBColor(0x66, 0x66, 0x66)
LIGHT = RGBColor(0xF4, 0xF6, 0xF8)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
ORANGE = RGBColor(0xB0, 0x5A, 0x1E)
GREEN = RGBColor(0x2E, 0x6E, 0x4E)
LINE = RGBColor(0xD5, 0xDA, 0xE0)

SW, SH = Inches(13.333), Inches(7.5)
MARGIN = Inches(0.62)


def textbox(slide, x, y, w, h, text, size=18, bold=False, color=INK,
            align=PP_ALIGN.LEFT, line_spacing=1.25, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Emu(0)
    tf.margin_top = tf.margin_bottom = Emu(0)
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = "微软雅黑"
    return tb


def title(slide, main, sub=None, accent=BLUE):
    textbox(slide, MARGIN, Inches(0.42), SW - 2 * MARGIN, Inches(0.55), main, 28, True, INK)
    y = Inches(1.02)
    if sub:
        textbox(slide, MARGIN, y, SW - 2 * MARGIN, Inches(0.4), sub, 15, False, GREY)
        y = Inches(1.46)
    bar = slide.shapes.add_shape(1, MARGIN, y, Inches(0.9), Pt(3.5))
    bar.fill.solid(); bar.fill.fore_color.rgb = accent; bar.line.fill.background()
    bar.shadow.inherit = False


def picture(slide, name, x, y, max_w, max_h):
    p = FIG / f"{name}.png"
    w, h = Image.open(p).size
    ratio = min(max_w / w, max_h / h)
    pw, ph = int(w * ratio), int(h * ratio)
    left = x + (max_w - pw) // 2
    top = y + (max_h - ph) // 2
    slide.shapes.add_picture(str(p), left, top, pw, ph)


def bullets(slide, x, y, w, h, items, size=16, gap=8, color=INK):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Emu(0)
    for i, (head, body) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap); p.line_spacing = 1.3
        if head:
            r = p.add_run(); r.text = "· " + head
            r.font.size = Pt(size); r.font.bold = True; r.font.color.rgb = color; r.font.name = "微软雅黑"
        if body:
            r2 = p.add_run(); r2.text = ("　" if head else "") + body
            r2.font.size = Pt(size); r2.font.color.rgb = INK; r2.font.name = "微软雅黑"
    return tb


def footer(slide, n, total):
    textbox(slide, SW - Inches(1.5), SH - Inches(0.55), Inches(1.0), Inches(0.3),
            f"{n} / {total}", 11, False, GREY, PP_ALIGN.RIGHT)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def build():
    prs = Presentation()
    prs.slide_width, prs.slide_height = SW, SH
    TOTAL = 12
    # ---------------- 1 封面 ----------------
    s = blank(prs)
    textbox(s, MARGIN, Inches(1.55), SW - 2 * MARGIN, Inches(1.5),
            "动态场景三维高斯泼溅 SLAM 的\n鲁棒跟踪、地图压缩与跨会话复用", 34, True, INK, line_spacing=1.35)
    textbox(s, MARGIN, Inches(3.45), SW - 2 * MARGIN, Inches(0.5),
            "学位论文中期检查汇报", 20, False, BLUE)
    textbox(s, MARGIN, Inches(5.0), SW - 2 * MARGIN, Inches(0.9),
            "陈彬　　计算机科学与技术　　202421100478\n导师：苏洁　　信息科学与工程学院", 15, False, GREY, line_spacing=1.5)
    textbox(s, MARGIN, Inches(6.55), SW - 2 * MARGIN, Inches(0.4), "2026 年 12 月 15 日", 14, False, GREY)
    notes(s, "各位老师上午好。我汇报的题目是动态场景三维高斯泼溅 SLAM 的鲁棒跟踪、地图压缩与跨会话复用。"
             "下面按三项研究内容汇报进展，重点是每项工作解决了什么问题、做到什么程度、还剩什么问题。")

    # ---------------- 2 一页看懂 ----------------
    s = blank(prs)
    title(s, "三项工作处理的是同一张地图的三个时刻", "前一项的输出是后一项的输入，数据上也是串起来的")
    picture(s, "ov_framework", MARGIN, Inches(1.75), SW - 2 * MARGIN, Inches(3.55))
    textbox(s, MARGIN, Inches(5.55), SW - 2 * MARGIN, Inches(1.3),
            "成形之前，哪些观测能进来（内容一）；成形之后，它是什么、能不能压小与修好（内容二）；"
            "被复用时，能不能被正确接受（内容三）。\n三项工作各对应一篇小论文：一篇已录用，一篇在审，一篇初稿完成。",
            16, False, INK, line_spacing=1.4)
    footer(s, 2, TOTAL)
    notes(s, "先用一张图说明三项工作的关系。三项不是三个并列的改进点，它们处理同一张地图在不同阶段的问题："
             "地图还没建的时候，哪些观测可以进来；建完之后，这张地图是什么、贵在哪、能不能压小；"
             "被下一次会话复用时，能不能被正确接受。前一项没处理好的问题会进入下一项，"
             "而且数据上是连着的，第二项用的地图就是第一项的系统跑出来的。")

    # ---------------- 3 内容一 问题与方法 ----------------
    s = blank(prs)
    title(s, "内容一：不依赖语义类别，判断观测值不值得信", "已录用（MMM 2027）", BLUE)
    bullets(s, MARGIN, Inches(1.85), Inches(6.0), Inches(4.6), [
        ("已有做法的代价", "先用语义分割划出动态区域再整体剔除，判断一旦出错就不可恢复"),
        ("换一个入口", "不判断属于哪一类，只判断此刻值不值得信，写成连续量"),
        ("两条光流比对", "观测光流与刚性场景应有的光流之差，衡量观测偏离刚体假设的程度"),
        ("权重有下界", "0.10 到 1 之间，最多衰减十倍，观测永不被移除"),
        ("不用跨场景调参", "阈值取自本帧自己的分布，崩溃点 50%"),
    ], 16, 10)
    picture(s, "c1_fig1_pipeline", Inches(6.95), Inches(1.85), Inches(5.75), Inches(4.4))
    footer(s, 3, TOTAL)
    notes(s, "第一项工作。动态场景里最大的问题是运动物体破坏了静态假设。常规做法是用语义分割把动态像素挑出来丢掉，"
             "问题是判断变成逐帧的分类，一旦分错，误差就直接进入位姿，而且不可恢复。"
             "我们换了一个入口：不去分它是什么，而是判断它此刻值不值得信，把这个过程写成 0.10 到 1 之间的连续权重。"
             "权重有下界，所以观测永远不会被移除，这是和掩码最本质的区别。阈值也取自当前帧自己的分布，不用跨场景调参。")

    # ---------------- 4 内容一 结果 ----------------
    s = blank(prs)
    title(s, "内容一：人群场景的差距接近两个数量级", "BONN 动态数据集，全轨迹 ATE RMSE，3 种子", BLUE)
    picture(s, "c1_fig2_factorial", MARGIN, Inches(1.7), Inches(6.2), Inches(4.3))
    bullets(s, Inches(7.05), Inches(1.95), Inches(5.65), Inches(4.4), [
        ("人群场景", "完整方法 2.2 到 2.7 cm，未修改基线 86.5 与 147.5 cm"),
        ("最难的序列", "person_tracking2 上 10.4 cm，是四个场景里最难的"),
        ("受控对照", "同样的光流换成朴素阈值，4 条里只有 2 条改善；我们的加权 4 条全部改善"),
        ("析因实验", "120 次，没有任何一条序列上三个组件同时必要"),
    ], 15.5, 10)
    footer(s, 4, TOTAL)
    notes(s, "结果上，人群场景的改善最大，从 86.5 和 147.5 厘米降到 2.2 到 2.7 厘米，接近两个数量级。"
             "最难的 person_tracking2 上是 10.4 厘米，这一格我们没有回避。"
             "右边这张图是 120 次析因实验，结论是没有一条序列上三个组件同时必要，"
             "也就是说必要的组件集合随场景类型而变，方法的使用前提是先知道场景有多动态。")

    # ---------------- 5 内容二 问题与方法 ----------------
    s = blank(prs)
    title(s, "内容二：把运行后的地图当作独立对象来读", "已投稿（CVM 2027）", GREEN)
    bullets(s, MARGIN, Inches(1.85), Inches(6.1), Inches(4.6), [
        ("既有研究不看这个对象", "高斯地图压缩以训练好的模型为输入，SLAM 运行时写出的地图没有被刻画过"),
        ("四个问题", "里面存了什么、能压到多小、排除动态内容的代价、被排除的能否补回"),
        ("解剖的发现", "三成字节是从不被读取的记账字段；四元数普遍偏离单位范数；多数基元接近各向同性"),
        ("为什么不用学习型", "后训练的学习型压缩器与我们的近无损点相差不到 10%"),
    ], 16, 10)
    picture(s, "c2_fig1_pipeline", Inches(7.0), Inches(1.9), Inches(5.7), Inches(4.2))
    footer(s, 5, TOTAL)
    notes(s, "第二项工作研究的是地图本身。以往动态 SLAM 只看轨迹误差，但系统真正存盘、交付、再次载入的是地图。"
             "已有的高斯地图压缩都是针对训练好的模型，动态 SLAM 运行时写出来的地图没有被当作一类输入刻画过。"
             "我们分四步：解剖这张地图、压缩、量化排除动态内容的代价、把被抹掉的内容离线补回来。"
             "解剖发现三成字节是从不被读取的记账字段，这个发现直接解释了为什么简单的量化就够用。")

    # ---------------- 6 内容二 结果 ----------------
    s = blank(prs)
    title(s, "内容二：简单的编解码器拿到大部分收益", "42 张地图；7 条 BONN 序列，三种子", GREEN)
    picture(s, "c2_fig2_rd", MARGIN, Inches(1.7), Inches(6.0), Inches(4.3))
    bullets(s, Inches(6.85), Inches(1.85), Inches(5.85), Inches(4.5), [
        ("压缩", "6 倍时渲染 PSNR 只损失约 0.01 dB，激进工作点 15 倍"),
        ("排除动态内容的代价", "被擦除区域 17.9 到 22.2 dB"),
        ("修复", "恢复 5.5 到 9.0 dB，静态区变化在 ±0.25 dB 以内，21 格全部通过"),
        ("为什么放离线", "同一机制放在线，逐帧开销增加接近一倍还损伤静态区；放离线只占原运行三成以内"),
    ], 15.5, 10)
    footer(s, 6, TOTAL)
    notes(s, "压缩的结果是 6 倍时渲染质量几乎没有损失，激进一点可以到 15 倍。"
             "更值得说的是放置位置。同一个修复机制，放在在线环路里，逐帧开销增加接近一倍，还损伤静态区，没有通过判据；"
             "放到离线，只占原运行时间的不到三成，21 格全部通过。差距来自放在哪里，不是实现效率。")

    # ---------------- 7 内容三 问题与方法 ----------------
    s = blank(prs)
    title(s, "内容三：接管有两类失效，修好一类不等于修好另一类", "初稿完成，尚未投稿", ORANGE)
    picture(s, "c3_fig1_failure", MARGIN, Inches(1.8), Inches(6.3), Inches(3.2))
    bullets(s, MARGIN, Inches(5.25), Inches(6.3), Inches(1.7), [
        ("坐标系从哪里来", "每个会话锚定在自己的首帧相机位姿上；载入器读的是逐帧位姿文件，不是米制轨迹"),
        ("修正怎么来", "单个刚体变换，由公开量与首帧真值位姿算出，不拟合系统估计的轨迹"),
    ], 13.5, 6)
    bullets(s, Inches(7.15), Inches(1.9), Inches(5.55), Inches(4.6), [
        ("状态失效", "参数到了，维护它的优化器与账本没有跟着迁移"),
        ("坐标失效", "状态修好之后仍然存在，未处理时不报任何错误"),
        ("为什么会有坐标差", "同一房间的两次录制可以相差数十度旋转与米级平移，两者各自都是对的"),
        ("代价", "未修正的接管跑完全程、不报错，ATE 比修正后高 1.47 cm"),
    ], 15.5, 9)
    footer(s, 7, TOTAL)
    notes(s, "第三项工作处理跨会话接管。一次会话建好的地图载入另一次会话继续建图，会出错，而且错得不报错。"
             "我们把失败拆成两类：一类是状态失效，载入的参数到了，但维护它的优化器和账本没跟着迁移；"
             "另一类是坐标失效，状态修好之后它仍然在。原因是每个会话的坐标系锚在自己的首帧位姿上，"
             "同一房间的两次录制可以差几十度旋转和米级平移。修正只用公开量和首帧真值位姿算一个刚体变换，不拟合估计轨迹。")

    # ---------------- 8 内容三 结果 ----------------
    s = blank(prs)
    title(s, "内容三：修正是必要的，残余在一个会话上有界", "Bonn RGB-D Dynamic，同一房间的三对会话", ORANGE)
    picture(s, "c3_fig2_necessity", MARGIN, Inches(1.75), Inches(5.15), Inches(4.3))
    picture(s, "c3_fig3_lineage", Inches(5.95), Inches(1.75), Inches(6.8), Inches(4.3))
    bullets(s, MARGIN, Inches(6.05), SW - 2 * MARGIN, Inches(1.1), [
        ("必要性", "未修正比修正高 1.18 到 1.46 cm；三点分属两个会话、种子数不同，只陈述幅度"),
        ("残余", "crowd3 上 0.13 到 0.15 cm，与种子波动同量级；另一个会话被种子波动淹没，检不出"),
        ("载入基元的去向", "以原样存活不到 0.5%，连同后代占 43.5% 到 46.5%，是材料不是成品"),
    ], 13.5, 4)
    footer(s, 8, TOTAL)
    notes(s, "结果上，不修正的代价是 1.18 到 1.46 厘米。修正之后残余在 crowd3 上是 0.13 到 0.15 厘米，和种子间波动同量级；"
             "在另一个会话上，那个会话自身从头建图的种子极差就有 0.91 厘米，残余被淹没，检不出。"
             "右图是载入基元的去向，以原样存活的不到 0.5%，连同后代占 43.5% 到 46.5%，说明存档地图在新会话里是材料，不是成品。")

    # ---------------- 9 存在的问题 ----------------
    s = blank(prs)
    title(s, "三个内容各自剩下的问题", "研究内容本身的边界，不是进度问题", GREY)
    cols = [
        ("内容一", BLUE, ["person_tracking2 上 10.4 cm，落后于用外部单目信号的系统，差距来自信息源",
                       "组件必要性随场景而变，给不出一组对所有场景都合适的配置",
                       "静态场景下剂量要下调，否则把正常观测错误降权"]),
        ("内容二", GREEN, ["修复只收回一部分，17.9 到 22.2 dB 的代价只找回 5.5 到 9.0 dB",
                        "结论都是离线、事后成立的，不改善在线跟踪",
                        "代价与修复的读数来自同一系统的地图，第二个系统只参加了解剖对照"]),
        ("内容三", ORANGE, ["首帧真值位姿是硬性输入，不是纯在线定位方法",
                         "三对会话在同一个房间；低重叠的未修正臂只有 1 个种子",
                         "残余有界只在一个会话上给出，先验误差的传播路径尚未定位"]),
    ]
    cw = (SW - 2 * MARGIN - Inches(0.5)) // 3
    for i, (head, color, items) in enumerate(cols):
        x = MARGIN + i * (cw + Inches(0.25))
        textbox(s, x, Inches(1.85), cw, Inches(0.4), head, 17, True, color)
        line = s.shapes.add_shape(1, x, Inches(2.25), cw, Pt(2))
        line.fill.solid(); line.fill.fore_color.rgb = color; line.line.fill.background(); line.shadow.inherit = False
        tb = s.shapes.add_textbox(x, Inches(2.45), cw, Inches(3.9))
        tf = tb.text_frame; tf.word_wrap = True
        tf.margin_left = tf.margin_right = Emu(0)
        for j, it in enumerate(items):
            p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
            p.space_after = Pt(12); p.line_spacing = 1.35
            r = p.add_run(); r.text = "· " + it
            r.font.size = Pt(13.5); r.font.color.rgb = INK; r.font.name = "微软雅黑"
    footer(s, 9, TOTAL)
    notes(s, "下面说问题。这三个问题都是研究内容本身的边界，不是进度问题。"
             "内容一最弱的是 person_tracking2，差距来自信息源；组件配置随场景而变。"
             "内容二修复只收回一部分，而且结论都是离线的。"
             "内容三是首帧真值位姿是硬输入，覆盖范围只有同一房间的三对会话，误差传播路径还没定位。")

    # ---------------- 10 下一步 ----------------
    s = blank(prs)
    title(s, "下一步：把第三项投出去，把第 5 章重写完", "2026 年 12 月至 2027 年 4 月", GREEN)
    picture(s, "plan_gantt", MARGIN, Inches(1.8), Inches(8.1), Inches(3.3))
    bullets(s, Inches(9.0), Inches(1.95), Inches(3.7), Inches(4.2), [
        ("1 月", "第三项论文投稿，摘要压到 250 词以内"),
        ("2 到 3 月", "第 5 章按现行方案整体重写，补三项实验"),
        ("3 月", "全文统稿，题目与口径统一"),
        ("4 月", "查重、送审、答辩准备"),
    ], 14, 9)
    footer(s, 10, TOTAL)
    notes(s, "下一步的安排。1 月把第三项投出去；2 到 3 月重写学位论文第 5 章，同时补三项实验："
             "低重叠那一对的未修正臂补到 3 个种子、首帧位姿加扰动、crowd 会话补种子；3 月统稿；4 月送审。")

    # ---------------- 11 学位论文进度 ----------------
    s = blank(prs)
    title(s, "学位论文进度：六章成文，第 5 章在重写", "2026 年 12 月 5 日定稿的全文 100 页，正文约 5.0 万字", BLUE)
    rows = [("第 1 章  绪论", "6,512", "成文"), ("第 2 章  相关工作与理论基础", "7,454", "成文"),
            ("第 3 章  研究内容一", "9,232", "成文"), ("第 4 章  研究内容二", "9,862", "成文"),
            ("第 5 章  研究内容三", "11,465", "按现行方案重写中"), ("第 6 章  结论与展望", "5,441", "成文")]
    top, rh = Inches(1.85), Inches(0.62)
    widths = [Inches(4.6), Inches(2.2), Inches(3.4)]
    heads = ["章", "正文汉字", "状态"]
    xx = MARGIN
    for wdt, hd in zip(widths, heads):
        textbox(s, xx, top, wdt, Inches(0.4), hd, 15, True, GREY)
        xx += wdt
    for i, (a, b, c) in enumerate(rows):
        y = top + Inches(0.46) + i * rh
        ln = s.shapes.add_shape(1, MARGIN, y - Pt(3), sum(widths, Emu(0)), Pt(1))
        ln.fill.solid(); ln.fill.fore_color.rgb = LINE; ln.line.fill.background(); ln.shadow.inherit = False
        col = ORANGE if "重写" in c else INK
        textbox(s, MARGIN, y + Inches(0.08), widths[0], Inches(0.45), a, 15, False, INK)
        textbox(s, MARGIN + widths[0], y + Inches(0.08), widths[1], Inches(0.45), b, 15, False, INK)
        textbox(s, MARGIN + widths[0] + widths[1], y + Inches(0.08), widths[2], Inches(0.45), c, 15, False, col)
    textbox(s, Inches(10.9), Inches(1.85), Inches(1.9), Inches(3.6),
            "仨\n篇\n小\n论\n文\n\n已\n经\n全\n部\n有\n稿", 14, False, GREY) if False else None
    textbox(s, Inches(10.85), Inches(1.95), Inches(2.0), Inches(4.0),
            "三篇小论文均已成稿：\n一篇已录用\n一篇在审\n一篇初稿完成", 13.5, False, GREY, line_spacing=1.6)
    footer(s, 11, TOTAL)
    notes(s, "学位论文整体情况。六章全部成文，定稿的全文 100 页、正文约 5 万字、18 幅图。"
             "第 3 章和第 4 章已经定稿，对应前两项研究内容。第 5 章的现有稿子还是按早期思路写的，正在按现行方案重写。")

    # ---------------- 12 收尾 ----------------
    s = blank(prs)
    title(s, "小结", None, BLUE)
    bullets(s, MARGIN, Inches(1.5), SW - 2 * MARGIN, Inches(4.4), [
        ("三项工作是一条链", "同一张地图的观测入口、地图形态与复用状态，前一项的输出是后一项的输入"),
        ("内容一", "不依赖语义类别，用一致性给出可靠性；人群场景从 86.5 cm 降到 2.2 cm，已录用"),
        ("内容二", "把地图当作独立对象；6 倍压缩几乎无损；同一修复机制放离线才负担得起，已投稿"),
        ("内容三", "拆出状态与坐标两类失效；修正是必要的，残余在一个会话上有界，初稿完成"),
        ("下一步", "1 月投出第三项，2 至 3 月重写第 5 章，4 月送审"),
    ], 17, 14)
    textbox(s, MARGIN, Inches(6.35), SW - 2 * MARGIN, Inches(0.5), "请各位老师批评指正。", 20, True, BLUE)
    footer(s, 12, TOTAL)
    notes(s, "最后小结。三项工作是一条链，分别处理同一张地图的观测入口、地图形态和复用状态，"
             "前一项的输出就是后一项的输入。下一步是 1 月把第三项投出去，2 到 3 月重写第 5 章，4 月送审。汇报到这里，请各位老师批评指正。")

    prs.save(OUT)
    print("written", OUT)


if __name__ == "__main__":
    build()
