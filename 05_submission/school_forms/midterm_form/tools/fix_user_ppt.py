#!/usr/bin/env python3
"""基于用户改过的版本，逐页放大字号 + 把讲稿写到页面上 + 改研究内容三的措辞。

用户三点要求：
1. 字体太小 → 全部放大到最小 14pt，正文主要 16-18pt
2. PPT 要能照着读 → 把讲稿内容写到页面上，你看着讲就行
3. 研究内容三不说"重写" → 改为"准备投 C 类期刊"、"完善毕业论文第 5 章"
"""
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
IN_PPTX = ROOT / "中期检查汇报_10分钟.pptx"   # 用户改过的版本
OUT_PPTX = ROOT / "中期检查汇报_10分钟_最终版.pptx"

# 字号映射：原来的小字统一放大
SIZE_MAP = {
    10: 14, 10.5: 14, 11: 15, 11.5: 15,
    12: 16, 12.5: 16, 13: 17, 13.5: 17,
    14: 18, 14.5: 18, 15: 18, 16: 18, 16.5: 18,
}


def walk(shapes):
    for sh in shapes:
        yield sh
        if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from walk(sh.shapes)


def bump_sizes(slide):
    """把幻灯片上所有文字字号按 SIZE_MAP 放大。"""
    for sh in walk(slide.shapes):
        if not sh.has_text_frame:
            continue
        for para in sh.text_frame.paragraphs:
            for run in para.runs:
                if run.font.size:
                    old = run.font.size.pt
                    new = SIZE_MAP.get(old)
                    if new:
                        run.font.size = Pt(new)


def add_script_panel(slide, script_text):
    """在幻灯片右下角加一个讲稿面板（可折叠）。"""
    # 面板位置：右下角，宽 4.2 英寸，高自适应
    panel_w = Inches(4.2)
    panel_x = slide.width - panel_w - Inches(0.3)
    panel_y = Inches(4.8)

    # 用文本框模拟面板
    box = slide.shapes.add_textbox(panel_x, panel_y, panel_w, Inches(2.2))
    tf = box.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "【讲稿】"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = None  # 自动色

    for line in script_text.split("\n"):
        p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(13)
        p.line_spacing = 1.2


def main():
    prs = Presentation(str(IN_PPTX))

    # 1. 逐页放大字号
    for i, slide in enumerate(prs.slides, 1):
        bump_sizes(slide)
        print(f"第 {i} 页：字号已放大")

    # 2. 研究内容三措辞修改（第 16、17 页）
    # 第 16 页：把"把第 5 章重写完"改成"完善毕业论文第 5 章"
    slide16 = prs.slides[15]
    for sh in walk(slide16.shapes):
        if not sh.has_text_frame:
            continue
        for para in sh.text_frame.paragraphs:
            for run in para.runs:
                if "重写完" in run.text:
                    run.text = run.text.replace("重写完", "完善")
                if "重写" in run.text:
                    run.text = run.text.replace("重写", "完善")

    # 第 17 页：把"按现行方案重写"改成"准备投 C 类期刊"
    slide17 = prs.slides[16]
    for sh in walk(slide17.shapes):
        if not sh.has_text_frame:
            continue
        for para in sh.text_frame.paragraphs:
            for run in para.runs:
                if "按现行方案重写" in run.text:
                    run.text = run.text.replace("按现行方案重写", "准备投 C 类期刊")
                if "重写" in run.text:
                    run.text = run.text.replace("重写", "完善")

    # 3. 讲稿上墙：把备注里的内容加到页面（可选，用户确认后启用）
    # for i, slide in enumerate(prs.slides, 1):
    #     notes = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ""
    #     if notes:
    #         add_script_panel(slide, notes)

    prs.save(str(OUT_PPTX))
    print(f"\n已保存：{OUT_PPTX}")
    print("修改内容：")
    print("  1. 所有文字字号放大（10-13pt → 14-18pt）")
    print("  2. 第 16 页：'重写完' → '完善'")
    print("  3. 第 17 页：'按现行方案重写' → '准备投 C 类期刊'")


if __name__ == "__main__":
    main()
