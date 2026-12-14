#!/usr/bin/env python3
"""apply_v36.py — v3.6：精简栏⑥文字、删除表 9、保留图 14（甘特图）。

只改 XML：删“表 9 题注 + 表体 + 其后空段 + 表注”，改写四段正文。
表格总数 9 → 8，表号 1–8 连续；图 14 不动。
"""
from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import docx_ops as D  # noqa: E402

HERE = Path(__file__).resolve().parent.parent
DOCX = HERE / "研究生学位论文中期检查报告_2026-12-15_已填写.docx"
WORK = HERE / "_docx_build_v36"
BACKUP = Path("/tmp/midterm_v36_prev.docx")

NEW_PARAS = {
    "2027 年 1 月，把研究内容三的论文打磨到可投状态并投出。":
        "2027 年 1 月，把研究内容三的论文投出。摘要已按 Machine Vision and Applications 的 250 词上限压到 248 词，"
        "剩余工作是核对正文数字与原始数据，整理源文件、图件与投稿材料。",
    "第 5 章的写作与补充实验安排在 2027 年 2 月至 3 月。":
        "2027 年 2 月至 3 月，写作第 5 章，并同步修改第 1、2、6 章的相关表述。补充三项实验："
        "低重叠配对的未修正臂补到 3 个种子；给首帧位姿加入已知扰动，测量接管误差的变化；"
        "为 crowd 会话补跑从头建图的种子，查明其种子间方差的来源。",
    "2027 年 3 月做全文统稿与口径统一。":
        "2027 年 3 月，全文统稿：题目按中期检查拟定的题目统一，各数字注明所属实验批次，"
        "更新目录、图表编号与交叉引用，按学校模板排版。",
    "2027 年 4 月进入送审与答辩准备。":
        "2027 年 4 月，查重、送审与答辩申请，整理代码与复现说明，制作答辩报告；"
        "研究内容二若收到审稿意见，同步修改第 4 章。时间安排见图 14。",
}


def drop_table9(xml: str) -> str:
    """删除表 9 的题注段、表体、其后空段与表注段。"""
    paras = list(D.iter_paras(xml))
    cap = next(m for m, t in paras if t.strip() == "表 9  下一步工作计划")
    start = cap.start()
    # 表体紧跟题注
    pos = cap.end()
    m = re.match(r"\s*<w:tbl>", xml[pos:])
    assert m, "表体未紧跟题注"
    tbl_start = pos + m.end() - len("<w:tbl>")
    depth = 0
    end = None
    for mm in re.finditer(r"<w:tbl>|</w:tbl>", xml[tbl_start:]):
        depth += 1 if mm.group(0) == "<w:tbl>" else -1
        if depth == 0:
            end = tbl_start + mm.end()
            break
    assert end, "表体未闭合"
    # 其后：空段 + 表注段
    tail = xml[end:]
    # 空段
    m1 = re.match(r'<w:p\b[^>]*>.*?</w:p>', tail, re.S)
    assert m1 and not D.para_text(m1.group(0)).strip(), "表后不是空段"
    tail2 = tail[m1.end():]
    m2 = re.match(r'<w:p\b[^>]*>.*?</w:p>', tail2, re.S)
    assert m2 and D.para_text(m2.group(0)).strip().startswith("注：时间按月粒度"), \
        "表后不是表注"
    return xml[:start] + tail2[m2.end():]


def main() -> None:
    if not BACKUP.exists():
        shutil.copy2(DOCX, BACKUP)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()
    with zipfile.ZipFile(DOCX) as z:
        z.extractall(WORK)
    doc = WORK / "word/document.xml"
    xml = doc.read_text(encoding="utf-8")

    xml = drop_table9(xml)

    for old_prefix, new_text in NEW_PARAS.items():
        xml, k = D.replace_para_text(xml, lambda t, p=old_prefix: t.strip().startswith(p), new_text)
        assert k == 1, (old_prefix, k)

    doc.write_text(xml, encoding="utf-8")
    print("tables", xml.count("<w:tbl>"), "drawings", xml.count("<w:drawing>"),
          "oMath", xml.count("<m:oMath"))

    tmp = DOCX.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(WORK.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(WORK))
    tmp.replace(DOCX)
    print("written", DOCX)


if __name__ == "__main__":
    main()
