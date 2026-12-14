#!/usr/bin/env python3
"""把中期报告里的三处公式从图片换成 Word 原生公式（OMML），并顺带理顺引导句。

改什么：
  1) 三处“公式图 + 手抬编号”的段落，整段换成 eq_omml.eq_para(n)：
     段内居中制表位放公式（m:oMath 原生），右制表位放编号（n），同段同基线；
  2) 公式前的引导句：交代式子要来了、符号先给定义，再出现式子，避免突兀；
  3) 删掉不再被引用的三张公式图片与其关系项（包内不残留死链）。

不改：正文其他文字、表格属性、样式、字体表、页面设置、栏⑤⑥⑦。

可重复运行：公式段按“是否已含 m:oMath”识别并原位替换；引导句已是目标措辞时跳过。
输出：就地写回 _已填写.docx，同时重建 _docx_build 目录便于核对。
"""
from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eq_omml import eq_para  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
DOC = HERE / "研究生学位论文中期检查报告_2026-12-15_已填写.docx"

# 公式前的引导句：(可接受的旧措辞, 目标措辞)
# 旧措辞有两个版本——图版原文、以及本脚本上一轮插入的过渡措辞，
# 两个都认，保证脚本在新旧稿子上都能跑。
LEADIN: list[tuple[tuple[str, ...], str]] = [
    (("以 d=1−s 记像素的动态分数，跟踪权重取为 Cauchy 型降权：",
      "把这一降权写成式子。以 d=1−s 记像素的动态分数，"
      "跟踪权重取 Cauchy 型，随 d 偏离膝点而衰减但不截断，观测始终保留："),
     "把这一降权写成式子。以 d=1−s 记像素的动态分数，"
     "跟踪权重取 Cauchy 型，d 越大权重越小，但不截断，观测始终保留："),
    (("编解码器对每个属性组的量化按该图自身范围取均匀步长：",
      "编解码器对每个属性组的量化按该图自身范围取均匀步长，"
      "再按该组的位宽取整，解码端按逆映射恢复："),
     "编解码器对每个属性组的量化按该图自身范围取均匀步长，再按该组的位宽取整："),
    (("记该刚体变换对基元位置与朝向的作用为：",
      "记该刚体变换的旋转与平移为 R、t，两者对基元位置与朝向的作用为："),
     "记该刚体变换对基元位置与朝向的作用为："),
]

# “式中”段：d 已在引导句里定义，这里只补 s 与 τ，不与引导句重复
SHIZHONG: list[tuple[tuple[str, ...], str]] = [
    (("式中，d 为像素的动态分数，s 为由光流与深度两路线索融合得到的静态置信度；",),
     "式中，s 为由光流与深度两路线索融合得到的静态置信度；"),
]


def esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def replace_in_runs(xml: str, olds: tuple[str, ...], new: str) -> tuple[str, bool]:
    """在一个 w:t 内部换文字（Word 常把一句话拆进多个 run，这里按整句落在同一
    w:t 里的情形处理）。返回 (新 xml, 是否改动)。已经是目标措辞则原样返回。"""
    if esc(new) in xml:
        return xml, False
    for m in re.finditer(r'(<w:t(?:\s[^>]*)?>)((?:(?!</w:t>).)*?)(</w:t>)', xml, re.S):
        for old in olds:
            if esc(old) in m.group(2):
                body = m.group(2).replace(esc(old), esc(new), 1)
                return xml[:m.start(2)] + body + xml[m.end(2):], True
    raise AssertionError(f"未找到待改句：{olds[0][:24]}…")


def patch_document(xml: str) -> tuple[str, list[str], int]:
    """返回 (新 xml, 被删掉的图片关系 rId 列表, 改动的引导句条数)。"""
    dead: list[str] = []
    touched = 0

    # 1) 三处公式段：整段替换（图片版或已替换过的原生公式版都命中）
    for n in (1, 2, 3):
        pat = re.compile(
            r"<w:p\b(?:(?!</w:p>).)*?(?:<w:drawing>|<m:oMath>)(?:(?!</w:p>).)*?"
            rf"<w:t[^>]*>（{n}）</w:t>(?:(?!</w:p>).)*?</w:p>", re.S)
        hits = list(pat.finditer(xml))
        assert len(hits) == 1, f"公式（{n}）命中 {len(hits)} 段，预期 1 段"
        old = hits[0].group(0)
        for rid in re.findall(r'r:embed="(rId\d+)"', old):
            dead.append(rid)
        xml = xml.replace(old, eq_para(n), 1)

    # 2) 引导句与“式中”段
    for olds, new in LEADIN + SHIZHONG:
        xml, ch = replace_in_runs(xml, olds, new)
        touched += int(ch)

    return xml, dead, touched


def main() -> None:
    work = HERE / "_docx_build"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir()
    with zipfile.ZipFile(DOC) as z:
        z.extractall(work)

    doc = work / "word/document.xml"
    xml, dead, touched = patch_document(doc.read_text(encoding="utf-8"))
    doc.write_text(xml, encoding="utf-8")

    # 3) 清理不再引用的公式图片与关系项
    if dead:
        rels_p = work / "word/_rels/document.xml.rels"
        rels = rels_p.read_text(encoding="utf-8")
        for rid in dead:
            m = re.search(rf'<Relationship Id="{rid}"[^>]*Target="([^"]+)"[^>]*/>', rels)
            if not m:
                continue
            target = m.group(1)
            rels = rels.replace(m.group(0), "")
            f = work / "word" / target
            if f.exists() and target.startswith("media/image"):
                f.unlink()
        rels_p.write_text(rels, encoding="utf-8")

    tmp = DOC.with_suffix(".tmp.docx")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(work.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(work))
    tmp.replace(DOC)

    print("公式：3 处为 Word 原生公式（m:oMath）")
    print("引导句改动：", touched, "处")
    print("删除公式图片：", dead or "无（已是原生公式）")


if __name__ == "__main__":
    main()
