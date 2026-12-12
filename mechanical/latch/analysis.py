"""Engineering estimates for the Scotch solenoid latch.

    python3 analysis.py      # prints the tables used in README.md, writes renders/*.png

Every input that is a guess is marked ASSUMED. Replace them with bench numbers.
"""

import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import params as p

HERE = os.path.dirname(os.path.abspath(__file__))
RENDERS = os.path.join(HERE, "renders")
G = 9.81

# ----------------------------------------------------------------------------- 1. loads
WEB_KG_M = 0.035        # per webbing, project brief: 30 to 40 g/m
N_WEBBINGS = 2          # main + backup both hang from the Scotch (ASSUMED)
DYN = 2.0               # dynamic factor: carabiner rolling, haul jerks, bounce (ASSUMED)
RHO_AIR = 1.2
CD_STRIP = 1.2          # flat strip broadside to the wind (ASSUMED)
WEB_W_M = 0.025

CASES = [  # (gap m, Scotch count)
    (200, 5),
    (500, 10),
    (1000, 10),
    (1000, 5),
    (1000, 50),
]


def spacing(gap, n):
    """Scotches split the gap into n+1 bays (anchors at both ends)."""
    return gap / (n + 1)


def static_load(s):
    return WEB_KG_M * N_WEBBINGS * G * s


def wind_load(s, v):
    q = 0.5 * RHO_AIR * v**2
    return q * CD_STRIP * WEB_W_M * N_WEBBINGS * s


DESIGN_RELEASE_N = 300.0  # must release cleanly at this line load
DESIGN_HOLD_N = 1000.0    # must hold this without slipping or breaking


# ----------------------------------------------------------------------------- 2. latch force chain
# F_line -> catch torque F*a -> pawl contact N = F*a/r_c
# pawl release torque = N*r_p*(mu + tan(beta)) ; force at the pawl tail = that / r_s + pawl spring
# with a sear: the pawl tail force becomes the sear's load, and the solenoid only trips the sear
_P = dict(a=p.lever_a(), r_c=p.CATCH_R, r_p=p.PAWL_ARM, r_s=p.PAWL_TAIL, beta=p.PAWL_LOCK_ANGLE, spring=1.0, ratio=1.0)
SEAR = dict(lever=0.5, mu=0.02, beta=3.0, spring=0.3)  # sear roller 5 mm from its pivot, solenoid 10 mm out
DESIGNS = {
    "A: cabinet lock as bought": dict(a=10.0, r_c=10.0, r_p=15.0, r_s=25.0, mu=0.25, beta=5.0, spring=1.5, ratio=1.0, stroke=4.0),
    "B: this model (sliding pawl)": dict(_P, mu=0.15, stroke=None),
    "C: B + roller on pawl tip": dict(_P, mu=0.02, stroke=None),
    "D: B + 3-ring stage (1:15)": dict(_P, mu=0.15, ratio=1 / 15, stroke=None),
    "E: C + sear stage in the box": dict(_P, mu=0.02, sear=SEAR, stroke=1.5),
}

# Solenoid: JF-0530B class (Adafruit 412 is one): 12 V, 40 ohm, 0.3 A, 5.5 mm stroke,
# 0.5 N at full stroke, 5 N when closed (core-electronics.com.au listing of ADA412).
# Force vs air gap x fitted as F0 * (x0 / (x + x0))^2 through those two points.
SOL_F0 = 5.0
SOL_X0 = 5.5 / (math.sqrt(SOL_F0 / 0.5) - 1)  # 2.54 mm
SOL_OVERDRIVE = (20.0 / 12.0) ** 2  # force ~ I^2: 20 V cap dump into the 12 V coil (optimistic near closed)


def solenoid_stroke():
    return p.PAWL_TAIL * math.sin(math.radians(p.PAWL_RELEASE_ROT))


def stroke_of(d):
    return d["stroke"] if d["stroke"] is not None else solenoid_stroke()


def solenoid_available(gap_mm, overdrive=False):
    """Force at the START of the stroke, where the release friction must be beaten."""
    f = SOL_F0 * (SOL_X0 / (gap_mm + SOL_X0)) ** 2
    return f * (SOL_OVERDRIVE if overdrive else 1.0)


def solenoid_force(F, d):
    N = F * d["ratio"] * d["a"] / d["r_c"]
    T = N * d["r_p"] * (d["mu"] + math.tan(math.radians(d["beta"])))
    f = T / d["r_s"] + d["spring"]
    s = d.get("sear")
    if s:
        f = f * s["lever"] * (s["mu"] + math.tan(math.radians(s["beta"]))) + s["spring"]
    return f, N


def max_releasable(F_sol, d):
    lo, hi = 0.0, 50000.0
    if solenoid_force(0.0, d)[0] > F_sol:
        return 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if solenoid_force(mid, d)[0] <= F_sol:
            lo = mid
        else:
            hi = mid
    return lo


# ----------------------------------------------------------------------------- 3. tape loop
TAPE_N_PER_CM = 250.0  # tesa 4590 and 4591 datasheets
TAPE_EPS_BREAK = 0.04  # tesa 4591 elongation at break
KNOCKDOWN = 0.35       # bends, overlap joint creep, abrasion, UV, ageing (ASSUMED, test it)


def loop_strength(turns):
    per_ply = TAPE_N_PER_CM * p.TAPE_W / 10.0
    raw = per_ply * 2 * turns
    return per_ply, raw, raw * KNOCKDOWN


def bend_strain(radius_mm, plies=1):
    return (plies * p.TAPE_T / 2) / radius_mm


# ----------------------------------------------------------------------------- 4. drive energy
COIL_R = 40.0      # ohm, Adafruit 412 / JF-0530B 12 V coil (0.3 A)
CAP_F = 2200e-6
CAP_V = 20.0
BOOST_EFF = 0.8
VBAT = 3.7
BATT_MAH = 3000.0  # ASSUMED 18650-class cell


def drive_numbers():
    E = 0.5 * CAP_F * CAP_V**2
    i_peak = CAP_V / COIL_R
    tau = COIL_R * CAP_F
    mah = E / BOOST_EFF / VBAT / 3.6
    # 5 V coil run straight off the cell
    r5 = 5.0
    i5 = VBAT / r5
    f5 = (VBAT / 5.0) ** 2
    mah5 = i5 * 0.1 / 3.6
    return dict(E=E, i_peak=i_peak, tau_ms=tau * 1e3, mah=mah, fires=BATT_MAH * 0.05 / mah,
                i5=i5, f5=f5, mah5=mah5)


# ----------------------------------------------------------------------------- report
def main():
    os.makedirs(RENDERS, exist_ok=True)
    print("## 1. Loads on one Scotch\n")
    print("| Gap | Scotches | Spacing | Static | x2 dynamic | Wind 5 m/s | Wind 10 m/s |")
    print("|---|---|---|---|---|---|---|")
    rows = []
    for gap, n in CASES:
        s = spacing(gap, n)
        st = static_load(s)
        rows.append((f"{gap} m / {n}", st, st * DYN, wind_load(s, 5), wind_load(s, 10)))
        print(f"| {gap} m | {n} | {s:.0f} m | {st:.0f} N | {st*DYN:.0f} N | {wind_load(s,5):.0f} N | {wind_load(s,10):.0f} N |")

    print("\n## 2. Solenoid force to release\n")
    print(f"Solenoid fit: F = {SOL_F0} N x ({SOL_X0:.2f} / (gap + {SOL_X0:.2f}))^2 at 12 V; x{SOL_OVERDRIVE:.1f} overdriven")
    print("| Design | Stroke | Needed at 300 N | Available 12 V | Available 20 V dump | Max release 12 V | Max release 20 V |")
    print("|---|---|---|---|---|---|---|")
    for name, d in DESIGNS.items():
        f, N = solenoid_force(DESIGN_RELEASE_N, d)
        st = stroke_of(d)
        a12, a20 = solenoid_available(st), solenoid_available(st, True)
        print(f"| {name} | {st:.1f} mm | {f:.2f} N | {a12:.2f} N | {a20:.2f} N | {max_releasable(a12, d):.0f} N | {max_releasable(a20, d):.0f} N |")

    print("\n## 3. TESA loop\n")
    for turns in (1, 2, 3, 4):
        per_ply, raw, kd = loop_strength(turns)
        print(f"{turns} turn(s): {2*turns} plies, raw {raw:.0f} N, after x{KNOCKDOWN} knockdown {kd:.0f} N, "
              f"SF on {DESIGN_RELEASE_N:.0f} N = {kd/DESIGN_RELEASE_N:.1f}")
    print("Bend strain in one ply (break at 4 %):")
    for label, r in [("7 mm rolled-tape toggle", p.TOGGLE_D / 2), ("webbing edge, ~1 mm", 1.0),
                     ("main+backup pack edge, ~2 mm", 2.0)]:
        print(f"  {label}: {bend_strain(r)*100:.1f} %")

    # toggle bearing on the catch slot, across the full tape width
    proj = p.STRIKE_D * p.TAPE_W
    print(f"Toggle bearing pressure at {DESIGN_RELEASE_N:.0f} N: {DESIGN_RELEASE_N/proj:.1f} MPa, at {DESIGN_HOLD_N:.0f} N: {DESIGN_HOLD_N/proj:.1f} MPa")
    print("\n## 4. Drive\n")
    d = drive_numbers()
    print(f"12 V coil, {CAP_F*1e6:.0f} uF charged to {CAP_V:.0f} V: {d['E']:.2f} J, peak {d['i_peak']:.2f} A, "
          f"tau {d['tau_ms']:.0f} ms, {d['mah']:.3f} mAh per fire, {d['fires']:.0f} fires per 5 % of a {BATT_MAH:.0f} mAh cell")
    print(f"5 V coil straight off the cell: {d['i5']:.2f} A, {d['f5']*100:.0f} % of rated force, {d['mah5']:.3f} mAh per 100 ms fire")

    charts(rows)


def charts(rows):
    blue, orange, aqua, yellow = "#257de0", "#f47230", "#00b894", "#f2a600"
    text, grid = "#191919", "#d9d9d9"
    plt.rcParams.update({"font.size": 11, "axes.edgecolor": "#999999", "axes.labelcolor": text,
                         "xtick.color": "#666666", "ytick.color": "#666666"})

    # Chart 1: loads per rig
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    labels = [r[0] for r in rows]
    series = [("Static weight", 1, blue), ("x2 dynamic", 2, orange), ("Wind 5 m/s", 3, aqua)]
    w = 0.26
    for k, (name, idx, c) in enumerate(series):
        xs = [i + (k - 1) * (w + 0.02) for i in range(len(rows))]
        ax.bar(xs, [r[idx] for r in rows], width=w, color=c, label=name, zorder=3)
    ax.axhline(DESIGN_RELEASE_N, color="#666666", ls="--", lw=1.2, zorder=2)
    ax.text(len(rows) - 0.55, DESIGN_RELEASE_N + 6, f"design release load {DESIGN_RELEASE_N:.0f} N",
            ha="right", va="bottom", color=text, fontsize=10)
    ax.set_xticks(range(len(rows)), labels)
    ax.set_xlabel("Gap / number of Scotches")
    ax.set_ylabel("Load on one Scotch (N)")
    ax.set_title("Load on each tape loop, main + backup webbing at 35 g/m", loc="left", color=text)
    ax.grid(axis="y", color=grid, lw=0.8, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(0, 360)
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.86))
    fig.tight_layout()
    fig.savefig(os.path.join(RENDERS, "loads.png"))
    plt.close(fig)

    # Chart 2: solenoid margin vs line load (20 V capacitor dump)
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    Fs = [i * 5 for i in range(1, 121)]
    violet = "#6a4ce2"
    colors = [orange, blue, aqua, yellow, violet]
    for (name, d), c in zip(DESIGNS.items(), colors):
        avail = solenoid_available(stroke_of(d), True)
        ys = [avail / solenoid_force(F, d)[0] for F in Fs]
        ax.plot(Fs, ys, color=c, lw=2, label=name)
    ax.axhline(1.0, color="#666666", ls="-", lw=1.0)
    ax.text(598, 1.04, "stalls below this line", ha="right", va="bottom", fontsize=9.5, color=text)
    ax.axhline(2.0, color="#666666", ls=":", lw=1.2)
    ax.text(598, 2.08, "2x margin wanted", ha="right", va="bottom", fontsize=9.5, color=text)
    ax.axvline(DESIGN_RELEASE_N, color="#666666", ls="--", lw=1.0)
    ax.text(DESIGN_RELEASE_N + 6, 0.035, "design release load", fontsize=9.5, color=text, va="bottom")
    ax.set_yscale("log")
    ax.set_ylim(0.03, 400)
    ax.set_xlim(0, 600)
    ax.set_xlabel("Line load on the tape loop (N)")
    ax.set_ylabel("Solenoid force available / needed (log)")
    ax.set_title("Small solenoid, 20 V capacitor dump: only the sear stage clears 2x at 300 N", loc="left", color=text)
    ax.grid(color=grid, lw=0.8, which="major")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper right", fontsize=9.5, ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(RENDERS, "release_force.png"))
    plt.close(fig)
    print("wrote charts to", RENDERS)


if __name__ == "__main__":
    main()
