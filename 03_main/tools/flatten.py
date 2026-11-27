#!/usr/bin/env python3
"""把 main.tex 的 \\input 递归展开成单文件，供 pandoc 转 docx。

pandoc 不展开 \\input，直接转 main.tex 会得到空文档。这个脚本做三件事：
  1. 递归展开 \\input{...}
  2. 整段删掉导言区命令（\\documentclass、\\usepackage、\\hypersetup{...}、
     \\ctexset{...} 这类可能跨多行的带括号命令）
  3. 删掉 docx 里没有对应物的结构命令（\\label、\\addcontentsline、\\maketitle 等）

只删「对 docx 无意义」的东西，不碰正文内容和章节命令。

用法：
    python3 flatten.py main.tex build/flat.tex
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 带参数、需要整段删除的命令 → 要吞掉多少个参数
# （有的命令有几个必选参数，比如 \addcontentsline{toc}{chapter}{标题} 是三个，
#   只删一个会留下 {chapter}{标题} 这种残骸）
DROP_WITH_ARG = {
    "documentclass": 1, "usepackage": 1, "RequirePackage": 1,
    "hypersetup": 1, "ctexset": 1, "captionsetup": 1,
    "DeclareCaptionFont": 2,          # \DeclareCaptionFont{名字}{定义}
    "graphicspath": 1, "bibliographystyle": 1, "bibliography": 1,
    "thesistitle": 1, "setlength": 2, "addcontentsline": 3,
    "renewcommand": 2, "newcommand": 2, "linespread": 1,
    "markboth": 2, "addbibresource": 1, "vspace": 1, "hspace": 1,
    "rule": 2,
    # 字号/字体切换：docx 侧由 Word 样式决定，这些命令只留残留参数。
    # `\zihao{5}` 若不删，紧跟其后的 `\endgroup` 会让 pandoc 报
    # "unexpected end of input"（实测踩过）。\begingroup/\endgroup 是分组
    # 分隔符，本身无内容，删掉即可，组内正文保留。
    "zihao": 1, "heiti": 0, "songti": 0, "kaishu": 0, "fangsong": 0,
    "noindent": 0, "ziju": 1, "CJKfamily": 1, "selectfont": 0,
    "centering": 0, "small": 0, "footnotesize": 0, "large": 0, "Large": 0,
    "normalsize": 0, "bfseries": 0, "itshape": 0,
    "begingroup": 0, "endgroup": 0,
}

# 直接删掉整行的命令。
# 注意结尾不能用 \b：{document} 以 "}" 收尾，后面紧跟行尾时不构成单词边界，
# 会导致 \begin{document} 漏删（实测踩过）。
DROP_LINE = re.compile(
    r"^\s*\\(begin\{document\}|end\{document\}|maketitle|tableofcontents|"
    r"frontmatterpagenumbering|mainmatterpagenumbering|phantomsection|"
    r"thispagestyle|pagestyle|clearpage|newpage|frenchspacing|raggedright|"
    r"label|tight)(?![a-zA-Z])"
)

INPUT = re.compile(r"^\s*\\input\{([^}]+)\}")

# \newlabel{key}{{编号}{页码}{标题}...} —— 取第一组里的编号
NEWLABEL = re.compile(r"\\newlabel\{([^}]+)\}\{\{([^{}]*)\}")


def load_labels(aux_path: Path) -> dict[str, str]:
    """从 LaTeX 的 .aux 读 \newlabel 的编号。

    pandoc 遇到 \\ref{...} 会**静默丢弃**，正文就只剩「表 」后面空空如也。
    转 docx 前用编译产物 aux 里的真实编号把它替换成文本。
    """
    if not aux_path.exists():
        print(f"⚠ 找不到 {aux_path}，交叉引用将保留为 \\ref（docx 里会丢编号）",
              file=sys.stderr)
        return {}
    labels: dict[str, str] = {}
    for line in aux_path.read_text(encoding="utf-8", errors="replace").splitlines():
        m = NEWLABEL.search(line)
        if m:
            key, num = m.group(1), m.group(2)
            if not key.endswith("@cref"):
                labels[key] = num
    return labels


def replace_refs(text: str, labels: dict[str, str]) -> tuple[str, int, list[str]]:
    """把 \\ref/\\cref/\\Cref 换成分辨率内的编号。

    返回 (文本, 替换的引用处数, 未能解析的 key 列表)。

    两种情况要分开：
      - `表~\\ref{tab:x}`：正文已经写了「表」，只需把 \\ref 换成编号。
      - `\\cref{tab:x}`：cleveref 自己加「表」前缀，需按 key 前缀判断类型。
    """
    unresolved: list[str] = []
    count = 0

    TYPE_BY_PREFIX = {
        "tab:": "表", "fig:": "图", "sec:": "节", "chap:": "章",
        "eq:": "式", "alg:": "算法",
    }

    def lookup(key: str) -> str | None:
        if key in labels:
            return labels[key]
        unresolved.append(key)
        return None

    # ① \cref / \Cref：按 key 前缀补「图/表」
    def sub_cref(m: re.Match) -> str:
        nonlocal count
        keys = [k.strip() for k in m.group(1).split(",")]
        out = []
        for k in keys:
            num = lookup(k)
            if num is None:
                out.append("??")
                continue
            prefix = next((v for p, v in TYPE_BY_PREFIX.items() if k.startswith(p)), "")
            out.append(f"{prefix}~{num}" if prefix else num)
        count += 1
        return "、".join(out)

    text = re.sub(r"\\[cC]ref\{([^}]+)\}", sub_cref, text)

    # ② 裸 \ref：正文自己写了「表/图」，只换编号
    def sub_ref(m: re.Match) -> str:
        nonlocal count
        keys = [k.strip() for k in m.group(1).split(",")]
        out = []
        for k in keys:
            num = lookup(k)
            out.append(num if num is not None else "??")
        count += 1
        return "、".join(out)

    text = re.sub(r"\\ref\{([^}]+)\}", sub_ref, text)
    return text, count, unresolved


def strip_command(text: str, cmd: str, nargs: int = 1) -> str:
    """删掉 \\cmd 及其 nargs 个配平的 {...} 参数，支持跨行和可选 [...] 参数。"""
    out = []
    i = 0
    pat = re.compile(r"\\" + re.escape(cmd) + r"\*?(?![a-zA-Z])\s*")

    def skip_group(s, j, open_ch, close_ch):
        """从 s[j] 起跳过一组配平的括号，返回结束位置。"""
        depth = 0
        while j < len(s):
            if s[j] == open_ch:
                depth += 1
            elif s[j] == close_ch:
                depth -= 1
                if depth == 0:
                    return j + 1
            j += 1
        return j

    while True:
        m = pat.search(text, i)
        if not m:
            out.append(text[i:])
            break
        out.append(text[i:m.start()])
        j = m.end()
        # 可选参数 [..]（\documentclass[UTF8]{...} 这种）
        while j < len(text) and text[j] == "[":
            j = skip_group(text, j, "[", "]")
            while j < len(text) and text[j] in " \t":
                j += 1
        # 必选参数
        k = 0
        while k < nargs and j < len(text) and text[j] == "{":
            j = skip_group(text, j, "{", "}")
            k += 1
            while j < len(text) and text[j] in " \t":
                j += 1
        # 吞掉行尾空白与换行
        if j < len(text) and text[j] == "\n":
            j += 1
        i = j
    return "".join(out)


def expand(path: Path, seen=None):
    if seen is None:
        seen = set()
    if path in seen:
        raise RuntimeError(f"循环 input：{path}")
    seen.add(path)

    if not path.exists():
        alt = path.with_suffix(".tex")
        if alt.exists():
            path = alt
        else:
            print(f"⚠ 找不到 {path}，跳过", file=sys.stderr)
            return ""

    text = path.read_text(encoding="utf-8")
    parts = []
    for line in text.splitlines():
        m = INPUT.match(line)
        if m:
            target = ROOT / m.group(1)
            if not target.suffix:
                target = target.with_suffix(".tex")
            parts.append(expand(target, seen))
            continue
        if DROP_LINE.match(line):
            continue
        parts.append(line + "\n")
    return "".join(parts)


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else "main.tex")
    dst = Path(sys.argv[2] if len(sys.argv) > 2 else "build/flat.tex")
    aux = Path(sys.argv[3]) if len(sys.argv) > 3 else (ROOT / "build/main.aux")
    if not src.is_absolute():
        src = ROOT / src
    if not dst.is_absolute():
        dst = ROOT / dst
    if not aux.is_absolute():
        aux = ROOT / aux
    dst.parent.mkdir(parents=True, exist_ok=True)

    text = expand(src)
    for cmd, nargs in DROP_WITH_ARG.items():
        text = strip_command(text, cmd, nargs)

    # 先剥注释行：注释里的 \ref{fig:x} 之类示例不该被当成未解析引用
    text = re.sub(r"(?m)^\s*%[^\n]*\n", "", text)

    # ★ 交叉引用：pandoc 遇到 \ref{...} 会静默丢弃（正文只剩「表 」+ 空）。
    # 用 LaTeX 编译产出的 .aux 里的真实编号替换掉。
    labels = load_labels(aux)
    if labels:
        text, nrefs, unresolved = replace_refs(text, labels)
        print(f"交叉引用：替换 {nrefs} 处，未解析 {len(unresolved)} 个"
              + (f"（{sorted(set(unresolved))[:5]}）" if unresolved else ""))
        if unresolved:
            print("⚠ 有未解析引用，docx 里会显示 ??", file=sys.stderr)

    # 带尺寸的换行 \\[0.3cm] pandoc 会当语法错，改成普通换行；
    # 不带参数的 \\ 保留（tabular 里它是行分隔符，pandoc 认）
    text = re.sub(r"\\\\\[[^\]]*\]", r"\\\\", text)
    text = re.sub(r"(?m)^\s*%\s*-+.*\n", "", text)   # 分隔线注释

    # ★ 图：pandoc 会把 .pdf 原样塞进 docx（实测 word/media/rIdNN.pdf），
    # Word 不认这种内嵌 PDF，显示为空白/损坏。同目录有同名 .png 时改用 png。
    # 只改 flat.tex 里的引用，不动源 .tex（LaTeX 侧仍用矢量 PDF）。
    def _png_for_pdf(m):
        path = m.group(2)
        if path.lower().endswith(".pdf"):
            cand = (ROOT / path).with_suffix(".png")
            if cand.exists():
                return f"{m.group(1)}{path[:-4]}.png}}"
        return m.group(0)

    text = re.sub(r"(\\includegraphics(?:\[[^\]]*\])?\{)([^}]+)\}", _png_for_pdf, text)

    text = re.sub(r"(?m)^\s*%[^\n]*\n", "", text)  # 注释行（pandoc 会当空行）

    # ★ \resizebox{宽}{高}{内容}：pandoc **静默丢弃整块**（实测：内部表格
    # 完全不出现在 docx 里，也不报错）。docx 侧没有等比缩放的等价物，正确做法
    # 是剥掉包装、保留内容——Word 里表格本来就会按页面宽度自动排。
    # 2026-11-28 实测：表 4.1 与表 4.2 因此从 docx 中消失，靠质量门的
    # 「表格数下限」才发现。
    # 用配平扫描剥掉 \resizebox{A}{B}{ ... } 的外壳，保留第三个参数里的内容。
    def strip_resizebox(s: str) -> str:
        out = []
        i = 0
        pat = re.compile(r"\\resizebox\*?\s*")
        while True:
            m = pat.search(s, i)
            if not m:
                out.append(s[i:])
                break
            out.append(s[i:m.start()])
            j = m.end()
            # 跳过两个必选参数
            for _ in range(2):
                while j < len(s) and s[j] in " \t\n":
                    j += 1
                if j < len(s) and s[j] == "{":
                    depth = 0
                    while j < len(s):
                        if s[j] == "{":
                            depth += 1
                        elif s[j] == "}":
                            depth -= 1
                            if depth == 0:
                                j += 1
                                break
                        j += 1
            # 第三个参数 = 要保留的内容
            while j < len(s) and s[j] in " \t\n":
                j += 1
            if j < len(s) and s[j] == "{":
                depth = 0
                start = j + 1
                while j < len(s):
                    if s[j] == "{":
                        depth += 1
                    elif s[j] == "}":
                        depth -= 1
                        if depth == 0:
                            break
                    j += 1
                body = s[start:j]
                # 原作者常写成 `{%` ... `%}`（用 % 吃掉换行）。剥掉外壳之后
                # 这两个 % 会变成孤立的注释行，把 \begin{table} 与
                # \begin{tabular} 隔开，pandoc 就不再把它们认成一张表。
                body = re.sub(r"^\s*%\s*", "", body)
                body = re.sub(r"\s*%\s*$", "", body)
                out.append(body)
                i = j + 1
            else:
                i = j
        return "".join(out)

    text = strip_resizebox(text)

    # ★ \multicolumn{N}{@{}l}{...} 会让 pandoc **放弃整张表**（实测：
    # 换成 {l} 就正常）。这是 pandoc 的 LaTeX 表格解析缺陷，只影响 docx 导出，
    # 不影响 LaTeX 编译。docx 里有没有 @{} 的差别只是左对齐留白，可以接受。
    # 2026-11-28 实测：表 4.1（8 列，含 4 个分组行）因此整表消失。
    text = re.sub(r"(\\multicolumn\{\d+\})\{@\{\}([^{}]*)\}", r"\1{\2}", text)

    # 形如 `{一、在校期间发表的科研成果}` 的裸分组（\noindent{\heiti\zihao{4} …}
    # 被删掉外框后剩的）在 pandoc 里是空组，末尾那个会报 unexpected end of input。
    # 转成纯文本行。
    text = re.sub(r"(?m)^\s*\{([^{}\n]+)\}\s*$", r"\1", text)

    text = re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"

    dst.write_text(text, encoding="utf-8")
    print(f"展开完成：{dst}（{len(text.splitlines())} 行）")


if __name__ == "__main__":
    main()
