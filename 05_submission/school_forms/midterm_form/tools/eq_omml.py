#!/usr/bin/env python3
"""中期报告三处公式的 Word 原生公式（OMML）定义。

每处公式输出一个段落：
    居中制表位 ├ 公式（m:oMath，Word 原生） ├ 右制表位 → 编号（n）
编号与公式同段同基线，靠制表位对齐，不用 w:position 抬字，
因此三条编号的基线、右边距都一致。

用法：
    from eq_omml import eq_para
    xml = eq_para(1, ppr)          # ppr 取自所在单元格正文段

公式与正文五号（21 半磅）同号；函数名 median/MAD/round 与下标 rel 用正体，
变量用数学斜体，与论文里的写法一致。
"""
from __future__ import annotations

SZ = 21            # 五号
TAB_CENTER = 4536  # 版心净宽 9072 twips 的一半
TAB_RIGHT = 9072


def _esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def R(t: str, upright: bool = False) -> str:
    """一个数学 run。upright=True 用正体（函数名、下标 rel）。"""
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if upright else ""
    rpr = ('<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math" '
           f'w:cs="Cambria Math"/><w:sz w:val="{SZ}"/><w:szCs w:val="{SZ}"/></w:rPr>')
    return f'<m:r>{sty}{rpr}<m:t xml:space="preserve">{_esc(t)}</m:t></m:r>'


def F(num: str, den: str) -> str:
    """竖分式。"""
    return f"<m:f><m:num>{num}</m:num><m:den>{den}</m:den></m:f>"


def SUP(e: str, s: str) -> str:
    return f"<m:sSup><m:e>{e}</m:e><m:sup>{s}</m:sup></m:sSup>"


def SUB(e: str, s: str) -> str:
    return f"<m:sSub><m:e>{e}</m:e><m:sub>{s}</m:sub></m:sSub>"


def D(e: str, beg: str = "(", end: str = ")") -> str:
    """随内容伸缩的括号（包分式时才会长高）。"""
    return (f'<m:d><m:dPr><m:begChr m:val="{beg}"/><m:sepChr m:val=""/>'
            f'<m:endChr m:val="{end}"/><m:grow/></m:dPr><m:e>{e}</m:e></m:d>')


GAP = R("\u2003\u2003")   # 两段公式之间的间距

# 式中符号与论文、与下方“式中……”段一致
EQ: dict[int, str] = {
    # (1) w_rel = 1 / (1 + (d/τ)^2),  τ = median(d) + 1.4826 MAD(d) + ε
    1: (SUB(R("w"), R("rel", True))
        + R("=") + F(R("1"), R("1") + R("+") + SUP(D(F(R("d"), R("τ"))), R("2")))
        + R(",") + GAP
        + R("τ") + R("=") + R("median", True) + R("(") + R("d") + R(")")
        + R("+") + R("1.4826") + R("MAD", True) + R("(") + R("d") + R(")")
        + R("+") + R("ε")),
    # (2) q = round( (a−ℓ)/(u−ℓ)·(2^b−1) ),  q ∈ [0, 2^b−1]
    2: (R("q") + R("=") + R("round", True)
        + D(F(R("a") + R("−") + R("ℓ"), R("u") + R("−") + R("ℓ"))
            + R("·") + D(SUP(R("2"), R("b")) + R("−") + R("1")))
        + R(",") + GAP
        + R("q") + R("∈")
        + D(R("0") + R(",") + R("\u2009") + SUP(R("2"), R("b")) + R("−") + R("1"),
            "[", "]")),
    # (3) x′ = R x + t,  q′ = q_R ∘ q
    3: (R("x") + R("′") + R("=") + R("R") + R("x") + R("+") + R("t") + R(",") + GAP
        + R("q") + R("′") + R("=") + SUB(R("q"), R("R")) + R("∘") + R("q")),
}


def num_run(n: int) -> str:
    """编号（n）：宋体 + Times New Roman，五号。"""
    return (f'<w:r><w:rPr><w:rFonts w:hint="default" w:ascii="Times New Roman" '
            f'w:hAnsi="Times New Roman" w:eastAsia="宋体" w:cs="Times New Roman"/>'
            f'<w:sz w:val="{SZ}"/><w:szCs w:val="{SZ}"/></w:rPr>'
            f'<w:t>（{n}）</w:t></w:r>')


def eq_para(n: int) -> str:
    """公式段：居中制表位放公式，右制表位放编号，同基线。"""
    return (
        '<w:p><w:pPr><w:ind w:firstLine="0"/>'
        f'<w:tabs><w:tab w:val="center" w:pos="{TAB_CENTER}"/>'
        f'<w:tab w:val="right" w:pos="{TAB_RIGHT}"/></w:tabs></w:pPr>'
        f'<w:r><w:tab/></w:r><m:oMath>{EQ[n]}</m:oMath>'
        f'<w:r><w:tab/></w:r>{num_run(n)}</w:p>'
    )
