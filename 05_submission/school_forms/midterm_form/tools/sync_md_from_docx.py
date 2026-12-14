#!/usr/bin/env python3
"""sync_md_from_docx.py — 从定稿 Word 的栏④生成 midterm_check_report.md 的栏④快照。

只替换 md 的栏④（从 '## ④' 到 '## ⑤'），其余栏（①②③⑤⑥⑦与附录）保持原样。
图：docx 内嵌图按 blip r:embed → media 文件名映射回 figs/*.png；
表：从嵌套 w:tbl 重建 markdown 表格（只有首列有字的组行加粗）；
公式：docx 的 OMML 段按顺序替换为 md 里现有的 $$ 块（按 (1)(2)(3) 编号匹配）。
"""
from __future__ import annotations

import re
import sys
import zipfile
from pathlib import Path

from lxml import etree

W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'

HERE = Path(__file__).resolve().parent.parent
DOCX = HERE / "研究生学位论文中期检查报告_2026-12-15_已填写.docx"
MD = HERE / "midterm_check_report.md"


def T(el) -> str:
    return ''.join(t.text or '' for t in el.iter(W + 't')).strip()


def main() -> None:
    z = zipfile.ZipFile(DOCX)
    rels = z.read('word/_rels/document.xml.rels').decode('utf-8')
    rid2file = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="media/([^"]+)"', rels))
    doc = etree.fromstring(z.read('word/document.xml'))
    body = doc.find(W + 'body')
    big = [t for t in body.findall(W + 'tbl') if len(t.findall(W + 'tr')) == 17][0]
    tc = big.findall(W + 'tr')[3].findall(W + 'tc')[0]

    # 现有 md 里的 3 个 $$ 块，按顺序取
    md = MD.read_text(encoding='utf-8')
    eqs = re.findall(r'\$\$[^\n]+\$\$', md)
    eq_i = 0

    out = []
    for ch in tc:
        tag = etree.QName(ch).localname
        if tag == 'p':
            blip = ch.find('.//' + A + 'blip')
            if blip is not None:
                rid = blip.get(R + 'embed')
                fn = rid2file.get(rid, '')
                out.append(('IMG', fn))
                continue
            t = T(ch)
            if not t:
                continue
            # 公式编号段
            if re.fullmatch(r'（[123]）', t):
                out.append('$$' + eqs[eq_i].strip('$') + '$$')
                eq_i += 1
                continue
            m = re.match(r'^(图|表) (\d+)  (.*)$', t)
            if m and (m.group(1) == '表' or True):
                # 图/表题注 vs 正文句子：题注形状为 '图 N  xxx。' 后跟两个空格；
                # 但正文里也有'图 5 是...' 这种，判定在下面用 state 处理
                pass
            out.append(('P', t))
        elif tag == 'tbl':
            rows = []
            for tr in ch.findall(W + 'tr'):
                cells = []
                for c in tr.findall(W + 'tc'):
                    cells.append(T(c).replace('|', '\\|'))
                rows.append(cells)
            out.append(('TBL', rows))

    # 标记：题注段（前面紧跟 IMG 的 P 是图题；TBL 前一个已见题注的是表题）
    md_lines = []
    # 找到 md 的 ④ 区段位置
    a = md.index('## ④ ')
    b = md.index('## ⑤ ')

    # 预处理：找出 captions
    norm = []
    for i, item in enumerate(out):
        if isinstance(item, tuple):
            norm.append(item)
        else:
            norm.append(('RAW', item))

    # 输出 markdown
    lines = []
    prev_img = None
    i = 0
    while i < len(norm):
        kind, val = norm[i]
        if kind == 'IMG':
            fn = val
            # 下一项应是图题注
            cap = ''
            if i + 1 < len(norm) and norm[i+1][0] == 'P' and re.match(r'^图 \d+  ', norm[i+1][1]):
                cap = norm[i+1][1]
                i += 1
            note = ''
            if i + 1 < len(norm) and norm[i+1][0] == 'P' and norm[i+1][1].startswith('注：') and norm[i-1][0]=='IMG':
                # note after image block is in caps? handled below
                pass
            base = fn
            lines.append(f'![{cap or "图"}](figs/{base})')
            lines.append('')
            lines.append(f'**{cap}**')
            lines.append('')
        elif kind == 'P':
            t = val
            if re.match(r'^图 \d+  ', t) and t.endswith('。'):
                # 图题注（在 IMG 处理时已吃掉，这里兜底）
                lines.append(f'**{t}**')
                lines.append('')
            elif re.match(r'^表 \d+  ', t):
                lines.append(f'**{t}**')
                lines.append('')
            else:
                lines.append(t)
                lines.append('')
        elif kind == 'TBL':
            rows = val
            lines.append('| ' + ' | '.join(rows[0]) + ' |')
            lines.append('|' + '---|' * len(rows[0]))
            for r in rows[1:]:
                body_cells = r[1:]
                if r[0] and not any(x for x in body_cells):
                    r = [f'**{r[0]}**'] + body_cells
                lines.append('| ' + ' | '.join(r) + ' |')
            lines.append('')
        elif kind == 'RAW':
            lines.append(val)
            lines.append('')
        i += 1

    new_sec = '## ④ 学位论文进展情况、所取得的阶段性成果\n\n' + '\n'.join(lines).strip() + '\n\n'
    md2 = md[:a] + new_sec + md[b:]
    MD.write_text(md2, encoding='utf-8')
    print('md synced; eqs used', eq_i, 'of', len(eqs))


if __name__ == '__main__':
    main()
