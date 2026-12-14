#!/usr/bin/env python3
"""docx_ops.py — 对已填写的 Word 做最小 XML 编辑（不重建文档）。

为什么需要它：v3.4 起 docx 是排版真源，`fill_form.py` 从 md 整篇重建会把
Word 原生公式（OMML）、作者的手工排版一并冲掉。本模块只替换/插入 XML 片段。

用法约定：只操作解包后的目录，调用方负责重新打包。
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
EMU_PER_CM = 360000


def esc(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def para_text(p: str) -> str:
    return "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p))


def iter_paras(xml: str):
    """按文档顺序给出 (match, text)：只取普通段落，不进入嵌套表格的单元格？——会进入，调用方自行过滤。"""
    for m in re.finditer(r"<w:p\b.*?</w:p>", xml, re.S):
        yield m, para_text(m.group(0))


def replace_para_text(xml: str, pred, new_text: str, *, count: int = 1) -> tuple[str, int]:
    """把满足 pred(text) 的段落的可见文字整体替换为 new_text，保留该段第一个 run 的格式。

    pred 接收去掉标签后的纯文字。返回 (新 xml, 替换次数)。
    """
    done = 0
    out = []
    pos = 0
    for m, t in iter_paras(xml):
        if done >= count:
            break
        if not pred(t):
            continue
        p = m.group(0)
        # 保留第一个 w:r 的 rPr（若有）
        rpr = ""
        rm = re.search(r"<w:r>(<w:rPr>.*?</w:rPr>)?", p, re.S)
        if rm and rm.group(1):
            rpr = rm.group(1)
        # 保留段落属性
        pm = re.search(r"<w:pPr>.*?</w:pPr>", p, re.S)
        ppr = pm.group(0) if pm else ""
        newp = f'<w:p>{ppr}<w:r>{rpr}<w:t xml:space="preserve">{esc(new_text)}</w:t></w:r></w:p>'
        out.append(xml[pos:m.start()])
        out.append(newp)
        pos = m.end()
        done += 1
    out.append(xml[pos:])
    return "".join(out), done


def insert_after_para(xml: str, pred, block: str, *, occurrence: int = 1) -> tuple[str, bool]:
    """在满足 pred 的第 occurrence 个段落之后插入 block。"""
    seen = 0
    for m, t in iter_paras(xml):
        if pred(t):
            seen += 1
            if seen == occurrence:
                return xml[:m.end()] + block + xml[m.end():], True
    return xml, False


def fig_block(rid: str, cx: int, cy: int, pid: int, caption: str,
              width_twips: int = 9128, cap_sz: int = 18) -> str:
    """图块：无边框单格表，行不可拆；图 + 居中题注（小五）。与文档中现有 11 图同构。"""
    return (
        '<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/>'
        '<w:tblBorders><w:top w:val="nil"/><w:left w:val="nil"/><w:bottom w:val="nil"/>'
        '<w:right w:val="nil"/><w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
        '<w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="0" w:type="dxa"/>'
        '<w:bottom w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tblCellMar>'
        f'</w:tblPr><w:tblGrid><w:gridCol w:w="{width_twips}"/></w:tblGrid>'
        '<w:tr><w:trPr><w:cantSplit/></w:trPr><w:tc><w:tcPr>'
        f'<w:tcW w:w="{width_twips}" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
        '<w:p><w:pPr><w:spacing w:after="40"/><w:keepNext/><w:spacing w:before="180" w:after="60"/>'
        '<w:jc w:val="center"/><w:rPr><w:rFonts w:hint="default" w:ascii="Times New Roman" '
        'w:hAnsi="Times New Roman" w:eastAsia="宋体" w:cs="Times New Roman"/>'
        '<w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr></w:pPr>'
        f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
        f'<wp:extent cx="{cx}" cy="{cy}"/><wp:docPr id="{pid}" name="Picture {pid}"/>'
        '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
        '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
        f'<pic:pic><pic:nvPicPr><pic:cNvPr id="{pid}" name="img{pid}.png"/><pic:cNvPicPr/></pic:nvPicPr>'
        f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
        f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
        '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
        '<w:p><w:pPr><w:spacing w:after="40"/><w:jc w:val="center"/>'
        '<w:rPr><w:rFonts w:hint="default" w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
        'w:eastAsia="宋体" w:cs="Times New Roman"/>'
        f'<w:sz w:val="{cap_sz}"/><w:szCs w:val="{cap_sz}"/></w:rPr></w:pPr>'
        '<w:r><w:rPr><w:rFonts w:hint="default" w:ascii="Times New Roman" w:hAnsi="Times New Roman" '
        'w:eastAsia="宋体" w:cs="Times New Roman"/>'
        f'<w:sz w:val="{cap_sz}"/><w:szCs w:val="{cap_sz}"/></w:rPr>'
        f'<w:t xml:space="preserve">{esc(caption)}</w:t></w:r></w:p></w:tc></w:tr></w:tbl>'
    )


def note_para_like(sample_note_para: str, text: str) -> str:
    """按现有“注：”段落的 pPr/rPr 生成新注段落。"""
    pm = re.search(r"<w:pPr>.*?</w:pPr>", sample_note_para, re.S)
    ppr = pm.group(0) if pm else ""
    rm = re.search(r"<w:r>(<w:rPr>.*?</w:rPr>)?", sample_note_para, re.S)
    rpr = rm.group(1) if (rm and rm.group(1)) else ""
    return f'<w:p>{ppr}<w:r>{rpr}<w:t xml:space="preserve">{esc(text)}</w:t></w:r></w:p>'


def add_image(work: Path, name: str, src_png: Path, rid: str) -> None:
    """把图片复制进包内并登记关系。"""
    media = work / "word/media"
    media.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_png, media / name)
    rels_path = work / "word/_rels/document.xml.rels"
    rels = rels_path.read_text(encoding="utf-8")
    assert f'Id="{rid}"' not in rels, f"{rid} already exists"
    rel = (f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/'
           f'relationships/image" Target="media/{name}"/>')
    rels = rels.replace("</Relationships>", rel + "</Relationships>")
    rels_path.write_text(rels, encoding="utf-8")


def image_extent(src_png: Path, dpi: float = 330.0) -> tuple[int, int]:
    from PIL import Image
    w, h = Image.open(src_png).size
    return int(round(w / dpi * 2.54 * EMU_PER_CM)), int(round(h / dpi * 2.54 * EMU_PER_CM))
