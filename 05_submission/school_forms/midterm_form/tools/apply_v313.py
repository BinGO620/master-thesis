#!/usr/bin/env python3
"""apply_v313.py — 中期报告 v3.13：题目改为「…鲁棒跟踪、地图维护与复用研究」＋审查遗留项收口。

对 Word（排版真源）就地改 XML（基于 v3.12 状态）：
  - 栏① 题目：鲁棒跟踪、地图维护与复用研究；
  - 栏③ 变更原因末句同步新题；
  - 栏④：删两段「三条结论」收尾；元话语改陈述句（不称作标定/不写成在线重定位、
    只陈述幅度/不把它读成…、两个口径不能混用、不并排比较、不是实现上的偏好而是…）；
    「操作者」→「操作臂」；「这一部分」→「本节」；题注补回限定（表 4/5/6/7、图 6、表 3）；
    表 1 研究内容三名称与栏④ H1 统一（坐标修正与代价）；
  - 栏⑤：三段方向表述同步新题，两条小标题抬到与栏④一级标题一致的小四加粗；
  - 栏⑤⑥⑦ 文案保持 v3.12（只在 md 侧同步）。

用法：python3 tools/apply_v313.py [src.docx] [dst.docx]
"""
from __future__ import annotations

import re
import shutil
import sys
import zipfile
from pathlib import Path

from lxml import etree

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
XML_SPACE = '{http://www.w3.org/XML/1998/namespace}space'

HERE = Path(__file__).resolve().parent.parent
DOCX = HERE / "研究生学位论文中期检查报告_2026-12-15_已填写.docx"
BACKUP = Path("/tmp/midterm_v313_prev.docx")
WORK = HERE / "_docx_build_v313"

NEW_TITLE = "动态场景三维高斯泼溅 SLAM 的鲁棒跟踪、地图维护与复用研究"


def T(el) -> str:
    return ''.join(t.text or '' for t in el.iter(W + 't')).strip()


def local(el) -> str:
    return etree.QName(el).localname


def set_text(p, text: str):
    runs = p.findall(W + 'r')
    if not runs:
        raise RuntimeError('paragraph has no w:r: ' + T(p)[:30])
    first = runs[0]
    for r in runs[1:]:
        p.remove(r)
    for t in list(first.findall(W + 't')):
        first.remove(t)
    t = etree.SubElement(first, W + 't')
    t.set(XML_SPACE, 'preserve')
    t.text = text


def find_p(container, prefix: str):
    hits = [p for p in container.iter(W + 'p') if T(p).startswith(prefix)]
    if len(hits) != 1:
        raise RuntimeError(f'prefix {prefix!r}: {len(hits)} hits')
    return hits[0]


def replace_in_para(p, old: str, new: str):
    t = T(p)
    if old not in t:
        raise RuntimeError(f'not found in para: {old!r} / {t[:40]}')
    set_text(p, t.replace(old, new))


def main(src: Path, dst: Path) -> None:
    if not BACKUP.exists() and src == DOCX:
        shutil.copy2(src, BACKUP)
    if WORK.exists():
        shutil.rmtree(WORK)
    WORK.mkdir()
    with zipfile.ZipFile(src) as z:
        z.extractall(WORK)
    docp = WORK / "word/document.xml"
    tree = etree.parse(str(docp))
    root = tree.getroot()
    body = root.find(W + 'body')
    big = [t for t in body.findall(W + 'tbl') if len(t.findall(W + 'tr')) == 17][0]
    rows = big.findall(W + 'tr')

    # ---------------- 栏① 题目
    tc0 = rows[0].findall(W + 'tc')[1]
    set_text(find_p(tc0, '动态场景三维高斯泼溅 SLAM'), NEW_TITLE)

    # ---------------- 栏③ 变更原因
    tc2 = rows[2].findall(W + 'tc')[0]
    replace_in_para(find_p(tc2, '开题报告的题目'),
                    '研究动态场景下的鲁棒跟踪、地图压缩与跨会话复用',
                    '研究动态场景下的鲁棒跟踪、地图维护与复用')

    # ---------------- 栏④
    tc = rows[3].findall(W + 'tc')[0]

    # (a) 这一部分 → 本节
    replace_in_para(find_p(tc, '动态场景 SLAM 的评价几乎只看轨迹误差'),
                    '这一部分回答四个问题', '本节回答四个问题')
    replace_in_para(find_p(tc, '结论的适用范围也做了检验'),
                    '本部分读数', '本节读数')

    # (b) 表 3 正文补无损实现明细
    replace_in_para(find_p(tc, '式中 a 为该组内一个属性值'),
                    'lzma 最多 1.62 倍，SOG 6.53 倍、Niedermayr 6.15 倍。',
                    'lzma 最多 1.62 倍（zlib、zstd、blosc2 分别为 1.47×、1.54×、1.37×），SOG 6.53 倍、Niedermayr 6.15 倍。')

    # (c) 操作者 → 操作臂
    replace_in_para(find_p(tc, '离线修复有两项保护是必需的'),
                    '约为操作者的 100 倍', '约为操作臂的 100 倍')

    # (d) 元话语改陈述
    replace_in_para(find_p(tc, '变换必须由公开量算出'),
                    '这一点不是实现上的偏好，而是由失效的性质决定的。',
                    '这一点由失效本身的性质决定。')
    replace_in_para(find_p(tc, '变换必须由公开量算出'),
                    '因此不称作标定，也不写成在线重定位。',
                    '因此这里不做标定，也不是在线重定位。')
    replace_in_para(find_p(tc, '实验在 Bonn RGB-D Dynamic'),
                    '因此只陈述幅度，不把它读成随错位角单调变化的关系',
                    '因此这里只报告幅度，不按错位角解释')
    replace_in_para(find_p(tc, '修正之后，相对从头建图的残余'),
                    '两个口径不能混用', '这里取均值口径')
    replace_in_para(find_p(tc, '结论的适用范围也做了检验'),
                    '两类数字不并排比较', '两类数字口径不同')

    # (e) 删两段「三条结论」
    for pre in ('这一部分有三条结论', '这一部分的结论有三条'):
        p = find_p(tc, pre)
        p.getparent().remove(p)

    # (f) 题注补限定
    set_text(find_p(tc, '表 3  七条 BONN 序列上的压缩率与质量'),
             '表 3  七条 BONN 序列上的压缩率与质量（42 张地图，3 种子均值；位宽依次为位置/不透明度/缩放/旋转/球谐；'
             'Δ 为相对未压缩文件的 PSNR 变化；无损一行取 zlib/zstd/lzma/blosc2 中最优；体素合并的消融不进工作点）')
    set_text(find_p(tc, '表 4  排除动态内容的代价'),
             '表 4  排除动态内容的代价（dB；动态区为真实损坏子集；每序列取两张图）')
    set_text(find_p(tc, '表 5  动态内容管理的在线与离线放置对照'),
             '表 5  动态内容管理的在线与离线放置对照（对照基线为擦除；在线仅两条序列，离线为 7 序列 × 3 种子完整网格；该对照是描述性的，不是单变量实验）')
    set_text(find_p(tc, '表 6  三对会话全部臂的轨迹精度'),
             '表 6  三对会话全部臂的轨迹精度（cm；括号内为种子极差；配对 1–3 依次为 crowd2→crowd3、crowd2→crowd、crowd→crowd3；'
             'ATE 为自由刚体对齐、不允许重缩放后的平移 RMSE）')
    set_text(find_p(tc, '表 7  接管偏移的时间结构'),
             '表 7  接管偏移的时间结构（cm；比值为前 50 帧与其余帧之比；帧之间不独立，不做显著性检验）')
    set_text(find_p(tc, '图 6  研究内容二的系统概览'),
             '图 6  研究内容二的系统概览（上排为在线部分，下排为离线部分；6.0 倍为 42 张地图的压缩率，+6.8 dB 为三条序列动态区增益均值）')

    # (g) 表 1 研究内容三名称与栏④ H1 统一
    for p in tc.iter(W + 'p'):
        if T(p).startswith('研究内容三  跨会话地图接管的坐标一致性'):
            set_text(p, '研究内容三  跨会话地图接管的坐标修正与代价')

    # ---------------- 栏⑤ 方向表述 + 小标题字号
    tc4 = rows[4].findall(W + 'tc')[0]
    replace_in_para(find_p(tc4, '本研究围绕动态场景下的三维高斯泼溅 SLAM'),
                    '已完成鲁棒跟踪、地图压缩与离线修复、跨会话地图接管三个方向的主体实验',
                    '已完成鲁棒跟踪、地图维护与复用三个方向的主体实验')
    replace_in_para(find_p(tc4, '研究定位未变'),
                    '研究内容相应收敛为动态场景鲁棒跟踪、高斯地图压缩与离线修复、跨会话地图接管的坐标一致性三个方向',
                    '研究内容相应收敛为动态场景鲁棒跟踪、高斯地图压缩与离线修复、跨会话地图接管的坐标修正与代价三个方向')
    for pre in ('一、阶段性工作中存在的主要问题', '二、与开题报告不相符的部分'):
        hp = find_p(tc4, pre)
        for tag in (W + 'sz', W + 'szCs'):
            for el in hp.iter(tag):
                el.set(W + 'val', '24')

    tree.write(str(docp), xml_declaration=True, encoding='UTF-8', standalone=True)

    tmp = dst.with_suffix('.tmp')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(WORK.rglob('*')):
            if f.is_file():
                z.write(f, f.relative_to(WORK))
    tmp.replace(dst)
    print('written', dst)


if __name__ == '__main__':
    src = Path(sys.argv[1]) if len(sys.argv) > 1 else DOCX
    dst = Path(sys.argv[2]) if len(sys.argv) > 2 else src
    main(src, dst)
