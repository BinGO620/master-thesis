#!/usr/bin/env python3
"""thesis_style.py — 毕业论文全部插图的统一风格（唯一真源）

字体、字号、配色、线宽、画布宽度、保存与自检都从这里取，任何一张图都不自己写
rcParams。改风格只改这一个文件。

规则（与学校模板和正文一致）：
  · 西文 Times New Roman，中文宋体（SimSun），与正文的「中宋西 Times」一致
  · 图内字号：轴标签与图内标题 10.5 pt（五号，与题注同号）；刻度、图例、注释 9 pt
    （小五）；任何印出来的字不得小于 8 pt
  · 画布宽度固定 = 版心宽 15.56 cm，正文一律 width=\\textwidth 插入，缩放系数 1.0，
    图内写的字号就是印出来的字号
  · 配色按角色取，同一角色全文同色（见 COLORS）；不靠色相单独区分（配合线型/标记）

保存前调用 audit(fig)：字号下限、文字互相重叠、文字越出画布、线穿过文字，任一不过
即抛错不出图。

用法：
    import sys, pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
    from thesis_style import apply_style, save, audit, C, FS_LABEL, FS_SMALL
"""
from __future__ import annotations

import pathlib

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
from matplotlib.text import Text

# ------------------------------------------------------------------ 字体 ---
_FONT_DIRS = ["/home/cb/.fonts", "/usr/share/fonts/truetype/msttcorefonts"]
_FONT_FILES = ["Times New Roman.ttf", "Times New Roman Bold.ttf",
               "Times New Roman Italic.ttf", "Times New Roman Bold Italic.ttf",
               "simsun.ttc", "SimHei.ttf"]
_registered = False


def register_fonts() -> None:
    """把本机的 Times New Roman 与宋体注册进 matplotlib（只做一次）。"""
    global _registered
    if _registered:
        return
    for d in _FONT_DIRS:
        for name in _FONT_FILES:
            p = pathlib.Path(d) / name
            if p.exists():
                try:
                    fm.fontManager.addfont(str(p))
                except Exception:
                    pass
    _registered = True


# ------------------------------------------------------------------ 尺寸 ---
PT2CM = 2.54 / 72.0
TEXTWIDTH_PT = 441.02              # \textwidth（ujnthsis.sty：A4，左右 3 cm / 2.5 cm）
WIDTH_CM = round(TEXTWIDTH_PT * PT2CM, 2)   # 15.56 cm
WIDTH_IN = WIDTH_CM / 2.54
FS_LABEL = 10.5                    # 五号：轴标签、图内标题、面板标题
FS_SMALL = 9.0                     # 小五：刻度、图例、文字注释
FS_MIN = 8.0                       # 印出字号下限

# ------------------------------------------------------------------ 配色 ---
# 角色色：全文一致。色盲安全（Okabe-Ito 主体）。
C = {
    "ink": "#222222",
    "edge": "#4D4D4D",
    "grid": "#D9D9D9",
    "muted": "#8C8C8C",
    "blue": "#0072B2",        # 本文方法 / 修正臂 / 主色
    "sky": "#56B4E9",
    "orange": "#E69F00",
    "vermillion": "#D55E00",  # 未修正臂 / 全关 / 警示
    "green": "#009E73",
    "purple": "#CC79A7",
    "grey": "#9A9A9A",        # 自建臂 / 基线
    # 浅色填充（示意图方框、箱线图）
    "blue_bg": "#D6E6F2",
    "orange_bg": "#FBE8CC",
    "vermillion_bg": "#F9D9CC",
    "green_bg": "#D4EDE4",
    "purple_bg": "#F2DCE9",
    "grey_bg": "#ECECEC",
}

# 第 5 章三臂固定色（与正文一致）
ARM = {"BE": C["grey"], "corr": C["blue"], "uncorr": C["vermillion"]}
ARM_BG = {"BE": C["grey_bg"], "corr": C["blue_bg"], "uncorr": C["vermillion_bg"]}

# 七条 BONN 序列的定性色 + 标记形状（率失真曲线用；色相不单独编码）
SEQ_STYLE = {
    "balloon": ("blue", "o"),
    "balloon2": ("sky", "s"),
    "crowd": ("vermillion", "^"),
    "crowd2": ("orange", "v"),
    "crowd3": ("purple", "D"),
    "person_tracking": ("green", "p"),
    "person_tracking2": ("ink", "*"),
}

# 第 1 章三层（观测 / 地图 / 状态）的研究内容色
LAYER = {
    "obs": ("blue", "blue_bg"),
    "map": ("green", "green_bg"),
    "state": ("orange", "orange_bg"),
}


def apply_style() -> None:
    """全局 rcParams：论文风格。每张图脚本开头调一次。"""
    register_fonts()
    plt.rcParams.update({
        "font.family": ["Times New Roman", "SimSun"],
        "mathtext.fontset": "stix",
        "axes.unicode_minus": False,
        "pdf.fonttype": 42,          # TrueType 嵌入，pdftotext 可读
        "ps.fonttype": 42,
        "font.size": FS_SMALL,
        "axes.labelsize": FS_LABEL,
        "axes.titlesize": FS_LABEL,
        "xtick.labelsize": FS_SMALL,
        "ytick.labelsize": FS_SMALL,
        "legend.fontsize": FS_SMALL,
        "axes.linewidth": 0.6,
        "axes.edgecolor": C["ink"],
        "axes.labelcolor": C["ink"],
        "xtick.color": C["ink"],
        "ytick.color": C["ink"],
        "xtick.major.width": 0.6,
        "ytick.major.width": 0.6,
        "xtick.minor.width": 0.4,
        "ytick.minor.width": 0.4,
        "xtick.major.size": 3.0,
        "ytick.major.size": 3.0,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "grid.color": C["grid"],
        "grid.linewidth": 0.4,
        "grid.linestyle": ":",
        "lines.linewidth": 1.1,
        "lines.markersize": 4.0,
        "patch.linewidth": 0.6,
        "legend.frameon": False,
        "legend.handlelength": 1.6,
        "legend.handletextpad": 0.5,
        "legend.columnspacing": 1.0,
        "legend.borderaxespad": 0.3,
        "figure.facecolor": "white",
        "savefig.facecolor": "white",
        "savefig.bbox": None,        # 不加 tight bbox：画布即成品尺寸，缩放=1
        "figure.dpi": 100,
    })


# ------------------------------------------------------------------ 画布 ---
def new_fig(height_cm: float, nrows: int = 1, ncols: int = 1, **kw):
    """按版心宽建图：figsize=(15.56cm, height_cm)。"""
    return plt.subplots(nrows, ncols, figsize=(WIDTH_IN, height_cm / 2.54), **kw)


def canvas_fig(height_cm: float, xlim=(0, 100), ylim=(0, 100)):
    """示意用全幅画布：坐标轴铺满整张图（无默认留白），数据单位自定。"""
    fig = plt.figure(figsize=(WIDTH_IN, height_cm / 2.54))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.axis("off")
    return fig, ax


def panel_label(ax, s: str, x: float = 0.0, y: float = 1.02, ha: str = "left"):
    """分图标题 (a) …：左上角，与轴标签同号（五号）。"""
    return ax.text(x, y, s, transform=ax.transAxes, ha=ha, va="bottom",
                   fontsize=FS_LABEL, color=C["ink"])


def tidy(ax, grid_axis: str = "y"):
    """统一的坐标轴收尾：浅灰点线网格在数据下方、轴脊只留左下。"""
    if grid_axis:
        ax.grid(axis=grid_axis, ls=":", lw=0.4, color=C["grid"], alpha=1.0)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    return ax


# ------------------------------------------------------------------ 保存 ---
FIGDIR = pathlib.Path(__file__).resolve().parents[1] / "figures"


def save(fig, stem: str, outdir: pathlib.Path | None = None, audit_first: bool = True) -> pathlib.Path:
    """先审计再存 PDF（只存 PDF，PNG 是中间预览件不入库）。"""
    if audit_first:
        audit(fig, stem)
    out = pathlib.Path(outdir) if outdir is not None else FIGDIR
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"{stem}.pdf"
    fig.savefig(p)                 # 不传 bbox_inches：保持画布尺寸
    plt.close(fig)
    print(f"saved {p}")
    return p


# ------------------------------------------------------------------ 审计 ---
def _artist_texts(fig):
    out = []
    for ax in fig.axes:
        for t in ax.texts:
            out.append(t)
        if not ax.axison:
            continue
        out += [ax.xaxis.label, ax.yaxis.label, ax.title]
        # 只取落在当前轴范围内的刻度标签（对数轴会为范围外的刻度也生成对象）
        for axis, getlim, kind in ((ax.xaxis, ax.get_xlim, "xtick"),
                                   (ax.yaxis, ax.get_ylim, "ytick")):
            lo, hi = sorted(getlim())
            for tick in axis.get_major_ticks():
                loc = tick.get_loc()
                if lo - 1e-9 <= loc <= hi + 1e-9:
                    for t in (tick.label1, tick.label2):
                        if t.get_visible() and t.get_text().strip():
                            t._ts_kind = kind
                            out.append(t)
        leg = ax.get_legend()
        if leg is not None:
            out += list(leg.get_texts())
            if leg.get_title().get_text():
                out.append(leg.get_title())
    out += list(fig.texts)
    res = []
    seen = set()
    for t in out:
        if id(t) in seen:
            continue
        seen.add(id(t))
        if t.get_visible() and t.get_text().strip():
            res.append(t)
    return res


def _renderer(fig):
    fig.canvas.draw()
    return fig.canvas.get_renderer()


def _arrow_paths(fig):
    """收集所有线段与箭头的显示坐标路径（用于「线不压字」检查）。"""
    from matplotlib.patches import FancyArrowPatch
    paths = []
    for ax in fig.axes:
        for ln in ax.lines:
            if not ln.get_visible():
                continue
            xy = ln.get_transform().transform(ln.get_xydata())
            paths.append((ln, xy))
        for p in ax.patches:
            if isinstance(p, FancyArrowPatch) and p.get_visible():
                path = p.get_path()
                codes = path.codes
                verts = path.vertices
                if codes is not None:
                    keep = (codes != path.STOP) & (codes != path.CLOSEPOLY)
                    verts = verts[keep]
                if len(verts) < 2:
                    continue
                paths.append((p, p.get_transform().transform(verts)))
    return paths


def audit(fig, name: str = "", min_pt: float = FS_MIN, pad_pt: float = 0.6,
          check_lines: bool = True) -> None:
    """保存前自检：字号下限、文字不得互压、不得越界、线不得穿过文字。"""
    r = _renderer(fig)
    W, H = fig.get_size_inches() * fig.dpi
    texts = _artist_texts(fig)
    boxes = []
    errs = []

    for t in texts:
        bb = t.get_window_extent(r)
        boxes.append((t, bb))
        if t.get_fontsize() < min_pt - 1e-6:
            errs.append(f"字号 {t.get_fontsize():.1f}pt < {min_pt}: {t.get_text()!r}")
        if bb.x0 < -0.5 or bb.y0 < -0.5 or bb.x1 > W + 0.5 or bb.y1 > H + 0.5:
            errs.append(f"文字越界: {t.get_text()!r} bbox=({bb.x0:.0f},{bb.y0:.0f})-({bb.x1:.0f},{bb.y1:.0f}) "
                        f"canvas=({W:.0f}x{H:.0f})")

    # 文字互压（同一标注的相邻行算一个整体，已按 artist 取整块 bbox）
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            ti, tj = boxes[i][0], boxes[j][0]
            # 旋转的刻度标签：外接矩形天然互相重叠但字形不重叠，交给画布边界检查
            if getattr(ti, "_ts_kind", "").endswith("tick") and ti.get_rotation() % 360 != 0:
                continue
            if getattr(tj, "_ts_kind", "").endswith("tick") and tj.get_rotation() % 360 != 0:
                continue
            a, b = boxes[i][1], boxes[j][1]
            ox = min(a.x1, b.x1) - max(a.x0, b.x0)
            oy = min(a.y1, b.y1) - max(a.y0, b.y0)
            if ox > pad_pt and oy > pad_pt:
                errs.append(f"文字重叠 {ox:.1f}x{oy:.1f}pt: {ti.get_text()!r} <-> {tj.get_text()!r}")

    # 线穿过文字：把线按 0.5pt 步长采样，看点是否落在文字框内
    if check_lines:
        import numpy as np
        for art, xy in _arrow_paths(fig):
            pts = np.asarray(xy, dtype=float)
            if pts.ndim != 2 or pts.shape[0] < 2:
                continue
            if hasattr(art, "get_linestyle") and art.get_linestyle() in ("None", "", "none"):
                continue
            # 采样各段
            segs = [pts]
            samples = []
            for k in range(len(pts) - 1):
                p0, p1 = pts[k], pts[k + 1]
                n = max(2, int(np.hypot(*(p1 - p0)) / 0.8))
                t = np.linspace(0, 1, n)[:, None]
                samples.append(p0 + (p1 - p0) * t)
            if not samples:
                continue
            sp = np.vstack(samples)
            for t, bb in boxes:
                # 刻度标签由 matplotlib 自动摆放（域外检查已覆盖），不参与压线检查
                if getattr(t, "_ts_kind", "").endswith("tick"):
                    continue
                # 文字框内缩 1pt（线从字边过不算压字，压进字里才算）
                if (sp[:, 0] > bb.x0 + 1.0).any() and (sp[:, 0] < bb.x1 - 1.0).any() \
                        and (sp[:, 1] > bb.y0 + 1.0).any() and (sp[:, 1] < bb.y1 - 1.0).any():
                    inside = ((sp[:, 0] > bb.x0 + 1.0) & (sp[:, 0] < bb.x1 - 1.0)
                              & (sp[:, 1] > bb.y0 + 1.0) & (sp[:, 1] < bb.y1 - 1.0))
                    if inside.any():
                        errs.append(f"线穿过文字: {t.get_text()!r}")
                        break

    if errs:
        print(f"[audit] {name}: FAIL ({len(errs)})")
        for e in dict.fromkeys(errs):
            print("   !", e)
        raise SystemExit(f"audit failed: {name}")
    print(f"[audit] {name}: PASS  ({len(texts)} labels, min {min(t.get_fontsize() for t in texts):.1f}pt)")
