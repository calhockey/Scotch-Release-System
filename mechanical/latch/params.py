"""Shared parameters for the Scotch latch model and analysis.

All lengths in mm, forces in N. Coordinates: X/Y in the plane of the base
plate, Y up (the highline hangs in -Y), Z out of the plate. The catch pivot is
the origin.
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
# One leg presses down on the top edge of the pawl tail (no hole: the pawl
# is laser-cut steel), the other rests on a post on the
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
MAN_T = 2.0             # 2 mm 420 stainless (magnetic, for the detent magnet), laser cut with the hook
MAN_DRIVE_R = 9.0       # pawl pivot to drive pin, along the pawl tail (+X)
MAN_TRAVEL = 18.0       # deg the pocket allows (release needs PAWL_RELEASE_ROT, 16.9); more would cut into the hook pin hole
MAN_MAG_D, MAN_MAG_T = 5.0, 1.0  # N52 disc magnet, push fit in the pocket floor (0.8 mm skin left)
MAN_POCKET_D = 2.2      # pocket depth in the 4 mm cover; lever face 0.2 mm below the cover face

SOL_BODY = (13.0, 20.0, 11.0)  # x, y, z of frame
SOL_GAP = 5.0                  # tail pin to top of frame
SOL_PLUNGER_D = 4.5

# --- Plate outline -------------------------------------------------------------
PLATE_X = (-31.0, 35.0)   # left part is the hook pivot and its swing room
PLATE_Y = (-15.0, 24.0)


# --- Hook jaw (Cal, 2026-12-13): grips the two soft shackles at a highline joint
# A stainless hook pivots at HOOK_PIVOT. Its tail carries an 8 mm roller where the
# toggle used to be, held in the rotary catch. Its jaw hangs below the box and,
# with a fixed keeper, closes round the shackle bundle. The line load sits right
# of the pivot, so it turns the hook clockwise (open) as soon as the catch lets go.
HOOK_PIVOT = (-21.0, 0.0)
HOOK_T = 5.0            # stainless plate, laser cut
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
HOOK_STOP = 46.0        # deg the hook swings open, to a stop
SHACKLE_BUNDLE = (12.0, 8.0)  # two double-wrapped 3 mm soft shackles, across x and y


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
