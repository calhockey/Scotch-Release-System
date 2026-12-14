#!/usr/bin/env python3
"""Generate the animated SVG diagrams used in the top-level README.

    python3 docs/diagrams/make_anims.py

Writes rigging.svg (one Scotch unit on the curtain line, arm and fire from the
Porterhouse) and retrieval.svg (release, then haul the curtain line in so the
stopper sweeps the units into a stack). Both are plain SVG with CSS keyframes,
so they animate inside a GitHub README with no scripts.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent
INK = "#1f2933"
MUTED = "#6b7785"
CURTAIN = "#2563eb"
HIGHLINE = "#d97706"
ARM = "#f59e0b"
FIRE = "#dc2626"
OK = "#16a34a"
FONT = "font-family='Helvetica, Arial, sans-serif'"


def pct(t, total):
    return f"{100 * t / total:.2f}%"


def opacity_steps(name, total, on_from, on_to, fade=0.15):
    """Keyframes: invisible, fade in at on_from, fade out at on_to."""
    a = max(on_from - fade, 0)
    b = min(on_to + fade, total)
    return (
        f"@keyframes {name} {{ 0%, {pct(a, total)} {{ opacity: 0 }} "
        f"{pct(on_from, total)}, {pct(on_to, total)} {{ opacity: 1 }} "
        f"{pct(b, total)}, 100% {{ opacity: 0 }} }}"
    )


def caption_block(captions, total, x, y, cls_prefix):
    """captions: list of (start, end, text). Returns (css, svg)."""
    css, svg = [], []
    for i, (t0, t1, text) in enumerate(captions):
        name = f"{cls_prefix}{i}"
        css.append(opacity_steps(name, total, t0, t1))
        css.append(f".{name} {{ animation: {name} {total}s linear infinite; opacity: 0 }}")
        svg.append(
            f"<text class='{name}' x='{x}' y='{y}' text-anchor='middle' {FONT} "
            f"font-size='19' font-weight='600' fill='{INK}'>{text}</text>"
        )
    return css, svg


# ---------------------------------------------------------------- rigging.svg
def rigging():
    T = 12.0
    W, H = 900, 660
    # Curtain line: slight slope like the sketch.
    def cy(x):
        return 70 + 25 * x / W

    bx = 470  # unit centre
    ly = cy(bx)
    box_top, box_bot = 300, 380
    pivot = (bx + 10, box_bot)  # hook pivot
    hook_y = 412  # where the highline sits in the jaw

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
        f"{pct(6.6, T)} {{ transform: translateY(150px); opacity: 0 }} "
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
        f".hook {{ transform-box: view-box; transform-origin: {pivot[0]}px {pivot[1]}px; "
        f"animation: hook {T}s ease-in-out infinite }}",
        f".hl {{ animation: drop {T}s ease-in infinite }}",
        f".unit {{ transform-box: view-box; transform-origin: {bx}px {ly}px; animation: sway {T}s ease-in-out infinite }}",
        f".fireBtn {{ animation: fireBtn {T}s steps(1) infinite }}",
        f".armSw {{ transform-box: view-box; transform-origin: 108px 522px; animation: armSw {T}s ease-out infinite }}",
    ]

    caps = [
        (0.0, 1.0, "Holding: the Scotch box carries the highline, no power used"),
        (1.2, 3.5, "ARM: the Porterhouse wakes every Scotch, each replies armed"),
        (3.8, 5.2, "FIRE (hold 1 s): all units get the same countdown"),
        (5.4, 9.0, "Released: the hook swings open, the highline drops free"),
        (9.2, 11.4, "Nothing is left on the highline; the box stays on the curtain line"),
    ]
    ccss, csvg = caption_block(caps, T, W / 2, 640, "c")
    css += ccss

    s = []
    s.append(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}'>")
    s.append(f"<title>One Scotch unit hanging from the curtain line, armed and fired from the Porterhouse</title>")
    s.append("<style>" + "\n".join(css) + "</style>")
    s.append(f"<rect x='0' y='0' width='{W}' height='{H}' rx='16' fill='#fbfaf7' stroke='#e5e1d8'/>")

    # Curtain line
    s.append(f"<line x1='0' y1='{cy(0)}' x2='{W}' y2='{cy(W)}' stroke='{CURTAIN}' stroke-width='4'/>")
    s.append(f"<text x='660' y='{cy(660) - 18}' {FONT} font-size='16' fill='{CURTAIN}'>4 mm HMPE curtain line</text>")

    # Unit (sways together after release)
    s.append("<g class='unit'>")
    # roller biner: oval frame + roller wheel on the line
    s.append(f"<ellipse cx='{bx}' cy='{ly + 22}' rx='17' ry='30' fill='none' stroke='{INK}' stroke-width='4'/>")
    s.append(f"<circle cx='{bx}' cy='{ly + 3}' r='9' fill='#cbd5e1' stroke='{INK}' stroke-width='2.5'/>")
    s.append(f"<circle cx='{bx}' cy='{ly + 3}' r='2.5' fill='{INK}'/>")
    # dogbone: spliced eyes top and bottom
    s.append(f"<ellipse cx='{bx}' cy='{ly + 58}' rx='6' ry='10' fill='none' stroke='#7c3aed' stroke-width='3'/>")
    s.append(f"<line x1='{bx}' y1='{ly + 68}' x2='{bx}' y2='{box_top - 22}' stroke='#7c3aed' stroke-width='4'/>")
    s.append(f"<ellipse cx='{bx}' cy='{box_top - 12}' rx='6' ry='10' fill='none' stroke='#7c3aed' stroke-width='3'/>")
    # lug on the box
    s.append(f"<rect x='{bx - 8}' y='{box_top - 8}' width='16' height='10' rx='3' fill='{INK}'/>")
    # box
    s.append(f"<rect x='{bx - 55}' y='{box_top}' width='110' height='{box_bot - box_top}' rx='10' fill='#fff' stroke='{INK}' stroke-width='3'/>")
    s.append(f"<text x='{bx - 40}' y='{box_top + 30}' {FONT} font-size='15' font-weight='700' fill='{INK}'>SCOTCH</text>")
    s.append(f"<text x='{bx - 40}' y='{box_top + 50}' {FONT} font-size='11' fill='{MUTED}'>Heltec V4, LiPo</text>")
    s.append(f"<text x='{bx - 40}' y='{box_top + 64}' {FONT} font-size='11' fill='{MUTED}'>solenoid latch</text>")
    s.append(f"<circle class='led' cx='{bx + 38}' cy='{box_top + 18}' r='7' fill='{OK}' stroke='{INK}' stroke-width='1.5'/>")
    s.append(f"<line x1='{bx + 42}' y1='{box_top}' x2='{bx + 42}' y2='{box_top - 26}' stroke='{INK}' stroke-width='4' stroke-linecap='round'/>")
    # hook jaw below the box, pivot at bottom
    px, py = pivot
    s.append("<g class='hook'>")
    s.append(
        f"<path d='M {px} {py} L {px} {hook_y + 10} Q {px} {hook_y + 20} {px - 12} {hook_y + 20} "
        f"L {px - 26} {hook_y + 20} L {px - 26} {hook_y + 6}' fill='none' stroke='#475569' stroke-width='6' "
        f"stroke-linejoin='round' stroke-linecap='round'/>"
    )
    s.append("</g>")
    s.append(f"<circle cx='{px}' cy='{py}' r='4' fill='{INK}'/>")
    s.append("</g>")

    # Highline with its fibre joint in the jaw
    jx = px - 14
    s.append("<g class='hl'>")
    s.append(
        f"<path d='M -10 480 Q 200 {hook_y + 5} {jx} {hook_y + 12} Q 700 {hook_y + 5} 910 480' "
        f"fill='none' stroke='{HIGHLINE}' stroke-width='7' stroke-linecap='round'/>"
    )
    s.append(f"<rect x='{jx - 11}' y='{hook_y + 4}' width='22' height='16' rx='6' fill='#fde68a' stroke='{HIGHLINE}' stroke-width='2'/>")
    s.append("</g>")

    # Labels with leader lines (static)
    def label(x, y, tx, ty, text, anchor="start", color=INK):
        s.append(f"<line x1='{tx}' y1='{ty}' x2='{x}' y2='{y}' stroke='{MUTED}' stroke-width='1.5' stroke-dasharray='4 3'/>")
        s.append(f"<text x='{tx + (6 if anchor == 'start' else -6)}' y='{ty + 5}' text-anchor='{anchor}' {FONT} font-size='15' fill='{color}'>{text}</text>")

    label(bx + 18, ly + 22, 560, 150, "Roller biner")
    label(bx + 4, ly + 130, 560, 210, "Spliced dogbone (~400 mm)")
    label(bx + 8, box_top - 4, 560, 270, "Attachment point (lug)")
    label(bx - 55, box_top + 40, 330, 300, "Magic box: Scotch receiver", anchor="end")
    label(jx + 6, hook_y + 18, 560, 470, "Hook jaw on the highline's fibre joint")
    s.append(f"<text x='190' y='415' {FONT} font-size='15' fill='{HIGHLINE}'>Highline</text>")

    # Operator far away
    ox, oy = 70, 500
    s.append(f"<g stroke='{INK}' stroke-width='3' fill='none' stroke-linecap='round'>")
    s.append(f"<circle cx='{ox}' cy='{oy}' r='12'/>")
    s.append(f"<line x1='{ox}' y1='{oy + 12}' x2='{ox}' y2='{oy + 50}'/>")
    s.append(f"<line x1='{ox}' y1='{oy + 50}' x2='{ox - 14}' y2='{oy + 80}'/>")
    s.append(f"<line x1='{ox}' y1='{oy + 50}' x2='{ox + 14}' y2='{oy + 80}'/>")
    s.append(f"<line x1='{ox}' y1='{oy + 22}' x2='{ox + 30}' y2='{oy + 30}'/>")
    s.append("</g>")
    # Porterhouse remote with ARM switch + FIRE button
    s.append(f"<rect x='{ox + 28}' y='{oy + 10}' width='34' height='44' rx='5' fill='#fff' stroke='{INK}' stroke-width='2.5'/>")
    s.append(f"<line class='armSw' x1='108' y1='522' x2='108' y2='512' stroke='{ARM}' stroke-width='4' stroke-linecap='round'/>")
    s.append(f"<circle class='fireBtn' cx='{ox + 45}' cy='{oy + 40}' r='6' fill='#fff' stroke='{FIRE}' stroke-width='2.5'/>")
    s.append(f"<line x1='{ox + 55}' y1='{oy + 10}' x2='{ox + 55}' y2='{oy - 6}' stroke='{INK}' stroke-width='3' stroke-linecap='round'/>")
    s.append(f"<text x='{ox - 40}' y='{oy + 105}' {FONT} font-size='14' fill='{INK}'>Operator + Porterhouse remote</text>")
    s.append(f"<text x='{ox - 40}' y='{oy + 122}' {FONT} font-size='13' fill='{MUTED}'>(far away, 200 to 1000 m)</text>")

    # Radio waves along a path from remote antenna to box antenna
    path = f"M {ox + 55} {oy - 10} Q 250 300 {bx + 42} {box_top - 30}"
    s.append(f"<path d='{path}' fill='none' stroke='#cbd5e1' stroke-width='1.5' stroke-dasharray='2 8'/>")
    s.append(f"<text x='190' y='360' {FONT} font-size='14' fill='{MUTED}'>LoRa 915 MHz</text>")
    s.append(f"<path class='wArm' d='{path}' fill='none' stroke='{ARM}' stroke-width='5' stroke-dasharray='14 16' stroke-linecap='round'/>")
    s.append(f"<path class='wFire' d='{path}' fill='none' stroke='{FIRE}' stroke-width='5' stroke-dasharray='14 16' stroke-linecap='round'/>")

    s += csvg
    s.append("</svg>")
    (OUT / "rigging.svg").write_text("\n".join(s) + "\n")


# -------------------------------------------------------------- retrieval.svg
def retrieval():
    T = 15.0
    W, H = 900, 380
    LY = 90  # curtain line height
    xs = [210, 390, 570, 750]  # unit start positions
    s0, s1 = 50, 600  # stopper travel
    pitch = 44
    tA, tB = 4.0, 11.5  # haul phase
    tFadeOut, tReset, tFadeIn = 13.8, 14.1, 14.4

    def stopper_x(t):
        if t <= tA:
            return s0
        if t >= tB:
            return s1
        return s0 + (s1 - s0) * (t - tA) / (tB - tA)

    css = []
    # stopper
    css.append(
        f"@keyframes stop {{ 0%, {pct(tA, T)} {{ transform: translateX(0) }} "
        f"{pct(tB, T)}, {pct(tReset, T)} {{ transform: translateX({s1 - s0}px) }} "
        f"{pct(tReset + 0.01, T)}, 100% {{ transform: translateX(0) }} }}"
    )
    css.append(f".stopper {{ animation: stop {T}s linear infinite }}")
    # units
    for i, x0 in enumerate(xs, start=1):
        final = s1 + pitch * i
        u = (x0 - pitch * i - s0) / (s1 - s0)
        tc = tA + u * (tB - tA)
        d = final - x0
        css.append(
            f"@keyframes u{i} {{ 0%, {pct(tc, T)} {{ transform: translateX(0) }} "
            f"{pct(tB, T)}, {pct(tReset, T)} {{ transform: translateX({d}px) }} "
            f"{pct(tReset + 0.01, T)}, 100% {{ transform: translateX(0) }} }}"
        )
        css.append(f".u{i} {{ animation: u{i} {T}s linear infinite }}")
    # the dashes on the curtain line ride with the stopper group, so they show the line moving
    # highline drop
    css.append(
        f"@keyframes drop {{ 0%, {pct(2.0, T)} {{ transform: translateY(0); opacity: 1 }} "
        f"{pct(3.2, T)} {{ transform: translateY(120px); opacity: 0 }} "
        f"{pct(tFadeIn - 0.2, T)} {{ transform: translateY(0); opacity: 0 }} "
        f"{pct(tFadeIn, T)}, 100% {{ transform: translateY(0); opacity: 1 }} }}"
    )
    css.append(f".hl {{ animation: drop {T}s ease-in infinite }}")
    # hooks open on fire
    css.append(
        f"@keyframes hook {{ 0%, {pct(1.8, T)} {{ transform: rotate(0deg) }} "
        f"{pct(2.1, T)}, {pct(tReset, T)} {{ transform: rotate(-46deg) }} "
        f"{pct(tReset + 0.01, T)}, 100% {{ transform: rotate(0deg) }} }}"
    )
    css.append(
        f"@keyframes led {{ 0%, {pct(1.8, T)} {{ fill: {OK} }} {pct(1.81, T)}, {pct(tReset, T)} {{ fill: {FIRE} }} "
        f"{pct(tReset + 0.01, T)}, 100% {{ fill: {OK} }} }}"
    )
    css.append(f".led {{ animation: led {T}s steps(1) infinite }}")
    # whole-scene fade for the loop reset
    css.append(
        f"@keyframes scene {{ 0%, {pct(tFadeOut, T)} {{ opacity: 1 }} {pct(tReset, T)} {{ opacity: 0 }} "
        f"{pct(tFadeIn, T)}, 100% {{ opacity: 1 }} }}"
    )
    css.append(f".scene {{ animation: scene {T}s linear infinite }}")
    css.append(
        f"@keyframes haul {{ 0%, {pct(tA - 0.3, T)} {{ opacity: 0.25 }} {pct(tA, T)}, {pct(tB, T)} {{ opacity: 1 }} "
        f"{pct(tB + 0.3, T)}, 100% {{ opacity: 0.25 }} }}"
    )
    css.append(f".haul {{ animation: haul {T}s linear infinite }}")

    caps = [
        (0.0, 1.7, "1. The highline hangs from the Scotch units along the curtain line"),
        (1.9, 3.8, "2. FIRE: every unit opens at the same instant and the highline drops"),
        (4.0, 8.0, "3. Haul the curtain line in from the near end"),
        (8.2, 13.6, "4. The stopper sweeps the units along; they stack up for collection"),
    ]
    ccss, csvg = caption_block(caps, T, W / 2, 355, "c")
    css += ccss

    def unit_svg(cls, x):
        g = [f"<g class='{cls}'>"]
        g.append(f"<ellipse cx='{x}' cy='{LY + 12}' rx='9' ry='17' fill='none' stroke='{INK}' stroke-width='3'/>")
        g.append(f"<circle cx='{x}' cy='{LY + 2}' r='5' fill='#cbd5e1' stroke='{INK}' stroke-width='2'/>")
        g.append(f"<line x1='{x}' y1='{LY + 29}' x2='{x}' y2='{LY + 70}' stroke='#7c3aed' stroke-width='3'/>")
        g.append(f"<rect x='{x - 20}' y='{LY + 70}' width='40' height='44' rx='7' fill='#fff' stroke='{INK}' stroke-width='2.5'/>")
        g.append(f"<circle class='led' cx='{x + 10}' cy='{LY + 82}' r='4.5' fill='{OK}'/>")
        hx, hy = x + 6, LY + 114
        g.append(
            f"<path style='transform-box: view-box; transform-origin: {hx}px {hy}px; animation: hook {T}s ease-in-out infinite' "
            f"d='M {hx} {hy} L {hx} {hy + 14} Q {hx} {hy + 20} {hx - 7} {hy + 20} L {hx - 15} {hy + 20}' "
            f"fill='none' stroke='#475569' stroke-width='4' stroke-linecap='round' stroke-linejoin='round'/>"
        )
        g.append("</g>")
        return "\n".join(g)

    s = []
    s.append(f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {W} {H}' width='{W}' height='{H}'>")
    s.append("<title>After release the curtain line is hauled in and the stopper stacks the Scotch units</title>")
    s.append("<style>" + "\n".join(css) + "</style>")
    s.append(f"<rect x='0' y='0' width='{W}' height='{H}' rx='16' fill='#fbfaf7' stroke='#e5e1d8'/>")
    s.append("<defs><clipPath id='near'><rect x='0' y='0' width='860' height='400'/></clipPath></defs>")

    s.append("<g class='scene'>")
    # Highline hanging under the hooks (fibre joints at each unit)
    hy = LY + 134
    pts = " ".join(
        f"Q {(a + b) / 2} {hy + 45} {b - 9} {hy}" for a, b in zip([-60] + xs, xs + [960])
    )
    s.append("<g class='hl'>")
    s.append(f"<path d='M -60 {hy + 60} {pts}' fill='none' stroke='{HIGHLINE}' stroke-width='6' stroke-linecap='round'/>")
    for x in xs:
        s.append(f"<rect x='{x - 17}' y='{hy - 6}' width='16' height='12' rx='4' fill='#fde68a' stroke='{HIGHLINE}' stroke-width='1.5'/>")
    s.append("</g>")

    # Curtain line: travels with the stopper (its far end), clipped at the hauler
    s.append("<g clip-path='url(#near)'>")
    s.append("<g class='stopper'>")
    s.append(f"<line x1='{s0}' y1='{LY}' x2='{s0 + 1500}' y2='{LY}' stroke='{CURTAIN}' stroke-width='4'/>")
    s.append(f"<circle cx='{s0}' cy='{LY}' r='11' fill='{INK}'/>")
    s.append(f"<text x='{s0}' y='{LY - 22}' text-anchor='middle' {FONT} font-size='14' fill='{INK}'>stopper</text>")
    s.append(f"<line x1='{s0 + 14}' y1='{LY}' x2='{s0 + 1500}' y2='{LY}' stroke='#fff' stroke-width='2' stroke-dasharray='3 22'/>")
    s.append("</g>")
    s.append("</g>")

    # Hauler at the near end
    s.append(f"<circle cx='872' cy='{LY + 10}' r='14' fill='#fff' stroke='{INK}' stroke-width='3'/>")
    s.append(f"<circle cx='872' cy='{LY + 10}' r='3' fill='{INK}'/>")
    s.append(f"<text x='{W - 28}' y='{LY - 30}' text-anchor='end' {FONT} font-size='14' fill='{MUTED}'>near end: haul in</text>")
    s.append(f"<g class='haul'><path d='M 700 {LY - 48} L 800 {LY - 48}' stroke='{CURTAIN}' stroke-width='3'/>")
    s.append(f"<path d='M 800 {LY - 55} L 814 {LY - 48} L 800 {LY - 41} Z' fill='{CURTAIN}'/></g>")
    s.append(f"<text x='{s0 - 30}' y='{LY - 50}' {FONT} font-size='13' fill='{MUTED}'>far end</text>")

    for i, x in enumerate(xs, start=1):
        s.append(unit_svg(f"u{i}", x))
    s.append("</g>")

    s += csvg
    s.append("</svg>")
    (OUT / "retrieval.svg").write_text("\n".join(s) + "\n")


if __name__ == "__main__":
    rigging()
    retrieval()
    print("wrote", OUT / "rigging.svg", OUT / "retrieval.svg")
