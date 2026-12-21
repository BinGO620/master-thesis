#!/usr/bin/env python
"""build_mpv.py -- MMM 2027 Multimedia Presentation Video (Paper 826, RoGS-SLAM).

Modes
-----
  --mode silent   build out/preview_silent.mp4 with the target timings, no audio
  --mode final    require audio/seg01..seg08.*; build out/826_MPV.mp4 (H.264+AAC)
  --stills t1,t2  render single frames at those times (seconds) to review/stills/

The script owns the narration cues, the animated storyboard (PIL, 1920x1080@30),
the subtitle timing (proportional to words inside each segment), the audio trim /
loudness normalisation and the ffmpeg encode.  Real motion material is used where
it exists: the BONN balloon RGB frames, their RAFT flow field and the dynamic
masks; the charts are redrawn from the paper's own numbers so that bars can grow
and numbers can count.  The paper figures (fig1, fig2, fig3 PNG exports) are read
only from ../../figure_src.

Run:
  /data/conda_envs/monogs-ours/bin/python build_mpv.py --mode silent
  /data/conda_envs/monogs-ours/bin/python build_mpv.py --mode final
  /data/conda_envs/monogs-ours/bin/python build_mpv.py --write-narration
  /data/conda_envs/monogs-ours/bin/python build_mpv.py --stills 2,8,15
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import wave
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PAPER = ROOT.parent
FIG_SRC = PAPER / "figure_src"
FACT_JSON = PAPER / "deliverable" / "evidence" / "wpa_factorial_readout.json"
BONN = Path("/home/cb/data/Datasets/Bonn/rgbd_bonn_balloon")
AUDIO_DIR = ROOT / "audio"
ASSETS = ROOT / "assets"
OUT = ROOT / "out"
REVIEW = ROOT / "review"

W, H = 1920, 1080
FPS = 30
SR = 48000
XF = 0.35          # cross-fade between segments (s)

FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

# palette from the paper's figures (figure_src/scripts/_figstyle_v3.py)
INK = "#262626"
GREY = "#6B6B6B"
LIGHT_GREY = "#9A9A9A"
RULE = "#BFBFBF"
PANEL = "#F7F7F7"
BLUE = "#1F5C99"        # combined / ours
LBLUE = "#5B92C8"       # mask-free
ORANGE = "#D9822B"      # naive counterpart / necessary
BAD = "#C46A3B"         # worse / negative
VANILLA = "#8C8C8C"
PALE_BLUE = "#EAF2FA"
PALE_ORANGE = "#FCF3EA"
WHITE = "#FFFFFF"

# bar colours used by the paper's fig4 (figure_src/scripts/make_fig4_component_necessity_v5.py)
FIG4_COLS = ["#1F5C99", "#E69F00", "#4DA198", "#A0529A"]

FIGS = {
    "fig1": "fig1_pipeline_v7.png",
    "fig2": "fig2_reliability_v6.png",
    "fig3": "fig3_map_comparison_v6.png",
}

# --------------------------------------------------------------------------
# narration: 8 segments, each a list of subtitle cues.
# Do not change numbers here without re-checking the camera-ready body.tex.
# --------------------------------------------------------------------------
SEGMENTS = [
    dict(id=1, target=13, cues=[
        "A moving object leaves residuals that a rigid estimator explains by moving the camera.",
        "Unmodified, our 3D Gaussian Splatting SLAM backbone drifts to 39 to 147 centimetres on dynamic scenes — about 1.5 on static ones.",
    ]),
    dict(id=2, target=15, cues=[
        "The usual answer: detect and discard. A class-conditioned network labels movers, and the estimator discards them.",
        "We instead trust pixels by consistency: observed flow against the flow a rigid scene would produce.",
        "Down-weighting, not removing.",
    ]),
    dict(id=3, target=15, cues=[
        "RoGS-SLAM adds four components: uniform keyframe coverage, robust Huber reweighting, a lineage lifecycle, and the reliability signal.",
        "The two cues give a static confidence s and a frame-adaptive Cauchy weight, floored at 0.10: attenuated, never removed.",
    ]),
    dict(id=4, target=15, cues=[
        "On the crowd scenes the combined configuration reaches 2.2 to 2.3 centimetres, where the backbone drifts to 86 to 147, at 4.0 gigabytes.",
        "Its mask-free core needs no category label — on balloon, 12.1 centimetres against 3.1 with the mask.",
    ]),
    dict(id=5, target=13, cues=[
        "A pre-registered factorial — 8 cells, 5 sequences, 3 seeds, 120 runs — finds that component necessity is regime-dependent.",
        "No sequence supports all three, so the full bundle is nowhere strictly necessary.",
    ]),
    dict(id=6, target=16, cues=[
        "Given the same frozen flow, a naive p90 threshold beats the baseline on only 2 of 4 sequences, and is worse on pt2: 51.07 against 45.37.",
        "Our mechanism improves on all four, and beats the counterpart on all four.",
    ]),
    dict(id=7, target=17, cues=[
        "One intervention: a hard tracking mask held for 100 iterations instead of 10.",
        "It makes the per-frame penalty worse by 0.0806 centimetres per frame, yet full-trajectory ATE better by 1.42 centimetres.",
        "A pose claim must name its endpoint.",
    ]),
    dict(id=8, target=17, cues=[
        "A per-frame observable marks where the mask-free arm stops being sufficient.",
        "On static scenes combined is worse than the backbone: 3.82 against 0.368 centimetres.",
        "We claim no state-of-the-art accuracy.",
        "Code is at github dot com slash BinGO620 slash RoGS-SLAM.",
    ]),
]

# --------------------------------------------------------------------------
# data copied verbatim from the paper's figure scripts (transcription-checked
# there by asserts and audits); do not edit without re-checking the source.
# --------------------------------------------------------------------------
# figure_src/scripts/make_fig4_component_necessity_v5.py: conditional ATE RMSE
# (cm, mean / sd over 3 seeds) for cells {K1R1L1, K0R1L1, K1R0L1, K1R1L0};
# redrawn from deliverable/evidence/wpa_factorial_readout.json at run time.
FACT_SEQS = ["mv_no_box", "mv_no_box2", "pt2", "balloon", "pt1"]
FACT_TAGS = ["object-only", "object-only", "person", "mixed-mover", "person, hard"]
FACT_CELLS = ["K1R1L1", "K0R1L1", "K1R0L1", "K1R1L0"]
FACT_ARMS = ["full (K·R·L)", "w/o K", "w/o R", "w/o L"]

# figure_src/scripts/make_fig5_controlled_comparison_v6.py: per-seed ATE RMSE
# (cm), 36 runs (3 arms x 4 sequences x 3 seeds).  WPB-CONFIRM campaign.
SEED_ATE = {
    "pt1|vanilla": [76.92, 55.63, 57.10],
    "pt1|flowmask": [62.11, 39.76, 52.36],
    "pt1|MRCS": [41.54, 37.49, 36.51],
    "pt2|vanilla": [45.15, 43.45, 47.50],
    "pt2|flowmask": [61.84, 39.67, 51.69],
    "pt2|MRCS": [9.40, 8.78, 9.09],
    "mv_no_box2|vanilla": [6.88, 5.88, 34.16],
    "mv_no_box2|flowmask": [6.61, 5.74, 6.35],
    "mv_no_box2|MRCS": [4.90, 4.71, 5.29],
    "balloon2|vanilla": [23.39, 24.40, 24.50],
    "balloon2|flowmask": [31.10, 11.37, 27.44],
    "balloon2|MRCS": [14.23, 10.92, 10.54],
}
F5_SEQS = ["pt1", "pt2", "mv_no_box2", "balloon2"]
F5_ARMS = [("vanilla", "vanilla", VANILLA),
           ("flowmask", "naive p90", ORANGE),
           ("MRCS", "ours", BLUE)]

# figure_src/scripts/make_fig6_pose_endpoints_v5.py: one intervention, three
# endpoints (shift, +/-1 re-run noise floor, floor multiple, display value).
ENDPOINTS = [
    ("per-frame penalty", "(cm/frame)", +0.0806, 0.0662, "1.22× floor", "+0.0806"),
    ("coherent amplitude", "(cm)", -0.0248, 0.0180, "1.38× floor", "−0.0248"),
    ("full-trajectory ATE", "(cm)", -1.4157, 0.3519, "4.0× floor", "−1.42"),
]

# figure_src/scripts/make_fig5_controlled_comparison_v6.py: boundary scatter
# (name, mask-free RPE cm/frame, mask necessity N, group), 18 + 5 held-out.
DEV = [
    ("f2_xyz", 0.222, 0.99, "redundant"), ("f3_office", 0.456, 1.02, "redundant"),
    ("f2_person", 0.498, 0.92, "redundant"), ("f1_desk", 0.847, 1.07, "redundant"),
    ("f3_st_xyz", 0.910, 0.57, "redundant"), ("mv_no_box", 1.210, 1.17, "redundant"),
    ("f3_st_rpy", 1.465, 1.02, "redundant"), ("mv_no_box2", 1.521, 1.09, "redundant"),
    ("pt2", 1.572, 0.89, "redundant"), ("f3_st_hf", 1.041, 1.21, "ambiguous"),
    ("f3_wk_xyz", 1.717, 8.76, "necessary"), ("balloon", 2.028, 3.96, "necessary"),
    ("f3_wk_rpy", 2.264, 3.41, "necessary"), ("f3_wk_hf", 2.327, 5.27, "necessary"),
    ("crowd", 2.643, 15.24, "necessary"), ("balloon2", 2.730, 1.92, "necessary"),
    ("pt1", 2.894, 2.73, "necessary"), ("crowd2", 2.980, 20.95, "necessary"),
]
HELD = [("obox2", 2.068, 1.62, "necessary"), ("synchronous", 2.424, 138.97, "necessary"),
        ("f2_desk_wp", 0.602, 0.94, "redundant"), ("f3_loh", 0.456, 1.09, "redundant"),
        ("obox", 2.117, 1.42, "in-band")]
TAU, BAND = 1.6445, (1.572, 1.717)


# --------------------------------------------------------------------------
# math / colour helpers
# --------------------------------------------------------------------------
def clamp01(x: float) -> float:
    return 0.0 if x < 0 else 1.0 if x > 1 else x


def ease_out(p: float) -> float:
    p = clamp01(p)
    return 1 - (1 - p) ** 3


def ease_in_out(p: float) -> float:
    p = clamp01(p)
    return p * p * (3 - 2 * p)


def prog(t: float, a: float, b: float) -> float:
    """Linear 0..1 progress of t through [a, b]."""
    if b <= a:
        return 1.0 if t >= b else 0.0
    return clamp01((t - a) / (b - a))


def window(t: float, t0: float, dur: float, fade: float = 0.15) -> float:
    """1 inside [t0, t0+dur] with `fade` s ramps on both ends."""
    return clamp01(min((t - t0) / fade, (t0 + dur - t) / fade, 1.0))


def rgb(c):
    if isinstance(c, tuple):
        return c[:3]
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def mix(c1: str, c2: str, p: float) -> str:
    """Blend c1 -> c2 by p (use mix(WHITE, col, p) to fade text in on white)."""
    a, b = rgb(c1), rgb(c2)
    p = clamp01(p)
    return "#%02x%02x%02x" % tuple(int(round(a[i] + (b[i] - a[i]) * p)) for i in range(3))


def slide_transition(a: Image.Image, b: Image.Image, p: float) -> Image.Image:
    """Push transition: b enters from the right, a exits to the left."""
    p = ease_in_out(clamp01(p))
    if p <= 0:
        return a
    if p >= 1:
        return b
    out = Image.new("RGB", (W, H))
    sx = int(round(p * W))
    if sx < W:
        out.paste(a.crop((sx, 0, W, H)), (0, 0))
    if sx > 0:
        out.paste(b.crop((0, 0, sx, H)), (W - sx, 0))
    # soft edge shadow between the two panels
    d = ImageDraw.Draw(out)
    d.line([(W - sx, 0), (W - sx, H)], fill="#D0D0D0", width=4)
    return out


def blob_transition(a: Image.Image, b: Image.Image, p: float) -> Image.Image:
    """Diagonal wipe: b sweeps in from the top-left corner over a."""
    p = ease_in_out(clamp01(p))
    if p <= 0:
        return a
    if p >= 1:
        return b
    out = a.copy()
    w = int(round(p * W))
    mask = Image.new("L", (W, H), 0)
    dm = ImageDraw.Draw(mask)
    # a slanted band: at the top it is ahead by a fixed slant
    slant = H
    xr = w + slant
    if xr >= W:
        dm.rectangle((0, 0, W, H), fill=255)
    else:
        dm.polygon([(0, 0), (xr, 0), (w, H), (0, H)], fill=255)
    out.paste(b, (0, 0), mask)
    return out


# --------------------------------------------------------------------------
# text engine + sprites
# --------------------------------------------------------------------------
@lru_cache(maxsize=None)
def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


@dataclass
class Run:
    text: str
    color: str = INK
    bold: bool = False
    size: int | None = None


def _words(runs, default_size):
    out = []
    for r in runs:
        sz = r.size or default_size
        for w in r.text.split():
            out.append((w, r.color, r.bold, sz))
    return out


def wrap_runs(runs, max_w: float, default_size: int):
    lines, cur, curw = [], [], 0.0
    for w, c, b, sz in _words(runs, default_size):
        f = font(sz, b)
        ww = f.getlength(w)
        sp = f.getlength(" ") if cur else 0.0
        if cur and curw + sp + ww > max_w:
            lines.append(cur)
            cur, curw = [(w, c, b, sz)], ww
        else:
            cur.append((w, c, b, sz))
            curw += sp + ww
    if cur:
        lines.append(cur)
    return lines


def draw_paragraph(d, x, y, max_w, runs, default_size=36, spacing=1.30,
                   align="left", max_lines=None):
    """Draw wrapped rich text; returns y after the last line."""
    lines = wrap_runs(runs, max_w, default_size)
    if max_lines:
        lines = lines[:max_lines]
    yy = y
    for ln in lines:
        sizes = [sz for *_, sz in ln]
        lh = int(max(sizes) * spacing)
        items, cw = [], 0.0
        for i, (w, c, b, sz) in enumerate(ln):
            f = font(sz, b)
            ww = f.getlength(w)
            sp = f.getlength(" ") if i else 0.0
            cw += sp + ww
            items.append((w, c, b, sz, f, sp, ww))
        cx = x
        if align == "center":
            cx = x + (max_w - cw) / 2
        for w, c, b, sz, f, sp, ww in items:
            cx += sp
            d.text((cx, yy + (lh - sz)), w, font=f, fill=c, anchor="la")
            cx += ww
        yy += lh
    return yy


def fit_size(text: str, max_w: float, start: int, bold=True, min_size=18) -> int:
    sz = start
    while sz > min_size and font(sz, bold).getlength(text) > max_w:
        sz -= 2
    return sz


@lru_cache(maxsize=None)
def load_fig(name: str) -> Image.Image:
    im = Image.open(FIG_SRC / FIGS[name]).convert("RGBA")
    bg = Image.new("RGB", im.size, WHITE)
    bg.paste(im, (0, 0), im)
    return bg


def fit(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    s = min(max_w / im.width, max_h / im.height)
    return im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)


def header(img: Image.Image, kicker: str, title: str, p: float = 1.0,
           title_size: int = 54, right: str | None = None, right_col: str | None = None):
    """Standard top band on a white canvas with a fade-in p in [0,1]."""
    d = ImageDraw.Draw(img)
    d.text((96, 52), kicker, font=font(26, True), fill=mix(WHITE, BLUE, p), anchor="la")
    d.text((W - 96, 58), right or "RoGS-SLAM  ·  MMM 2027", font=font(24),
           fill=mix(WHITE, right_col or GREY, p), anchor="ra")
    sz = fit_size(title, 1728, title_size, True, 32)
    d.text((96, 94), title, font=font(sz, True), fill=mix(WHITE, INK, p), anchor="la")
    d.line([(96, 174), (W - 96, 174)], fill=mix(WHITE, "#E2E2E2", p), width=2)


def card(d, box, fill=PANEL, outline=RULE, width=3, radius=26):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def chip(img: Image.Image, x, y, text, size=26, bold=True, fg=WHITE, bg=INK,
         bg_a=165, alpha=1.0, pad=20):
    """Translucent label chip pasted at (x, y).  Returns its width."""
    if alpha <= 0.01:
        return 0
    f = font(size, bold)
    tw = f.getlength(text)
    w, h = int(tw + 2 * pad), int(size * 1.7)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=12, fill=rgb(bg) + (int(bg_a * alpha),))
    d.text((pad, (h - size * 1.22) / 2), text, font=f, fill=rgb(fg) + (int(255 * alpha),))
    img.paste(ov, (int(x), int(y)), ov)
    return w


# --------------------------------------------------------------------------
# BONN balloon assets: RGB frames, dynamic masks, RAFT flow
# --------------------------------------------------------------------------
@lru_cache(maxsize=None)
def _balloon():
    rgbs = sorted((BONN / "rgb").glob("*.png"))
    mp = {}
    for line in (BONN / "associations.txt").read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        p = line.split()
        mp[Path(p[1]).stem] = Path(p[3]).stem      # rgb stem -> depth/mask/flow stem
    return rgbs, mp


def balloon_rgb(i: int) -> Image.Image:
    rgbs, _ = _balloon()
    return Image.open(rgbs[max(0, min(i, len(rgbs) - 1))]).convert("RGB")


@lru_cache(maxsize=None)
def balloon_mask(i: int) -> Image.Image | None:
    rgbs, mp = _balloon()
    stem = mp.get(rgbs[i].stem)
    if stem is None:
        return None
    p = BONN / "dynamic_mask" / (stem + ".png")
    return Image.open(p).convert("L") if p.exists() else None


@lru_cache(maxsize=None)
def balloon_flow(i: int):
    rgbs, mp = _balloon()
    stem = mp.get(rgbs[i].stem)
    if stem is None:
        return None
    p = BONN / "flow_raft" / (stem + ".npy")
    return np.load(p).astype(np.float32) if p.exists() else None


# ==========================================================================
# SCENES  (each takes segment-relative time t and SegTiming st)
# ==========================================================================
def _scene_title_a(t: float) -> Image.Image:
    """Full-bleed BONN balloon footage with an overlay chip and caption."""
    idx = 10 + int(t * 20)
    fr = balloon_rgb(idx).resize((1920, 1440), Image.LANCZOS)
    img = fr.crop((0, 180, 1920, 1260)).copy()
    a = ease_out(prog(t, 0.1, 0.6))
    chip(img, 60, 48, "MMM 2027  ·  MULTIMEDIA PRESENTATION VIDEO", 26, True,
         WHITE, (16, 16, 16), 150, a)
    b = ease_out(prog(t, 0.4, 1.0))
    if b > 0:
        txt = "BONN balloon  ·  a mover crosses a hand-held RGB-D scene"
        f = font(28)
        tw = f.getlength(txt)
        ov = Image.new("RGBA", (int(tw + 48), 56), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        d.rounded_rectangle((0, 0, ov.width - 1, ov.height - 1), radius=12,
                            fill=(16, 16, 16, int(140 * b)))
        d.text((24, 12), txt, font=f, fill=(255, 255, 255, int(255 * b)))
        img.paste(ov, (W - 60 - ov.width, 48), ov)
    return img


def _scene_title_b(t: float, tB: float, T: float) -> Image.Image:
    """Title layout that builds itself: text slides/fades, tiles count up."""
    u = t - tB
    img = Image.new("RGB", (W, H), WHITE)
    d = ImageDraw.Draw(img)

    p = ease_out(prog(u, 0.0, 0.4))
    d.text((96, 62), "MMM 2027  ·  MULTIMEDIA PRESENTATION VIDEO", font=font(24, True),
           fill=mix(WHITE, BLUE, p))
    p = ease_out(prog(u, 0.05, 0.55))
    d.text((96 - int(70 * (1 - p)), 104), "RoGS-SLAM", font=font(132, True),
           fill=mix(WHITE, BLUE, p))
    p = ease_out(prog(u, 0.30, 0.70))
    y = draw_paragraph(d, 96, 292, 980,
                       [Run("Robust Gaussian Splatting SLAM in Dynamic Environments "
                            "via Reliability-Guided Weighting", mix(WHITE, INK, p))],
                       40, 1.28)
    p = ease_out(prog(u, 0.50, 0.90))
    d.text((96, max(478, y + 22)), "Bin Chen  ·  Jie Su  ·  Jing Zhang",
           font=font(34), fill=mix(WHITE, INK, p))
    d.text((96, max(532, y + 78)), "University of Jinan  ·  Yantai Institute of Science and Technology",
           font=font(25), fill=mix(WHITE, GREY, p))

    # two stat tiles that slide up and count
    tiles = [
        ("BACKBONE DRIFT · DYNAMIC", 0.72, "unmodified MonoGS"),
        ("ON STATIC SCENES", 0.92, "same backbone"),
    ]
    ty0, ty1 = 640, 880
    for i, (label, t_show, note) in enumerate(tiles):
        x0 = 96 + i * 494
        x1 = x0 + 470
        s = ease_out(prog(u, t_show, t_show + 0.45))
        if s <= 0:
            continue
        dy = int(46 * (1 - s))
        y0, y1 = ty0 + dy, ty1 + dy
        d.rounded_rectangle((x0, y0, x1, y1), radius=22,
                            fill=mix(WHITE, PANEL, s), outline=mix(WHITE, "#D8D8D8", s), width=2)
        d.text((x0 + 30, y0 + 26), label, font=font(22, True), fill=mix(WHITE, GREY, s))
        d.text((x0 + 30, y0 + 176), note, font=font(24), fill=mix(WHITE, GREY, s))
        c = ease_out(prog(u, t_show + 0.25, t_show + 1.15))
        vs = 62
        if i == 0:
            val = f"{round(39 * c)}–{round(147 * c)} cm"
        else:
            val = f"≈ {1.5 * c:.1f} cm"
        d.text((x0 + 30, y0 + 72), val, font=font(vs, True), fill=mix(WHITE, INK, s))

    # right: video panel (keeps playing)
    fr = balloon_rgb(10 + int(t * 20)).resize((680, 510), Image.LANCZOS)
    img.paste(fr, (1140, 100))
    d.rectangle([1140, 100, 1140 + 680 - 1, 100 + 510 - 1], outline=BLUE, width=4)
    p = ease_out(prog(u, 0.4, 0.9))
    draw_paragraph(d, 1140, 626, 680,
                   [Run("BONN balloon  ·  a mover crosses a handheld RGB-D scene", mix(WHITE, GREY, p))],
                   26, 1.25)
    return img


def scene_title(t: float, st) -> Image.Image:
    T = st.dur
    tB = st.rel_cues[1][0]
    if t < tB - 0.2:
        return _scene_title_a(t)
    if t > tB + 0.2:
        return _scene_title_b(t, tB, T)
    p = (t - (tB - 0.2)) / 0.4
    return slide_transition(_scene_title_a(t), _scene_title_b(t, tB, T), p)


# --------------------------------------------------------------------------
# segment 2 -- "the idea": a real frame with mask overlay and flow arrows
# --------------------------------------------------------------------------
IDEA_IDX = 160          # balloon frame where the mover is large and central
IDEA_PW, IDEA_PH = 780, 585


@lru_cache(maxsize=None)
def idea_assets():
    base = balloon_rgb(IDEA_IDX).resize((IDEA_PW, IDEA_PH), Image.LANCZOS)
    m = balloon_mask(IDEA_IDX).resize((IDEA_PW, IDEA_PH), Image.NEAREST)
    m = m.point(lambda v: 255 if v > 127 else 0)
    orange = Image.new("RGB", (IDEA_PW, IDEA_PH), (217, 130, 43))
    tinted = Image.composite(orange, base, m)
    veil_col = Image.new("RGB", (IDEA_PW, IDEA_PH), (226, 226, 226))
    veiled = Image.composite(veil_col, base, m)
    blue = Image.new("RGB", (IDEA_PW, IDEA_PH), (91, 146, 200))
    blueish = Image.composite(blue, base, m)
    bbox = m.getbbox()
    return base, tinted, veiled, blueish, bbox


@lru_cache(maxsize=None)
def flow_overlays():
    """One RGBA arrow overlay (in panel pixels) per sampled balloon frame."""
    sx, sy = IDEA_PW / 640.0, IDEA_PH / 480.0
    out = []
    for i in range(60, 221, 10):
        f = balloon_flow(i)
        if f is None:
            continue
        ov = Image.new("RGBA", (IDEA_PW, IDEA_PH), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        for y in range(16, 470, 26):
            for x in range(12, 630, 26):
                u, v = float(f[y, x, 0]), float(f[y, x, 1])
                if (u * u + v * v) ** 0.5 < 1.2:
                    continue
                x0, y0 = x * sx, y * sy
                dx, dy = u * 1.6 * sx, v * 1.6 * sy
                L = math.hypot(dx, dy)
                if L > 46:
                    k = 46 / L
                    dx *= k
                    dy *= k
                d.line([(x0, y0), (x0 + dx, y0 + dy)], fill=(255, 214, 0, 235), width=3)
        out.append(ov)
    return out


def scene_idea(t: float, st) -> Image.Image:
    T = st.dur
    c0, c1, c2 = st.rel_cues
    img = Image.new("RGB", (W, H), WHITE)
    header(img, "THE IDEA", "Which pixels should we trust?", p=ease_out(prog(t, 0, 0.4)))
    base, tinted, veiled, blueish, bbox = idea_assets()
    lx, rx, py = 90, 1050, 236

    # labels above the panels
    p = ease_out(prog(t, 0.15, 0.55))
    d = ImageDraw.Draw(img)
    d.text((lx, 190), "DETECT & DISCARD", font=font(30, True), fill=mix(WHITE, "#5A5A5A", p))
    d.text((rx, 190), "TRUST BY CONSISTENCY", font=font(30, True), fill=mix(WHITE, BLUE, p))
    d.text((lx + int(font(30, True).getlength("DETECT & DISCARD")) + 22, 196),
           "common practice", font=font(24), fill=mix(WHITE, GREY, p))
    d.text((rx + int(font(30, True).getlength("TRUST BY CONSISTENCY")) + 22, 196),
           "this work", font=font(24), fill=mix(WHITE, GREY, p))

    # ---- left panel: mask fades in, then gets veiled and crossed out -----
    p_mask = ease_out(prog(t, c0[0] + 0.30, c0[0] + 1.00))
    p_disc = ease_out(prog(t, c0[0] + 1.80, c0[0] + 2.50))
    left = base
    if p_mask > 0:
        left = Image.blend(base, tinted, 0.45 * p_mask)
    if p_disc > 0:
        left = Image.blend(left, veiled, 0.85 * p_disc)
    img.paste(left, (lx, py))
    if p_disc > 0.02 and bbox:
        x0, y0, x1, y1 = bbox
        ov = Image.new("RGBA", (IDEA_PW, IDEA_PH), (0, 0, 0, 0))
        dd = ImageDraw.Draw(ov)
        a = int(230 * p_disc)
        pad = 10
        dd.line([(x0 + pad, y0 + pad), (x1 - pad, y1 - pad)], fill=(90, 90, 90, a), width=14)
        dd.line([(x0 + pad, y1 - pad), (x1 - pad, y0 + pad)], fill=(90, 90, 90, a), width=14)
        img.paste(ov, (lx, py), ov)

    # ---- right panel: flow arrows loop + soft (blue) weight tint ----------
    p_tint = ease_out(prog(t, c1[0] + 0.20, c1[0] + 1.00))
    right = base
    if p_tint > 0:
        w = 0.32 + 0.08 * math.sin(2 * math.pi * 0.5 * t)
        right = Image.blend(base, blueish, min(0.45, w * p_tint))
    img.paste(right, (rx, py))
    overlays = flow_overlays()
    if overlays:
        k = int(t * 8) % len(overlays)
        ov = overlays[k]
        img.paste(ov, (rx, py), ov)

    d = ImageDraw.Draw(img)
    # formula lines under each panel
    p = ease_out(prog(t, c1[0] + 0.6, c1[0] + 1.1))
    d.text((lx + 8, 842), "hard mask  →  weight 0", font=font(34, True),
           fill=mix(WHITE, "#5A5A5A", p))
    p = ease_out(prog(t, c2[0], c2[0] + 0.5))
    d.text((rx + 8, 842), "soft Cauchy weight  ≥ 0.10  ·  never removed", font=font(30, True),
           fill=mix(WHITE, BLUE, p))
    # panel frames
    d.rectangle([lx, py, lx + IDEA_PW - 1, py + IDEA_PH - 1], outline="#B9B9B9", width=3)
    d.rectangle([rx, py, rx + IDEA_PW - 1, py + IDEA_PH - 1], outline=LBLUE, width=3)
    return img


# --------------------------------------------------------------------------
# segment 3 -- fig1 then fig2 with component highlights
# --------------------------------------------------------------------------
# box coordinates in the source PNGs (2881 px wide); from the fill-colour audit
FIG1_BOX = {"K": (1005, 682, 1589, 872), "R": (196, 682, 916, 872),
            "D": (2033, 682, 2742, 872), "L": (51, 993, 703, 1170)}
FIG2_BOX = {"obs": (668, 0, 1249, 221), "rigid": (1366, 0, 1881, 221),
            "dis": (594, 522, 1322, 854), "eflow": (1453, 522, 1825, 854),
            "s": (1988, 522, 2830, 854)}


def _highlight(img: Image.Image, box, scale, ox, oy, col: str, a: float):
    if a <= 0.01:
        return
    x0, y0, x1, y1 = box
    r = [ox + x0 * scale - 6, oy + y0 * scale - 6, ox + x1 * scale + 6, oy + y1 * scale + 6]
    w, h = int(r[2] - r[0]), int(r[3] - r[1])
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    c = rgb(col)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=18,
                        fill=c + (int(46 * a),), outline=c + (int(255 * a),), width=8)
    img.paste(ov, (int(r[0]), int(r[1])), ov)


def _fig_scene(t, T, switch_t, fig_a, fig_b, kick_a, tit_a, kick_b, tit_b, boxes_a, boxes_b):
    if t < switch_t - 0.2:
        phase = "a"
    elif t > switch_t + 0.2:
        phase = "b"
    else:
        phase = "blend"
        p = (t - (switch_t - 0.2)) / 0.4
        return blob_transition(_fig_phase(0, t, switch_t, T, fig_a, kick_a, tit_a, boxes_a),
                               _fig_phase(1, t, switch_t, T, fig_b, kick_b, tit_b, boxes_b), p)
    return _fig_phase(0 if phase == "a" else 1, t, switch_t, T,
                      fig_a if phase == "a" else fig_b,
                      kick_a if phase == "a" else kick_b,
                      tit_a if phase == "a" else tit_b,
                      boxes_a if phase == "a" else boxes_b)


@lru_cache(maxsize=None)
def _fig_disp(name: str, max_h: int):
    im = fit(load_fig(name), 1700, max_h)
    ox = (W - im.width) // 2
    oy = 196
    return im, ox, oy, im.width / load_fig(name).width


def _fig_phase(which, t, switch_t, T, fig_name, kicker, title, boxes):
    img = Image.new("RGB", (W, H), WHITE)
    header(img, kicker, title)
    disp, ox, oy, scale = _fig_disp(fig_name, 620)
    img.paste(disp, (ox, oy))
    names = list(boxes)
    if which == 0:
        n = len(names)
        span = switch_t - 0.6
        for i, nm in enumerate(names):
            st0 = 0.35 + span * (0.10 + 0.80 * i / max(1, n - 1)) if n > 1 else 0.5
            a = window(t, st0, 1.15, 0.16)
            _highlight(img, boxes[nm], scale, ox, oy, BLUE if nm in ("K", "R", "D") else ORANGE, a)
    else:
        n = len(names)
        span = (T - switch_t) - 0.4
        for i, nm in enumerate(names):
            st0 = switch_t + 0.15 + span * (0.45 * i / max(1, n - 1)) if n > 1 else switch_t + 0.3
            a = window(t, st0, 1.0, 0.15)
            _highlight(img, boxes[nm], scale, ox, oy, ORANGE, a)
        # the 0.10 floor gets a lasting badge under the figure once s is highlighted
        p = ease_out(prog(t, switch_t + 0.70 * span, switch_t + 0.70 * span + 0.5))
        if p > 0:
            txt = "floor 0.10  ·  attenuated, never removed"
            tw = int(font(26, True).getlength(txt)) + 36
            chip(img, (W - tw) // 2, 832 - int(14 * (1 - p)), txt,
                 26, True, WHITE, BLUE, 235, p, 18)
    return img


def scene_method(t: float, st) -> Image.Image:
    T = st.dur
    tA = st.rel_cues[1][0]
    return _fig_scene(t, T, tA, "fig1", "fig2",
                      "METHOD  ·  1 OF 2", "Four components, four attachment points",
                      "METHOD  ·  2 OF 2", "The reliability signal: static confidence s",
                      {k: FIG1_BOX[k] for k in ("K", "R", "D", "L")},
                      {k: FIG2_BOX[k] for k in ("obs", "rigid", "dis", "eflow", "s")})


# --------------------------------------------------------------------------
# segment 4 -- fig3 strip reveal, push-in on vanilla, stat cards counting
# --------------------------------------------------------------------------
FIG3_B = [0, 583, 1155, 1727, 2299, 2881]
FIG3_DEST = (70, 200, 1780, 336)     # x, y, w, h of the strip band


def _zoom_view(src: Image.Image, dw: int, dh: int, zoom: float, cx: float, cy: float) -> Image.Image:
    sw, sh = src.size
    vw, vh = sw / zoom, sh / zoom
    target = dw / dh
    if vw / vh > target:
        vw = vh * target
    else:
        vh = vw / target
    x0 = min(max(0.0, cx * sw - vw / 2), sw - vw)
    y0 = min(max(0.0, cy * sh - vh / 2), sh - vh)
    return src.crop((round(x0), round(y0), round(x0 + vw), round(y0 + vh))).resize((dw, dh), Image.LANCZOS)


@lru_cache(maxsize=None)
def _fig3_src():
    return load_fig("fig3")


def scene_map(t: float, st) -> Image.Image:
    T = st.dur
    c0, c1 = st.rel_cues
    img = Image.new("RGB", (W, H), WHITE)
    header(img, "RESULT  ·  CROWD SCENES", "Combined 2.2–2.3 cm  ·  backbone 86–147 cm",
           p=ease_out(prog(t, 0, 0.4)))

    src = _fig3_src()
    h = src.height
    strip = src.copy()
    dd = ImageDraw.Draw(strip)
    for k in range(5):
        t0 = (0.05 + k * 0.055) * T
        p = ease_out(prog(t, t0, t0 + 0.5))
        if p < 1.0:
            x0, x1 = FIG3_B[k], FIG3_B[k + 1]
            xv = int(x0 + (x1 - x0) * p)
            dd.rectangle((xv, 0, x1, h), fill="white")
    # vanilla ghost panel enlarged as a framed inset, then it hands over to the cards
    p_in = ease_out(prog(t, 0.27 * T, 0.35 * T))
    p_out = ease_in_out(prog(t, 0.50 * T, 0.56 * T))
    x, y, dw, dh = FIG3_DEST
    img.paste(_zoom_view(strip, dw, dh, 1.0, 0.5, 0.5), (x, y))
    if p_in > 0 and p_out < 1:
        pv = p_in * (1 - p_out)
        ix0, ix1 = FIG3_B[2], FIG3_B[3]
        panel = strip.crop((ix0, 0, ix1, h))
        ih = int(330 * (0.9 + 0.1 * pv))
        iw = int(panel.width * ih / panel.height)
        panel = panel.resize((iw, ih), Image.LANCZOS)
        px = (W - iw) // 2
        py = 404 + 40 * int(1 - pv)
        ov = Image.new("RGBA", (iw + 16, ih + 16), (0, 0, 0, 0))
        dd2 = ImageDraw.Draw(ov)
        dd2.rounded_rectangle((0, 0, iw + 15, ih + 15), radius=18,
                              fill=(255, 255, 255, int(250 * pv)),
                              outline=rgb(ORANGE) + (int(255 * pv),), width=6)
        img.paste(ov, (px - 8, py - 8), ov)
        img.paste(panel, (px, py))

    # stat cards
    d = ImageDraw.Draw(img)
    cw, gap = 420, 22
    cy0, cy1 = 590, 886
    cards = [
        ("COMBINED ATE", 0.56, "crowd · crowd2", "semantic mask on", BLUE),
        ("BACKBONE DRIFT", 0.60, "unmodified", "MonoGS", "#5A5A5A"),
        ("GPU MEMORY", 0.64, "combined", "mask-free core", BLUE),
        ("BALLOON", 0.68, "mask-free → combined", "ATE (cm)", LBLUE),
    ]
    for i, (label, tf, note1, note2, col) in enumerate(cards):
        s = ease_out(prog(t, tf * T, tf * T + 0.45))
        if s <= 0:
            continue
        x0 = 70 + i * (cw + gap)
        dy = int(46 * (1 - s))
        y0, y1 = cy0 + dy, cy1 + dy
        d.rounded_rectangle((x0, y0, x0 + cw, y1), radius=22,
                            fill=mix(WHITE, PANEL, s), outline=mix(WHITE, "#DEDEDE", s), width=2)
        d.text((x0 + 30, y0 + 26), label, font=font(24, True), fill=mix(WHITE, GREY, s))
        d.text((x0 + 30, y0 + 188), note1, font=font(26), fill=mix(WHITE, GREY, s))
        d.text((x0 + 30, y0 + 224), note2, font=font(24), fill=mix(WHITE, GREY, s))
        c = ease_out(prog(t, tf * T + 0.22, tf * T + 1.05))
        vcol = mix(WHITE, col, s)
        if i == 0:
            val = f"{2.2 * c:.1f}–{2.3 * c:.1f} cm"
            sz = 68
        elif i == 1:
            val = f"{round(86 * c)}–{round(147 * c)} cm"
            sz = 68
        elif i == 2:
            val = f"{4.0 * c:.1f} GB"
            sz = 76
        else:
            val = f"{12.1 * c:.1f} → {3.1 * c:.1f}"
            sz = 64
        sz = fit_size(val, cw - 60, sz, True)
        d.text((x0 + 30, y0 + 78), val, font=font(sz, True), fill=vcol)
    return img


# --------------------------------------------------------------------------
# segment 5 -- factorial bars redrawn from the readout JSON, growing
# --------------------------------------------------------------------------
def _ly(v: float, ytop: float, ybot: float, ymin: float, ymax: float) -> float:
    return ybot - (math.log(v) - math.log(ymin)) / (math.log(ymax) - math.log(ymin)) * (ybot - ytop)


@lru_cache(maxsize=None)
def factorial_data():
    j = json.loads(FACT_JSON.read_text())
    mean = [[j["layers"][s][c]["ate_mean"] for c in FACT_CELLS] for s in FACT_SEQS]
    sd = [[j["layers"][s][c]["ate_sd"] for c in FACT_CELLS] for s in FACT_SEQS]
    directional = [[False] * 4 for _ in FACT_SEQS]
    for i, s in enumerate(FACT_SEQS):
        for k, f in enumerate(("K", "R", "L")):
            m = j["marginals"][s][f]
            directional[i][k + 1] = abs(m["mean_log"]) < m["sd"]
    return mean, sd, directional


def scene_factorial(t: float, st) -> Image.Image:
    T = st.dur
    mean, sd, directional = factorial_data()
    img = Image.new("RGB", (W, H), WHITE)
    header(img, "MEASURED  ·  PRE-REGISTERED FACTORIAL",
           "Component necessity is regime-dependent", p=ease_out(prog(t, 0, 0.35)))
    d = ImageDraw.Draw(img)
    x0, x1, ytop, ybot = 220, 1800, 292, 660
    ymin, ymax = 2.2, 120.0

    # grid + y ticks
    for v in (3, 5, 10, 20, 50, 100):
        yy = _ly(v, ytop, ybot, ymin, ymax)
        d.line([(x0, yy), (x1, yy)], fill="#E6E6E6", width=2)
        d.text((x0 - 16, yy - 14), str(v), font=font(24), fill=GREY, anchor="ra")
    d.text((x0, ytop - 38), "ATE RMSE (cm, log scale)", font=font(24), fill=GREY)
    d.line([(x0, ybot), (x1, ybot)], fill=INK, width=3)

    # legend (top band, above the y-axis label)
    lx = x0 + 10
    ly_ = 194
    for j, lab in enumerate(FACT_ARMS):
        d.rectangle((lx, ly_, lx + 22, ly_ + 22), fill=FIG4_COLS[j])
        d.text((lx + 32, ly_ - 3), lab, font=font(24), fill=INK)
        lx += 32 + int(font(24).getlength(lab)) + 36
    d.ellipse((lx + 2, ly_ + 3, lx + 18, ly_ + 19), outline=INK, width=3)
    d.text((lx + 28, ly_ - 3), "removal effect within 1 sd (directional)", font=font(24), fill=INK)

    # groups
    gw = (x1 - x0) / len(FACT_SEQS)
    bw, boff = 42, 46
    for i, s in enumerate(FACT_SEQS):
        cx = x0 + (i + 0.5) * gw
        gs = (0.05 + i * 0.105) * T
        for j in range(4):
            p = ease_out(prog(t, gs + j * 0.07, gs + j * 0.07 + 0.45))
            v = mean[i][j]
            if p <= 0:
                continue
            vv = math.exp(math.log(ymin) + (math.log(v) - math.log(ymin)) * p)
            bx = cx + (j - 1.5) * boff
            yb = _ly(vv, ytop, ybot, ymin, ymax)
            d.rectangle((bx - bw / 2, yb, bx + bw / 2, ybot), fill=FIG4_COLS[j])
            if p >= 0.999:
                lo = max(0.5, v - sd[i][j])
                hi = v + sd[i][j]
                ylo = _ly(lo, ytop, ybot, ymin, ymax)
                yhi = _ly(hi, ytop, ybot, ymin, ymax)
                d.line([(bx, yhi), (bx, ylo)], fill=INK, width=2)
                d.line([(bx - 9, yhi), (bx + 9, yhi)], fill=INK, width=2)
                d.line([(bx - 9, ylo), (bx + 9, ylo)], fill=INK, width=2)
                if directional[i][j]:
                    yring = yhi - 18
                    d.ellipse((bx - 10, yring - 10, bx + 10, yring + 10), outline=INK, width=3)
        d.text((cx, ybot + 10), s, font=font(26), fill=INK, anchor="ma")
        d.text((cx, ybot + 42), FACT_TAGS[i], font=font(21), fill=GREY, anchor="ma")

    # badge with the two headline numbers
    pb = ease_out(prog(t, 0.55 * T, 0.55 * T + 0.5))
    if pb > 0:
        dy = int(40 * (1 - pb))
        bx0, bx1, by0, by1 = 420, 1500, 750 + dy, 884 + dy
        d.rounded_rectangle((bx0, by0, bx1, by1), radius=24,
                            fill=mix(WHITE, PANEL, pb), outline=mix(WHITE, "#E0E0E0", pb), width=2)
        d.text((960, by0 + 18), "120 runs  ·  8 cells × 5 sequences × 3 seeds",
               font=font(28), fill=mix(WHITE, GREY, pb), anchor="ma")
        d.text((960, by0 + 58), "0 of 5 sequences support all three components",
               font=font(42, True), fill=mix(WHITE, INK, pb), anchor="ma")
    return img


# --------------------------------------------------------------------------
# segment 6 -- same-flow comparison, redrawn bars + tally cards
# --------------------------------------------------------------------------
@lru_cache(maxsize=None)
def f5_data():
    D = {(s, a): np.array(SEED_ATE[f"{s}|{a}"]) for s in F5_SEQS for a, _, _ in F5_ARMS}
    mean = {(s, a): float(D[(s, a)].mean()) for s in F5_SEQS for a, _, _ in F5_ARMS}
    sd = {(s, a): float(D[(s, a)].std()) for s in F5_SEQS for a, _, _ in F5_ARMS}

    def stable_win(arm):
        # all three seeds improve on vanilla (the paper's all-seeds-same-sign rule)
        return all(float(D[(s, arm)][k]) < float(D[(s, "vanilla")][k])
                   for s in F5_SEQS for k in range(3))
    return D, mean, sd, stable_win


def scene_sameflow(t: float, st) -> Image.Image:
    T = st.dur
    D, mean, sd, stable = f5_data()
    img = Image.new("RGB", (W, H), WHITE)
    header(img, "CONTROLLED COMPARISON  ·  SAME FROZEN FLOW",
           "The gain is not the information alone", p=ease_out(prog(t, 0, 0.35)))
    d = ImageDraw.Draw(img)
    x0, x1, ytop, ybot = 190, 1060, 292, 640
    ymin, ymax = 3.0, 500.0

    for v in (5, 20, 100):
        yy = _ly(v, ytop, ybot, ymin, ymax)
        d.line([(x0, yy), (x1, yy)], fill="#E6E6E6", width=2)
        d.text((x0 - 14, yy - 14), str(v), font=font(24), fill=GREY, anchor="ra")
    d.text((x0, ytop - 38), "ATE RMSE (cm, log scale)", font=font(24), fill=GREY)
    d.line([(x0, ybot), (x1, ybot)], fill=INK, width=3)

    # legend
    lx, ly_ = x0 + 4, 194
    for key, lab, col in F5_ARMS:
        d.rectangle((lx, ly_, lx + 22, ly_ + 22), fill=col)
        d.text((lx + 32, ly_ - 3), lab, font=font(24), fill=INK)
        lx += 32 + int(font(24).getlength(lab)) + 34

    gw = (x1 - x0) / len(F5_SEQS)
    bw, boff = 44, 52
    for i, s in enumerate(F5_SEQS):
        cx = x0 + (i + 0.5) * gw
        gs = (0.04 + i * 0.075) * T
        for j, (key, lab, col) in enumerate(F5_ARMS):
            p = ease_out(prog(t, gs + j * 0.07, gs + j * 0.07 + 0.42))
            v = mean[(s, key)]
            if p > 0:
                vv = math.exp(math.log(ymin) + (math.log(v) - math.log(ymin)) * p)
                bx = cx + (j - 1) * boff
                yb = _ly(vv, ytop, ybot, ymin, ymax)
                d.rectangle((bx - bw / 2, yb, bx + bw / 2, ybot), fill=col)
                if p >= 0.999:
                    lo = max(0.3, v - sd[(s, key)])
                    hi = v + sd[(s, key)]
                    ylo = _ly(lo, ytop, ybot, ymin, ymax)
                    yhi = _ly(hi, ytop, ybot, ymin, ymax)
                    d.line([(bx, yhi), (bx, ylo)], fill=INK, width=2)
                    d.line([(bx - 8, yhi), (bx + 8, yhi)], fill=INK, width=2)
                    d.line([(bx - 8, ylo), (bx + 8, ylo)], fill=INK, width=2)
                    d.text((bx, yhi - 8), f"{v:.1f}", font=font(20), fill=INK, anchor="mb")
        d.text((cx, ybot + 10), s, font=font(25), fill=INK, anchor="ma")

    # pt2 callout: naive p90 is worse than vanilla (below the x tick labels)
    pc = ease_out(prog(t, 0.42 * T, 0.42 * T + 0.5))
    if pc > 0:
        ov = Image.new("RGBA", (740, 96), (0, 0, 0, 0))
        dd = ImageDraw.Draw(ov)
        a = int(255 * pc)
        dd.rounded_rectangle((0, 0, 739, 95), radius=18,
                             fill=rgb(PALE_ORANGE) + (a,), outline=rgb(ORANGE) + (a,), width=4)
        dd.text((24, 12), "naive p90 on pt2: 51.07 vs 45.37 cm", font=font(30, True),
                fill=rgb("#8A4E17") + (a,))
        dd.text((24, 54), "worse than vanilla", font=font(24), fill=rgb(INK) + (a,))
        img.paste(ov, (190, int(712 - 24 * (1 - pc))), ov)

    # right column: two tally cards
    author_x, author_w = 1140, 684
    cards = [("NAIVE P90 THRESHOLD", "flowmask", ORANGE, PALE_ORANGE, 0.50, "naive p90"),
             ("OUR WEIGHTING", "MRCS", BLUE, PALE_BLUE, 0.66, "ours")]
    for k, (lab, arm, col, fill, tf, _n) in enumerate(cards):
        s = ease_out(prog(t, tf * T, tf * T + 0.45))
        if s <= 0:
            continue
        dy = int(46 * (1 - s))
        y0 = (214 if k == 0 else 524) + dy
        y1 = y0 + 292
        d.rounded_rectangle((author_x, y0, author_x + author_w, y1), radius=24,
                            fill=mix(WHITE, fill, s), outline=mix(WHITE, col, s), width=4)
        d.text((author_x + 34, y0 + 24), lab, font=font(26, True), fill=mix(WHITE, col, s))
        wins = sum(1 for sq in F5_SEQS if all(
            float(D[(sq, arm)][kk]) < float(D[(sq, "vanilla")][kk]) for kk in range(3)))
        c = ease_out(prog(t, tf * T + 0.2, tf * T + 0.9))
        d.text((author_x + 34, y0 + 62), f"{round(wins * c)} of 4", font=font(78, True),
               fill=mix(WHITE, col, s))
        # one chip per sequence: tick = all three seeds beat vanilla
        cx0, cy0 = author_x + 34, y0 + 174
        for i, sq in enumerate(F5_SEQS):
            win = all(float(D[(sq, arm)][kk]) < float(D[(sq, "vanilla")][kk]) for kk in range(3))
            pp = ease_out(prog(t, tf * T + 0.55 + i * 0.08, tf * T + 0.55 + i * 0.08 + 0.3))
            if pp <= 0:
                continue
            txt = f"{sq} {'✓' if win else '✗'}"
            wpx = int(font(24, True).getlength(txt) + 28)
            d.rounded_rectangle((cx0, cy0, cx0 + wpx, cy0 + 42), radius=10,
                                fill=mix(WHITE, WHITE, 1.0),
                                outline=mix(WHITE, BLUE if win else ORANGE, pp), width=2)
            d.text((cx0 + 14, cy0 + 7), txt, font=font(24, True),
                   fill=mix(WHITE, BLUE if win else ORANGE, pp))
            cx0 += wpx + 12
            if cx0 > author_x + author_w - 120:
                cx0, cy0 = author_x + 34, cy0 + 52
    return img


# --------------------------------------------------------------------------
# segment 7 -- pose-side endpoints redrawn with growing bars
# --------------------------------------------------------------------------
def scene_endpoints(t: float, st) -> Image.Image:
    T = st.dur
    c0, c1, c2 = st.rel_cues
    img = Image.new("RGB", (W, H), WHITE)
    header(img, "POSE-SIDE MECHANISM  ·  NAME YOUR ENDPOINT",
           "One intervention, three endpoints, opposite signs", p=ease_out(prog(t, 0, 0.35)),
           right="hard tracking mask:  10 → 100 iterations", right_col=BLUE)
    d = ImageDraw.Draw(img)
    pw, gap = 540, 55
    x_start = (W - (3 * pw + 2 * gap)) // 2
    for i, (cap1, cap2, shift, floor, mult, disp) in enumerate(ENDPOINTS):
        t_show = 0.02 * T + i * 0.105 * T
        s = ease_out(prog(t, t_show, t_show + 0.5))
        if s <= 0:
            continue
        px = x_start + i * (pw + gap)
        xc = px + pw // 2
        lim = max(abs(shift), floor) * 1.75
        xlim = lim * 1.3
        ytop, ybot = 286, 548

        def X(v):
            return xc + v / xlim * (pw / 2 - 12)

        # grow from 0 to 1 while extending the bar
        g = ease_out(prog(t, t_show + 0.15, t_show + 0.85))
        # noise floor band + zero line
        d.rectangle((X(-floor), ytop, X(floor), ybot), fill=mix(WHITE, PANEL, s))
        d.line([(xc, ytop - 6), (xc, ybot + 6)], fill=mix(WHITE, INK, s), width=3)
        # bar
        col = BAD if shift > 0 else BLUE
        v = shift * g
        if abs(v) > 1e-9:
            xa, xb = sorted((xc, X(v)))
            d.rectangle((xa, 356, xb, 466), fill=mix(WHITE, col, s))
        # value label
        if i < 2:
            val = ("+" if shift > 0 else "−") + f"{abs(v):.4f}"
        else:
            val = ("+" if shift > 0 else "−") + f"{abs(v):.2f}"
        d.text((xc, 200), val, font=font(50, True), fill=mix(WHITE, col, s), anchor="ma")
        d.text((xc, 486), mult, font=font(26), fill=mix(WHITE, "#707070", s), anchor="ma")
        d.text((X(-lim), ybot + 6), "better", font=font(24), fill=mix(WHITE, INK, s), anchor="ma")
        d.text((xc, ybot + 6), "0", font=font(24), fill=mix(WHITE, INK, s), anchor="ma")
        d.text((X(lim), ybot + 6), "worse", font=font(24), fill=mix(WHITE, INK, s), anchor="ma")
        d.line([(px, ybot + 40), (px + pw, ybot + 40)], fill=mix(WHITE, INK, s), width=2)
        d.text((xc, ybot + 58), cap1, font=font(32), fill=mix(WHITE, INK, s), anchor="ma")
        d.text((xc, ybot + 98), cap2, font=font(28), fill=mix(WHITE, INK, s), anchor="ma")

    # closing banner for cue 3
    pb = ease_out(prog(t, c2[0], c2[0] + 0.5))
    if pb > 0:
        txt = "A pose claim must name its endpoint."
        f = font(44, True)
        tw = f.getlength(txt)
        w, h = int(tw + 90), 92
        x = (W - w) // 2
        y = 762 + int(30 * (1 - pb))
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        dd = ImageDraw.Draw(ov)
        a = int(255 * pb)
        dd.rounded_rectangle((0, 0, w - 1, h - 1), radius=46, fill=rgb(BLUE) + (a,))
        dd.text((w / 2, 18), txt, font=f, fill=(255, 255, 255, a), anchor="ma")
        img.paste(ov, (x, y), ov)
    return img


# --------------------------------------------------------------------------
# segment 8 -- boundary scatter (points pop in) then the closing card
# --------------------------------------------------------------------------
def _diamond(d, cx, cy, r, **kw):
    d.polygon([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], **kw)


def _triangle(d, cx, cy, r, **kw):
    d.polygon([(cx, cy - r), (cx + r, cy + r * 0.85), (cx - r, cy + r * 0.85)], **kw)


def _scatter_phase(t, st):
    img = Image.new("RGB", (W, H), WHITE)
    header(img, "SCOPE  ·  PER-FRAME OBSERVABLE",
           "Where mask-free stops being sufficient", p=ease_out(prog(t, 0, 0.3)))
    d = ImageDraw.Draw(img)
    x0, x1, ytop, ybot = 190, 900, 300, 720
    xmin, xmax = 0.0, 3.05
    ymin, ymax = 0.5, 200.0

    def PX(v):
        return x0 + (v - xmin) / (xmax - xmin) * (x1 - x0)

    def PY(v):
        return ybot - (math.log(v) - math.log(ymin)) / (math.log(ymax) - math.log(ymin)) * (ybot - ytop)

    for v in (0.5, 2, 10, 50, 200):
        yy = PY(v)
        d.line([(x0, yy), (x1, yy)], fill="#E6E6E6", width=2)
        d.text((x0 - 12, yy - 14), ("%g" % v), font=font(23), fill=GREY, anchor="ra")
    for v in (0, 1, 2, 3):
        xx = PX(v)
        d.line([(xx, ybot), (xx, ybot + 6)], fill=INK, width=2)
        d.text((xx, ybot + 10), str(v), font=font(23), fill=GREY, anchor="ma")
    d.line([(x0, ytop), (x0, ybot)], fill=INK, width=3)
    d.line([(x0, ybot), (x1, ybot)], fill=INK, width=3)
    d.text((x0, ytop - 42), "mask necessity N (log)", font=font(23), fill=GREY)
    d.text(((x0 + x1) // 2, ybot + 44), "mask-free arm's own RPE (cm/frame)",
           font=font(25), fill=GREY, anchor="ma")

    # band + tau (appear after the points start popping)
    p_band = ease_out(prog(t, 1.5, 2.1))
    if p_band > 0:
        a = int(70 * p_band)
        ov = Image.new("RGBA", (x1 - x0, ybot - ytop), (0, 0, 0, 0))
        dd = ImageDraw.Draw(ov)
        xa, xb = PX(BAND[0]) - x0, PX(BAND[1]) - x0
        dd.rectangle((xa, 0, xb, ybot - ytop), fill=(170, 170, 170, a))
        # dashed tau line
        xt = PX(TAU) - x0
        yy = 0
        while yy < ybot - ytop:
            dd.line([(xt, yy), (xt, min(ybot - ytop, yy + 14))], fill=(60, 60, 60, 220), width=2)
            yy += 24
        img.paste(ov, (x0, ytop), ov)
        d = ImageDraw.Draw(img)
        d.text((PX(TAU) + 8, ytop + 4), "τ = 1.6445", font=font(21), fill=GREY)

    # points
    allpts = [(nm, x, y, g, False) for nm, x, y, g in DEV] + \
             [(nm, x, y, g, True) for nm, x, y, g in HELD]
    for i, (nm, xv, yv, g, held) in enumerate(allpts):
        ts = 0.15 + i * 0.055
        p = ease_out(prog(t, ts, ts + 0.35))
        if p <= 0:
            continue
        px_, py_ = PX(xv), PY(yv)
        if g == "redundant":
            col = LBLUE
        elif g == "necessary":
            col = ORANGE
        elif g == "ambiguous":
            col = INK
        else:
            col = LIGHT_GREY
        c = mix(WHITE, col, p)
        r = 11
        if g == "necessary":
            _diamond(d, px_, py_, r + 1, fill=c)
        elif g == "ambiguous":
            _triangle(d, px_, py_, r + 2, fill=c)
        else:
            d.ellipse((px_ - r, py_ - r, px_ + r, py_ + r), fill=c)
        if held:
            d.ellipse((px_ - r - 6, py_ - r - 6, px_ + r + 6, py_ + r + 6),
                      outline=mix(WHITE, INK, p), width=3)

    # right column explanation
    rx, rw = 950, 860
    p = ease_out(prog(t, 0.5, 1.0))
    if p > 0:
        d.rounded_rectangle((rx, 232, rx + rw, 330), radius=22, fill=mix(WHITE, PALE_ORANGE, p),
                            outline=mix(WHITE, ORANGE, p), width=3)
        d.text((rx + 34, 258), "N ≥ 1.5  ·  mask necessary", font=font(40, True),
               fill=mix(WHITE, ORANGE, p))
    p = ease_out(prog(t, 0.8, 1.3))
    if p > 0:
        d.rounded_rectangle((rx, 352, rx + rw, 450), radius=22, fill=mix(WHITE, PALE_BLUE, p),
                            outline=mix(WHITE, BLUE, p), width=3)
        d.text((rx + 34, 378), "N ≤ 1.2  ·  mask redundant", font=font(40, True),
               fill=mix(WHITE, BLUE, p))
    p = ease_out(prog(t, 1.4, 1.9))
    if p > 0:
        d.text((rx, 496), "N = ATE(mask-free) / ATE(combined)", font=font(30),
               fill=mix(WHITE, GREY, p))
        d.text((rx, 548), "The two per-frame RPE groups do not overlap:", font=font(32),
               fill=mix(WHITE, INK, p))
        d.text((rx, 594), "0.222–1.572   vs   1.717–2.980 cm/frame", font=font(34, True),
               fill=mix(WHITE, INK, p))
        d.text((rx, 670), "Per-frame drift tracks mask necessity; accumulated error does not.",
               font=font(26), fill=mix(WHITE, INK, p))
        d.text((rx, 760), "Post-hoc diagnosis, not a selector.", font=font(28),
               fill=mix(WHITE, GREY, p))
    return img


@lru_cache(maxsize=None)
def _closing_base():
    img = Image.new("RGB", (W, H), BLUE)
    d = ImageDraw.Draw(img)
    pale = "#BFD7EE"
    d.text((96, 58), "RoGS-SLAM", font=font(40, True), fill=WHITE)
    d.text((W - 96, 70), "MMM 2027  ·  paper 826", font=font(26), fill=pale, anchor="ra")
    return img


def _closing_phase(t, st):
    tB = st.rel_cues[1][0]
    t_claim = st.rel_cues[2][0]
    t_url = st.rel_cues[3][0]
    u = t - tB
    img = _closing_base().copy()
    d = ImageDraw.Draw(img, "RGBA")
    pale = "#BFD7EE"

    # static-scene line (cue 2)
    p = ease_out(prog(u, 0.05, 0.55))
    if p > 0:
        a = int(255 * p)
        d.text((W // 2, 178 - int(24 * (1 - p))), "On static scenes, combined is worse than the backbone:",
               font=font(40), fill=rgb(pale) + (a,), anchor="ma")
        d.text((W // 2, 240 - int(24 * (1 - p))), "3.82 vs 0.368 cm — Replica office0",
               font=font(56, True), fill=(255, 255, 255, a), anchor="ma")

    # the central claim (cue 3)
    p = ease_out(prog(u, t_claim - tB + 0.05, t_claim - tB + 0.55))
    if p > 0:
        a = int(255 * p)
        d.text((W // 2, 400 + int(30 * (1 - p))), "We claim no state-of-the-art accuracy.",
               font=font(74, True), fill=(255, 255, 255, a), anchor="ma")

    # thank you
    p = ease_out(prog(u, t_claim - tB + 0.7, t_claim - tB + 1.3))
    if p > 0:
        a = int(255 * p)
        d.text((W // 2, 560), "Thank you", font=font(92, True), fill=(255, 255, 255, a), anchor="ma")

    # code URL typed on (cue 4)
    base = "Code:  github.com/BinGO620/RoGS-SLAM"
    p = prog(u, t_url - tB, t_url - tB + 1.0)
    if p > 0:
        n = max(1, int(round(len(base) * p)))
        d.text((W // 2, 730), base[:n], font=font(42), fill=(255, 255, 255, 255), anchor="ma")

    d.text((W // 2, 846),
           "RoGS-SLAM: Robust Gaussian Splatting SLAM in Dynamic Environments via Reliability-Guided Weighting",
           font=font(26), fill=rgb(pale) + (220,), anchor="ma")
    return img


def scene_scope(t: float, st) -> Image.Image:
    tB = st.rel_cues[1][0]
    if t < tB - 0.2:
        return _scatter_phase(t, st)
    if t > tB + 0.2:
        return _closing_phase(t, st)
    p = (t - (tB - 0.2)) / 0.4
    return slide_transition(_scatter_phase(t, st), _closing_phase(t, st), p)


# --------------------------------------------------------------------------
# dispatch
# --------------------------------------------------------------------------
def scene_seg(idx: int, t: float, st) -> Image.Image:
    """Dispatch one segment's visual (idx is 0-based, t is segment-relative)."""
    if idx == 0:
        return scene_title(t, st)
    if idx == 1:
        return scene_idea(t, st)
    if idx == 2:
        return scene_method(t, st)
    if idx == 3:
        return scene_map(t, st)
    if idx == 4:
        return scene_factorial(t, st)
    if idx == 5:
        return scene_sameflow(t, st)
    if idx == 6:
        return scene_endpoints(t, st)
    if idx == 7:
        return scene_scope(t, st)
    raise ValueError(idx)


# --------------------------------------------------------------------------
# subtitles (with fade)
# --------------------------------------------------------------------------
def wrap_plain(text: str, f: ImageFont.FreeTypeFont, max_w: float):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if cur and f.getlength(t) > max_w:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


@lru_cache(maxsize=256)
def _subtitle_base(text: str) -> Image.Image:
    max_w = 1480
    padx, pady = 30, 12
    sz = 40
    for sz in (40, 38, 36, 34):
        f = font(sz)
        lines = wrap_plain(text, f, max_w)
        if len(lines) <= 2:
            break
    lh = int(sz * 1.30)
    tw = max(f.getlength(l) for l in lines)
    bw, bh = int(tw + 2 * padx), int(len(lines) * lh + 2 * pady)
    im = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, bw - 1, bh - 1], radius=16, fill=(16, 16, 16, 205))
    for i, l in enumerate(lines):
        d.text((bw / 2, pady + i * lh), l, font=f, fill=(255, 255, 255, 255), anchor="ma")
    return im


_SUB_CACHE = {}


def paste_subtitle(img: Image.Image, text: str, alpha: float = 1.0):
    k = int(round(clamp01(alpha) * 12))
    if k <= 0:
        return
    key = (text, k)
    sub = _SUB_CACHE.get(key)
    if sub is None:
        base = _subtitle_base(text)
        if k < 12:
            sub = base.copy()
            sub.putalpha(base.getchannel("A").point(lambda v: v * k // 12))
        else:
            sub = base
        _SUB_CACHE[key] = sub
    x = (W - sub.width) // 2
    y = H - 30 - sub.height
    img.paste(sub, (x, y), sub)


def paste_subtitle_plain(img: Image.Image, text: str):
    paste_subtitle(img, text, 1.0)


# --------------------------------------------------------------------------
# audio
# --------------------------------------------------------------------------
def find_audio(seg_id: int) -> Path | None:
    for ext in ("wav", "m4a", "mp3", "ogg", "flac"):
        p = AUDIO_DIR / f"seg{seg_id:02d}.{ext}"
        if p.exists():
            return p
    return None


# pitch-preserving tempo applied to every recorded segment in --mode final.
# The raw 8-segment voice track runs 2:35; the conference asks for an "about
# 2-minute" video, and 1.18x brings it to ~2:12 without changing pitch.
AUDIO_TEMPO = 1.18


def decode_audio(path: Path, tempo: float | None = None) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(SR)]
    tempo = AUDIO_TEMPO if tempo is None else tempo
    if abs(tempo - 1.0) > 1e-6:
        cmd += ["-af", f"atempo={tempo}"]
    cmd += ["-f", "f32le", "-"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype="<f4").astype(np.float32)


def trim_silence(x: np.ndarray, sr: int = SR):
    blk = int(sr * 0.010)
    n = len(x) // blk
    if n == 0:
        return x, (0, len(x))
    env = np.sqrt(np.mean(x[: n * blk].reshape(n, blk) ** 2, axis=1) + 1e-12)
    peak = float(env.max())
    thr = max(peak * 0.03, 0.002)
    act = np.where(env > thr)[0]
    if len(act) == 0:
        return x, (0, len(x))
    pad = int(sr * 0.12)
    a = max(0, int(act[0]) * blk - pad)
    b = min(len(x), (int(act[-1]) + 1) * blk + pad)
    return x[a:b], (a, b)


def detect_pauses(x: np.ndarray, sr: int = SR, min_gap: float = 0.08):
    """Silent runs inside a trimmed segment, as (start, end) seconds."""
    blk = int(sr * 0.010)
    n = len(x) // blk
    if n == 0:
        return []
    env = np.sqrt(np.mean(x[: n * blk].reshape(n, blk) ** 2, axis=1) + 1e-12)
    thr = max(float(env.max()) * 0.04, 0.002)
    act = env > thr
    out, s = [], None
    for k, v in enumerate(act):
        if not v and s is None:
            s = k
        if v and s is not None:
            if (k - s) * 0.010 >= min_gap:
                out.append((s * 0.010, k * 0.010))
            s = None
    return out


def snap_cue_bounds(rel_bounds, pauses, tol=0.9):
    """Snap word-proportional cue boundaries to the nearest detected pause.

    Each internal boundary is set to the start of the nearest pause whose
    midpoint is within `tol` seconds; otherwise the estimate is left as is.
    """
    out = []
    for b in rel_bounds:
        best = None
        for p0, p1 in pauses:
            mid = 0.5 * (p0 + p1)
            d = abs(mid - b)
            if d <= tol and (best is None or d < best[0]):
                best = (d, p0)
        out.append(best[1] if best is not None else b)
    # keep strictly increasing
    for i in range(1, len(out)):
        if out[i] <= out[i - 1] + 0.4:
            out[i] = rel_bounds[i]
    return out


@dataclass
class SegTiming:
    seg: dict
    t0: float = 0.0
    dur: float = 0.0
    audio_dur: float = 0.0
    src: str = ""
    cues: list = field(default_factory=list)   # (t0_global, t1_global, text)
    rel_cues: list = field(default_factory=list)  # (t0_rel, t1_rel)


def compute_timeline(mode: str):
    timings = []
    t = 0.0
    missing = []
    for seg in SEGMENTS:
        st = SegTiming(seg=seg)
        p = find_audio(seg["id"])
        if mode == "final":
            if p is None:
                missing.append(seg["id"])
                st.dur = float(seg["target"])
                st.src = "MISSING"
            else:
                x = decode_audio(p)
                x, _ = trim_silence(x)
                st.audio_dur = len(x) / SR
                st.dur = st.audio_dur + 0.40
                st.src = str(p.relative_to(ROOT))
        else:
            st.dur = float(seg["target"])
            st.src = "target"
        st.t0 = t
        speech = st.audio_dur if (mode == "final" and p is not None) else st.dur
        if speech <= 0:
            speech = st.dur
        wc = [len(c.split()) for c in seg["cues"]]
        tot = max(1, sum(wc))
        # word-proportional cue boundaries
        rel_bounds, acc = [], 0.0
        for w in wc[:-1]:
            acc += w
            rel_bounds.append(speech * acc / tot)
        # in final mode snap each boundary to the nearest pause in the recording
        if mode == "final" and p is not None:
            x = decode_audio(p)
            x, _ = trim_silence(x)
            pauses = detect_pauses(x)
            snapped = snap_cue_bounds(rel_bounds, pauses)
            if snapped != rel_bounds:
                print(f"  seg {seg['id']}: cue boundaries snapped "
                      f"{[round(b,2) for b in rel_bounds]} -> {[round(b,2) for b in snapped]}")
            rel_bounds = snapped
        edges = [0.0] + rel_bounds + [speech]
        for c, (a, b) in zip(seg["cues"], zip(edges[:-1], edges[1:])):
            st.cues.append((st.t0 + a, st.t0 + b, c))
        st.rel_cues = [(a, b) for a, b in zip(edges[:-1], edges[1:])]
        timings.append(st)
        t += st.dur
    return timings, t, missing


def build_audio_track(timings, total: float, out_wav: Path):
    """Per-segment loudness equalisation (speech RMS -> -22 dBFS, peak-safe),
    then one global trim to -18 dBFS RMS with a 0.89 peak ceiling."""
    n = int(math.ceil((total + 0.05) * SR))
    mix = np.zeros(n, dtype=np.float32)
    rows = []
    level = 10 ** (-22 / 20)
    for st in timings:
        p = find_audio(st.seg["id"])
        raw = decode_audio(p)
        x, _ = trim_silence(raw)
        rms = float(np.sqrt(np.mean(x ** 2) + 1e-12))
        seg_gain = level / rms
        pk = float(np.abs(x).max()) * seg_gain
        if pk > 0.95:
            seg_gain *= 0.95 / pk
        x = x * seg_gain
        i0 = int(st.t0 * SR)
        i1 = min(n, i0 + len(x))
        mix[i0:i1] += x[: i1 - i0]
        rows.append(dict(seg=st.seg["id"], file=p.name, raw_s=round(len(raw) / SR, 2),
                         trimmed_s=round(len(x) / SR, 2), peak=round(float(np.abs(x).max()), 4),
                         rms_db=round(20 * math.log10(rms), 1),
                         seg_gain=round(float(seg_gain), 2)))
    rms = float(np.sqrt(np.mean(mix ** 2) + 1e-12))
    gain = (10 ** (-18 / 20)) / rms
    pk = float(np.abs(mix).max()) * gain
    if pk > 0.89:
        gain *= 0.89 / pk
    y = np.clip(mix * gain, -1.0, 1.0)
    pcm = (y * 32767.0).astype("<i2")
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return rows, gain, float(np.abs(y).max())


# --------------------------------------------------------------------------
# render + encode
# --------------------------------------------------------------------------
def render_frame(t: float, timings) -> Image.Image:
    si = len(timings) - 1
    for i, s in enumerate(timings):
        if s.t0 <= t < s.t0 + s.dur:
            si = i
            break
    st = timings[si]
    img = scene_seg(si, t - st.t0, st)
    # slide transition from the previous segment
    if si > 0 and (t - st.t0) < XF:
        prev = timings[si - 1]
        p = (t - st.t0) / XF
        a = scene_seg(si - 1, t - prev.t0, prev)
        img = slide_transition(a, img, p)
    # subtitles with fade in/out
    for c0, c1, text in st.cues:
        if c0 <= t < c1:
            a = min(1.0, (t - c0) / 0.18, (c1 - t) / 0.18)
            paste_subtitle(img, text, a)
            break
    return img


def encode(timings, total: float, out_path: Path, wav: Path | None):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["ffmpeg", "-y", "-v", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if wav is not None:
        cmd += ["-i", str(wav), "-c:a", "aac", "-b:a", "192k", "-ar", str(SR), "-ac", "1"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-movflags", "+faststart", "-shortest", str(out_path)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    nframes = int(round(total * FPS))
    try:
        for i in range(nframes):
            t = i / FPS
            img = render_frame(t, timings)
            proc.stdin.write(img.tobytes())
            if i % 300 == 0:
                print(f"  frame {i}/{nframes}  t={t:6.2f}s", flush=True)
    finally:
        proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise SystemExit(f"ffmpeg failed rc={rc}")
    return nframes


def probe(path: Path) -> dict:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-print_format", "json",
                                   "-show_format", "-show_streams", str(path)])
    return json.loads(out)


def check_output(path: Path, mode: str, report_path: Path):
    j = probe(path)
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    a = next((s for s in j["streams"] if s["codec_type"] == "audio"), None)
    dur = float(j["format"]["duration"])
    data = path.read_bytes()[:2_000_000]
    moov, mdat = data.find(b"moov"), data.find(b"mdat")
    fast = moov != -1 and (mdat == -1 or moov < mdat)
    checks = {
        "duration_90_140": 90 <= dur <= 140,
        "1920x1080": (v["width"], v["height"]) == (1920, 1080),
        "h264": v["codec_name"] == "h264",
        "pix_fmt_yuv420p": v["pix_fmt"] == "yuv420p",
        "fps_30": abs(eval(v["r_frame_rate"]) - 30) < 0.01,
        "faststart_moov_before_mdat": bool(fast),
    }
    if not (110 <= dur <= 135):
        print(f"  WARNING: duration {dur:.1f}s is outside the 110-135s target band (aim for ~2 min).")
    if mode == "final":
        checks["has_audio"] = a is not None
        checks["audio_aac_48k"] = a is not None and a["codec_name"] == "aac" and int(a["sample_rate"]) == 48000
    else:
        checks["no_audio_expected"] = a is None
    rep = dict(file=str(path), mode=mode, duration_s=round(dur, 3),
               size_mb=round(path.stat().st_size / 1e6, 2),
               video=dict(codec=v["codec_name"], width=v["width"], height=v["height"],
                          pix_fmt=v["pix_fmt"], fps=v["r_frame_rate"], nb_frames=v.get("nb_frames")),
               audio=(dict(codec=a["codec_name"], sample_rate=a["sample_rate"],
                           channels=a["channels"]) if a else None),
               faststart=bool(fast), checks=checks, all_pass=all(checks.values()))
    report_path.write_text(json.dumps(rep, indent=2, ensure_ascii=False))
    for k, ok in checks.items():
        print(f"  [{'PASS' if ok else 'FAIL'}] {k}")
    return rep


def contact_sheet(path: Path, out_jpg: Path):
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(path),
           "-vf", "fps=1/4,scale=480:-1,tile=4x8", "-frames:v", "1", str(out_jpg)]
    subprocess.run(cmd, check=True)


def write_narration():
    total_words = sum(len(c.split()) for s in SEGMENTS for c in s["cues"])
    total_target = sum(s["target"] for s in SEGMENTS)
    lines = ["# MMM 2027 MPV — Narration script (English)",
             "",
             "Paper 826 · *RoGS-SLAM: Robust Gaussian Splatting SLAM in Dynamic Environments via Reliability-Guided Weighting*",
             "",
             f"8 segments, {total_words} words, target total ≈ {total_target} s at ~{round(total_words / total_target * 60)} words/min.",
             "Record **one file per segment**: `audio/seg01.wav` … `audio/seg08.wav` (m4a/mp3 also accepted).",
             "Target seconds are only a guide; the video is laid out from your actual recording lengths.",
             "See `RECORDING.md` for the how-to.",
             "",
             "## How to read",
             "",
             "- **RoGS-SLAM**: “rogs-slam” (rhymes with *dogs*).",
             "- **pt2**: “P-T-two”.  **p90**: “P ninety”.  **office0**: “office zero”.",
             "- **0.0806**: “zero point zero eight zero six”.  **0.368**: “zero point three six eight”.",
             "- **BinGO620**: “B-I-N-G-O six-two-zero”.",
             "- Words in *[square brackets]* are not read; they are stage directions.",
             "- `—` = a short pause (about half a second). Speak at a calm, steady pace; do not rush.",
             "",
             "---", ""]
    onscreen = {
        1: "full-screen BONN balloon footage (a mover crosses the scene) → title card: RoGS-SLAM slides in, "
           "two stat tiles count up 39–147 cm and ≈1.5 cm",
        2: "BONN balloon frame with the dynamic mask fading in, then greyed out and crossed out "
           "(detect & discard) | the same frame with animated optical-flow arrows and a soft blue weight tint "
           "(trust by consistency)",
        3: "Fig. 1 with the K, R, D, L component boxes highlighted in turn → Fig. 2 with the five boxes "
           "highlighted in turn (observed flow, rigid flow, disagreement, e_flow, static confidence s)",
        4: "Fig. 3 five panels wipe in left to right, slow push-in on the vanilla ghost-trail panel, "
           "then four stat cards slide up and count (2.2–2.3 cm, 86–147 cm, 4.0 GB, 12.1 → 3.1)",
        5: "factorial bar chart redrawn: 5 sequence groups grow bar by bar; badge slides in: "
           "120 runs · 0 of 5 sequences support all three components",
        6: "same-flow bar chart (vanilla / naive p90 / ours) grows group by group, pt2 callout "
           "“naive p90: 51.07 vs 45.37 cm”, then two tally cards count 2 of 4 and 4 of 4 with per-sequence ticks",
        7: "three endpoint panels redraw: bars extend from zero, values count (+0.0806, −0.0248, −1.42); "
           "banner slides in: “A pose claim must name its endpoint.”",
        8: "boundary scatter (18 + 5 held-out points) pops in, τ line and band appear → closing card: "
           "3.82 vs 0.368 cm, “We claim no state-of-the-art accuracy.”, Thank you, GitHub URL typed on",
    }
    for seg in SEGMENTS:
        text = " ".join(seg["cues"])
        wc = len(text.split())
        lines += [f"## Segment {seg['id']}  ·  target ≈ {seg['target']} s  ·  {wc} words", "",
                  "> " + text, "",
                  f"*[On screen: {onscreen[seg['id']]}]*", ""]
    lines += ["---", "", f"Total: {total_words} words.", ""]
    (ROOT / "NARRATION.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote NARRATION.md ({total_words} words)")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mode", choices=["silent", "final"], default="final")
    ap.add_argument("--write-narration", action="store_true")
    ap.add_argument("--no-encode", action="store_true", help="layout/sanity only")
    ap.add_argument("--stills", default="", help="comma separated times (s); write review/stills/*.png")
    args = ap.parse_args()

    if args.write_narration:
        write_narration()
        return

    for d in (ASSETS, OUT, REVIEW):
        d.mkdir(exist_ok=True)

    if args.stills:
        times = [float(x) for x in args.stills.split(",")]
        timings, total, _ = compute_timeline("silent")
        sd = REVIEW / "stills"
        sd.mkdir(parents=True, exist_ok=True)
        for tt in times:
            img = render_frame(tt, timings)
            img.save(sd / f"still_{tt:06.2f}.png")
        print(f"wrote {len(times)} stills to {sd}")
        return

    timings, total, missing = compute_timeline(args.mode)
    print(f"mode={args.mode}  segments={len(timings)}  total={total:.1f}s")
    for st in timings:
        print(f"  seg {st.seg['id']}: t0={st.t0:6.1f}  dur={st.dur:5.1f}  "
              f"audio={st.audio_dur:5.1f}  src={st.src}")

    if args.mode == "final" and missing:
        print("\nMISSING recordings for segments: " + ", ".join(f"seg{i:02d}" for i in missing))
        print("Put them in audio/ as segNN.wav (or .m4a), then re-run --mode final.")
        print("For a silent layout check run --mode silent (output out/preview_silent.mp4).")
        sys.exit(2)
    if total > 135:
        print(f"WARNING: total {total:.1f}s exceeds 135s; narration is too slow or too long.")

    if args.mode == "final":
        wav = OUT / "_audio_mix.wav"
        rows, gain, peak = build_audio_track(timings, total, wav)
        rep = ["# Audio report (final build)", "",
               f"total {total:.2f} s · mix gain {gain:.2f}× · peak {peak:.3f}", "",
               "| seg | file | raw s | trimmed s | peak | rms dBFS | seg gain |", "|---|---|---|---|---|---|---|"]
        for r in rows:
            rep.append(f"| {r['seg']} | {r['file']} | {r['raw_s']} | {r['trimmed_s']} | {r['peak']} | {r['rms_db']} | {r['seg_gain']}× |")
        (REVIEW / "audio_report.md").write_text("\n".join(rep) + "\n")
        out_path = OUT / "826_MPV.mp4"
    else:
        wav = None
        out_path = OUT / "preview_silent.mp4"

    if args.no_encode:
        return

    n = encode(timings, total, out_path, wav)
    print(f"encoded {n} frames -> {out_path} ({out_path.stat().st_size/1e6:.1f} MB)")
    rep_path = REVIEW / f"ffprobe_{out_path.stem}.json"
    rep = check_output(out_path, args.mode, rep_path)
    sheet = REVIEW / f"contact_{out_path.stem}.jpg"
    contact_sheet(out_path, sheet)
    print(f"contact sheet: {sheet}")
    if args.mode == "final" and wav and wav.exists():
        wav.unlink()        # keep the build dir clean; the mp4 carries the audio
    print("ALL PASS" if rep["all_pass"] else "CHECK FAILED -- see report")


if __name__ == "__main__":
    main()
