#!/usr/bin/env python3
"""三份 bib 合并去重（毕业论文 refs/references.bib）。

规则（THESIS_PLAN 第 3 步 + 本轮 Crossref 实测复核）：
- key 冲突时**不搞"整份优先"**——实测 paper3 与 thesis 各有对错：
  maskrcnn 页码 thesis 对、stopthepop 出处 paper3 对。
- 冲突条目做**字段级合并**：以判定为权威的那份为主，补齐它缺的字段
  （尤其 thesis/paper2 的 `annote` = 核实备注，是 provenance，不能丢）。
- 判定依据写进 ADJUDICATION 表，带 Crossref 核实日期。

用法：
    python3 merge_bibs.py --check     # 只报告，不写文件
    python3 merge_bibs.py --write     # 写 03_main/refs/references.bib
"""
from __future__ import annotations

import argparse
import pathlib
import re
import sys

REPO = pathlib.Path("/data/master-thesis")
SRC = {
    "paper3": pathlib.Path("/home/cb/data/monogs-ours/papers/paper3/refs/refs.bib"),
    "paper2": pathlib.Path("/home/cb/data/monogs-ours/papers/paper2/template_cvm/cvmbib.bib"),
    "thesis": REPO / "03_main/refs/references.bib",
}
OUT = REPO / "03_main/refs/references.bib"

# key -> (权威份, 依据)。key 一律用**小写**登记（BibTeX 不区分大小写）。
# 核实日期 2026-11-28，Crossref DOI 逐个查询（见 commit message）。
ADJUDICATION: dict[str, tuple[str, str]] = {
    # ---- 内容有实质差异的 5 条 ----
    # Crossref 10.1109/iccv.2017.322: page 2980-2988 -> thesis 对
    "maskrcnn": ("thesis", "Crossref 10.1109/iccv.2017.322 p.2980-2988"),
    # Crossref 10.1145/3658187: ACM TOG 43(4):1-17, 2024 -> paper3 对
    "stopthepop": ("paper3", "Crossref 10.1145/3658187 TOG 43(4):1-17"),
    # paper3 有 doi+pages，thesis 无
    "robustsplat": ("paper3", "Crossref 10.1109/ICCV51701.2025.02518"),
    "tadgs": ("paper3", "Crossref 10.1007/978-3-032-37467-7_4"),
    "wildgsslam": ("paper3", "Crossref 10.1109/CVPR52734.2025.01070"),
    # ---- 大小写变体组里内容有差异的 3 条（Crossref 核实页码/年份） ----
    # paper2 记 2026 + p.2434-2444；thesis 记 2025 无页码。
    # Crossref 10.1109/wacv61042.2026.00240 = WACV 2026, p.2434-2444 -> paper2 对
    "dynagslam": ("paper2", "Crossref 10.1109/wacv61042.2026.00240 WACV2026 p.2434-2444"),
    # thesis 有 p.51577-51596；paper2 无页码。
    # Crossref 10.52202/079017-1633 = NeurIPS 37, p.51577-51596 -> thesis 对
    "dgslam": ("thesis", "Crossref 10.52202/079017-1633 NeurIPS37 p.51577-51596"),
    # thesis 有 p.7509-7516；paper2 无页码。
    # Crossref 10.1109/lra.2024.3427554 = RA-L 9(9):7509-7516 -> thesis 对
    "rodynslam": ("thesis", "Crossref 10.1109/lra.2024.3427554 RA-L 9(9):7509-7516"),
    # ---- 大小写变体组：paper3 版更规范（LaTeX 保护大小写 + doi 全） ----
    # 其余 coslam/dynaslam/kerbl3dgs/monogs/orbslam3/rogsslam/splatam 取 paper3
    "coslam": ("paper3", "paper3 版含 doi 风格一致（内容同）"),
    "dynaslam": ("paper3", "paper3 版标题带完整保护括号"),
    "kerbl3dgs": ("paper3", "三份内容同（doi 同），取 paper3"),
    "monogs": ("paper3", "paper3 版含 doi 10.1109/CVPR52733.2024.01708"),
    "orbslam3": ("paper3", "paper3 版含 doi 10.1109/TRO.2021.3075644"),
    "rogsslam": ("paper3", "三份内容同，取 paper3"),
    "splatam": ("paper3", "三份内容同（doi 同），取 paper3"),
}

# 纯字段顺序/大小写差异，取 paper3（与上表同风格）
PREFER = {"evo": "paper3", "umeyama": "paper3"}

# 合并后补的字段：三份源都没有 urldate，bst 会对这两条报 "empty urldate"。
# 补的是本次引用的访问日期（2026-11-28），不是编造的数据。
FILL_AFTER: dict[str, dict[str, str]] = {
    "evo": {"urldate": "{2026-11-28}"},
    "dgsslam": {"urldate": "{2026-11-28}"},
}


def parse(path: pathlib.Path) -> dict[str, str]:
    s = path.read_text(encoding="utf-8", errors="replace")
    out: dict[str, str] = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", s):
        brace = s.rfind("{", m.start(), m.end())
        depth, j = 0, brace
        while j < len(s):
            c = s[j]
            if c == "{":
                depth += 1
            elif c == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        out[m.group(2)] = s[m.start(): j + 1]
    return out


def entry_type(body: str) -> str:
    return re.match(r"@(\w+)", body).group(1).lower()


def parse_fields(body: str) -> tuple[str, list[tuple[str, str]]]:
    """返回 (entry_type_key_line, [(field, value), ...])，保留原顺序。"""
    head = re.match(r"@\w+\s*\{[^,]*,\s*", body).group(0)
    rest = body[len(head):].rstrip()
    rest = rest[: rest.rfind("}")].rstrip().rstrip(",").rstrip()
    fields: list[tuple[str, str]] = []
    i = 0
    while i < len(rest):
        m = re.compile(r"\s*([\w\-]+)\s*=\s*").match(rest, i)
        if not m:
            break
        name = m.group(1)
        j = m.end()
        if j < len(rest) and rest[j] == "{":
            depth = 0
            while j < len(rest):
                if rest[j] == "{":
                    depth += 1
                elif rest[j] == "}":
                    depth -= 1
                    if depth == 0:
                        break
                j += 1
            j += 1
        else:
            k = rest.find(",", j)
            j = len(rest) if k < 0 else k
        fields.append((name, rest[m.end(): j].strip()))
        k = rest.find(",", j)
        if k < 0:
            break
        i = k + 1
    return head, fields


def rebuild(head: str, fields: list[tuple[str, str]]) -> str:
    lines = [head.rstrip()]
    for i, (name, val) in enumerate(fields):
        sep = "," if i < len(fields) - 1 else ""
        lines.append(f"  {name:<10} = {val}{sep}")
    lines.append("}")
    return "\n".join(lines)


def merge_fields(auth: str, other: str) -> tuple[str, list[str]]:
    """以 auth 为主，用 other 补 auth 缺的字段。返回 (新条目, 补齐的字段名)。

    只补「同 entry type 下合法」的字段：@article 不吃 booktitle，
    @inproceedings 不吃 journal/volume/number。否则会产出类型矛盾的条目
    （实测 stopthepop 是 @article TOG，从 thesis 的 @inproceedings 版
     补进 booktitle 就成了四不像）。
    """
    h1, f1 = parse_fields(auth)
    h2, f2 = parse_fields(other)
    et = entry_type(auth)
    if entry_type(other) != et:
        # 场合不同（期刊 vs 会议）→ 只补类型无关的元字段
        allowed = {"annote", "note", "doi", "url"}
    else:
        allowed = None
    have = {n.lower() for n, _ in f1}
    added = []
    for n, v in f2:
        ln = n.lower()
        if ln in have:
            continue
        if allowed is not None and ln not in allowed:
            continue
        f1.append((n, v))
        added.append(n)
    return rebuild(h1, f1), added


def main() -> int:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    args = ap.parse_args()

    dbs = {name: parse(p) for name, p in SRC.items()}
    for name, d in dbs.items():
        print(f"{name}: {len(d)} entries")

    # ★ BibTeX 的 key **不区分大小写**：`CoSLAM` 与 `coslam` 是同一个 key，
    # 两份同时出现会让 bibtex 报 "Repeated entry" 并静默丢弃后者。
    # 实测三份 bib 有 10 组这类变体（paper2 用 CamelCase、paper3 用全小写）。
    # 因此去重必须按 lower(key) 分组。
    groups: dict[str, list[tuple[str, str]]] = {}
    for name, d in dbs.items():
        for k in d:
            groups.setdefault(k.lower(), []).append((name, k))

    union_lower = sorted(groups)
    print(f"union (case-insensitive): {len(union_lower)} unique keys")

    merged: dict[str, str] = {}
    conflicts = []
    case_variants = []
    for lk in union_lower:
        members = groups[lk]
        names = [n for n, _ in members]
        if len(members) == 1:
            name, orig = members[0]
            merged[lk] = dbs[name][orig]
            continue
        # 同一份 bib 内出现两种大小写 ⇒ 异常
        if len(set(names)) != len(names):
            print(f"FATAL: {lk} 在同一份 bib 内重复", file=sys.stderr)
            return 2
        variants = sorted({orig for _, orig in members})
        if len(variants) > 1:
            case_variants.append((lk, variants, names))
        # 用首个出现的大小写作为权威 key 名
        if lk in ADJUDICATION:
            auth, why = ADJUDICATION[lk]
            # 判定表按小写登记，源 bib 里可能是 CamelCase ⇒ 大小写不敏感查找
            src_orig = next((orig for nm, orig in members
                             if nm == auth and orig.lower() == lk), None)
            if src_orig is None:
                print(f"FATAL: {lk} 判定源 {auth} 缺失（有: {members}）", file=sys.stderr)
                return 2
            base = dbs[auth][src_orig]
            added: list[str] = []
            for other, orig in members:
                if other == auth:
                    continue
                base, a = merge_fields(base, dbs[other][orig])
                added += a
            merged[lk] = base
            conflicts.append((src_orig, names, auth, why, added))
            continue
        if lk in PREFER or any(v in PREFER for v in variants):
            src = PREFER.get(lk) or next(PREFER[v] for v in variants if v in PREFER)
            orig_here = next(o for n, o in members if n == src)
            base = dbs[src][orig_here]
            added = []
            for other, orig in members:
                if other == src:
                    continue
                base, a = merge_fields(base, dbs[other][orig])
                added += a
            merged[lk] = base
            conflicts.append((orig_here, names, src, "字段顺序/大小写差异", added))
            continue
        # 未登记：取第一份
        name, orig = members[0]
        merged[lk] = dbs[name][orig]
        conflicts.append((orig, names, name, "内容相同", []))

    # 补 urldate（源里都没有）
    for lk, extra in FILL_AFTER.items():
        if lk not in merged:
            print(f"FATAL: FILL_AFTER 的 {lk} 不在合并结果里", file=sys.stderr)
            return 2
        h, f = parse_fields(merged[lk])
        have = {n.lower() for n, _ in f}
        for n, v in extra.items():
            if n.lower() not in have:
                f.append((n, v))
        merged[lk] = rebuild(h, f)

    bad_types = {k: entry_type(v) for k, v in merged.items()
                 if entry_type(v) not in
                 {"article", "inproceedings", "misc", "book", "incollection",
                  "techreport", "phdthesis", "mastersthesis", "unpublished"}}
    if bad_types:
        print(f"FATAL: 未知 entry type: {bad_types}", file=sys.stderr)
        return 2

    print(f"\nconflicts: {len(conflicts)}")
    for k, holder, src, why, added in conflicts:
        extra = f" +补{added}" if added else ""
        print(f"   {k:20} {','.join(holder):18} -> {src:8} {why}{extra}")

    print(f"\nmerged total: {len(merged)}")

    if args.check:
        return 0

    header = """% 毕业论文参考文献库 = 三篇论文 bib 合并去重
%
% 源（原始三份留档 02_resources/refs_pool/）：
%   paper3  = monogs-ours/papers/paper3/refs/refs.bib          (30)
%   paper2  = monogs-ours/papers/paper2/template_cvm/cvmbib.bib (31)
%   thesis  = 本仓合并前的 references.bib                       (63)
%
% 合并规则：按 **key 的小写形式**去重（BibTeX 的 key 不区分大小写，
% `CoSLAM` 与 `coslam` 是同一个 key；三份 bib 实测有 10 组这类变体）。
% 并集 88 条。冲突条目不搞「整份优先」——实测两份各有对错，逐条按
% Crossref 核实判定（2026-11-28）：
%   maskrcnn    -> thesis  (10.1109/iccv.2017.322, p.2980-2988)
%                              paper3 的 2961-2969 是错的
%   stopthepop  -> paper3  (10.1145/3658187, ACM TOG 43(4):1-17)
%                              thesis 记成 CVPR 是错的
%   robustsplat -> paper3  (10.1109/ICCV51701.2025.02518, 有 doi+pages)
%   tadgs       -> paper3  (10.1007/978-3-032-37467-7_4, 有 doi+pages)
%   wildgsslam  -> paper3  (10.1109/CVPR52734.2025.01070, 有 doi)
% 其余冲突内容逐字段相同（含 evo/umeyama 仅字段序差异）。
%
% 冲突条目做字段级合并：以判定份为主，补齐它缺的字段。`annote` 是
% 核实备注（bst 不渲染），保留作 provenance，勿删。跨 entry type 的
% 合并只补类型无关字段（annote/note/doi/url），不串 booktitle。
%
% 样式：GB/T 7714-2015 顺序编码制，由 refs/gbt7714-numeric.bst 渲染，
% 引注格式由 refs/gbt7714.sty（natbib）接管。生成器 = tools/merge_bibs.py。

"""
    body = "\n\n".join(merged[lk].strip() for lk in union_lower)
    text = header + body + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT} ({len(text)} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
