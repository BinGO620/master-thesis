#!/usr/bin/env python3
"""把中期报告正文与配图填进官方表，不改表格格式。

只做三件事：
  1) 在既有空段落里插入 run（文字），复用该段落自带的 pPr/rPr；
  2) 段落不够时复制同单元格空段落的 pPr/rPr 补齐；
  3) 图片用段落内嵌（w:drawing），段落继承同样的 pPr，仅把对齐设为居中。

不动：表格属性、网格列宽、行高、页面设置、样式表、字体表、任何已有文字。
输出：研究生学位论文中期检查报告_2026-12-15_已填写.docx（原文件不动）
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
IMG_W_CM = 15.0

NEW_TITLE = "动态场景三维高斯泼溅 SLAM 的鲁棒跟踪、地图压缩与跨会话复用研究"
OLD_TITLE = "面向动态复杂环境的语义增强点线视觉 SLAM 系统研究"

# 在栏④的哪些段落之后插图（段首关键字 -> 图片名）
FIG_ANCHORS = [
    ("人群场景的改善最大", "c1_fig3_map"),                 # 内容一：地图对比
    ("增益从哪里来", "c1_fig2_factorial"),                 # 内容一：析因
    ("排除动态内容不是没有代价", "c2_fig3_repair"),        # 内容二：修复对比
    ("结论的适用范围也做了检验", "c2_fig2_rd"),            # 内容二：率失真
    ("我们把失败拆成两类", "c3_fig1_failure"),             # 内容三：两类失效
    ("修正之后，相对从头建图", "c3_fig2_necessity"),       # 内容三：三臂
    ("载入的地图是材料，不是成品", "c3_fig3_lineage"),      # 内容三：谱系
]


def load_sections() -> dict[str, list[str]]:
    s = REPORT.read_text(encoding="utf-8")
    marks = {"③": "## ③ ", "④": "## ④ ", "⑤": "## ⑤ ", "⑥": "## ⑥ ", "⑦": "## ⑦ "}
    order = ["③", "④", "⑤", "⑥", "⑦"]
    out: dict[str, list[str]] = {}
    for i, k in enumerate(order):
        a = s.index(marks[k])
        b = s.index(marks[order[i + 1]]) if i + 1 < len(order) else s.index("\n---\n\n# 附  数据来源")
        paras = []
        for line in s[a:b].split("\n"):
            t = line.strip()
            if not t or t.startswith(("|", "![", "#", "*附页", "**图 ", "**表 ")):
                continue
            t = re.sub(r"^\d+\.\s+", "", t).replace("**", "")
            paras.append(t)
        out[k] = paras
    return out


def esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def add_ppr(ppr: str, *, align: str | None = None, indent: bool = False,
            line: int | None = None, before: int = 0, after: int = 0,
            keep_next: bool = False) -> str:
    """line 默认 None = 沿用模板（模板正文栏不设行距，即单倍），不擅改。"""
    p = ppr
    if not p.startswith("<w:pPr>"):
        p = "<w:pPr>"
    if align:
        p = re.sub(r"<w:jc [^/]*/>", "", p)
        p = p.replace("<w:pPr>", f'<w:pPr><w:jc w:val="{align}"/>')
    if indent and "<w:ind " not in p:
        p = p.replace("<w:pPr>", '<w:pPr><w:ind w:firstLineChars="200" w:firstLine="420"/>')
    if line:
        p = re.sub(r"<w:spacing [^/]*/>", "", p)
        p = p.replace("<w:pPr>", f'<w:pPr><w:spacing w:line="{line}" w:lineRule="auto"/>')
    # line=None 时不动 spacing：模板正文栏本就无 spacing（单倍）
    # 段前/段后与“与下段同页”：只调段间距，不动行距
    if before or after:
        p = re.sub(r"<w:spacing [^/]*/>", "", p)
        attrs = (f' w:before="{before}"' if before else "") + (f' w:after="{after}"' if after else "")
        p = p.replace("<w:pPr>", f"<w:pPr><w:spacing{attrs}/>")
    if keep_next and "<w:keepNext" not in p:
        p = p.replace("<w:pPr>", "<w:pPr><w:keepNext/>")
    if not p.endswith("</w:pPr>"):
        p += "</w:pPr>"
    return p


def para(text: str, ppr: str, rpr: str, **kw) -> str:
    return f"<w:p>{add_ppr(ppr, **kw)}<w:r>{rpr}<w:t xml:space=\"preserve\">{esc(text)}</w:t></w:r></w:p>"


def pic_para(rid: str, cx: int, cy: int, pid: int, ppr: str) -> str:
    return (
        f"<w:p>{add_ppr(ppr, align='center')}"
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


def table_xml(title: str, head: list[str], rows: list[list[str]], note: str,
              ppr: str, rpr: str) -> str:
    """生成无边框、五号字、表头加粗的表格，宽度自适应单元格。"""
    ncol = len(head)
    # 列宽：首列略宽，其余均分；合计 15.6 cm = 8845 twips
    total = 8845
    first = int(total * (0.26 if ncol <= 4 else 0.20))
    rest = (total - first) // (ncol - 1)
    grid = "".join(f'<w:gridCol w:w="{first if i == 0 else rest}"/>' for i in range(ncol))
    bd = ('<w:tblBorders>' + "".join(
        f'<w:{e} w:val="single" w:sz="4" w:space="0" w:color="808080"/>'
        for e in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>")

    def cell(t: str, w: int, bold: bool = False, center: bool = False) -> str:
        r = rpr.replace('<w:sz w:val="21"/>', '<w:sz w:val="18"/>').replace(
            '<w:szCs w:val="21"/>', '<w:szCs w:val="18"/>')
        if bold:
            r = r.replace("<w:rPr>", "<w:rPr><w:b/>")
        jc = '<w:jc w:val="center"/>' if center else ""
        return (f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr>{jc}{r}</w:pPr><w:r>{r}<w:t xml:space="preserve">{esc(t)}</w:t></w:r></w:p></w:tc>')

    # 表题居中，段前留 6 磅；表注段后留 6 磅。行距仍不动（沿用模板单倍）
    out = [f'<w:p>{add_ppr(ppr, align="center", before=120, keep_next=True)}'
           f'<w:r>{rpr.replace("<w:rPr>", "<w:rPr><w:b/>")}<w:t xml:space="preserve">{esc(title)}</w:t></w:r></w:p>']
    out.append(f'<w:tbl><w:tblPr><w:tblW w:w="{total}" w:type="dxa"/><w:jc w:val="center"/>'
               f'{bd}<w:tblLayout w:type="fixed"/>'
               '<w:tblCellMar><w:top w:w="20" w:type="dxa"/><w:left w:w="60" w:type="dxa"/>'
               '<w:bottom w:w="20" w:type="dxa"/><w:right w:w="60" w:type="dxa"/></w:tblCellMar>'
               f'</w:tblPr><w:tblGrid>{grid}</w:tblGrid>')
    out.append("<w:tr><w:trPr><w:tblHeader/></w:trPr>"
               + "".join(cell(h, first if i == 0 else rest, bold=True, center=(i > 0))
                         for i, h in enumerate(head)) + "</w:tr>")
    for row in rows:
        out.append("<w:tr>" + "".join(cell(c, first if i == 0 else rest, center=(i > 0))
                                      for i, c in enumerate(row)) + "</w:tr>")
    out.append("</w:tbl>")
    if note:
        out.append(f'<w:p>{add_ppr(ppr, after=120)}<w:r>{rpr}<w:t xml:space="preserve">{esc(note)}</w:t></w:r></w:p>')
    return "".join(out)


def emu(path: Path) -> tuple[int, int]:
    w, h = Image.open(path).size
    cx = int(IMG_W_CM * EMU_PER_CM)
    return cx, int(round(cx * h / w))


def paras_of(tc: str) -> list[str]:
    return re.findall(r"<w:p\b.*?</w:p>", tc, re.S)


def ppr_rpr(p: str) -> tuple[str, str]:
    m = re.search(r"<w:pPr>(?:(?!</w:pPr>).)*</w:pPr>", p, re.S)
    ppr = m.group(0) if m else "<w:pPr></w:pPr>"
    r = re.search(r"<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>", ppr, re.S)
    if not r:
        r = re.search(r"<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>", p, re.S)
    return ppr, (r.group(0) if r else "")


def main() -> None:
    sec = load_sections()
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

    # 注册图片
    figs = sorted({f for _, f in FIG_ANCHORS})
    rid: dict[str, str] = {}
    for i, name in enumerate(figs, start=101):
        shutil.copy2(FIG / f"{name}.png", work / "word/media" / f"{name}.png")
        rid[name] = f"rId{i}"
        rels = rels.replace(
            "</Relationships>",
            f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
            f'Target="media/{name}.png"/></Relationships>')
    rels_path.write_text(rels, encoding="utf-8")

    # 补齐图片命名空间：先取出根标签，缺哪个补哪个，再整体替换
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

    # ---- 行0：中期题目换字；行1：开题题目填字 ----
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
        """items 为已生成的 <w:p> 列表；保留首个段落（栏名），替换其余空段落。"""
        tc = cell(row)
        ps = paras_of(tc)
        head, rest = ps[0], ps[1:]
        new = [head] + items
        # 至少留一个空段落收尾（与原表视觉一致）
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
    rows[2] = rebuild(rows[2], [para(t, ppr, rpr, indent=True) for t in sec["③"]])

    # ④（段落间插图与表格）
    TABLES = append_tables.build_all()
    TABLE_ANCHORS = [
        ("人群场景的改善最大", [0]),           # 表1 主表
        ("增益从哪里来", [1]),                 # 表2 析因
        ("后训练的学习型压缩器", [2]),          # 表3 工作点（锚点=该段首句片段）
        ("排除动态内容不是没有代价", [3, 4]),   # 表4 代价 + 表5 放置
        ("实验在 Bonn RGB-D Dynamic", [5]),    # 表6 三臂
        ("逐基元追踪谱系显示", [6]),            # 表7 时间结构+谱系
        ("不是部署速率", [7]),                  # 表8 内容一五项检验
        ("横移 0.3 米", [8]),                   # 表9 分层编码消融
        ("同种子重跑", [9]),                    # 表10 逐种子与重跑
    ]
    # ⚠ 关键：表格 XML 若直接拼进单元格，会与外层 <w:tbl> 混淆。
    # 做法：先插入唯一占位符（纯文本），等整张外层表拼好、写回 document.xml 之后，
    #       再按占位符做一次全局替换。占位符只在文本节点内，不会破坏结构。
    ppr4, rpr4 = template(rows[3])
    blocks: list[str] = []
    pending: dict[str, str] = {}
    pid = 900
    for t in sec["④"]:
        blocks.append(para(t, ppr4, rpr4, indent=True))
        for key, fname in FIG_ANCHORS:
            if key in t:
                pid += 1
                cx, cy = emu(FIG / f"{fname}.png")
                token = f"@@FIG{pid}@@"
                pending[token] = pic_para(rid[fname], cx, cy, pid, ppr4)
                blocks.append(para(token, ppr4, rpr4))
        for key, idxs in TABLE_ANCHORS:
            if key in t:
                for i in idxs:
                    title, head, trs, note = TABLES[i]
                    token = f"@@TBL{i}@@"
                    pending[token] = table_xml(title, head, trs, note, ppr4, rpr4)
                    blocks.append(para(token, ppr4, rpr4))
    rows[3] = rebuild(rows[3], blocks)

    # ⑤⑥⑦
    for r_i, k in [(4, "⑤"), (5, "⑥"), (6, "⑦")]:
        ppr, rpr = template(rows[r_i])
        rows[r_i] = rebuild(rows[r_i], [para(t, ppr, rpr, indent=True) for t in sec[k]])

    # ---- 写回 ----
    new_tbl = tbl.group(0)
    for old, new in zip(re.findall(r"<w:tr[ >].*?</w:tr>", tbl.group(0), re.S), rows):
        if old != new:
            new_tbl = new_tbl.replace(old, new, 1)
    xml = xml[:tbl.start()] + new_tbl + xml[tbl.end():]
    # 占位符 -> 真正的图片/表格 XML
    for token, payload in pending.items():
        holder = re.search(r'<w:p\b[^>]*>(?:(?!</w:p>).)*' + re.escape(token) + r'(?:(?!</w:p>).)*</w:p>', xml, re.S)
        assert holder, f"占位符未找到: {token}"
        xml = xml.replace(holder.group(0), payload, 1)
    doc_path.write_text(xml, encoding="utf-8")

    if DST.exists():
        DST.unlink()
    with zipfile.ZipFile(DST, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(work.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(work))
    print("written", DST)
    print("段落数：", {k: len(v) for k, v in sec.items()})


if __name__ == "__main__":
    main()
