"""Shared parameters for the Scotch latch model and analysis.

All lengths in mm, forces in N. Coordinates: X/Y in the plane of the base
plate, Y up (the highline hangs in -Y), Z out of the plate. The catch pivot is
the origin.
"""

import math

# --- Strike: rigid stirrup that the tape loop wraps around -------------------
BAR_D = 5.0          # steel catch bar the rotary catch grabs (dia)
SPOOL_D = 12.0       # spool the TESA loop wraps around (dia). Big radius keeps glass filaments below their bend-strain limit
STIRRUP_PITCH = 26.0 # catch-bar centre to spool centre
LINK_T = 2.5         # stirrup side link thickness
TAPE_W = 20.0        # TESA 4590/4591 width as used
TAPE_T = 0.105       # TESA 4590 total thickness (datasheet 105 um; 4591 is 115 um)

# --- Housing stack (Z) -------------------------------------------------------
BASE_T = 3.0
CATCH_T = 5.0
GAP = 0.5
COVER_T = 3.0
Z_CATCH = BASE_T + GAP                     # bottom of catch/pawl layer
Z_COVER = Z_CATCH + CATCH_T + GAP          # bottom of cover plate
STACK_T = Z_COVER + COVER_T                # 12 mm

# --- Rotary catch ------------------------------------------------------------
CATCH_R = 14.0          # catch outer radius = radius of the locking notch (r_c)
CHANNEL_X = -5.0        # entry channel centreline offset from the catch pivot (a)
BAR_Y_CLOSED = -3.0     # bar centre height when latched
NOTCH_ANGLE = 20.0      # deg, where the pawl engages the catch rim when latched
NOTCH_DEPTH = 1.8

# --- Pawl ----------------------------------------------------------------------
PAWL_ARM = 12.0         # pawl pivot to tip contact (r_p)
PAWL_TAIL = 26.0        # pawl pivot to solenoid pin (r_s)
PAWL_W = 6.0
PAWL_LOCK_ANGLE = 3.0  # deg the strut leans past neutral so load pushes the pawl IN (never out)
PAWL_RELEASE_ROT = 10.5 # deg CCW: tip lifts 12*sin(10.5) = 2.2 mm, notch is 1.8 mm

# --- Solenoid (JF-0530B class open-frame push/pull) ---------------------------
SOL_BODY = (13.0, 27.0, 14.0)  # x, y, z of frame
SOL_PLUNGER_D = 4.5

# --- Plate outline -------------------------------------------------------------
PLATE_X = (-30.0, 48.0)
PLATE_Y = (-18.0, 52.0)

# Stirrup links sit outside the housing, spaced to clear the 20 mm tape
LINK_GAP = TAPE_W + 3.0               # inner spacing between links
Z_LINK_IN = STACK_T / 2 - LINK_GAP / 2 # inner face of the -Z link


def catch_open_rot():
    """Catch rotation (deg CCW) from latched to open. The slot is radial, so the
    catch angle follows the bar as it slides along the entry channel; it is
    open when the bar reaches the catch rim."""
    th_closed = math.atan2(BAR_Y_CLOSED, CHANNEL_X)
    y_open = -math.sqrt(CATCH_R**2 - CHANNEL_X**2)
    th_open = math.atan2(y_open, CHANNEL_X)
    return math.degrees(th_open - th_closed)


def bar_closed():
    return (CHANNEL_X, BAR_Y_CLOSED)


def lever_a():
    """Moment arm of the line load about the catch pivot (load acts in -Y)."""
    return abs(CHANNEL_X)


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
