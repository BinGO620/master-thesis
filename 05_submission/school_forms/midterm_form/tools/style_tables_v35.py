#!/usr/bin/env python3
"""style_tables_v35.py — 把 9 张数据表调成同学模板的观感。

对同学模板（01-.docx）的实测：数据表同样是三线表（顶/底线 sz=12，表头线 sz=6），
差别只在三点——① 所有单元格（不只表头）居中；② 行高下限 trHeight=284 twips；
③ 单元格左右边距 70 twips。本脚本只改这三点，不动线宽、列宽、字号。

图块表（tblBorders 全 nil）与官方表外壳（sz=4 全框）一律跳过。
"""
from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
DOCX = HERE / "研究生学位论文中期检查报告_2026-12-15_已填写.docx"
WORK = HERE / "_docx_build_v35"

ROW_H = "284"
CELL_MAR = ("<w:tblCellMar><w:top w:w=\"20\" w:type=\"dxa\"/><w:left w:w=\"70\" w:type=\"dxa\"/>"
            "<w:bottom w:w=\"20\" w:type=\"dxa\"/><w:right w:w=\"70\" w:type=\"dxa\"/></w:tblCellMar>")


def is_data_table(tbl: str) -> bool:
    m = re.search(r"<w:tblBorders>.*?</w:tblBorders>", tbl, re.S)
    if not m:
        return False
    b = m.group(0)
    return 'w:sz="12"' in b and 'w:left w:val="nil"' in b


def patch_table(tbl: str) -> str:
    # 行高下限：每个 <w:tr> 的 trPr 里加 trHeight（已有则替换）
    def patch_row(m: re.Match) -> str:
        row = m.group(0)
        trpr = re.search(r"<w:trPr>.*?</w:trPr>", row, re.S)
        if trpr:
            pr = trpr.group(0)
            if "<w:trHeight" in pr:
                pr2 = re.sub(r"<w:trHeight[^/]*/>", f'<w:trHeight w:val="{ROW_H}" w:hRule="atLeast"/>', pr)
            else:
                pr2 = pr.replace("<w:trPr>", f'<w:trPr><w:trHeight w:val="{ROW_H}" w:hRule="atLeast"/>')
            return row.replace(pr, pr2, 1)
        return row.replace("<w:tr", f'<w:tr><w:trPr><w:trHeight w:val="{ROW_H}" w:hRule="atLeast"/></w:trPr>', 1)

    tbl = re.sub(r"<w:tr[ >].*?</w:tr>", patch_row, tbl, flags=re.S)

    # 所有单元格内容居中：在 tc 内每个 w:p 的 pPr 里补 <w:jc w:val="center"/>
    def patch_tc(m: re.Match) -> str:
        tc = m.group(0)
        def patch_p(pm: re.Match) -> str:
            p = pm.group(0)
            if "<w:jc " in p:
                return p
            if "<w:pPr>" in p:
                return p.replace("<w:pPr>", '<w:pPr><w:jc w:val="center"/>', 1)
            return p.replace("<w:p>", '<w:p><w:pPr><w:jc w:val="center"/></w:pPr>', 1)
        return re.sub(r"<w:p\b.*?</w:p>", patch_p, tc, flags=re.S)

    tbl = re.sub(r"<w:tc>.*?</w:tc>", patch_tc, tbl, flags=re.S)
    # 单元格边距
    if "<w:tblCellMar>" in tbl:
        tbl = re.sub(r"<w:tblCellMar>.*?</w:tblCellMar>", CELL_MAR, tbl, flags=re.S)
    else:
        tbl = tbl.replace("</w:tblPr>", CELL_MAR + "</w:tblPr>", 1)
    return tbl


def main() -> None:
    if not WORK.exists():
        with zipfile.ZipFile(DOCX) as z:
            WORK.mkdir()
            z.extractall(WORK)
    doc = WORK / "word/document.xml"
    xml = doc.read_text(encoding="utf-8")
    n = 0

    def sub(m: re.Match) -> str:
        nonlocal n
        t = m.group(0)
        if not is_data_table(t):
            return t
        n += 1
        return patch_table(t)

    xml = re.sub(r"<w:tbl>.*?</w:tbl>", sub, xml, flags=re.S)
    doc.write_text(xml, encoding="utf-8")
    print(f"styled {n} data tables")

    tmp = DOCX.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(WORK.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(WORK))
    tmp.replace(DOCX)
    print("written", DOCX)


if __name__ == "__main__":
    main()
