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
BASE_T = 4.0          # PETG bulkhead: the catch and pawl pins bear in it
GAP = 0.5
CATCH_T = TAPE_W + 0.5 + 2 * 3.0   # plates sit OUTSIDE the tape and hold the toggle's bare ends
CATCH_PLATE_T = 3.0      # twin 3 mm catch plates (cabinet-lock profile, doubled), 14 mm apart outside
PAWL_T = 3.0             # pawl works on the rear catch plate only
COVER_T = 4.0         # PETG front cover: other end of the pins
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
# the inner face of the front cover (clear of the throat). One leg in the cover,
# the other in a hole in the front catch plate
CSPRING_R = 2.75        # mean coil radius (OD 6.0 with 0.5 mm wire)
CSPRING_WIRE = 0.5
CSPRING_TURNS = 4
CSPRING_POCKET_R = 3.25
CSPRING_POCKET_D = 2.2
CSPRING_LEG_PLATE = (2.97, -2.97)   # leg hole in the front catch plate (latched pose), r = 4.2
CSPRING_LEG_COVER = (0.0, 4.6)      # leg hole in the cover
NOTCH_ANGLE = 30.0      # deg, where the pawl engages the catch rim when latched
NOTCH_DEPTH = 1.8

# --- Pawl ----------------------------------------------------------------------
PAWL_ARM = 10.0         # pawl pivot to tip contact (r_p)
PAWL_TAIL = 20.0        # pawl pivot to solenoid pin (r_s)
PAWL_W = 5.0
PAWL_LOCK_ANGLE = 3.0   # deg the strut leans past neutral so load pushes the pawl IN (never out)
PAWL_RELEASE_ROT = 12.7 # deg CCW: tip lifts 10*sin(12.7) = 2.2 mm, notch is 1.8 mm

# --- Solenoid (JF-0530B class open-frame push/pull, used as PUSH from below the tail)
SOL_BODY = (13.0, 20.0, 11.0)  # x, y, z of frame
SOL_GAP = 5.0                  # tail pin to top of frame
SOL_PLUNGER_D = 4.5

# --- Plate outline -------------------------------------------------------------
PLATE_X = (-22.0, 35.0)
PLATE_Y = (-15.0, 24.0)


def catch_open_rot():
    """Catch rotation (deg CCW) from latched to open. The slot is radial, so the
    catch angle follows the toggle as it slides along the entry channel; it is
    open when the toggle reaches the catch rim."""
    th_closed = math.atan2(BAR_Y_CLOSED, CHANNEL_X)
    y_open = -math.sqrt(HORN_R**2 - CHANNEL_X**2)
    th_open = math.atan2(y_open, CHANNEL_X)
    return math.degrees((th_open - th_closed + math.pi) % (2 * math.pi) - math.pi)


def bar_closed():
    return (CHANNEL_X, BAR_Y_CLOSED)


def lever_a():
    """Effective moment arm of the line load about the catch pivot.

    The toggle is trapped where the fixed vertical throat (x = CHANNEL_X)
    crosses the catch's radial slot. For the catch to turn by d(theta) the
    toggle must slide d(y) = r^2 / |x| * d(theta) down the throat, so by
    virtual work the catch torque is F * r^2 / |x|, not F * |x|. The throat
    walls take the rest of the load sideways."""
    bx, by = bar_closed()
    return (bx**2 + by**2) / abs(bx)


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
