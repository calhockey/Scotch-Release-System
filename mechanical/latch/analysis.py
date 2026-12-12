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
# pawl release torque = N*r_p*(mu + tan(beta)) ; solenoid force = that / r_s + pawl spring
DESIGNS = {
    "A: cabinet lock as bought": dict(a=10.0, r_c=10.0, r_p=15.0, r_s=25.0, mu=0.25, beta=5.0, spring=1.5, ratio=1.0),
    "B: this model (sliding pawl)": dict(a=p.lever_a(), r_c=p.CATCH_R, r_p=p.PAWL_ARM, r_s=p.PAWL_TAIL, mu=0.15, beta=p.PAWL_LOCK_ANGLE, spring=1.0, ratio=1.0),
    "C: B + roller on pawl tip": dict(a=p.lever_a(), r_c=p.CATCH_R, r_p=p.PAWL_ARM, r_s=p.PAWL_TAIL, mu=0.02, beta=p.PAWL_LOCK_ANGLE, spring=1.0, ratio=1.0),
    "D: B + 3-ring stage (1:15)": dict(a=p.lever_a(), r_c=p.CATCH_R, r_p=p.PAWL_ARM, r_s=p.PAWL_TAIL, mu=0.15, beta=p.PAWL_LOCK_ANGLE, spring=1.0, ratio=1 / 15),
}


def solenoid_force(F, d):
    N = F * d["ratio"] * d["a"] / d["r_c"]
    T = N * d["r_p"] * (d["mu"] + math.tan(math.radians(d["beta"])))
    return T / d["r_s"] + d["spring"], N


def max_releasable(F_sol, d):
    k = d["ratio"] * d["a"] / d["r_c"] * d["r_p"] * (d["mu"] + math.tan(math.radians(d["beta"]))) / d["r_s"]
    return max(F_sol - d["spring"], 0) / k


SOL_NOMINAL_N = 5.0    # JF-0530B class, 12 V, ~5 mm stroke (listed 5 N at 10 mm; ASSUMED similar at 5 mm)
SOL_OVERDRIVE = (20.0 / 12.0) ** 2  # force ~ I^2: 20 V cap dump into a 12 V coil


def solenoid_stroke():
    return p.PAWL_TAIL * math.sin(math.radians(p.PAWL_RELEASE_ROT))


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
COIL_R = 12.0      # ohm, 12 V / 1 A JF-0530B variant (ASSUMED; 0.3 A variants exist)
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
    print(f"Solenoid stroke at the pawl tail: {solenoid_stroke():.1f} mm")
    print("| Design | Pawl load at 300 N | Solenoid force at 300 N | Max release, 5 N solenoid | Max release, 14 N overdriven |")
    print("|---|---|---|---|---|")
    for name, d in DESIGNS.items():
        f, N = solenoid_force(DESIGN_RELEASE_N, d)
        print(f"| {name} | {N:.0f} N | {f:.1f} N | {max_releasable(SOL_NOMINAL_N, d):.0f} N | {max_releasable(SOL_NOMINAL_N*SOL_OVERDRIVE, d):.0f} N |")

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

    # Chart 2: solenoid force vs line load
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    Fs = [i * 5 for i in range(0, 121)]
    colors = [orange, blue, aqua, yellow]
    for (name, d), c in zip(DESIGNS.items(), colors):
        ys = [solenoid_force(F, d)[0] for F in Fs]
        ax.plot(Fs, ys, color=c, lw=2, label=name)
    for val, lab in [(SOL_NOMINAL_N, "small 12 V solenoid, ~5 N"),
                     (SOL_NOMINAL_N * SOL_OVERDRIVE, "same, 20 V cap overdrive, ~14 N")]:
        ax.axhline(val, color="#666666", ls=":", lw=1.2)
        ax.text(598, val * 1.06, lab, ha="right", va="bottom", fontsize=9.5, color=text)
    ax.axvline(DESIGN_RELEASE_N, color="#666666", ls="--", lw=1.0)
    ax.text(DESIGN_RELEASE_N + 6, 0.6, "design\nrelease load", fontsize=9.5, color=text, va="bottom")
    ax.set_yscale("log")
    ax.set_ylim(0.5, 200)
    ax.set_xlim(0, 600)
    ax.set_xlabel("Line load on the tape loop (N)")
    ax.set_ylabel("Solenoid pull needed to release (N, log)")
    ax.set_title("Release force: geometry and a leverage stage matter more than the solenoid", loc="left", color=text)
    ax.grid(color=grid, lw=0.8, which="major")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(RENDERS, "release_force.png"))
    plt.close(fig)
    print("wrote charts to", RENDERS)


if __name__ == "__main__":
    main()
