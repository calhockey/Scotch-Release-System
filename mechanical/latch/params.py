"""Shared parameters for the Scotch latch model and analysis.

All lengths in mm, forces in N. Coordinates: X/Y in the plane of the base
plate, Z out of the plate. The catch pivot is the origin.

Two frames (2026-12-22, Cal: "redesign so it hangs symmetrical from the curtain
line"). The latch now stands on its end inside the box:
- "core" coordinates (the default here): the catch, pawl, sear, solenoid,
  electronics and housing. The box hangs with core -X down.
- "hang" coordinates: the same, turned HANG deg anticlockwise (front view)
  about the hook pivot, so Y is up and the highline hangs in -Y. The hook's jaw,
  the keeper, the floor slot, the tab and the whip turret are drawn upright in
  hang coordinates (the JAW_* and SHACKLE_* numbers are hang coordinates) and
  turned into core coordinates with to_core(). Renders, the STEP files and the
  viewer show everything in hang coordinates.
"""

import math

# --- Strike: tape only. A TESA loop wound round a toggle of rolled TESA -------
TAPE_W = 12.0        # TESA 4590/4591 width as used (Cal, 2026-12-12: go down to 12 mm)
TAPE_T = 0.105       # TESA 4590 total thickness (datasheet 105 um; 4591 is 115 um)
TOGGLE_D = 8.0       # toggle: TESA rolled tight into a 7 mm plug, as wide as the tape, inside the loop.
                     # The catch cradles it across its full width, so it never has to resist bending
LOOP_TURNS = 5      # 12 mm tape is 300 N per ply: 5 turns = 10 plies = 3 kN raw
STRIKE_D = TOGGLE_D   # the catch plates grip the bare toggle ends, outside the tape
THROAT_D = 2.2       # depth of the fixed throat slots in the bulkhead and front cover
TOGGLE_L = TAPE_W + 0.5 + 2 * 3.0 + 2 * (0.5 + THROAT_D - 0.2)  # tape in the middle, bare ends through
                     # each catch plate and on into the fixed throat slots
LOOP_DROP = 22.0     # toggle centre to webbing centre

# --- Housing stack (Z) -------------------------------------------------------
BASE_T = 4.0          # ASA bulkhead: the catch and pawl pins bear in it
GAP = 0.5
CATCH_T = TAPE_W + 0.5 + 2 * 3.0   # plates sit OUTSIDE the tape and hold the toggle's bare ends
CATCH_PLATE_T = 3.0      # twin 3 mm catch plates (cabinet-lock profile, doubled), 14 mm apart outside
PAWL_T = 3.0             # pawl works on the rear catch plate only
COVER_T = 4.0         # ASA front cover: other end of the pins
Z_CATCH = BASE_T + GAP
Z_COVER = Z_CATCH + CATCH_T + GAP
STACK_T = Z_COVER + COVER_T

# catch pin: 4 mm dowel (4 x 36), carrying 0.77 x the line load. It sits in a
# boss behind the bulkhead (in the dry bay) and a taller boss on the front
# cover, so printed PETG bears it at about 12 / 16 MPa at 1 kN
CATCH_PIN_D = 4.0
CATCH_PIN_L = 36.0
CATCH_REAR_BOSS = 5.0      # boss depth behind the bulkhead (z -5..0)
CATCH_BOSS_D = 9.0
CATCH_COVER_BOSS = 5.0     # boss height on the front of the cover (was 2.0)
CATCH_COVER_BOSS_D = 8.0   # inside the catch spring's leg slot (r 4.15), so the leg runs beside it

# --- Rotary catch ------------------------------------------------------------
CATCH_R = 13.0          # catch outer radius = radius of the locking notch (r_c)
CHANNEL_X = -8.0        # throat centreline offset from the catch pivot
BAR_Y_CLOSED = 0.0      # toggle centre level with the pivot when latched: the catch slot is then
                        # square to the throat, like a car door latch, and the lower horn closes right under the toggle
HORN_R = 15.0           # the catch's lower horn reaches out further, so it wraps well under the toggle
HORN_SPAN = 40.0        # deg below the slot centreline (latched pose) that gets the longer horn
# catch return spring: small torsion spring round the catch pin, in a pocket in
# the inner face of the front cover (clear of the throat). One leg in a hole in
# the front catch plate; the other runs out through an arc slot in the cover.
# Assembly: fit the cover with that leg at the free end of the slot, then push
# it round the slot with pliers (winds the spring) and let it drop into the bay
# at the end. To re-tension or service, lift it back out of the bay.
CSPRING_R = 2.75        # mean coil radius (OD 6.0 with 0.5 mm wire)
CSPRING_WIRE = 0.5
CSPRING_TURNS = 4
CSPRING_POCKET_R = 5.2       # wide enough for both legs to swing: plate leg (r 4.2) over the catch travel, cover leg (r 4.6) along its slot
CSPRING_POCKET_D = 2.2
CSPRING_LEG_PLATE = (2.97, -2.97)   # leg hole in the front catch plate (latched pose), r = 4.2
CSPRING_LEG_COVER = (0.0, 4.6)      # bay at the wound end of the cover slot, r = 4.6
CSPRING_WIND = 57.0                 # deg wound on the cover slot: about 9 N.mm latched, 3 N.mm open

# pawl spring: on the pawl pin above the pawl, pushes the pawl into the notch.
# One leg presses down on the top edge of the pawl tail (no hole in the
# steel pawl), the other rests on a post on the
# bulkhead (wind it past the post with a pick before the cover goes on).
PSPRING_R, PSPRING_WIRE, PSPRING_TURNS = 3.0, 0.6, 3
PSPRING_LEG = 7.5                   # fixed leg length, straight up (+Y) from the pin
PSPRING_POST_R = 1.5
# hook spring: on the hook pin in front of the hook plate, swings the hook open
# (clockwise). One leg presses down on the top edge of the hook tail, the other
# rests on the left front-cover screw boss. Wound with a pick before the cover.
HSPRING_R, HSPRING_WIRE, HSPRING_TURNS = 3.6, 0.8, 3
HSPRING_TAIL_X = 6.0                # leg on the tail, this far right of the hook pivot
NOTCH_ANGLE = 30.0      # deg, where the pawl engages the catch rim when latched
NOTCH_DEPTH = 2.5       # Cal (2026-12-21): 1.8 looked too little to hold. With twin pawls the
                        # bearing area is 2 x 2.5 x 3 = 15 mm2 (was 5.4), and the parts are steel

# lobe on the rear catch plate that presses the latch switch when latched
LOBE_ANGLE = 130.0      # deg, latched (was 150, where the switch's lever would have met the lobe end-on)
SW_ANGLE = 122.0        # deg from the catch pivot to the switch: 8 deg past the lobe, so the lever is still
                        # climbing the lobe when the catch comes home, and the switch clicks close to home
LOBE_R = 2.5            # lobe radius, centred on the rim
# Latch switch: Omron D2F-01L, sizes from its datasheet p4. It lies on the bulkhead on
# two M2 x 10 screws with nuts trapped in slots in the back of the bulkhead; slide it in or
# out until it clicks just before the catch is home (its operating position is +-1.5 mm)
SW_HOLES = 6.5          # between its two mounting holes
SW_OP = 6.8             # hole line to the lever where it operates
SW_OVER = 0.3           # lever pressed this far past that when latched (overtravel is 0.55 min)
SW_ADJ = 1.5            # slot travel each way
SW_NUT = (4.2, 1.9)     # nut slot in the back of the bulkhead: width (M2 nut 4.0 across flats), depth

# --- Pawl ----------------------------------------------------------------------
PAWL_ARM = 10.0         # pawl pivot to tip contact (r_p)
PAWL_TAIL = 18.0        # pawl pivot to solenoid pin (r_s); 18 keeps the stroke under 5.5 mm with the 2.5 mm notch
PAWL_W = 5.0
PAWL_LOCK_ANGLE = 3.0   # deg the strut leans past neutral so load pushes the pawl IN (never out)
PAWL_RELEASE_ROT = None # set below from NOTCH_DEPTH: tip lifts 0.4 mm clear of the notch

# --- Solenoid (JF-0530B class open-frame push/pull, used as PUSH from below the tail)
# Manual release (Cal, 2026-12-21): if the solenoid can't fire, someone rolls out
# and pulls a lever down by hand. The lever sits flush in a pocket on the front
# cover, turns on the pawl pin, and drives the pawl through a 3 mm pin in an arc
# slot in the cover. Pull DOWN on the finger tab = pawl turns CCW = release.
MAN_L = 26.0            # pawl pivot to finger tab centre (handle points -X)
MAN_W = 6.0             # lever width
MAN_T = 2.0             # 2 mm 420 stainless (magnetic, for the detent magnet)
MAN_DRIVE_R = 9.0       # pawl pivot to the dowel that couples the twin pawls, along the tail (+X)
MAN_TRAVEL = 8.0        # deg the pocket allows. Since the sear stage (2026-12-21) the lever only trips the sear (about 6 deg)
MAN_MAG_D, MAN_MAG_T = 5.0, 1.0  # N52 disc magnet, push fit in the pocket floor (0.8 mm skin left)
MAN_POCKET_D = 2.2      # pocket depth in the 4 mm cover; lever face 0.2 mm below the cover face

# --- Solenoid: Adafruit 412 = Chaocheng TAU0730TM-14 (Cal, 2026-12-22: "yes" to the 412)
# Sizes from the maker's drawing, hardware/Scotch/reference/TAU0730TM-14_Chaocheng_solenoid_drawing.pdf
# (drawn energised). It stands under the sear with the brass push cap up (in core coordinates;
# it lies across the top of the hanging box). The 17 mm side runs front to back and the plate
# with the two mounting ears is the back one: it sits in a pocket in the bulkhead, and a pad
# on the front cover clamps the front plate.
SOL_X = 21.0            # the nub on the sear's trip arm: the push acts here, 8.5 mm left of the sear pin
SOL_AXIS = (21.3, 11.0) # x, z of the solenoid's axis. The cap is flat and the nub round; the nub drifts
                        # right as the sear turns, and stays on the cap's flat until after the trip
SOL_FRAME = (14.0, 29.7, 17.0)   # x, y, z of the frame
SOL_PLATE_T = 1.0       # frame plates (the ear plate is the back one)
SOL_ROD_D = 3.2
SOL_CAP_D, SOL_CAP_L = 5.0, 10.0  # brass push cap on the rod
SOL_ROD_OUT = 15.4      # cap end to the frame's cap-end face, energised (closed)
SOL_HEAD_D, SOL_HEAD_OUT = 6.9, 6.8  # armature tail out of the other end, energised
SOL_CLIP_W = 10.4       # e-clip on the tail; the return spring sits under it
SOL_EAR_OFF, SOL_EAR_R = 2.1, 4.0    # ear hole centre beyond the frame's side; ear radius
SOL_EAR_CAP, SOL_EAR_HEAD = 7.8, 6.3  # ear hole centres from the cap-end and head-end faces
SOL_EAR_SLOT = (3.5, 4.4)
SOL_CLIP = (6.4, 3.4, 2.9)  # stroke spacer, a C-shaped clip: OD, bore, mouth (snaps over the 3.2 rod)
SOL_PREGAP = 0.3        # cap to the nub under the sear's trip arm, at rest
SOL_STOP = 1.7          # cap travel from rest to closed: a spacer tube on the rod, under the cap, stops
                        # the return stroke here instead of at 4.9 mm. The sear has tripped after about 1.1 mm
TRIP_PIN_Z0 = 16.0      # the manual lever's trip pin stops here, in front of the push cap


def sol_frame_top():
    """y of the frame's cap-end face: the cap rests SOL_PREGAP under the nub, SOL_STOP short of closed."""
    return SEAR_NUB_Y - SOL_PREGAP - (SOL_ROD_OUT - SOL_STOP)


# --- Sear stage (Cal, 2026-12-21: "add the sear stage, small solenoid") ---------
# The pawl is now LOAD-OPENING: the notch face is turned back NOTCH_FACE_TILT so
# the line load pushes the pawl out. A small sear holds the pawl's tail down: a
# roller on the sear sits on a ledge at the square end of the tail. The sear is
# a tie from its pin below the tail, leaning SEAR_LOCK past dead centre so the
# load holds it shut. The solenoid (or the manual lever) only has to roll the
# sear off the ledge; then the line load does the rest.
NOTCH_FACE_TILT = 22.0  # deg the notch face's outer end is turned back from radial
NOSE_F = 0.75           # where the pawl tip bears on that face: 0 = notch floor, 1 = rim.
                        # The tip face is relieved NOSE_RELIEF deg inboard of this point, so the
                        # contact (and so the pawl's lean) is set by the drawing, not by tolerances
NOSE_RELIEF = 3.0
PAWL_FLOOR_CLR = 0.40   # pawl tip to the notch floor, loaded (was 0.15). Unloaded, the pawl drops this far
                        # further in, which is what lets the sear click back; 0.15 left about 1 printed
                        # build in 4 that couldn't re-arm, 0.40 about 1 in 80 (2026-12-22 inspection, estimate)
TAIL_END = 2.8          # square tail end, this far past T
LEDGE_L = 3.5           # ledge cut into the top of the tail end, measured from the corner
SEAR_S = (29.5, 9.0)    # sear pivot (3 mm pin), below the tail
SEAR_E = 1.0            # roller contact this far inboard of the tail corner (engagement)
SEAR_CLEAR = 0.3        # extra roll past the corner before the tail is free to push the roller aside
SEAR_LOCK = 2.0         # deg the sear leans past dead centre (self-locking)
SEAR_ROLLER_D = 4.0     # roller = 681X-2Z stainless ball bearing, 1.5 x 4 x 2 mm, on a 1.5 mm pin pressed into the sear
SEAR_ROLLER_PIN = 1.5
SEAR_ROLLER_W = 2.0
SEAR_ROLLER_MU = 0.01   # ball-bearing friction referred to the bore (SKF gives ~0.0015 for deep-groove bearings; x6 for shields, grease and grit)
SEAR_T = 3.0            # 3 mm hardened stainless, in front of the rear pawl
# 2026-12-22 (hanging symmetrically): the trip arm moved up beside the roller, so the solenoid
# sits 10.5 mm higher (further left in the hanging box) and the box is symmetric about the jaw
SEAR_ARM_Y = (17.9, 21.9)  # trip arm (left of the roller): the plunger pushes the nub on its lower edge up
SEAR_ARM_X0 = 19.6      # left end of the trip arm
SEAR_NUB_Y = 16.9       # lowest point of the round nub under the trip arm, over the plunger
SEAR_STOP_Y0 = 7.0      # bottom of the stop ear on the right of the pivot
SEAR_STUB_X0 = 24.8     # left end of the stub that carries the sear spring's leg hole (1 mm clear of the push cap)
SOL_TOP_Y = sol_frame_top()  # y of the solenoid frame's top (cap-end) face
SEAR_DOWEL_XY = (22.5, 19.9)  # 2 mm dowel in the trip arm, above the nub, standing forward for the manual lever
SEAR_DOWEL_D = 2.0
SEAR_DOWEL_TOP = 19.0   # z top of that dowel
SSPRING_R, SSPRING_WIRE, SSPRING_TURNS = 2.4, 0.5, 3   # sear spring, on the sear pin in front of the sear

# --- Plate outline -------------------------------------------------------------
PLATE_X = (-31.0, 35.0)   # left part is the hook pivot and its swing room
JAW_LINE_Y = -5.8         # core y of the shackle seat: the jaw hangs straight under the box's middle
PLATE_Y = (2 * JAW_LINE_Y - 24.5, 24.0)   # the box's inner faces at y -36.1 and 24.5 sit either side of it


# --- Hook jaw (Cal, 2026-12-13): grips the two soft shackles at a highline joint
# A stainless hook pivots at HOOK_PIVOT. Its tail carries an 8 mm roller where the
# toggle used to be, held in the rotary catch. Its jaw hangs below the box and,
# with a fixed keeper, closes round the shackle bundle. The line load sits right
# of the pivot, so it turns the hook clockwise (open) as soon as the catch lets go.
HOOK_PIVOT = (-21.0, 0.0)
HOOK_T = 5.0            # stainless plate (how it is made is not decided)
HOOK_W = 8.0            # arm width
JAW_C = (-15.0, -29.0)  # centre of the jaw's inside, latched
JAW_RI = 7.0            # inside radius: room for a ~12 mm shackle bundle
JAW_W = 6.0             # ring width
JAW_ARC = (100.0, 340.0)  # deg of the jaw ring that is metal; the rest is the mouth
# angular jaw (Cal, 2026-12-13): flat floor that rises 8 deg toward the mouth
# when latched (so the shackles settle at the back), and so tips 38 deg the
# other way once the hook has swung open: nothing to cup the shackles
JAW_BACK_X = -21.5      # inside face of the jaw's back wall
JAW_FLOOR_Y = -35.0     # floor top at the back wall
JAW_FLOOR_RISE = 8.0    # deg the floor rises toward the mouth, latched
JAW_END_X = -3.0        # square end of the floor, under the keeper
JAW_TOP = (-24.0, -19.0)  # y range of the top bar from the arm to the back wall
HOOK_STOP = 48.0        # deg the hook swings open, to a stop: the jaw's back meets the end of its slot in the
                        # box's left wall at about 48.5 (the roller has left the catch at 45)
SHACKLE_BUNDLE = (12.0, 8.0)  # two double-wrapped 3 mm soft shackles, across x and y

HANG = 90.0             # deg: the core frame is turned this much anticlockwise (front view) about the
                        # hook pivot to hang. The hook's tail points up into the catch, the jaw hangs down


def _turn(pt, deg, c):
    a = math.radians(deg)
    x, y = pt[0] - c[0], pt[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))


def to_core(pt):
    """Hang coordinates (Y up) to core coordinates."""
    return _turn(pt, -HANG, HOOK_PIVOT)


def to_hang(pt):
    """Core coordinates to hang coordinates (Y up)."""
    return _turn(pt, HANG, HOOK_PIVOT)


def vec_to_core(v):
    return _turn(v, -HANG, (0.0, 0.0))


def tail_pos(phi):
    """Tail roller centre when the hook has turned phi deg clockwise (open)."""
    hx, hy = HOOK_PIVOT
    bx, by = bar_closed()
    a = -math.radians(phi)
    dx, dy = bx - hx, by - hy
    return (hx + dx * math.cos(a) - dy * math.sin(a), hy + dx * math.sin(a) + dy * math.cos(a))


def _wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def hook_exit():
    """Hook angle at which the tail roller leaves the catch (reaches the horn)."""
    lo, hi = 0.0, 90.0
    for _ in range(60):
        m = (lo + hi) / 2
        x, y = tail_pos(m)
        lo, hi = (m, hi) if math.hypot(x, y) < HORN_R else (lo, m)
    return lo


def catch_for_hook(phi):
    """Catch rotation (deg CCW) that follows the tail roller in its radial slot,
    until the roller leaves the catch; then the catch spring holds it open."""
    phi = min(phi, hook_exit())
    x, y = tail_pos(phi)
    return math.degrees(_wrap(math.atan2(y, x) - math.atan2(BAR_Y_CLOSED, CHANNEL_X)))


def catch_open_rot():
    return catch_for_hook(hook_exit())


def bar_closed():
    return (CHANNEL_X, BAR_Y_CLOSED)


def lever_a_catch():
    """Effective moment arm of the line load about the catch pivot.

    The toggle is trapped where the fixed vertical throat (x = CHANNEL_X)
    crosses the catch's radial slot. For the catch to turn by d(theta) the
    toggle must slide d(y) = r^2 / |x| * d(theta) down the throat, so by
    virtual work the catch torque is F * r^2 / |x|, not F * |x|. The throat
    walls take the rest of the load sideways."""
    bx, by = bar_closed()
    return (bx**2 + by**2) / abs(bx)


def lever_a():
    """Line load to catch torque, through the hook: the load acts JAW_C.x - H.x
    from the hook pivot and the tail roller is |b - H| out, so the roller pushes
    on the catch with W * a1 / b1, on the catch lever above."""
    a1 = JAW_C[0] - HOOK_PIVOT[0]
    b1 = math.hypot(bar_closed()[0] - HOOK_PIVOT[0], bar_closed()[1] - HOOK_PIVOT[1])
    return a1 / b1 * lever_a_catch()


PAWL_RELEASE_ROT = math.degrees(math.asin((NOTCH_DEPTH + 0.4) / PAWL_ARM))
PSPRING_TAIL_X = 5.0    # pawl spring leg presses the tail this far right of the pawl pivot


def notch_point():
    t = math.radians(NOTCH_ANGLE)
    return (CATCH_R * math.cos(t), CATCH_R * math.sin(t))


def notch_force_dir():
    """Direction the catch pushes the pawl tip (tangential, catch tends CCW)."""
    t = math.radians(NOTCH_ANGLE)
    return (-math.sin(t), math.cos(t))


def pawl_pivot():
    """Pawl pivot almost on the line of the notch force, so the pawl is a strut.
    It leans PAWL_LOCK_ANGLE past neutral so that the line load presses the tip
    into the notch: tolerances or wear can then never turn it into a pawl that
    the load pushes open by itself."""
    ex, ey = notch_point()
    dx, dy = notch_force_dir()
    b = -math.radians(PAWL_LOCK_ANGLE)
    rx, ry = dx * math.cos(b) - dy * math.sin(b), dx * math.sin(b) + dy * math.cos(b)
    return (ex + PAWL_ARM * rx, ey + PAWL_ARM * ry)


def pawl_tail():
    px, py = pawl_pivot()
    return (px + PAWL_TAIL, py)


def _rot(v, deg):
    a = math.radians(deg)
    return (v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a))


def notch_face():
    """The catch's locking face, latched: inner end (on the notch floor), unit
    direction outward along the face, length to the rim, and the unit normal
    pointing out of the catch into the pawl tip."""
    a = math.radians(NOTCH_ANGLE)
    r0 = CATCH_R - NOTCH_DEPTH
    fin = (r0 * math.cos(a), r0 * math.sin(a))
    uf = (math.cos(a - math.radians(NOTCH_FACE_TILT)), math.sin(a - math.radians(NOTCH_FACE_TILT)))
    b = fin[0] * uf[0] + fin[1] * uf[1]
    L = -b + math.sqrt(b * b - (r0 * r0 - CATCH_R ** 2))
    return fin, uf, L, (-uf[1], uf[0])


def nose_point():
    """Where the pawl tip bears on the notch face when latched."""
    fin, uf, L, _ = notch_face()
    return (fin[0] + NOSE_F * L * uf[0], fin[1] + NOSE_F * L * uf[1])


def pawl_lean():
    """Deg the contact normal leans past the pawl strut at the nose: negative
    means the line load pushes the pawl OPEN (needs the sear to hold it)."""
    C = nose_point()
    _, _, _, nf = notch_face()
    px, py = pawl_pivot()
    s = (px - C[0], py - C[1])
    return math.degrees(math.atan2(s[0] * nf[1] - s[1] * nf[0], s[0] * nf[0] + s[1] * nf[1]))


def tail_corner():
    px, py = pawl_pivot()
    return (px + PAWL_TAIL + TAIL_END, py + PAWL_W / 2)


def sear_geometry():
    """Ledge angle (deg, rising toward the corner), unit ledge direction (toward
    the corner), unit ledge normal (out of the tail), roller contact point and
    roller centre, all latched. The roller's load line runs from the contact
    through the roller centre and passes SEAR_LOCK past the sear pivot, on the
    side that turns the sear shut (anticlockwise)."""
    cx, cy = tail_corner()
    sx, sy = SEAR_S
    r = SEAR_ROLLER_D / 2
    phi = 0.0
    for _ in range(40):
        ul = (math.cos(math.radians(phi)), math.sin(math.radians(phi)))
        nl = (-ul[1], ul[0])
        C0 = (cx - SEAR_E * ul[0], cy - SEAR_E * ul[1])
        Q = (C0[0] + r * nl[0], C0[1] + r * nl[1])
        d = math.hypot(Q[0] - sx, Q[1] - sy)
        n0 = ((Q[0] - sx) / d, (Q[1] - sy) / d)
        ns = _rot(n0, SEAR_LOCK)
        phi = math.degrees(math.atan2(ns[1], ns[0])) - 90.0
    return phi, ul, nl, C0, Q


def sear_trip_rot():
    """Deg the sear turns (clockwise) to roll the roller off the corner."""
    _, _, _, _, Q = sear_geometry()
    return math.degrees((SEAR_E + SEAR_CLEAR) / math.hypot(Q[0] - SEAR_S[0], Q[1] - SEAR_S[1]))


def nub_lift(th):
    """How far the nub's lowest point rises when the sear turns th deg clockwise
    (the nub is a 1 mm radius bump on the trip arm's lower edge)."""
    a = math.radians(th)
    dx, dy = SOL_X - SEAR_S[0], SEAR_NUB_Y + 1.0 - SEAR_S[1]
    return (-dx * math.sin(a) + dy * math.cos(a)) - dy


def nub_x(th):
    """x of the nub's lowest point with the sear turned th deg clockwise."""
    a = math.radians(th)
    dx, dy = SOL_X - SEAR_S[0], SEAR_NUB_Y + 1.0 - SEAR_S[1]
    return SEAR_S[0] + dx * math.cos(a) + dy * math.sin(a)


def sear_for_lift(lift):
    """Sear angle (deg clockwise) with the plunger lifted `lift` mm from rest."""
    u = lift - SOL_PREGAP
    if u <= 0:
        return 0.0
    lo, hi = 0.0, 35.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if nub_lift(mid) < u:
            lo = mid
        else:
            hi = mid
    return lo


def sol_arm(th=0.0):
    """Moment arm (mm) of the vertical push about the sear pin, sear turned th deg."""
    return SEAR_S[0] - nub_x(th)


def sear_max_rot():
    """Deg (clockwise) the plunger turns the sear to by the end of its stroke."""
    return sear_for_lift(SOL_STOP)


def sear_trip_travel():
    """Plunger travel from rest until the sear has tripped (mm)."""
    return SOL_PREGAP + nub_lift(sear_trip_rot())
