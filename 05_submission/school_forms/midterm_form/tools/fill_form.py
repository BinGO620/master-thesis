#!/usr/bin/env python3
"""把中期报告正文与全部图表填进官方表，不改表格格式。

只做三件事：
  1) 在既有空段落里插入 run（文字），复用该段落自带的 pPr/rPr；
  2) 段落不够时复制同单元格空段落的 pPr/rPr 补齐；
  3) 图片用段落内嵌（w:drawing），段落继承同样的 pPr，仅把对齐设为居中。

不动：表格属性、网格列宽、行高、页面设置、样式表、字体表、任何已有文字。
输出：研究生学位论文中期检查报告_2026-12-15_已填写.docx（原文件不动）

v2.0 起改为**按 md 的块顺序**逐块落地：标题、段落、图（含题注）、表（含题注）
各自保留在原来的位置，正文里的“图 n”“表 n”因此都能在 Word 里找到对应对象。
"""
from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import append_tables  # noqa: E402

HERE = Path(__file__).resolve().parent.parent   # 报告目录（tools 的上一级）
SRC = HERE / "研究生学位论文中期检查报告_2026-12-15.docx"
DST = HERE / "研究生学位论文中期检查报告_2026-12-15_已填写.docx"
FIG = HERE / "figs_embed"
REPORT = HERE / "midterm_check_report.md"

EMU_PER_CM = 360000
# 图按生成时的物理宽度 1:1 嵌入（生成宽度已按 15 cm 版心设定），
# 不再强制拉伸到 15 cm，否则图内字号会被放大。
IMG_W_CM = 15.0
IMG_DPI = 330
# 横版重绘的图（figs_embed/）优先，避免方形图在 15 cm 宽下过高、把版面顶散。
EMBED = HERE / "figs_embed"

NEW_TITLE = "动态场景三维高斯泼溅 SLAM 的鲁棒跟踪、地图压缩与跨会话复用研究"
OLD_TITLE = "面向动态复杂环境的语义增强点线视觉 SLAM 系统研究"

# 表题前强制分页：避免“表题留在页底、表体翻到下一页”的孤立表题。
# 暂不启用——报告内容还会增删，分页位置随之变化，等定稿再开。
# 需要时把表号写进来即可，例如 {"B1"}。
PAGE_BREAK_BEFORE: set[str] = set()

# 需要拆成“表 + 续表”的长表：编号 -> 前半部分保留的数据行数。
# 续表另起一页并重复表头，符合学位论文里续表的做法。
SPLIT_TABLES: dict[str, int] = {}


# ---------------------------------------------------------------- md 解析
def esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def mdtables() -> dict[str, tuple[list[str], list[list[str]]]]:
    """把 md 里的每个表格解析出来，键为题注里的编号（如 'B1'）。"""
    s = REPORT.read_text(encoding="utf-8")
    out: dict[str, tuple[list[str], list[list[str]]]] = {}
    for m in re.finditer(r"^\*\*表 ([A-E]?\d+)\s+(.*?)\*\*\n\n((?:\|.*\n)+)", s, re.M):
        tid, cap, body = m.group(1), m.group(2), m.group(3)
        rows = []
        for line in body.strip().split("\n"):
            if re.match(r"^\|[\s:\-|]+\|$", line):      # 分隔行
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append(cells)
        out[tid] = rows
    return out


def parse_blocks() -> dict[str, list[tuple[str, str]]]:
    """解析各栏，返回 [(kind, payload)]；kind ∈ h/p/fig/tbl。"""
    s = REPORT.read_text(encoding="utf-8")
    marks = {"③": "## ③ ", "④": "## ④ ", "⑤": "## ⑤ ", "⑥": "## ⑥ ", "⑦": "## ⑦ "}
    order = ["③", "④", "⑤", "⑥", "⑦"]
    res: dict[str, list[tuple[str, str]]] = {}
    for i, k in enumerate(order):
        a = s.index(marks[k])
        b = s.index(marks[order[i + 1]]) if i + 1 < len(order) else s.index("\n---\n\n# 附  数据来源")
        sec = s[a:b]
        blocks = [x.strip() for x in sec.split("\n\n") if x.strip()]
        items: list[tuple[str, str]] = []
        j = 0
        while j < len(blocks):
            bk = blocks[j]
            if bk.startswith("## "):                    # 栏标题（与表内栏名重复）跳过
                j += 1
            elif bk.startswith("#"):                    # 正文小标题
                items.append(("h", re.sub(r"^#+\s*", "", bk).strip()))
                j += 1
            elif bk.startswith("!["):                   # 图：紧跟的块是题注
                # 题注里可能含括号（如“失效。(a)”），只取行末最后一个括号
                path = re.search(r"\]\(([^)]+)\)\s*$", bk).group(1)
                cap = ""
                if j + 1 < len(blocks) and blocks[j + 1].startswith("**图 "):
                    cap = re.sub(r"^\*\*|\*\*$", "", blocks[j + 1]).strip()
                    j += 1
                note = ""
                if j + 1 < len(blocks) and blocks[j + 1].startswith("注："):
                    note = blocks[j + 1].replace("\n", "").replace("**", "")
                    j += 1
                items.append(("fig", path + "\x00" + cap + "\x00" + note))
                j += 1
            elif bk.startswith("**表 "):                # 表：题注 + 表体在同一块的下一段
                cap = re.sub(r"^\*\*|\*\*$", "", bk.split("\n")[0]).strip()
                body = "\n".join(bk.split("\n")[1:]).strip()
                if not body and j + 1 < len(blocks) and blocks[j + 1].startswith("|"):
                    body = blocks[j + 1]
                    j += 1
                items.append(("tbl", cap + "\x00" + body))
                j += 1
            elif bk.startswith("|"):                    # 孤立表体（上一块已处理）
                j += 1
            elif bk.startswith("注："):                  # 图表下方的注，小五号、不缩进
                items.append(("note", bk.replace("\n", "").replace("**", "")))
                j += 1
            else:
                raw = bk.replace("\n", "")
                # 有序列表项保留“1. ”前缀（栏⑤里有编号条目）
                keep_no = re.match(r"^(\d+\.)\s+", raw)
                t = re.sub(r"^\d+\.\s+", "", raw)
                t = re.sub(r"\*\*", "", t)
                if keep_no:
                    t = keep_no.group(1) + " " + t
                # 独占一行的“研究内容一/二/三”是分组小标题，按小标题处理
                if re.fullmatch(r"研究内容[一二三]", t):
                    items.append(("h", t))
                else:
                    items.append(("p", t))
                j += 1
        res[k] = items
    return res


# ---------------------------------------------------------------- XML 片段
def add_ppr(ppr: str, *, align: str | None = None, indent: bool = False,
            line: int | None = None, before: int = 0, after: int = 0,
            keep_next: bool = False) -> str:
    """line 默认 None = 沿用模板（模板正文栏不设行距，即单倍），不擅改。"""
    p = ppr if ppr.startswith("<w:pPr>") else "<w:pPr>"
    if align:
        p = re.sub(r"<w:jc [^/]*/>", "", p)
        p = p.replace("<w:pPr>", f'<w:pPr><w:jc w:val="{align}"/>')
    if indent and "<w:ind " not in p:
        p = p.replace("<w:pPr>", '<w:pPr><w:ind w:firstLineChars="200" w:firstLine="420"/>')
    if line:
        p = re.sub(r"<w:spacing [^/]*/>", "", p)
        p = p.replace("<w:pPr>", f'<w:pPr><w:spacing w:line="{line}" w:lineRule="auto"/>')
    if before or after:
        p = re.sub(r"<w:spacing [^/]*/>", "", p)
        attrs = (f' w:before="{before}"' if before else "") + (f' w:after="{after}"' if after else "")
        p = p.replace("<w:pPr>", f"<w:pPr><w:spacing{attrs}/>")
    if keep_next and "<w:keepNext" not in p:
        p = p.replace("<w:pPr>", "<w:pPr><w:keepNext/>")
    return p if p.endswith("</w:pPr>") else p + "</w:pPr>"


def para(text: str, ppr: str, rpr: str, **kw) -> str:
    return f'<w:p>{add_ppr(ppr, **kw)}<w:r>{rpr}<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>'


def head_para(text: str, ppr: str, rpr: str) -> str:
    """小标题：加粗、段前留白、与下段同页。字号仍用五号（模板正文栏），不放大。"""
    b = rpr.replace("<w:rPr>", "<w:rPr><w:b/>") if rpr else "<w:rPr><w:b/></w:rPr>"
    return f'<w:p>{add_ppr(ppr, before=180, after=60, keep_next=True)}<w:r>{b}' \
           f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>'


def pic_para(rid: str, cx: int, cy: int, pid: int, ppr: str) -> str:
    return (
        f"<w:p>{add_ppr(ppr, align='center', before=180, after=60, keep_next=True)}"
        f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/>'
        f'<wp:docPr id="{pid}" name="Picture {pid}"/>'
        f'<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{pid}" name="img{pid}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
        f"</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>"
    )


def fig_block(rid: str, cx: int, cy: int, pid: int, ppr: str, rpr: str,
              cap: str, note: str, width: int = 8700) -> tuple[str, str]:
    """图、题注、注合为一个无边框单格表：行 cantSplit，渲染器不会把图与题注拆开。"""
    r = rpr.replace('<w:sz w:val="21"/>', '<w:sz w:val="18"/>').replace(
        '<w:szCs w:val="21"/>', '<w:szCs w:val="18"/>')
    pic = pic_para(rid, cx, cy, pid, ppr)
    inner = pic.replace("<w:pPr>", '<w:pPr><w:spacing w:after="40"/>', 1)
    parts = [inner]
    if cap:
        parts.append(f'<w:p>{add_ppr(ppr, align="center", after=40)}<w:r>{r}'
                     f'<w:t xml:space="preserve">{esc(cap)}</w:t></w:r></w:p>')
    return ('<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/>'
            '<w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
            '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
            '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/>'
            '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>'
            f'</w:tblPr><w:tblGrid><w:gridCol w:w="{width}"/></w:tblGrid>'
            f'<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:tcW w:w="{width}" '
            'w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
            + "".join(parts) + '</w:tc></w:tr></w:tbl>',
            (f'<w:p>{add_ppr(ppr, align="both", after=160)}<w:r>{r}'
             f'<w:t xml:space="preserve">{esc(note)}</w:t></w:r></w:p>') if note else "")


def caption(text: str, ppr: str, rpr: str, after: int = 160, keep: bool = True,
            page_break: bool = False, note: str | None = None) -> str:
    """图题/表题：居中、小五号（18 半磅）、段后留白。page_break 时另起一页。"""
    r = rpr.replace('<w:sz w:val="21"/>', '<w:sz w:val="18"/>').replace(
        '<w:szCs w:val="21"/>', '<w:szCs w:val="18"/>')
    p = add_ppr(ppr, align="center", after=after, keep_next=keep)
    brk = (f'<w:p>{add_ppr(ppr, line=20)}<w:r><w:br w:type="page"/></w:r></w:p>'
           if page_break else "")
    if note:
        # 题注居中 + 注左对齐，放入无边框单格表（行不可拆），两种渲染器都不会把注甩到下一页
        r2 = r
        return brk + (
            '<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/>'
            '<w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
            '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
            '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/>'
            '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>'
            '</w:tblPr><w:tblGrid><w:gridCol w:w="8700"/></w:tblGrid>'
            '<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr><w:tcW w:w="8700" w:type="dxa"/>'
            '<w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p>{add_ppr(ppr, align="center", after=40)}<w:r>{r}'
            f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>'
            f'<w:p>{add_ppr(ppr, align="both", after=after)}<w:r>{r2}'
            f'<w:t xml:space="preserve">{esc(note)}</w:t></w:r></w:p>'
            '</w:tc></w:tr></w:tbl>'
        )
    return brk + f'<w:p>{p}<w:r>{r}' \
           f'<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>'


def note_para(text: str, ppr: str, rpr: str) -> str:
    """图的注：小五号、两端对齐、不首行缩进、紧贴图题下方。"""
    r = rpr.replace('<w:sz w:val="21"/>', '<w:sz w:val="18"/>').replace(
        '<w:szCs w:val="21"/>', '<w:szCs w:val="18"/>')
    p = add_ppr(ppr, align="both", after=200, keep_next=False)
    if "<w:keepLines" not in p:                     # 注整段不拆页
        p = p.replace("<w:pPr>", "<w:pPr><w:keepLines/>")
    return f'<w:p>{p}<w:r>{r}<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>'


def table_xml(head: list[str], rows: list[list[str]], ppr: str, rpr: str,
              total: int = 8845) -> str:
    """三线表：顶线、表头下线、底线三条横线，无竖线、无行线；小五号字，表头加粗。
    列宽按各列最长单元格的文字宽度分配（数字列窄、文字列宽），避免首列折成三行。
    total 为可用宽度（twips），须小于所在单元格净宽。
    """
    ncol = len(head)

    # 文字宽度按 twips 估：小五号（9 pt）下中文约 210、ASCII 约 115，加左右边距 120。
    def tw(s: str) -> int:
        return sum(210 if ord(ch) > 0x2E80 else 115 for ch in s)

    body = [r for r in rows if any(r[1:])] or rows      # 去掉分组行（整行只有首列）
    need, floor = [], []
    for i in range(ncol):
        cells = [head[i]] + [r[i] for r in body if i < len(r)]
        need.append(max(tw(c) for c in cells) + 120)        # 整列不折行
        # 不可断底线：短单元格整格不折；长单元格只保最长的一个词
        words = [head[i]] + [w for r in body if i < len(r) for w in r[i].split()]
        fl = max(tw(w) for w in words) + 120
        short = max((tw(c) + 120 for c in cells if tw(c) <= 1400), default=0)
        floor.append(max(fl, short))
    floor = [min(f, n) for f, n in zip(floor, need)]

    # 首列是“项目名”，语义上不可折行；给它 need，其余列按剩余宽度分配
    if ncol > 2 and sum(floor[1:]) + need[0] <= total:
        cols = [need[0]]
        rest = total - need[0]
        need, floor = need[1:], floor[1:]
        extra, over = rest - sum(floor), [n - f for n, f in zip(need, floor)]
        k = extra / sum(over) if sum(over) else 0
        cols += [int(f + o * k) for f, o in zip(floor, over)]
    else:
        cols = None

    if cols is None:
        if sum(floor) >= total:      # 极窄表：保比例压缩，允许折行
            cols = [int(f * total / sum(floor)) for f in floor]
        else:
            extra = total - sum(floor)
            over = [n - f for n, f in zip(need, floor)]
            k = extra / sum(over) if sum(over) else 0
            cols = [int(f + o * k) for f, o in zip(floor, over)]
    cols[-1] += total - sum(cols)    # 余数补到末列，保证总宽精确
    if cols[-1] < 600:               # 末列不能窄到不可读
        cols[-1] = 600
    grid = "".join(f'<w:gridCol w:w="{c}"/>' for c in cols)
    # 三线表：顶线与底线 1.5 磅（sz=12），表头下线 0.75 磅（sz=6）
    bd = ('<w:tblBorders>'
          '<w:top w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
          '<w:left w:val="nil"/><w:bottom w:val="single" w:sz="12" w:space="0" w:color="000000"/>'
          '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/>'
          '</w:tblBorders>')

    def cell(t: str, w: int, bold: bool = False, head_cell: bool = False) -> str:
        r = rpr.replace('<w:sz w:val="21"/>', '<w:sz w:val="18"/>').replace(
            '<w:szCs w:val="21"/>', '<w:szCs w:val="18"/>')
        if bold:
            r = r.replace("<w:rPr>", "<w:rPr><w:b/>")
        jc = '<w:jc w:val="center"/>' if head_cell else ""
        tcb = ('<w:tcBorders><w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
               '</w:tcBorders>') if head_cell else ""
        return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:vAlign w:val="center"/>{tcb}</w:tcPr>'
                f'<w:p><w:pPr>{jc}{r}</w:pPr><w:r>{r}<w:t xml:space="preserve">{esc(t)}</w:t></w:r></w:p></w:tc>')

    out = [f'<w:tbl><w:tblPr><w:tblW w:w="{total}" w:type="dxa"/><w:jc w:val="center"/>'
           f'{bd}<w:tblLayout w:type="fixed"/>'
           '<w:tblCellMar><w:top w:w="20" w:type="dxa"/><w:left w:w="60" w:type="dxa"/>'
           '<w:bottom w:w="20" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar>'
           f'</w:tblPr><w:tblGrid>{grid}</w:tblGrid>']
    out.append("<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>"
               + "".join(cell(h, cols[i], bold=True, head_cell=True)
                         for i, h in enumerate(head)) + "</w:tr>")
    for row in rows:
        row = (row + [""] * ncol)[:ncol]
        group = bool(row[0]) and not any(row[1:])       # 分组行：只有首列有字
        out.append("<w:tr><w:trPr><w:cantSplit/></w:trPr>" + "".join(
            cell(c, cols[i], bold=group) for i, c in enumerate(row)) + "</w:tr>")
    out.append("</w:tbl>")
    return "".join(out)


def emu(path: Path, max_h_cm: float = 13.0) -> tuple[int, int]:
    """按图片自身的物理宽度（dpi 已知）1:1 嵌入；只对超出栏高/栏宽的图按比例缩小。"""
    im = Image.open(path)
    w, h = im.size
    dpi = im.info.get("dpi", (IMG_DPI, IMG_DPI))[0] or IMG_DPI
    cx = int(round(w / dpi * 2.54 * EMU_PER_CM))
    cy = int(round(h / dpi * 2.54 * EMU_PER_CM))
    if cx > IMG_W_CM * EMU_PER_CM:              # 只缩不放
        k = IMG_W_CM * EMU_PER_CM / cx
        cx, cy = int(cx * k), int(cy * k)
    if cy > max_h_cm * EMU_PER_CM:              # 过高的图按高度反推宽度
        k = max_h_cm * EMU_PER_CM / cy
        cx, cy = int(cx * k), int(max_h_cm * EMU_PER_CM)
    return cx, cy


def paras_of(tc: str) -> list[str]:
    return re.findall(r"<w:p\b.*?</w:p>", tc, re.S)


def ppr_rpr(p: str) -> tuple[str, str]:
    m = re.search(r"<w:pPr>(?:(?!</w:pPr>).)*</w:pPr>", p, re.S)
    ppr = m.group(0) if m else "<w:pPr></w:pPr>"
    r = re.search(r"<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>", ppr, re.S)
    if not r:
        r = re.search(r"<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>", p, re.S)
    return ppr, (r.group(0) if r else "")


def md_table_to_rows(body: str) -> tuple[list[str], list[list[str]]]:
    """把 md 表体解析成 (表头, 行)；整行加粗的分组行转为普通行、首列加 '【】' 区分。"""
    lines = [x.strip() for x in body.strip().split("\n") if x.strip()]
    rows: list[list[str]] = []
    for line in lines:
        if re.match(r"^\|[\s:\-|]+\|$", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        cells = [re.sub(r"\*\*", "", c) for c in cells]
        rows.append(cells)
    assert len(rows) >= 2, body[:80]
    head, data = rows[0], rows[1:]
    return head, data


# ---------------------------------------------------------------- 主流程
def main() -> None:
    blocks = parse_blocks()
    work = HERE / "_docx_build"
    if work.exists():
        shutil.rmtree(work)
    work.mkdir()
    with zipfile.ZipFile(SRC) as z:
        z.extractall(work)

    doc_path = work / "word/document.xml"
    xml = doc_path.read_text(encoding="utf-8")
    rels_path = work / "word/_rels/document.xml.rels"
    rels = rels_path.read_text(encoding="utf-8")
    (work / "word/media").mkdir(exist_ok=True)

    # 注册所有图片（以 md 里出现的顺序）
    figs: list[str] = []
    for items in blocks.values():
        for kind, payload in items:
            if kind == "fig":
                figs.append(payload.split("\x00")[0])
    rid: dict[str, str] = {}
    src: dict[str, Path] = {}
    for i, rel in enumerate(figs, start=101):
        name = Path(rel).name
        wide = EMBED / name
        src[rel] = wide if wide.exists() else (HERE / rel)
        shutil.copy2(src[rel], work / "word/media" / name)
        rid[rel] = f"rId{i}"
        rels = rels.replace(
            "</Relationships>",
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
            f'Target="media/{name}"/></Relationships>')
    rels_path.write_text(rels, encoding="utf-8")

    # 补 png 的 Content-Type 声明：原表只有 wmf，缺 png 会让 Word 判定文件损坏
    ct_path = work / "[Content_Types].xml"
    ct = ct_path.read_text(encoding="utf-8")
    if 'Extension="png"' not in ct:
        ct = ct.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
        ct_path.write_text(ct, encoding="utf-8")
        print("补 png Content-Type")

    # 补齐图片命名空间
    m_root = re.search(r"<w:document\b[^>]*>", xml)
    root = m_root.group(0)
    NS = {"wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
          "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
          "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture"}
    added = []
    for ns, uri in NS.items():
        if f"xmlns:{ns}=" not in root:
            root = root[:-1] + f' xmlns:{ns}="{uri}">'
            added.append(ns)
    if added:
        xml = xml[:m_root.start()] + root + xml[m_root.end():]
        print("补齐命名空间:", added)

    tbl = [m for m in re.finditer(r"<w:tbl>.*?</w:tbl>", xml, re.S)][1]
    rows = re.findall(r"<w:tr[ >].*?</w:tr>", tbl.group(0), re.S)
    assert len(rows) == 17, len(rows)

    def cell(row: str, idx: int = 0) -> str:
        return re.findall(r"<w:tc>.*?</w:tc>", row, re.S)[idx]

    def set_cell(row: str, new_tc: str, idx: int = 0) -> str:
        old = cell(row, idx)
        return row.replace(old, new_tc, 1)

    # ---- 行0：中期题目；行1：开题题目 ----
    tc0 = cell(rows[0], 1)
    assert OLD_TITLE.replace(" ", "") in tc0.replace(" ", ""), "行0 旧题目未命中"
    tc0_new = re.sub(r"(<w:t[^>]*>)[^<]*(</w:t>)",
                     lambda m: m.group(1) + NEW_TITLE + m.group(2), tc0, count=1)
    rows[0] = set_cell(rows[0], tc0_new, 1)

    tc1 = cell(rows[1], 1)
    ps = paras_of(tc1)
    ppr, rpr = ppr_rpr(ps[-1])
    rows[1] = set_cell(rows[1], tc1.replace(ps[-1], para(OLD_TITLE, ppr, rpr, align="center"),
                                           1), 1)

    # ---- 行2–6：正文 ----
    def rebuild(row: str, items: list[str]) -> str:
        tc = cell(row)
        ps = paras_of(tc)
        head, rest = ps[0], ps[1:]
        new = [head] + items
        if rest:
            ppr, _ = ppr_rpr(rest[0])
            new.append(f"<w:p>{add_ppr(ppr, line=240)}</w:p>")
        first = tc.index(head)
        last = tc.rindex(ps[-1]) + len(ps[-1])
        tc2 = tc[:first] + "".join(new) + tc[last:]
        return set_cell(row, tc2)

    def template(row: str) -> tuple[str, str]:
        ps = paras_of(cell(row))
        return ppr_rpr(ps[-1] if len(ps) > 1 else ps[0])

    # ③
    ppr, rpr = template(rows[2])
    rows[2] = rebuild(rows[2], [para(p, ppr, rpr, indent=True)
                                for k, p in blocks["③"] if k == "p"])

    # ④⑤⑥⑦：按 md 块序落地。表格 XML 用占位符，等外层表拼好再替换，
    # 否则嵌套 <w:tbl> 会让外层表的解析提前收口。
    # 每栏可用宽度 = 该行单元格宽 - 左右边距(60+60 twips)
    usable = {3: 9288 - 120, 4: 8769 - 120, 5: 8769 - 120, 6: 8769 - 120}

    pending: dict[str, str] = {}
    pid = 900
    for r_i, k in [(3, "④"), (4, "⑤"), (5, "⑥"), (6, "⑦")]:
        ppr, rpr = template(rows[r_i])
        out: list[str] = []
        ti = 0
        for kind, payload in blocks[k]:
            if kind == "p":
                out.append(para(payload, ppr, rpr, indent=True))
            elif kind == "h":
                out.append(head_para(payload, ppr, rpr))
            elif kind == "fig":
                rel, cap, note = payload.split("\x00")
                pid += 1
                cx, cy = emu(src[rel])
                tok = f"@@FIG{pid}@@"
                blk, note_xml = fig_block(rid[rel], cx, cy, pid, ppr, rpr, cap, note,
                                          width=usable[r_i] - 40)
                pending[tok] = blk
                out.append(para(tok, ppr, rpr))
                if note_xml:
                    out.append(note_xml)
            elif kind == "note":
                out.append(note_para(payload, ppr, rpr))
            elif kind == "tbl":
                cap, body = payload.split("\x00")
                head, data = md_table_to_rows(body)
                ti += 1
                tok = f"@@TBL{r_i}_{ti}@@"
                tid = re.match(r"表 ([A-E]?\d+)", cap)
                tid = tid.group(1) if tid else ""
                brk = tid in PAGE_BREAK_BEFORE
                if tid in SPLIT_TABLES:
                    n1 = SPLIT_TABLES[tid]
                    cont = f"续表 {tid}  下一步工作计划（续）"
                    pending[tok] = (caption(cap, ppr, rpr, after=80, page_break=brk) +
                                    table_xml(head, data[:n1], ppr, rpr, total=usable[r_i]) +
                                    f'<w:p>{add_ppr(ppr, line=120)}</w:p>' +
                                    caption(cont, ppr, rpr, after=80, page_break=True) +
                                    table_xml(head, data[n1:], ppr, rpr, total=usable[r_i]) +
                                    f'<w:p>{add_ppr(ppr, line=120)}</w:p>')
                else:
                    pending[tok] = (caption(cap, ppr, rpr, after=80, page_break=brk) +
                                    table_xml(head, data, ppr, rpr, total=usable[r_i]) +
                                    f'<w:p>{add_ppr(ppr, line=120)}</w:p>')
                out.append(para(tok, ppr, rpr))
        rows[r_i] = rebuild(rows[r_i], out)

    # 追加三张补充表：表 B3/B4/C4 已在 md 里，若仍缺则由 append_tables 提供
    # （本版本 md 已自带全部表，无需追加）

    # ---- 写回 ----
    new_tbl = tbl.group(0)
    for old, new in zip(re.findall(r"<w:tr[ >].*?</w:tr>", tbl.group(0), re.S), rows):
        if old != new:
            new_tbl = new_tbl.replace(old, new, 1)
    xml = xml[:tbl.start()] + new_tbl + xml[tbl.end():]
    for tok, payload in pending.items():
        holder = re.search(r'<w:p\b[^>]*>(?:(?!</w:p>).)*' + re.escape(tok) +
                           r'(?:(?!</w:p>).)*</w:p>', xml, re.S)
        assert holder, f"占位符未找到: {tok}"
        xml = xml.replace(holder.group(0), payload, 1)
    doc_path.write_text(xml, encoding="utf-8")

    if DST.exists():
        DST.unlink()
    with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(work.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(work))

    nfig = sum(1 for v in blocks.values() for k, _ in v if k == "fig")
    ntbl = sum(1 for v in blocks.values() for k, _ in v if k == "tbl")
    print("written", DST)
    print(f"图 {nfig} 幅，表 {ntbl} 张")
    print("块数：", {k: len(v) for k, v in blocks.items()})


if __name__ == "__main__":
    main()
