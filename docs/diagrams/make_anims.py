#!/usr/bin/env python3
"""Generate the animated SVG diagrams used in the top-level README.

    python3 docs/diagrams/make_anims.py

Writes rigging.svg (one Scotch unit on the curtain line, armed and fired from
the Porterhouse) and retrieval.svg (release, then haul the curtain line in so
the stopper sweeps the units into a stack). Both are plain SVG with CSS
keyframes, so they animate inside a GitHub README with no scripts.

Drawing references:
- Roller biner: a pear-shaped aluminium carabiner with a ball-bearing sheave
  built into its narrow end (Petzl Rollclip, DMM Revolver, Spider Rollex).
  On the curtain line it hangs narrow end up, so the line runs over the
  sheave inside the frame, and the dogbone clips into the wide basket.
- Highline: 25 mm flat webbing, a main line with a backup line taped to it
  about every metre (the backup hangs in shallow loops between tape wraps).
  Sections are joined by soft shackles through sewn end loops; that joint is
  what the Scotch hook holds.
"""
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent
INK = "#1f2933"
MUTED = "#6b7785"
CURTAIN = "#2563eb"
MAIN = "#f59e0b"
MAIN_EDGE = "#b45309"
BACKUP = "#0f766e"
ARM = "#f59e0b"
FIRE = "#dc2626"
OK = "#16a34a"
DOGBONE = "#7c3aed"
FONT = "font-family='Helvetica, Arial, sans-serif'"

DEFS = f"""<defs>
<linearGradient id='alu' x1='0' x2='1'><stop offset='0' stop-color='#eef1f5'/><stop offset='0.5' stop-color='#b8c0cb'/><stop offset='1' stop-color='#8e98a6'/></linearGradient>
<linearGradient id='petg' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#f4f7fb'/><stop offset='1' stop-color='#d5dde7'/></linearGradient>
<linearGradient id='sky' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#f3f7fc'/><stop offset='1' stop-color='#fbfaf7'/></linearGradient>
<linearGradient id='rock' x1='0' x2='1'><stop offset='0' stop-color='#a8a29e'/><stop offset='1' stop-color='#78716c'/></linearGradient>
<radialGradient id='ledglow'><stop offset='0' stop-color='#fff' stop-opacity='0.9'/><stop offset='1' stop-color='#fff' stop-opacity='0'/></radialGradient>
</defs>"""


def pct(t, total):
    return f"{100 * t / total:.2f}%"


def opacity_steps(name, total, on_from, on_to, fade=0.15):
    a = max(on_from - fade, 0)
    b = min(on_to + fade, total)
    return (
        f"@keyframes {name} {{ 0%, {pct(a, total)} {{ opacity: 0 }} "
        f"{pct(on_from, total)}, {pct(on_to, total)} {{ opacity: 1 }} "
        f"{pct(b, total)}, 100% {{ opacity: 0 }} }}"
    )


def caption_block(captions, total, x, y, prefix):
    css, svg = [], []
    for i, (t0, t1, text) in enumerate(captions):
        name = f"{prefix}{i}"
        css.append(opacity_steps(name, total, t0, t1))
        css.append(f".{name} {{ animation: {name} {total}s linear infinite; opacity: 0 }}")
        svg.append(
            f"<text class='{name}' x='{x}' y='{y}' text-anchor='middle' {FONT} "
            f"font-size='19' font-weight='600' fill='{INK}'>{text}</text>"
        )
    return css, svg


# ------------------------------------------------------------------ geometry
def quad(p0, c, p1, t):
    u = 1 - t
    return (u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0],
            u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1])


def quad_tangent(p0, c, p1, t):
    dx = 2 * (1 - t) * (c[0] - p0[0]) + 2 * t * (p1[0] - c[0])
    dy = 2 * (1 - t) * (c[1] - p0[1]) + 2 * t * (p1[1] - c[1])
    return math.degrees(math.atan2(dy, dx))


def highline(points, sag, tape_every=70, joints=(), scale=1.0):
    """Main + backup webbing through `points`, sagging `sag` px between them,
    with tape wraps and soft-shackle joints at the indexes in `joints`."""
    segs = []
    for a, b in zip(points, points[1:]):
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 2 * sag)
        segs.append((a, c, b))
    tapes = []
    for a, c, b in segs:
        n = max(2, round(math.dist(a, b) / tape_every))
        for k in range(n + 1):
            t = k / n
            tapes.append((quad(a, c, b, t), quad_tangent(a, c, b, t)))
    main_d = f"M {points[0][0]:.1f} {points[0][1]:.1f} " + " ".join(
        f"Q {c[0]:.1f} {c[1]:.1f} {b[0]:.1f} {b[1]:.1f}" for a, c, b in segs)
    off = 3.5 * scale
    back = []
    for (p, _), (q, _) in zip(tapes, tapes[1:]):
        if math.dist(p, q) < 1:
            continue
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2 + 9 * scale
        back.append(f"M {p[0]:.1f} {p[1] + off:.1f} Q {mx:.1f} {my + off:.1f} {q[0]:.1f} {q[1] + off:.1f}")
    w = 7 * scale
    s = [
        f"<path d='{' '.join(back)}' fill='none' stroke='{BACKUP}' stroke-width='{4 * scale:.1f}' stroke-linecap='round'/>",
        f"<path d='{main_d}' fill='none' stroke='{MAIN_EDGE}' stroke-width='{w + 2:.1f}' stroke-linecap='round'/>",
        f"<path d='{main_d}' fill='none' stroke='{MAIN}' stroke-width='{w - 1:.1f}' stroke-linecap='round'/>",
    ]
    for (x, y), ang in tapes:
        s.append(
            f"<rect x='{-2 * scale:.1f}' y='{-6 * scale:.1f}' width='{4 * scale:.1f}' height='{14 * scale:.1f}' "
            f"rx='1' fill='#f8fafc' stroke='#94a3b8' stroke-width='0.8' "
            f"transform='translate({x:.1f} {y:.1f}) rotate({ang:.1f})'/>")
    for j in joints:
        x, y = points[j]
        s.append(shackle_joint(x, y, scale if scale < 1 else 1.0))
    return "\n".join(s)


def shackle_joint(x, y, s=1.0):
    """Two sewn webbing loops linked by a double-wrapped soft shackle."""
    return (
        f"<g transform='translate({x:.1f} {y:.1f}) scale({s})'>"
        f"<ellipse cx='-7' cy='0' rx='8' ry='5' fill='none' stroke='{MAIN_EDGE}' stroke-width='3'/>"
        f"<ellipse cx='7' cy='0' rx='8' ry='5' fill='none' stroke='{MAIN_EDGE}' stroke-width='3'/>"
        f"<ellipse cx='0' cy='0' rx='4.5' ry='8' fill='none' stroke='#334155' stroke-width='3.2'/>"
        f"<ellipse cx='1.5' cy='0' rx='4.5' ry='8' fill='none' stroke='#64748b' stroke-width='2'/>"
        f"<circle cx='0' cy='-9' r='2.6' fill='#334155'/>"
        f"</g>"
    )


# -------------------------------------------------------------------- parts
def roller_biner():
    """Local coords: (0,0) is where the curtain line sits on the sheave."""
    frame = "M -9 -4 A 11 11 0 0 1 11 -4 L 21 42 A 21 21 0 0 1 -21 42 Z"
    return (
        f"<path d='{frame}' fill='none' stroke='#475569' stroke-width='8.5' stroke-linejoin='round'/>"
        f"<path d='{frame}' fill='none' stroke='url(#alu)' stroke-width='5.5' stroke-linejoin='round'/>"
        # gate (right side) and screw sleeve
        f"<line x1='12.5' y1='3' x2='21' y2='40' stroke='#f8fafc' stroke-width='3'/>"
        f"<line x1='12' y1='3' x2='20.5' y2='40' stroke='#64748b' stroke-width='1.2'/>"
        f"<rect x='14.5' y='20' width='7' height='13' rx='2' fill='#0ea5e9' stroke='#0c4a6e' stroke-width='1' transform='rotate(-12 18 26)'/>"
        # sheave on bearings
        f"<circle cx='0' cy='6' r='6.5' fill='#cbd5e1' stroke='#334155' stroke-width='2'/>"
        f"<circle cx='0' cy='6' r='4.2' fill='none' stroke='#94a3b8' stroke-width='0.8'/>"
        f"<circle cx='0' cy='6' r='2.2' fill='#334155'/>"
    )


def dogbone(y0, y1):
    """Spliced Dyneema dogbone from y0 (top eye) to y1 (bottom eye)."""
    return (
        f"<ellipse cx='0' cy='{y0 + 9}' rx='7' ry='11' fill='none' stroke='{DOGBONE}' stroke-width='3.5'/>"
        f"<path d='M -2.5 {y0 + 19} L -1.5 {y0 + 45} L 1.5 {y0 + 45} L 2.5 {y0 + 19} Z' fill='{DOGBONE}'/>"
        f"<line x1='0' y1='{y0 + 20}' x2='0' y2='{y1 - 20}' stroke='{DOGBONE}' stroke-width='3.5'/>"
        f"<line x1='0' y1='{y0 + 22}' x2='0' y2='{y1 - 22}' stroke='#c4b5fd' stroke-width='1' stroke-dasharray='3 4'/>"
        f"<path d='M -2.5 {y1 - 19} L -1.5 {y1 - 45} L 1.5 {y1 - 45} L 2.5 {y1 - 19} Z' fill='{DOGBONE}'/>"
        f"<ellipse cx='0' cy='{y1 - 9}' rx='7' ry='11' fill='none' stroke='{DOGBONE}' stroke-width='3.5'/>"
    )


BOX_W, BOX_H = 110, 80
PIVOT = (12, BOX_H)  # relative to the box's top-centre
JAW = (PIVOT[0] - 14, PIVOT[1] + 32)  # where the shackle bundle sits


def scotch_box(detail=True):
    """Local coords: (0,0) is the top-centre of the box."""
    w, h = BOX_W, BOX_H
    s = [
        # lug + antenna
        f"<path d='M -11 2 L -11 -9 A 11 11 0 0 1 11 -9 L 11 2 Z' fill='#cbd5e1' stroke='{INK}' stroke-width='2'/>",
        f"<circle cx='0' cy='-9' r='4.5' fill='#fbfaf7' stroke='{INK}' stroke-width='1.5'/>",
        f"<rect x='{w / 2 - 20}' y='-24' width='8' height='24' rx='3' fill='#334155'/>",
        f"<path d='M {w / 2 - 20} -20 l 8 3 M {w / 2 - 20} -14 l 8 3 M {w / 2 - 20} -8 l 8 3' stroke='#94a3b8' stroke-width='1'/>",
        # body
        f"<rect x='{-w / 2}' y='0' width='{w}' height='{h}' rx='10' fill='url(#petg)' stroke='{INK}' stroke-width='2.5'/>",
        f"<line x1='{-w / 2 + 4}' y1='{h - 14}' x2='{w / 2 - 4}' y2='{h - 14}' stroke='#94a3b8' stroke-width='1'/>",
    ]
    for sx in (-w / 2 + 8, w / 2 - 8):
        for sy in (8, h - 7):
            s.append(f"<circle cx='{sx}' cy='{sy}' r='2.2' fill='#94a3b8' stroke='#475569' stroke-width='0.8'/>")
    if detail:
        s.append(f"<text x='{-w / 2 + 16}' y='27' {FONT} font-size='15' font-weight='700' fill='{INK}'>SCOTCH</text>")
        s.append(f"<text x='{-w / 2 + 16}' y='44' {FONT} font-size='10' fill='{MUTED}'>Heltec V4 · LiPo</text>")
        s.append(f"<text x='{-w / 2 + 16}' y='57' {FONT} font-size='10' fill='{MUTED}'>solenoid latch</text>")
    s.append(f"<rect x='{-w / 2 - 2}' y='30' width='4' height='12' rx='1.5' fill='#334155'/>")  # USB-C
    s.append(f"<circle cx='{w / 2 - 20}' cy='16' r='9' fill='url(#ledglow)'/>")
    s.append(f"<circle class='led' cx='{w / 2 - 20}' cy='16' r='5.5' fill='{OK}' stroke='{INK}' stroke-width='1.2'/>")
    return "\n".join(s)


def hook(cls):
    """Stainless hook jaw; local coords origin at the pivot."""
    j = JAW[1] - PIVOT[1]
    d = f"M 0 0 L 0 {j - 2} Q 0 {j + 8} -10 {j + 8} L -30 {j + 6} L -30 {j - 4}"
    return (
        f"<g class='{cls}'>"
        f"<path d='{d}' fill='none' stroke='#334155' stroke-width='8' stroke-linejoin='round' stroke-linecap='round'/>"
        f"<path d='{d}' fill='none' stroke='#cbd5e1' stroke-width='4' stroke-linejoin='round' stroke-linecap='round'/>"
        f"</g>"
        f"<circle cx='0' cy='0' r='4.5' fill='#94a3b8' stroke='{INK}' stroke-width='1.5'/>"
        f"<path d='M -22 -2 L -22 8 L -38 8' fill='none' stroke='#475569' stroke-width='3' stroke-linecap='round'/>"
    )


def unit(x, y, scale, drop_len, sway_cls, hook_cls, detail=True, extra_cls=""):
    """A whole hanging Scotch: roller biner on the line at (x, y)."""
    box_top = 60 + drop_len
    return (
        f"<g class='{extra_cls}'><g transform='translate({x} {y}) scale({scale})'><g class='{sway_cls}'>"
        f"{dogbone(48, box_top - 6)}"
        f"{roller_biner()}"
        f"<g transform='translate(0 {box_top})'>{scotch_box(detail)}"
        f"<g transform='translate({PIVOT[0]} {PIVOT[1]})'>{hook(hook_cls)}</g></g>"
        f"</g></g></g>"
    )


def unit_jaw(x, y, scale, drop_len):
    box_top = 60 + drop_len
    return (x + scale * JAW[0], y + scale * (box_top + JAW[1]))


def curtain_line(x0, y0, x1, y1):
    return (
        f"<line x1='{x0}' y1='{y0}' x2='{x1}' y2='{y1}' stroke='#1e3a8a' stroke-width='5' stroke-linecap='round'/>"
        f"<line x1='{x0}' y1='{y0}' x2='{x1}' y2='{y1}' stroke='{CURTAIN}' stroke-width='3.2' stroke-dasharray='5 3' stroke-linecap='round'/>"
    )


# ---------------------------------------------------------------- rigging.svg
def rigging():
    T = 12.0
    W, H = 900, 680
    LY0, LY1 = 70, 95

    def cy(x):
        return LY0 + (LY1 - LY0) * x / W

    bx = 470
    ly = cy(bx)
    drop = 190
    jx, jy = unit_jaw(bx, ly, 1.0, drop)
    box_top = ly + 60 + drop

    css = [
        f"@keyframes wavesArm {{ 0%, {pct(1.2, T)} {{ opacity: 0; stroke-dashoffset: 0 }} "
        f"{pct(1.3, T)} {{ opacity: 1 }} {pct(2.4, T)} {{ opacity: 1; stroke-dashoffset: -120 }} "
        f"{pct(2.5, T)}, 100% {{ opacity: 0 }} }}",
        f"@keyframes wavesFire {{ 0%, {pct(3.8, T)} {{ opacity: 0; stroke-dashoffset: 0 }} "
        f"{pct(3.9, T)} {{ opacity: 1 }} {pct(5.0, T)} {{ opacity: 1; stroke-dashoffset: -120 }} "
        f"{pct(5.1, T)}, 100% {{ opacity: 0 }} }}",
        f"@keyframes led {{ 0%, {pct(2.5, T)} {{ fill: {OK} }} {pct(2.55, T)}, {pct(5.1, T)} {{ fill: {ARM} }} "
        f"{pct(5.15, T)}, {pct(11.4, T)} {{ fill: {FIRE} }} {pct(11.5, T)}, 100% {{ fill: {OK} }} }}",
        f"@keyframes hook {{ 0%, {pct(5.1, T)} {{ transform: rotate(0deg) }} "
        f"{pct(5.45, T)}, {pct(11.2, T)} {{ transform: rotate(-46deg) }} "
        f"{pct(11.6, T)}, 100% {{ transform: rotate(0deg) }} }}",
        f"@keyframes drop {{ 0%, {pct(5.3, T)} {{ transform: translateY(0); opacity: 1 }} "
        f"{pct(6.8, T)} {{ transform: translateY(170px); opacity: 0 }} "
        f"{pct(11.4, T)} {{ transform: translateY(0); opacity: 0 }} "
        f"{pct(11.9, T)}, 100% {{ transform: translateY(0); opacity: 1 }} }}",
        f"@keyframes sway {{ 0%, {pct(5.3, T)} {{ transform: rotate(0deg) }} "
        f"{pct(5.9, T)} {{ transform: rotate(4deg) }} {pct(6.6, T)} {{ transform: rotate(-2.5deg) }} "
        f"{pct(7.3, T)} {{ transform: rotate(1deg) }} {pct(8.0, T)}, 100% {{ transform: rotate(0deg) }} }}",
        f"@keyframes fireBtn {{ 0%, {pct(3.4, T)} {{ fill: #fff }} {pct(3.5, T)}, {pct(4.4, T)} {{ fill: {FIRE} }} "
        f"{pct(4.5, T)}, 100% {{ fill: #fff }} }}",
        f"@keyframes armSw {{ 0%, {pct(1.0, T)} {{ transform: rotate(0deg) }} {pct(1.15, T)}, {pct(11.4, T)} "
        f"{{ transform: rotate(40deg) }} {pct(11.5, T)}, 100% {{ transform: rotate(0deg) }} }}",
        f".wArm {{ animation: wavesArm {T}s linear infinite; opacity: 0 }}",
        f".wFire {{ animation: wavesFire {T}s linear infinite; opacity: 0 }}",
        f".led {{ animation: led {T}s steps(1) infinite }}",
        f".hook {{ animation: hook {T}s ease-in-out infinite }}",
        f".hl {{ animation: drop {T}s ease-in infinite }}",
        f".sway {{ animation: sway {T}s ease-in-out infinite }}",
        f".fireBtn {{ animation: fireBtn {T}s steps(1) infinite }}",
        f".armSw {{ animation: armSw {T}s ease-out infinite }}",
    ]
    caps = [
        (0.0, 1.0, "Holding: the Scotch box carries the highline, no power used"),
        (1.2, 3.5, "ARM: the Porterhouse wakes every Scotch, each replies armed"),
        (3.8, 5.2, "FIRE (hold 1 s): all units get the same countdown"),
        (5.45, 9.0, "Released: the hook swings open, the highline drops free"),
        (9.2, 11.4, "Only webbing and soft shackles fall; the box stays on the curtain line"),
    ]
    ccss, csvg = caption_block(caps, T, W / 2, 662, "c")
    css += ccss

    s = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}'>",
         "<title>One Scotch unit hanging from the curtain line, armed and fired from the Porterhouse</title>",
         "<style>" + "\n".join(css) + "</style>", DEFS,
         f"<rect x='0' y='0' width='{W}' height='{H}' rx='16' fill='url(#sky)' stroke='#e5e1d8'/>"]
    s.append("<path d='M 0 600 C 150 560 260 590 380 570 S 640 540 900 585 L 900 680 L 0 680 Z' fill='#e7ece3'/>")
    s.append("<path d='M 0 630 C 180 600 300 625 450 610 S 720 590 900 620 L 900 680 L 0 680 Z' fill='#d9e2d3'/>")

    s.append(curtain_line(0, cy(0), W, cy(W)))
    s.append(f"<text x='660' y='{cy(660) - 16}' {FONT} font-size='15' fill='{CURTAIN}'>4 mm HMPE curtain line</text>")

    s.append("<g class='hl'>")
    s.append(highline([(-30, 470), (jx, jy), (930, 470)], sag=48, tape_every=60, joints=(1,)))
    s.append("</g>")

    s.append(unit(bx, ly, 1.0, drop, "sway", "hook"))

    def label(x, y, tx, ty, text, anchor="start", color=INK):
        s.append(f"<line x1='{tx}' y1='{ty}' x2='{x}' y2='{y}' stroke='{MUTED}' stroke-width='1.2' stroke-dasharray='4 3'/>")
        s.append(f"<text x='{tx + (6 if anchor == 'start' else -6)}' y='{ty + 5}' text-anchor='{anchor}' {FONT} font-size='15' fill='{color}'>{text}</text>")

    label(bx + 22, ly + 20, 560, ly + 34, "Roller biner")
    s.append(f"<text x='566' y='{ly + 56}' {FONT} font-size='12' fill='{MUTED}'>curtain line runs over a bearing sheave in its narrow end</text>")
    label(bx + 4, ly + 150, 560, ly + 150, "Spliced Dyneema dogbone (~400 mm)")
    label(bx + 10, box_top - 8, 590, box_top - 20, "Attachment point (lug)")
    label(bx - 55, box_top + 40, 330, box_top + 10, "Magic box: Scotch receiver", anchor="end")
    label(jx + 6, jy + 6, 590, jy - 28, "Hook jaw on the soft-shackle joint")
    s.append(f"<text x='30' y='{jy - 14}' {FONT} font-size='15' fill='{MAIN_EDGE}'>Highline: main webbing</text>")
    s.append(f"<text x='30' y='{jy + 4}' {FONT} font-size='13' fill='{BACKUP}'>+ backup, taped every ~1 m</text>")

    ox, oy = 70, 520
    s.append(f"<path d='M 0 {oy + 82} L 160 {oy + 82} L 178 {oy + 100} L 0 {oy + 100} Z' fill='url(#rock)'/>")
    s.append(f"<g stroke='{INK}' stroke-width='3' fill='none' stroke-linecap='round'>"
             f"<circle cx='{ox}' cy='{oy}' r='11'/>"
             f"<line x1='{ox}' y1='{oy + 11}' x2='{ox}' y2='{oy + 50}'/>"
             f"<line x1='{ox}' y1='{oy + 50}' x2='{ox - 13}' y2='{oy + 81}'/>"
             f"<line x1='{ox}' y1='{oy + 50}' x2='{ox + 13}' y2='{oy + 81}'/>"
             f"<line x1='{ox}' y1='{oy + 22}' x2='{ox + 30}' y2='{oy + 30}'/></g>")
    s.append(f"<g transform='translate({ox + 28} {oy + 8})'>"
             f"<rect x='0' y='0' width='34' height='46' rx='6' fill='#1f2937' stroke='{INK}' stroke-width='2'/>"
             f"<rect x='4' y='4' width='26' height='12' rx='2' fill='#0b3b5a'/>"
             f"<g transform='translate(10 30)'><line class='armSw' x1='0' y1='0' x2='0' y2='-9' stroke='{ARM}' stroke-width='4' stroke-linecap='round'/></g>"
             f"<circle class='fireBtn' cx='24' cy='32' r='6' fill='#fff' stroke='{FIRE}' stroke-width='2.5'/>"
             f"<line x1='28' y1='0' x2='28' y2='-16' stroke='{INK}' stroke-width='3' stroke-linecap='round'/></g>")
    s.append(f"<text x='190' y='{oy + 40}' {FONT} font-size='14' fill='{INK}'>Operator + Porterhouse remote</text>")
    s.append(f"<text x='190' y='{oy + 58}' {FONT} font-size='13' fill='{MUTED}'>(far away, 200 to 1000 m; not to scale)</text>")

    path = f"M {ox + 56} {oy - 12} Q 260 330 {bx + 39} {box_top - 30}"
    s.append(f"<path d='{path}' fill='none' stroke='#cbd5e1' stroke-width='1.5' stroke-dasharray='2 8'/>")
    s.append(f"<text x='118' y='300' {FONT} font-size='14' fill='{MUTED}'>LoRa 915 MHz</text>")
    s.append(f"<path class='wArm' d='{path}' fill='none' stroke='{ARM}' stroke-width='5' stroke-dasharray='14 16' stroke-linecap='round'/>")
    s.append(f"<path class='wFire' d='{path}' fill='none' stroke='{FIRE}' stroke-width='5' stroke-dasharray='14 16' stroke-linecap='round'/>")

    s += csvg
    s.append("</svg>")
    (OUT / "rigging.svg").write_text("\n".join(s) + "\n")


# -------------------------------------------------------------- retrieval.svg
def retrieval():
    T = 15.0
    W, H = 900, 440
    LY = 100
    SC = 0.5
    DROP = 130
    xs = [230, 400, 570, 740]
    pitch = BOX_W * SC + 4
    s0 = 70
    s1 = 828 - pitch * len(xs)
    tA, tB = 4.0, 11.5
    tFadeOut, tReset, tFadeIn = 13.8, 14.1, 14.4

    css = [
        f"@keyframes stop {{ 0%, {pct(tA, T)} {{ transform: translateX(0) }} "
        f"{pct(tB, T)}, {pct(tReset, T)} {{ transform: translateX({s1 - s0:.1f}px) }} "
        f"{pct(tReset + 0.01, T)}, 100% {{ transform: translateX(0) }} }}",
        f".stopper {{ animation: stop {T}s linear infinite }}",
    ]
    for i, x0 in enumerate(xs, start=1):
        final = s1 + pitch * i
        u = (x0 - pitch * i - s0) / (s1 - s0)
        tc = tA + u * (tB - tA)
        css.append(
            f"@keyframes u{i} {{ 0%, {pct(tc, T)} {{ transform: translateX(0) }} "
            f"{pct(tB, T)}, {pct(tReset, T)} {{ transform: translateX({final - x0:.1f}px) }} "
            f"{pct(tReset + 0.01, T)}, 100% {{ transform: translateX(0) }} }}")
        css.append(f".u{i} {{ animation: u{i} {T}s linear infinite }}")
    css += [
        f"@keyframes drop {{ 0%, {pct(2.0, T)} {{ transform: translateY(0); opacity: 1 }} "
        f"{pct(3.3, T)} {{ transform: translateY(110px); opacity: 0 }} "
        f"{pct(tFadeIn - 0.2, T)} {{ transform: translateY(0); opacity: 0 }} "
        f"{pct(tFadeIn, T)}, 100% {{ transform: translateY(0); opacity: 1 }} }}",
        f".hl {{ animation: drop {T}s ease-in infinite }}",
        f"@keyframes hook {{ 0%, {pct(1.8, T)} {{ transform: rotate(0deg) }} "
        f"{pct(2.1, T)}, {pct(tReset, T)} {{ transform: rotate(-46deg) }} "
        f"{pct(tReset + 0.01, T)}, 100% {{ transform: rotate(0deg) }} }}",
        f".hook {{ animation: hook {T}s ease-in-out infinite }}",
        f"@keyframes led {{ 0%, {pct(1.8, T)} {{ fill: {OK} }} {pct(1.81, T)}, {pct(tReset, T)} {{ fill: {FIRE} }} "
        f"{pct(tReset + 0.01, T)}, 100% {{ fill: {OK} }} }}",
        f".led {{ animation: led {T}s steps(1) infinite }}",
        f"@keyframes scene {{ 0%, {pct(tFadeOut, T)} {{ opacity: 1 }} {pct(tReset, T)} {{ opacity: 0 }} "
        f"{pct(tFadeIn, T)}, 100% {{ opacity: 1 }} }}",
        f".scene {{ animation: scene {T}s linear infinite }}",
        f"@keyframes haul {{ 0%, {pct(tA - 0.3, T)} {{ opacity: 0.25 }} {pct(tA, T)}, {pct(tB, T)} {{ opacity: 1 }} "
        f"{pct(tB + 0.3, T)}, 100% {{ opacity: 0.25 }} }}",
        f".haul {{ animation: haul {T}s linear infinite }}",
        f"@keyframes reel {{ 0%, {pct(tA, T)} {{ transform: rotate(0deg) }} {pct(tB, T)}, 100% {{ transform: rotate(1440deg) }} }}",
        f".reel {{ animation: reel {T}s linear infinite }}",
    ]
    caps = [
        (0.0, 1.7, "1. The highline hangs from the Scotch units along the curtain line"),
        (1.95, 3.8, "2. FIRE: every unit opens at the same instant and the highline drops"),
        (4.0, 8.0, "3. Haul the curtain line in from the near end"),
        (8.2, 13.6, "4. The stopper sweeps the units along; they stack up for collection"),
    ]
    ccss, csvg = caption_block(caps, T, W / 2, 422, "c")
    css += ccss

    s = [f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}'>",
         "<title>After release the curtain line is hauled in and the stopper stacks the Scotch units</title>",
         "<style>" + "\n".join(css) + "</style>", DEFS,
         f"<rect x='0' y='0' width='{W}' height='{H}' rx='16' fill='url(#sky)' stroke='#e5e1d8'/>",
         "<defs><clipPath id='near'><rect x='0' y='0' width='862' height='440'/></clipPath></defs>"]
    s.append("<path d='M 40 390 C 250 355 450 380 600 367 S 800 355 860 385 L 860 440 L 40 440 Z' fill='#dfe7d8'/>")
    s.append("<path d='M 0 70 L 34 70 L 44 110 L 38 170 L 52 260 L 44 340 L 60 440 L 0 440 Z' fill='url(#rock)'/>")
    s.append("<path d='M 900 70 L 862 70 L 852 120 L 860 200 L 846 290 L 858 360 L 842 440 L 900 440 Z' fill='url(#rock)'/>")
    s.append(f"<text x='10' y='60' {FONT} font-size='13' fill='{MUTED}'>far side</text>")
    s.append(f"<text x='890' y='60' text-anchor='end' {FONT} font-size='13' fill='{MUTED}'>near side</text>")

    s.append("<g class='scene'>")
    pts = [(44, 240)] + [unit_jaw(x, LY, SC, DROP) for x in xs] + [(856, 240)]
    s.append("<g class='hl'>")
    s.append(highline(pts, sag=22, tape_every=42, joints=range(1, len(xs) + 1), scale=0.6))
    s.append("<rect x='38' y='232' width='10' height='14' rx='2' fill='#475569'/>")
    s.append("<rect x='852' y='232' width='10' height='14' rx='2' fill='#475569'/>")
    s.append("</g>")

    s.append("<g clip-path='url(#near)'><g class='stopper'>")
    s.append(curtain_line(s0, LY, s0 + 1500, LY))
    s.append(f"<path d='M {s0 - 12} {LY - 9} L {s0 + 4} {LY - 9} L {s0 + 9} {LY} L {s0 + 4} {LY + 9} L {s0 - 12} {LY + 9} Z' "
             f"fill='#111827' stroke='#000' stroke-width='1'/>")
    s.append(f"<text x='{s0 - 4}' y='{LY - 18}' text-anchor='middle' {FONT} font-size='14' fill='{INK}'>stopper</text>")
    s.append("</g></g>")

    rx, ry = 872, LY + 6
    s.append(f"<g transform='translate({rx} {ry})'><g class='reel'>"
             f"<circle r='15' fill='#e2e8f0' stroke='{INK}' stroke-width='3'/>"
             f"<path d='M -11 0 L 11 0 M 0 -11 L 0 11' stroke='{INK}' stroke-width='2'/></g>"
             f"<circle r='3' fill='{INK}'/></g>")
    s.append(f"<g class='haul'><path d='M 700 {LY - 46} L 800 {LY - 46}' stroke='{CURTAIN}' stroke-width='3'/>"
             f"<path d='M 800 {LY - 53} L 814 {LY - 46} L 800 {LY - 39} Z' fill='{CURTAIN}'/>"
             f"<text x='700' y='{LY - 56}' {FONT} font-size='13' fill='{MUTED}'>haul in</text></g>")

    for i, x in enumerate(xs, start=1):
        s.append(unit(x, LY, SC, DROP, "", "hook", detail=False, extra_cls=f"u{i}"))
    s.append("</g>")
    s += csvg
    s.append("</svg>")
    (OUT / "retrieval.svg").write_text("\n".join(s) + "\n")


if __name__ == "__main__":
    rigging()
    retrieval()
    print("wrote", OUT / "rigging.svg", OUT / "retrieval.svg")
