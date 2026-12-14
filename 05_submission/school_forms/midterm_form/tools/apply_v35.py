#!/usr/bin/env python3
"""apply_v35.py — v3.5：给中期报告加 3 张图、重排图号、修 6 处行文、微调数据表留白。

输入：研究生学位论文中期检查报告_2026-12-15_已填写.docx（v3.4 版，含 OMML 公式）
输出：同文件（先备份到 /tmp/midterm_v35_prev.docx）

顺序很重要：
  1) 先把既有“图 N”（N=1..11）整体重排到新号；
  2) 再插入三张新图（题注直接用最终号 3 / 7 / 12），避免被第 1 步二次映射；
  3) 最后插入正文引用句与行文修改。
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
WORK = HERE / "_docx_build_v35"
BACKUP = Path("/tmp/midterm_v35_prev.docx")

# 旧号 -> 新号（14 图，见 INDEX）
REMAP = {1: 1, 2: 2, 3: 4, 4: 5, 5: 6,
         6: 8, 7: 9, 8: 10, 9: 11, 10: 13, 11: 14}

NEW_FIGS = [
    dict(anchor="注：①可靠性信号进入位姿求解的残差权重",
         png="c1_fig4_weight.png", rid="rId112", pid=950,
         cap="图 3  跟踪权重随动态分数的变化。"),
    dict(anchor="注：上排为在线部分（产生地图）",
         png="c2_fig4_bytes.png", rid="rId113", pid=951,
         cap="图 7  一个高斯基元的 80 字节构成。"),
    dict(anchor="注：柱高为种子均值，误差线为极差的一半",
         png="c3_fig4_transient.png", rid="rId114", pid=952,
         cap="图 12  修正接管的逐帧偏移。"),
]


def renumber(xml: str) -> tuple[str, int]:
    """把 <w:t> 里的“图 N”按 REMAP 换号；只匹配数字，不碰“图表”“图例”。"""
    n = 0

    def sub_text(m: re.Match) -> str:
        nonlocal n
        body = m.group(2)

        def one(mm: re.Match) -> str:
            nonlocal n
            old = int(mm.group(1))
            new = REMAP.get(old)
            if new is None:
                return mm.group(0)
            n += 1
            return f"图 {new}"

        return m.group(1) + re.sub(r"图\s*(\d+)", one, body) + m.group(3)

    xml = re.sub(r"(<w:t[^>]*>)([^<]*)(</w:t>)", sub_text, xml)
    return xml, n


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
    before_draw = xml.count("<w:drawing>")
    before_math = xml.count("<m:oMath")

    # ---- 1) 重排图号 ----
    xml, nref = renumber(xml)
    print(f"renumbered 图 refs: {nref}")

    # ---- 2) 插入三张新图 ----
    for spec in NEW_FIGS:
        src = HERE / "figs_embed" / spec["png"]
        assert src.exists(), src
        D.add_image(WORK, spec["png"], src, spec["rid"])
        cx, cy = D.image_extent(src)
        block = D.fig_block(spec["rid"], cx, cy, spec["pid"], spec["cap"])
        xml, ok = D.insert_after_para(
            xml, lambda t, s=spec["anchor"]: t.startswith(s), block)
        assert ok, spec["anchor"]
        print(f"inserted {spec['cap'][:8]}… {cx/360000:.2f}x{cy/360000:.2f} cm")

    # ---- 3) 行文 ----
    # 3a 五项检验 -> 四项
    xml, k = D.replace_para_text(
        xml, lambda t: t.startswith("另有五项检验"), "另有四项检验支撑上面两条，逐项说明如下。")
    assert k == 1, k
    # 3b 删掉残留句
    xml, k = D.replace_para_text(
        xml, lambda t: t.endswith("不是论文数量。"),
        "代价方面，完整配置在单张 RTX 3090 上为 0.75 FPS、显存 4.02 GB。"
        "这个帧率只算在线阶段，预计算的光流网络不在计时内，把它加回去每帧多 54 毫秒，"
        "端到端约 0.6 FPS，所以 0.75 是在线阶段的速率，不是部署速率。"
        "方法的使用前提是先知道场景有多动态，静态场景上的反例见栏⑤。")
    assert k == 1, k
    # 3c 压缩与开头重复的成果交代
    xml, k = D.replace_para_text(
        xml, lambda t: t.startswith("三项研究内容的主要实验都已完成"),
        "三项研究内容的主要实验都已完成；每项内容整理成一个独立代码仓库，共三个，"
        "都带说明文档、环境配置与复现脚本。学位论文六章成文，三项内容与成果状态见表 1。")
    assert k == 1, k
    # 3d 图 3 引用：式中段末尾
    xml, k = D.replace_para_text(
        xml, lambda t: t.startswith("式中，s 为由光流与深度两路线索融合"),
        "式中，s 为由光流与深度两路线索融合得到的静态置信度；膝点 τ 取自本帧 d 分布的中位数与"
        "绝对中位差，阈值随帧自适应，无需跨场景调参。权重随动态分数的变化见图 3。")
    assert k == 1, k
    # 3e 图 7 引用：插在“解剖下来有四条规律。”之后
    old = "解剖下来有四条规律。"
    new = "解剖下来有四条规律。先看一个基元里存了什么，见图 7。"
    n0 = xml.count(old)
    assert n0 == 1, n0
    xml = xml.replace(old, new, 1)
    # 3f 图 12 引用
    old = "偏移在时间上的结构见表 7。"
    new = "偏移在时间上的结构见表 7，逐帧差值见图 12。"
    assert xml.count(old) == 1
    xml = xml.replace(old, new, 1)

    after_draw = xml.count("<w:drawing>")
    after_math = xml.count("<m:oMath")
    doc.write_text(xml, encoding="utf-8")
    print(f"drawings {before_draw} -> {after_draw}; oMath {before_math} -> {after_math}")

    # ---- 打包 ----
    tmp = DOCX.with_suffix(".v35.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(WORK.rglob("*")):
            if f.is_file():
                z.write(f, f.relative_to(WORK))
    tmp.replace(DOCX)
    print("written", DOCX)


if __name__ == "__main__":
    main()
