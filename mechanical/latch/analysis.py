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

# Receivers sit every 50 m, with a few 100 m gaps in the middle of bigger lines (Cal, 2026-12-23).
CASES = [(50, 50), (50, 100), (100, 100)]  # the gap on each side of the receiver, m


def carried(left, right):
    """Length of line one receiver carries: half of each gap beside it."""
    return (left + right) / 2


def static_load(s):
    return WEB_KG_M * N_WEBBINGS * G * s


def wind_load(s, v):
    q = 0.5 * RHO_AIR * v**2
    return q * CD_STRIP * WEB_W_M * N_WEBBINGS * s


DESIGN_RELEASE_N = 400.0  # must release cleanly at this line load (Cal, 2026-12-23; was 300)
DESIGN_HOLD_N = 1000.0    # must hold this without slipping or breaking


# ----------------------------------------------------------------------------- 2. latch force chain
# F_line -> catch torque F*a -> pawl contact N = F*a/r_c
# pawl release torque = N*r_p*(mu + tan(beta)) ; force at the pawl tail = that / r_s + pawl spring
# with a sear: the pawl tail force becomes the sear's load, and the solenoid only trips the sear
# A to D drive a self-locking pawl directly (the v3 model, before the sear stage)
_P = dict(a=p.lever_a(), r_c=p.CATCH_R, r_p=p.PAWL_ARM, r_s=p.PAWL_TAIL, beta=p.PAWL_LOCK_ANGLE, spring=1.0, ratio=1.0)
DESIGNS = {
    "A: cabinet lock as bought": dict(a=10.0, r_c=10.0, r_p=15.0, r_s=25.0, mu=0.25, beta=5.0, spring=1.5, ratio=1.0, stroke=4.0),
    "B: v3 model, direct drive (sliding pawl)": dict(_P, mu=0.15, stroke=5.2),
    "C: B + roller on pawl tip": dict(_P, mu=0.02, stroke=5.2),
    "D: B + 3-ring stage (1:15)": dict(_P, mu=0.15, ratio=1 / 15, stroke=5.2),
    "E: sear stage (this model), bearing roller, sear pin greased": dict(sear_model=True, mu_rp=p.SEAR_ROLLER_MU, mu_sp=0.15),
    "E: same, sear pin dry": dict(sear_model=True, mu_rp=p.SEAR_ROLLER_MU, mu_sp=0.25),
    "E: worst case: dry, 60 C coil, pawl tip bearing at the rim": dict(sear_model=True, mu_rp=p.SEAR_ROLLER_MU, mu_sp=0.25, f=1.0, derate=0.75),
    "E: fallback, plain roller on a dry pin": dict(sear_model=True, mu_rp=0.25, mu_sp=0.25),
}

# ----------------------------------------------------------------------------- 2b. sear stage (2026-12-21)
# The pawl is load-opening: its tip bears on a locking face turned back
# NOTCH_FACE_TILT, at the nose point, so the line load turns it OPEN with
#   M_open = (C - P) x N (n_f - mu u_f)
# A roller on the sear sits on a ledge at the tail end and holds it, with
#   F_sear = M_open / ((C0 - P) x n_ledge)        (worst case: mu_tip = 0)
# Tripping the sear means rolling it SEAR_E along the ledge and over the tail's
# corner. The roller's load line starts SEAR_LOCK past the sear pin and moves
# away from it as the roller rolls, so its lever arm h grows from 0.38 mm to
# about 1.4 mm at the corner, then falls again as the roller goes over:
#   M_trip = F_sear (h + rho mu_rp r_pin / r_roller) + R mu_sp r_sear_pin + sear spring
#   R = the sear pin's load: the roller's push and the solenoid's, added as vectors
#   F_solenoid = M_trip / (S_x - plunger_x)
# The solenoid gets stronger as its gap closes, so what counts is the worst
# ratio of available to needed force anywhere in the stroke, not the first push.
PSPRING_NMM = 3.0     # pawl spring torque, latched (ASSUMED: spec it this light, the sear holds the pawl)
SSPRING_NMM = 2.0     # sear spring torque at the trip point (ASSUMED)
MU_TIP = 0.15         # pawl tip on the locking face, hardened stainless with dry-film lube (ASSUMED)
MU_PIVOT = 0.15


def _cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def pawl_open_moment(F_line, mu_tip, f=None, mu_pivot=0.0):
    """Moment (N mm, + = opening) the line load puts on the pawl, and the tip
    contact force. f = where on the face the tip bears (default: the nose)."""
    f = p.NOSE_F if f is None else f
    fin, uf, L, nf = p.notch_face()
    C = (fin[0] + f * L * uf[0], fin[1] + f * L * uf[1])
    d = (nf[0] - mu_tip * uf[0], nf[1] - mu_tip * uf[1])
    N = F_line * p.lever_a() / _cross(C, d)
    F = (N * d[0], N * d[1])
    P = p.pawl_pivot()
    M = _cross((C[0] - P[0], C[1] - P[1]), F) - mu_pivot * math.hypot(*F) * 1.5
    return M, N


def sear_contact(th):
    """Roller contact with the sear turned th deg clockwise from latched, the
    pawl following so that the two stay touching. Returns the lever arm of the
    roller's load about the sear pin and about the pawl pin (mm), and the
    load's direction (the roller goes from the flat ledge onto the corner)."""
    _, ul, nl, C0, Q0 = p.sear_geometry()
    P, S, K, r = p.pawl_pivot(), p.SEAR_S, p.tail_corner(), p.SEAR_ROLLER_D / 2
    Q = p._turn(Q0, -th, S)

    def solve(gap):
        """Pawl angle (deg) that brings gap(angle) to zero."""
        lo, hi = -3.0, 3.0
        up = gap(hi) > 0
        for _ in range(50):
            m = (lo + hi) / 2
            lo, hi = (lo, m) if (gap(m) > 0) == up else (m, hi)
        return (lo + hi) / 2

    def ledge_gap(a):
        n, c = p._rot(nl, a), p._turn(C0, a, P)
        return n[0] * (Q[0] - c[0]) + n[1] * (Q[1] - c[1]) - r

    a = solve(ledge_gap)
    n, u, k = p._rot(nl, a), p._rot(ul, a), p._turn(K, a, P)
    C = (Q[0] - r * n[0], Q[1] - r * n[1])
    corner = u[0] * (C[0] - k[0]) + u[1] * (C[1] - k[1]) > 0
    if corner:
        def corner_gap(b):
            c = p._turn(K, b, P)
            return math.hypot(Q[0] - c[0], Q[1] - c[1]) - r
        a = solve(corner_gap)
        C = p._turn(K, a, P)
        n = ((Q[0] - C[0]) / r, (Q[1] - C[1]) / r)
    # clockwise = opening for the sear, so its load resists with a positive arm
    return _cross((Q[0] - S[0], Q[1] - S[1]), n), _cross((C[0] - P[0], C[1] - P[1]), n), n


def sear_numbers(F_line, mu_rp=p.SEAR_ROLLER_MU, mu_sp=0.15, f=None, th=0.0):
    """Loads in the sear stage with the sear turned th deg (0 = first push)."""
    M, N = pawl_open_moment(F_line, 0.0, f)
    h, arm, n = sear_contact(th)
    Fs = max(M, 0.0) / arm
    rho = math.hypot(p.sear_geometry()[4][0] - p.SEAR_S[0], p.sear_geometry()[4][1] - p.SEAR_S[1])
    Mt = 0.0
    for _ in range(20):  # the solenoid's push adds to the pin's load, so to its friction
        R = math.hypot(Fs * n[0], Fs * n[1] + Mt / p.sol_arm(th))
        Mt = Fs * (h + rho * mu_rp * (p.SEAR_ROLLER_PIN / 2) / (p.SEAR_ROLLER_D / 2)) + mu_sp * 1.5 * R + SSPRING_NMM
    return dict(N=N, M_open=M, F_sear=Fs, arm=arm, h=h, rho=rho, M_trip=Mt, F_sol=Mt / p.sol_arm(th))


def sear_path(n=40):
    """(sear angle, solenoid gap) from the first push until the sear has tripped."""
    for i in range(n + 1):
        th = p.sear_trip_rot() * i / n
        yield th, p.SOL_STOP - p.SOL_PREGAP - p.nub_lift(th)


def sear_worst(F_line, d, force=None):
    """The point of the stroke with the least force to spare: (margin, needed,
    available, gap). force(gap) = what the solenoid gives; default the dump."""
    force = force or (lambda g: solenoid_available(g, True))
    pts = [(sear_numbers(F_line, d["mu_rp"], d["mu_sp"], d.get("f"), th)["F_sol"], force(g), g) for th, g in sear_path()]
    return min((a / f, f, a, g) for f, a, g in pts)


MAGNET_N = 1.5  # 5 x 1 mm N52 disc on 2 mm 420 through the 0.8 mm pocket skin: about 1-2 N breakaway (estimate)


def manual_pull(F_line, mu_sp=0.15):
    """Pull on the lever tab (N) to trip the sear: the trip pin lifts the
    sear's standing dowel; plus the detent magnet. Taken at the hardest point
    of the sear's travel, with the lever arms as latched."""
    import latch_model as lm
    P, S = p.pawl_pivot(), p.SEAR_S
    M_trip = max(sear_numbers(F_line, p.SEAR_ROLLER_MU, mu_sp, th=th)["M_trip"] for th, _ in sear_path())
    F_dowel = M_trip / abs(S[0] - lm.sear_dowel_xy()[0])
    M = F_dowel * (lm.trip_pin_xy()[0] - P[0]) + MAGNET_N * (P[0] - hs_magnet_x())
    return M / p.MAN_L


def hs_magnet_x():
    import housing as hs
    return hs.manual_magnet_xy()[0]


def opening_limit_mu(f=None):
    """Tip friction above which the load can no longer open the pawl."""
    lo, hi = 0.0, 1.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if pawl_open_moment(1.0, m, f, MU_PIVOT)[0] > 0 else (lo, m)
    return lo


def min_opening_load(mu_tip=MU_TIP, f=None):
    """Line load below which the pawl spring holds the pawl shut after the trip."""
    m = pawl_open_moment(1.0, mu_tip, f, MU_PIVOT)[0]
    return PSPRING_NMM / m if m > 0 else float("inf")

# Solenoid: Adafruit 412 = Chaocheng TAU0730TM-14 (maker's spec and drawing, 2026-12-22):
# 12 V, 40 ohm, 0.3 A, 4.9 mm stroke, about 0.5 N at 4 mm and at least 5 N closed.
# Force vs air gap x fitted as F0 * (x0 / (x + x0))^2 through those two points.
SOL_F0 = 5.0
SOL_X0 = 4.0 / (math.sqrt(SOL_F0 / 0.5) - 1)  # 1.85 mm
SOL_OVERDRIVE = (19.7 / 12.0) ** 2  # force ~ I^2: the receiver board's 19.7 V, 1000 uF dump into the 12 V coil (optimistic near closed)


def stroke_of(d):
    """Gap at which the solenoid first has to push: for the sear, the gap left
    once the plunger has taken up its pre-gap."""
    return p.SOL_STOP - p.SOL_PREGAP if d.get("sear_model") else d["stroke"]


def solenoid_available(gap_mm, overdrive=False):
    """Force with gap_mm still to close."""
    f = SOL_F0 * (SOL_X0 / (gap_mm + SOL_X0)) ** 2
    return f * (SOL_OVERDRIVE if overdrive else 1.0)


def solenoid_force(F, d):
    """Force needed at the first push, and the pawl's contact force."""
    if d.get("sear_model"):
        r = sear_numbers(F, d["mu_rp"], d["mu_sp"], d.get("f"))
        return r["F_sol"], r["N"]
    N = F * d["ratio"] * d["a"] / d["r_c"]
    T = N * d["r_p"] * (d["mu"] + math.tan(math.radians(d["beta"])))
    f = T / d["r_s"] + d["spring"]
    return f, N


HOT_COIL = 0.75  # force left with the coil at 60 C: 15 % more resistance, so 1 / 1.15^2


def margin(F, d, overdrive=True, derate=1.0):
    """Solenoid force available / needed: over the whole stroke for the sear, at
    the first push for the direct drives, where their friction peaks."""
    derate *= d.get("derate", 1.0)
    if d.get("sear_model"):
        return sear_worst(F, d, lambda g: derate * solenoid_available(g, overdrive))[0]
    return derate * solenoid_available(stroke_of(d), overdrive) / solenoid_force(F, d)[0]


def max_releasable(d, overdrive=True, derate=1.0):
    """Highest line load (N) the solenoid can release."""
    lo, hi = 0.0, 5000.0
    if margin(0.0, d, overdrive, derate) < 1:
        return 0.0
    for _ in range(20):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if margin(mid, d, overdrive, derate) >= 1 else (lo, mid)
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
COIL_R = 40.0      # ohm, Adafruit 412 (TAU0730TM-14) 12 V coil (0.3 A)
CAP_F = 1000e-6
CAP_V = 19.7       # receiver board (PR 11): TPS61040 boost to 19.7 V
BOOST_EFF = 0.8
VBAT = 3.7
BATT_MAH = 1500.0  # 803450-size pouch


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
# ----------------------------------------------------------------------------- 5. housing strength (2026-12-21)
# Cal (2026-12-21): the housing will probably be printed in PETG. Printed PETG
# yields at about 40-45 MPa along the layers for a short load; for a load that
# hangs for hours, keep it under about 12 MPa (creep).
PETG_SHORT, PETG_SUSTAINED = 40.0, 12.0


def pin_reactions():
    """Loads the pins put into the housing, per newton of line load (statics in
    the front view, latched, core coordinates). Hook: the line load sits 6 mm
    from the hook pivot and the tail roller 13 mm out, so the roller takes
    0.46. Since the latch stands on its end (2026-12-22) the roller's push is
    square to the line load, so the hook pin takes the whole load plus that
    push: about 1.1 (it was 0.54). Catch: the roller pushes 8 mm from the
    catch pin; the pawl nose holds it along the notch face's normal."""
    import numpy as np
    a_seat = p.HOOK_PIVOT[0] - p.JAW_C[0]
    a_roll = p.bar_closed()[0] - p.HOOK_PIVOT[0]
    roll = abs(a_seat) / a_roll
    L = p.vec_to_core((0.0, -1.0))                     # the line load, in core coordinates
    hook = math.hypot(-L[0], -L[1] - roll)            # pin force on the hook = -(load + roller force)
    E = np.array(p.nose_point())
    nf = np.array(p.notch_face()[3])
    R = np.array([0.0, -roll])
    Mr = p.bar_closed()[0] * R[1]
    d = -nf if (E[0] * -nf[1] - E[1] * -nf[0]) * Mr < 0 else nf
    N = -Mr / (E[0] * d[1] - E[1] * d[0])
    catch = float(np.linalg.norm(R + N * d))
    sear = sear_numbers(1.0)["F_sear"]
    return dict(roller=roll, hook=hook, catch=catch, pawl=N - sear, nose=N)


def _split(z_load, z_rear, z_front):
    """Share of a load at z_load carried by the rear support (simple beam)."""
    return (z_front - z_load) / (z_front - z_rear)


def housing_strength(F):
    """Bearing and lug stresses in the printed housing at line load F (N)."""
    import housing as hs
    import latch_model as lm
    r = pin_reactions()
    rows = []
    zh = lm.z_hook() + p.HOOK_T / 2
    hr, hf = (hs.HOOK_PIN_Z0, lm.z_hook() - 0.5), (hs.ZF, hs.HOOK_PIN_Z0 + hs.HOOK_PIN_L)
    s = _split(zh, sum(hr) / 2, sum(hf) / 2)
    rows.append(("Hook pin (4 mm) in the bulkhead boss", r["hook"] * F * s / (4.0 * (hr[1] - hr[0]))))
    rows.append(("Hook pin (4 mm) in the front cover", r["hook"] * F * (1 - s) / (4.0 * (hf[1] - hf[0]))))
    d = p.CATCH_PIN_D
    cr, cf = (hs.CATCH_PIN_Z0, p.BASE_T), (hs.ZF + p.CSPRING_POCKET_D, hs.CATCH_PIN_Z0 + p.CATCH_PIN_L)
    zr, zf = p.Z_CATCH + p.CATCH_PLATE_T / 2, p.Z_COVER - p.GAP - p.CATCH_PLATE_T / 2
    rear = r["catch"] * F / 2 * (_split(zr, sum(cr) / 2, sum(cf) / 2) + _split(zf, sum(cr) / 2, sum(cf) / 2))
    rows.append((f"Catch pin ({d:.0f} mm) in the bulkhead and rear boss, {cr[1] - cr[0]:.1f} mm deep", rear / (d * (cr[1] - cr[0]))))
    rows.append((f"Catch pin ({d:.0f} mm) in the front cover boss, {cf[1] - cf[0]:.1f} mm deep", (r["catch"] * F - rear) / (d * (cf[1] - cf[0]))))
    rows.append(("Pawl pin (3 mm) in the bulkhead", r["pawl"] * F * 0.55 / (3.0 * (p.BASE_T - hs.HOOK_PIN_Z0))))
    net = 2 * hs.LUG_LIG * hs.LUG_T - 4 * (1 - math.pi / 4) * hs.LUG_EDGE_R ** 2
    rows.append(("Dogbone tab, across the hole (mean)", F / net))
    rows.append(("Dogbone tab, crown where the eye sits (shear)", F / net))
    return rows


def main():
    os.makedirs(RENDERS, exist_ok=True)
    print("## 1. Loads on one Scotch\n")
    print("| Gaps either side | Line carried | Static | x2 dynamic | Wind 5 m/s | Wind 10 m/s | Static + wind 10 m/s |")
    print("|---|---|---|---|---|---|---|")
    rows = []
    for left, right in CASES:
        s = carried(left, right)
        st, w5, w10 = static_load(s), wind_load(s, 5), wind_load(s, 10)
        rows.append((f"{left} m and {right} m", st, st * DYN, w5, w10))
        print(f"| {left} m and {right} m | {s:.0f} m | {st:.0f} N | {st*DYN:.0f} N | {w5:.0f} N | {w10:.0f} N | {math.hypot(st, w10):.0f} N |")

    print("\n## 2. Solenoid force to release\n")
    print(f"Solenoid fit: F = {SOL_F0} N x ({SOL_X0:.2f} / (gap + {SOL_X0:.2f}))^2 at 12 V; x{SOL_OVERDRIVE:.1f} overdriven")
    print("First push only, except the last three columns, which take the worst point of the stroke.")
    print(f"| Design | Stroke | Needed at {DESIGN_RELEASE_N:.0f} N | Available 12 V | Available 20 V dump | Margin at {DESIGN_RELEASE_N:.0f} N, 20 V | Max release 12 V | Max release 20 V |")
    print("|---|---|---|---|---|---|---|---|")
    for name, d in DESIGNS.items():
        f, N = solenoid_force(DESIGN_RELEASE_N, d)
        st = stroke_of(d)
        a12, a20 = (d.get("derate", 1.0) * solenoid_available(st, od) for od in (False, True))
        print(f"| {name} | {st:.1f} mm | {f:.2f} N | {a12:.2f} N | {a20:.2f} N | {margin(DESIGN_RELEASE_N, d):.2f}x | {max_releasable(d, False):.0f} N | {max_releasable(d):.0f} N |")

    print("\n## 2b. Sear stage\n")
    print(f"Pawl lean at the nose: {p.pawl_lean():.1f} deg (negative = load opens it); tip bears {p.NOSE_F:.2f} of the way up the face")
    for f, lab in [(None, "nose (as drawn)"), (1.0, "rim edge (worst case)")]:
        r = sear_numbers(DESIGN_RELEASE_N, f=f)
        print(f"  {lab}: pawl contact {r['N']:.0f} N, opening moment {r['M_open']:.0f} N mm, sear load {r['F_sear']:.1f} N "
              f"(arm {r['arm']:.1f} mm), trip moment {r['M_trip']:.1f} N mm, solenoid {r['F_sol']:.2f} N")
    print(f"Sear trips after {p.sear_trip_rot():.1f} deg; plunger travel to trip {p.sear_trip_travel():.2f} mm of {p.SOL_STOP:.1f} mm "
          f"(first {p.SOL_PREGAP:.1f} mm free); first push at {p.SOL_STOP - p.SOL_PREGAP:.1f} mm gap")
    print(f"Pawl opens by itself after the trip while tip friction < {opening_limit_mu():.2f} (pivot mu {MU_PIVOT}); "
          f"min line load to open with a {PSPRING_NMM:.0f} N mm pawl spring: {min_opening_load():.0f} N at mu {MU_TIP}, "
          f"{min_opening_load(0.2):.0f} N at mu 0.2")
    print("| Line load, sear pin | First push | Hardest point: needed / available | Margin | Margin, 60 C coil |")
    print("|---|---|---|---|---|")
    for W in (160.0, DESIGN_RELEASE_N):
        for name, d in DESIGNS.items():
            if d.get("sear_model"):
                k = d.get("derate", 1.0)
                m, need, avail, g = sear_worst(W, d, lambda x: k * solenoid_available(x, True))
                hot = f"{margin(W, d, True, HOT_COIL):.2f}x" if k == 1 else "included"
                print(f"| {W:.0f} N, {name[3:]} | {solenoid_force(W, d)[0]:.2f} N | {need:.2f} / {avail:.2f} N at a {g:.2f} mm gap | "
                      f"{m:.2f}x | {hot} |")
    for name, d in DESIGNS.items():
        if d.get("sear_model"):
            print(f"  max release on the dump, {name[3:]}: {max_releasable(d):.0f} N"
                  + ("" if "derate" in d else f" cold, {max_releasable(d, True, HOT_COIL):.0f} N at 60 C"))
    import latch_model as lm
    print(f"Manual lever: trips the sear after {lm.lever_trip_travel():.1f} deg of its {p.MAN_TRAVEL:.0f} deg; pull at the tab "
          f"{manual_pull(0.0):.1f} N with no load, {manual_pull(DESIGN_RELEASE_N):.1f} N (sear pin greased) / "
          f"{manual_pull(DESIGN_RELEASE_N, 0.25):.1f} N (dry) at {DESIGN_RELEASE_N:.0f} N (magnet {MAGNET_N} N included)")

    print("\n## 3. TESA loop\n")
    for turns in (2, 3, 4, 5, 6):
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
    print(f"12 V coil, {CAP_F*1e6:.0f} uF charged to {CAP_V:.1f} V: {d['E']:.2f} J, peak {d['i_peak']:.2f} A, "
          f"tau {d['tau_ms']:.0f} ms, {d['mah']:.3f} mAh per fire, {d['fires']:.0f} fires per 5 % of a {BATT_MAH:.0f} mAh cell")
    print(f"5 V coil straight off the cell: {d['i5']:.2f} A, {d['f5']*100:.0f} % of rated force, {d['mah5']:.3f} mAh per 100 ms fire")

    print("\n## 5. Housing strength (printed PETG)\n")
    r = pin_reactions()
    print(f"Per newton of line load: hook pin {r['hook']:.2f}, catch pin {r['catch']:.2f}, pawl pin {r['pawl']:.2f} (pawl nose {r['nose']:.2f}), "
          f"roller on the catch {r['roller']:.2f}")
    loads = (160.0, DESIGN_RELEASE_N, DESIGN_HOLD_N)
    print("| Where | " + " | ".join(f"{W:.0f} N" for W in loads) + " |")
    print("|---|" + "---|" * len(loads))
    tabs = [housing_strength(W) for W in loads]
    for k, (name, _) in enumerate(tabs[0]):
        print(f"| {name} | " + " | ".join(f"{t[k][1]:.1f} MPa" for t in tabs) + " |")
    print(f"PETG: about {PETG_SHORT:.0f} MPa for a short load along the layers; keep sustained loads under about {PETG_SUSTAINED:.0f} MPa")

    charts(rows)


def charts(rows):
    blue, orange, aqua, yellow = "#257de0", "#f47230", "#00b894", "#f2a600"
    text, grid = "#191919", "#d9d9d9"
    plt.rcParams.update({"font.size": 11, "axes.edgecolor": "#999999", "axes.labelcolor": text,
                         "xtick.color": "#666666", "ytick.color": "#666666"})

    # Chart 1: loads per rig
    fig, ax = plt.subplots(figsize=(9, 4.8), dpi=150)
    labels = [r[0] for r in rows]
    series = [("Static weight", 1, blue), ("x2 dynamic", 2, orange), ("Wind 5 m/s", 3, aqua), ("Wind 10 m/s", 4, yellow)]
    w = 0.2
    for k, (name, idx, c) in enumerate(series):
        xs = [i + (k - 1.5) * (w + 0.02) for i in range(len(rows))]
        ax.bar(xs, [r[idx] for r in rows], width=w, color=c, label=name, zorder=3)
    ax.axhline(DESIGN_RELEASE_N, color="#666666", ls="--", lw=1.2, zorder=2)
    ax.text(0.5, DESIGN_RELEASE_N + 6, f"design release load {DESIGN_RELEASE_N:.0f} N",
            ha="center", va="bottom", color=text, fontsize=10)
    ax.set_xticks(range(len(rows)), labels)
    ax.set_xlabel("Gap on each side of the receiver")
    ax.set_ylabel("Load on one receiver (N)")
    ax.set_title("Load on each receiver, main + backup webbing at 35 g/m", loc="left", color=text, pad=30)
    ax.grid(axis="y", color=grid, lw=0.8, zorder=0)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(0, 450)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(-0.01, 1.0), ncols=4)
    fig.tight_layout()
    fig.savefig(os.path.join(RENDERS, "loads.png"))
    plt.close(fig)

    # Chart 2: solenoid margin vs line load (20 V capacitor dump)
    fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
    Fs = [i * 10 for i in range(1, 81)]
    violet = "#6a4ce2"
    styles = [(orange, "-"), (blue, "-"), (aqua, "-"), (yellow, "-"), (violet, "-"), (violet, "--"), ("#d6336c", "-"), (violet, ":")]
    for (name, d), (c, ls) in zip(DESIGNS.items(), styles):
        ys = [margin(F, d) for F in Fs]
        ax.plot(Fs, ys, color=c, lw=2, ls=ls, label=name)
    ax.axhline(1.0, color="#666666", ls="-", lw=1.0)
    ax.text(110, 1.04, "stalls below this line", ha="left", va="bottom", fontsize=9.5, color=text)
    ax.axhline(2.0, color="#666666", ls=":", lw=1.2)
    ax.text(798, 2.08, "2x margin wanted", ha="right", va="bottom", fontsize=9.5, color=text)
    ax.axvline(DESIGN_RELEASE_N, color="#666666", ls="--", lw=1.0)
    ax.text(DESIGN_RELEASE_N + 6, 0.035, "design release load", fontsize=9.5, color=text, va="bottom")
    ax.set_yscale("log")
    ax.set_ylim(0.03, 100)
    ax.set_xlim(0, 800)
    ax.set_xlabel("Line load on the hook (N)")
    ax.set_ylabel("Solenoid force available / needed, worst point (log)")
    ax.set_title(f"Adafruit 412 on the 19.7 V capacitor dump: only the sear stage releases at {DESIGN_RELEASE_N:.0f} N", loc="left", color=text)
    ax.grid(color=grid, lw=0.8, which="major")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper right", fontsize=8.5, ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(RENDERS, "release_force.png"))
    plt.close(fig)
    print("wrote charts to", RENDERS)


if __name__ == "__main__":
    main()
