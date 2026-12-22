"""Printable ASA housing for the transmitter (handheld remote).

Parts
-----
shell     front shell (the "tub"): front face, walls, e-paper window pocket and
          light tunnel, ARM / FIRE / POWER wells, USB-C and SMA holes, LED light
          pipe, PCB bosses with M3 heat-set inserts, deck screw bosses, hook
          slots for the lid. Print face down (front on the bed), no supports.
lid       back lid: gasket groove, standoffs that clamp the PCB, battery
          cradle ribs, two hooks at the antenna end. Print outer face down.
window    1.5 mm UV-stabilised polycarbonate, laser cut (DXF exported too).
usb_bung  TPU 95A plug for the USB-C opening, tethered to the shell.
sun_cover optional ASA cover over the window, held by 2 magnets each side.

Assembly in one sentence: the PCB drops into the shell face down onto four
bosses, the battery lies on its back, and the lid's four standoffs clamp
both when the lid's M3 x 20 countersunk screws go through the board holes into
the bosses' inserts. Two more M3 x 10 at the deck corners and two printed
hooks at the antenna end close the gasket. No metal within 15 mm of the
ESP32 antenna.
"""

import math

import cadquery as cq

import params as p

XO = p.IN_X + p.WALL                  # outer face of the -X wall (top as held), as +ve number
X1_O = p.IN_X1 + p.WALL               # outer face of the +X wall (bottom as held)
Y_TOP_O = p.IN_TOP + p.WALL_TOP       # outer antenna end
Y_BOT_O = p.IN_BOT - p.WALL           # outer other end
CX_O = (X1_O - XO) / 2
W_O = X1_O + XO
CY_O = (Y_TOP_O + Y_BOT_O) / 2
LEN_O = Y_TOP_O - Y_BOT_O
CX_I = (p.IN_X1 - p.IN_X) / 2
W_I = p.IN_X1 + p.IN_X
CY_I = (p.IN_TOP + p.IN_BOT) / 2
LEN_I = p.IN_TOP - p.IN_BOT


def outer_size():
    """(long side, short side, depth) as held: landscape."""
    return LEN_O, W_O, p.Z_FRONT_OUT - p.Z_BACK_OUT


def _rr(w, h, r, z0, z1, cx=0.0, cy=0.0):
    """Rounded rectangle prism from z0 to z1."""
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, cy)
            .rect(w, h).extrude(z1 - z0).edges("|Z").fillet(r))


def _cyl(d, z0, z1, x, y):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def _box(x0, y0, z0, x1, y1, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def win_centre():
    return p.EPD_CX, p.EPD_AA_CY


# ----------------------------------------------------------------------------
def shell():
    zb, zf_in, zf = p.Z_BACK_IN, p.Z_FRONT_IN, p.Z_FRONT_OUT
    body = _rr(W_O, LEN_O, p.CORNER_R, zb, zf, CX_O, CY_O)
    body = body.faces(">Z").edges().fillet(p.EDGE_R)
    cav = _rr(W_I, LEN_I, p.CORNER_R - p.WALL, zb - 1, zf_in, CX_I, CY_I)
    s = body.cut(cav)

    # --- solid corner (+X, -Y) for the lanyard hole ----------------------
    s = s.union(_box(p.IN_X1 - 7.2, p.IN_BOT - 0.5, zb, p.IN_X1 + 0.5, p.IN_BOT + 4.8, zf_in + 0.5))

    # --- PCB bosses (front face down to the board top) --------------------
    for x, y in p.HOLES:
        s = s.union(_cyl(p.BOSS_D, 0.0, zf_in + 0.5, x, y))
    # --- ribs that hold the board's bottom edge (copper-free strip) -------
    for x in p.EDGE_RIB_X:
        s = s.union(_box(x - 1.0, -p.PCB_H / 2 - 0.6, 0.0, x + 1.0, -p.PCB_H / 2 + 0.45, zf_in + 0.5))
    # --- deck screw bosses (rim to front face) ----------------------------
    for x, y in p.DECK_BOSSES:
        s = s.union(_cyl(p.BOSS_D, zb, zf_in + 0.5, x, y))

    # --- e-paper light tunnel ---------------------------------------------
    wx, wy = win_centre()
    zt0 = p.EPD_Z + p.EPD_T + p.EPD_FOAM
    t_out = p.APERTURE + 2 * p.TUNNEL_WALL
    tunnel = _box(wx - t_out / 2, wy - t_out / 2, zt0, wx + t_out / 2, wy + t_out / 2, zf_in + 0.5)
    s = s.union(tunnel)

    # --- LED light-pipe tube ----------------------------------------------
    lx, ly = p.LED_XY
    s = s.union(_cyl(6.0, 2.6, zf_in + 0.5, lx, ly))

    # --- ARM lever well (slot) and FIRE guard well: thick pads inside ------
    aw, ah, ad = p.ARM_WELL
    ax, ay = p.ARM_XY
    a_floor_in = zf - ad - p.FRONT_T
    s = s.union(_rr(aw + 4, ah + 4, 3, a_floor_in, zf_in + 0.5, ax, ay))
    fx, fy = p.FIRE_XY
    f_floor_in = zf - p.FIRE_WELL_DEPTH - p.FRONT_T
    s = s.union(_cyl(p.FIRE_WELL_D + 4, f_floor_in, zf_in + 0.5, fx, fy))

    # --- POWER rocker: pad inside the +X end wall so the recess leaves a
    # snap-clip panel of PWR_PANEL ----------------------------------------
    fy_, fz_, fd = p.PWR_FLANGE
    x_panel_in = X1_O - fd - p.PWR_PANEL
    s = s.union(_box(x_panel_in, p.PWR_Y - fy_ / 2 - 2.5, p.PWR_Z - fz_ / 2 - 2.5,
                     p.IN_X1 + 0.5, p.PWR_Y + fy_ / 2 + 2.5, p.PWR_Z + fz_ / 2 + 2.5))

    # ================= cuts =================================================
    # window pocket + aperture + tunnel bore
    pk_w, pk_h = p.WIN_W + 2 * p.WIN_POCKET_CLR, p.WIN_H + 2 * p.WIN_POCKET_CLR
    pk_depth = p.WIN_T + p.WIN_TAPE
    s = s.cut(_rr(pk_w, pk_h, 1.2, zf - pk_depth, zf + 1, wx, wy))
    s = s.cut(_rr(p.APERTURE, p.APERTURE, 0.8, zt0 - 1, zf + 1, wx, wy))

    # light pipe bore (3 mm rod, light press)
    s = s.cut(_cyl(p.LIGHTPIPE_D + 0.1, 2.0, zf + 1, lx, ly))

    # PCB boss insert holes (open toward the board)
    for x, y in p.HOLES:
        s = s.cut(_cyl(p.INSERT_HOLE, -1, p.INSERT_DEPTH, x, y))
    # deck boss insert holes (open toward the lid)
    for x, y in p.DECK_BOSSES:
        s = s.cut(_cyl(p.INSERT_HOLE, zb - 1, zb + p.INSERT_DEPTH + 1.5, x, y))

    # ARM well + bushing hole (+ 2.5 mm anti-rotation hole for the tab washer)
    s = s.cut(_rr(aw, ah, 2.5, zf - ad, zf + 1, ax, ay))
    s = s.cut(_cyl(p.TOGGLE_HOLE, a_floor_in - 1, zf, ax, ay))
    s = s.cut(_cyl(2.6, a_floor_in - 1, zf, ax + p.ARM_KEY[0], ay + p.ARM_KEY[1]))
    # FIRE well + button hole
    s = s.cut(_cyl(p.FIRE_WELL_D, zf - p.FIRE_WELL_DEPTH, zf + 1, fx, fy))
    s = s.cut(_cyl(p.FIRE_HOLE, f_floor_in - 1, zf, fx, fy))

    # POWER rocker: bezel recess + rectangular snap-in cutout
    s = s.cut(_box(X1_O - fd, p.PWR_Y - fy_ / 2, p.PWR_Z - fz_ / 2,
                   X1_O + 1, p.PWR_Y + fy_ / 2, p.PWR_Z + fz_ / 2).edges("|X").fillet(1.0))
    cy_, cz_ = p.PWR_CUT
    s = s.cut(_box(x_panel_in - 1, p.PWR_Y - cy_ / 2, p.PWR_Z - cz_ / 2,
                   X1_O, p.PWR_Y + cy_ / 2, p.PWR_Z + cz_ / 2))

    # USB-C opening (stadium) through the side wall
    uw, uh = p.USB_OPEN
    xw = p.USB_SIDE * (p.IN_X + p.WALL / 2)
    usb = (cq.Workplane("YZ").workplane(offset=xw - 3).center(p.USB_Y, p.USB_Z)
           .slot2D(uw, uh, 0).extrude(6))
    s = s.cut(usb)
    # tether peg hole for the bung, beside the port
    s = s.cut(cq.Workplane("YZ").workplane(offset=xw - 3).center(p.USB_Y + p.TETHER_DY, p.USB_Z)
              .circle(1.1).extrude(6))

    # SMA bulkhead hole (D-flat) in the left wall
    sma = cq.Workplane("YZ").workplane(offset=-XO - 1).center(p.SMA_Y, p.SMA_Z).circle(p.SMA_HOLE / 2).extrude(p.WALL + 2)
    if p.SMA_FLAT:
        keep = _box(-XO - 2, p.SMA_Y - 10, p.SMA_Z - p.SMA_HOLE, -p.IN_X + 1, p.SMA_Y + 10,
                    p.SMA_Z - p.SMA_HOLE / 2 + (p.SMA_HOLE - p.SMA_FLAT) - 0.0)
        sma = sma.cut(keep)
    s = s.cut(sma)

    # lid hook slots in the antenna-end wall
    for hx in p.HOOK_X:
        s = s.cut(_box(hx - p.HOOK_W / 2 - 0.3, p.IN_TOP - 0.5, zb + 3.3,
                       hx + p.HOOK_W / 2 + 0.3, p.IN_TOP + 1.3, zb + 6.6))

    # lanyard hole (Z through)
    lx2, ly2 = p.LANYARD_XY
    s = s.cut(_cyl(p.LANYARD_D, zb - 1, zf + 1, lx2, ly2))

    # magnet pockets for the optional sun cover (glue 6 x 2 discs in)
    for mx, my in p.MAG_XY:
        s = s.cut(_cyl(p.MAG_D, zf - p.MAG_T, zf + 1, mx, my))
    return s


# ----------------------------------------------------------------------------
def _ring(offset_out, offset_in, z0, z1):
    """Ring following the shell outline, between two inward offsets."""
    def rr(off):
        return _rr(W_O - 2 * off, LEN_O - 2 * off, max(p.CORNER_R - off, 0.3), z0, z1, CX_O, CY_O)
    return rr(offset_out).cut(rr(offset_in))


def lid():
    zb, zo = p.Z_BACK_IN, p.Z_BACK_OUT
    l = _rr(W_O, LEN_O, p.CORNER_R, zo, zb, CX_O, CY_O)
    l = l.faces("<Z").edges().fillet(p.EDGE_R)

    # standoffs that clamp the PCB against the shell bosses
    for x, y in p.HOLES:
        l = l.union(_cyl(p.STANDOFF_D, zb - 0.1, p.Z_BOARD_BACK, x, y))

    # posts under the board's bottom edge (0.2 mm short; the screws clamp)
    for x, y in p.EDGE_POST_XY:
        l = l.union(_cyl(4.0, zb - 0.1, p.Z_BOARD_BACK - 0.2, x, y))

    # battery cradle: low ribs round the cell, open at the lead end (bottom)
    bx0 = p.BAT_CX - p.BAT_W / 2 - 0.6
    bx1 = p.BAT_CX + p.BAT_W / 2 + 0.6
    by0 = p.BAT_CY - p.BAT_L / 2 - 0.6
    by1 = p.BAT_CY + p.BAT_L / 2 + 0.6
    rib_h = 2.5
    for (x0, y0, x1, y1) in [(bx0 - 1.0, by0 + 8, bx0, by1 + 1.0), (bx1, by0 + 8, bx1 + 1.0, by1 + 1.0),
                             (bx0 - 1.0, by1, bx0 + 10, by1 + 1.0), (bx1 - 10, by1, bx1 + 1.0, by1 + 1.0)]:
        l = l.union(_box(x0, y0, zb - 0.1, x1, y1, zb + rib_h))

    # hooks at the antenna end
    for hx in p.HOOK_X:
        y1 = p.IN_TOP - 0.25
        tab = _box(hx - p.HOOK_W / 2, y1 - p.HOOK_T, zb - 0.1, hx + p.HOOK_W / 2, y1, zb + p.HOOK_H)
        barb = (cq.Workplane("YZ").workplane(offset=hx - p.HOOK_W / 2)
                .polyline([(y1 - 0.01, zb + 3.6), (y1 + p.HOOK_BARB, zb + 4.4),
                           (y1 + p.HOOK_BARB, zb + 5.2), (y1 - 0.01, zb + p.HOOK_H)]).close()
                .extrude(p.HOOK_W))
        l = l.union(tab).union(barb)

    # gasket groove under the shell rim (centre of the side walls)
    off = p.WALL / 2
    l = l.cut(_ring(off - p.GROOVE_W / 2, off + p.GROOVE_W / 2, zb - p.GROOVE_D, zb + 1))

    # screw holes + countersinks: board standoffs and deck corners
    for x, y in list(p.HOLES) + list(p.DECK_BOSSES):
        l = l.cut(_cyl(p.SCREW_CLR, zo - 1, p.Z_BOARD_BACK + 1, x, y))
        l = l.cut(cq.Workplane("XY").workplane(offset=zo).center(x, y)
                  .circle(p.CSK_D / 2 + 0.1).workplane(offset=(p.CSK_D - p.SCREW_CLR) / 2)
                  .circle(p.SCREW_CLR / 2).loft())
    # lanyard
    l = l.cut(_cyl(p.LANYARD_D, zo - 1, zb + 1, *p.LANYARD_XY))
    return l


# ----------------------------------------------------------------------------
def window():
    wx, wy = win_centre()
    zf = p.Z_FRONT_OUT
    z0 = zf - p.WIN_T - p.WIN_TAPE + p.WIN_TAPE
    return _rr(p.WIN_W, p.WIN_H, 1.0, z0, z0 + p.WIN_T, wx, wy)


def window_tape():
    wx, wy = win_centre()
    z0 = p.Z_FRONT_OUT - p.WIN_T - p.WIN_TAPE
    outer = _rr(p.WIN_W - 0.4, p.WIN_H - 0.4, 1.0, z0, z0 + p.WIN_TAPE, wx, wy)
    inner = _rr(p.APERTURE + 1.0, p.APERTURE + 1.0, 1.0, z0 - 1, z0 + 1, wx, wy)
    return outer.cut(inner)


def gasket():
    off = p.WALL / 2
    r = p.GASKET_CORD / 2
    return _ring(off - r, off + r, p.Z_BACK_IN - p.GROOVE_D, p.Z_BACK_IN - p.GROOVE_D + p.GASKET_CORD * 0.75 + 0.33)


def usb_bung():
    """TPU 95A plug: stadium body that fills the opening, a thin flange, a
    pull tab and a tether strap ending in a mushroom peg that snaps through
    the 2.2 mm hole beside the port. Built for the right wall, mirrored for
    the left."""
    uw, uh = p.USB_OPEN
    yc, zc = p.USB_Y, p.USB_Z

    body = (cq.Workplane("YZ").workplane(offset=p.IN_X + 0.3).center(yc, zc)
            .slot2D(uw + 0.2, uh + 0.2, 0).extrude(XO - p.IN_X - 0.3))
    flange = (cq.Workplane("YZ").workplane(offset=XO).center(yc, zc)
              .slot2D(uw + 3.0, uh + 3.0, 0).extrude(1.0))
    strap = cq.Workplane("YZ").workplane(offset=XO).center(yc + p.TETHER_DY * 0.6, zc).rect(10.0, 3.0).extrude(1.0)
    peg = cq.Workplane("YZ").workplane(offset=p.IN_X).center(yc + p.TETHER_DY, zc).circle(1.0).extrude(XO - p.IN_X)
    head = cq.Workplane("YZ").workplane(offset=p.IN_X - 1.2).center(yc + p.TETHER_DY, zc).circle(1.6).extrude(1.2)
    tab = cq.Workplane("YZ").workplane(offset=XO).center(yc - uw / 2 - 1.0, zc).rect(3.0, 4.0).extrude(4.0)
    b = body.union(flange).union(strap).union(peg).union(head).union(tab)
    return b.mirror("YZ") if p.USB_SIDE < 0 else b


def sun_cover():
    """Optional: covers the window in strong sun or for transport. Sits on
    the front face, held by magnets in both parts (opposite poles)."""
    zf = p.Z_FRONT_OUT
    w = 2 * (max(abs(m[0]) for m in p.MAG_XY) + 4.5)
    ys = [m[1] for m in p.MAG_XY]
    h = max(p.WIN_H + 6, max(ys) - min(ys) + 9)
    cy = (max(ys) + min(ys)) / 2
    c = _rr(w, h, 3.0, zf + 0.05, zf + 2.25, 0, cy)
    c = c.faces(">Z").edges().fillet(0.8)
    for mx, my in p.MAG_XY:
        c = c.cut(_cyl(p.MAG_D, zf, zf + p.MAG_T, mx, my))
    # finger notch on the +X edge (bottom as held)
    c = c.cut(_cyl(12, zf - 1, zf + 3, w / 2 + 3.5, cy))
    return c


def screen_frame():
    """Printed frame that presses over the end of the e-paper light tunnel.
    A pocket holds the glass by its edges; the side the FPC leaves by is
    open, and the wall is notched round the J3 header."""
    gx0 = p.EPD_CX - p.EPD_W / 2 - p.FRAME_GLASS_CLR
    gx1 = p.EPD_CX + p.EPD_W / 2 + p.FRAME_GLASS_CLR
    gy0 = p.EPD_BOT - p.FRAME_GLASS_CLR
    gy1 = p.EPD_BOT + p.EPD_H + p.FRAME_GLASS_CLR
    w = p.FRAME_WALL
    zg = p.EPD_Z + p.EPD_T + 0.05                       # glass top
    wx, wy = win_centre()
    t = p.APERTURE / 2 + p.TUNNEL_WALL                  # tunnel outer half size
    sx0, sx1 = wx - t - p.FRAME_SLEEVE_CLR, wx + t + p.FRAME_SLEEVE_CLR
    sy0, sy1 = wy - t - p.FRAME_SLEEVE_CLR, wy + t + p.FRAME_SLEEVE_CLR
    ox0, ox1 = min(gx0, sx0) - w, max(gx1, sx1) + w
    oy0, oy1 = min(gy0, sy0) - w, max(gy1, sy1) + w
    f = _box(ox0, oy0, p.FRAME_Z0, ox1, oy1, p.FRAME_Z1)
    f = f.cut(_box(gx0, gy0, p.FRAME_Z0 - 1, gx1, gy1, zg))                  # glass pocket
    f = f.cut(_box(sx0, sy0, zg - 0.01, sx1, sy1, p.FRAME_Z1 + 1))           # tunnel sleeve
    f = f.cut(_box(wx - p.APERTURE / 2, wy - p.APERTURE / 2, p.FRAME_Z0 - 1,
                   wx + p.APERTURE / 2, wy + p.APERTURE / 2, p.FRAME_Z1 + 1))
    # lead-in chamfer on the pocket mouth so the glass finds its way in
    f = f.cut(cq.Workplane("XY").workplane(offset=p.FRAME_Z0 - 0.01)
              .center((gx0 + gx1) / 2, (gy0 + gy1) / 2).rect(gx1 - gx0 + 1.2, gy1 - gy0 + 1.2)
              .workplane(offset=0.6).rect(gx1 - gx0, gy1 - gy0).loft())
    # FPC side open (the glass's bottom edge, toward J1)
    f = f.cut(_box(p.EPD_CX - 6.0, oy0 - 1, p.FRAME_Z0 - 1, p.EPD_CX + 6.0, gy0 + 0.01, p.FRAME_Z1 + 1))
    # notch round J3 (courtyard x >= 15.55, y 5.7..11.2) + 0.3 mm
    f = f.cut(_box(15.25, 5.4, p.FRAME_Z0 - 1, ox1 + 1, 11.5, p.FRAME_Z1 + 1))
    # crush ribs: one per side, 0.25 into the sleeve gap
    r = p.FRAME_RIB + p.FRAME_SLEEVE_CLR
    zr0 = zg + 0.5
    for x0, y0, x1, y1 in [(sx0, wy - 3, sx0 + r, wy + 3), (sx1 - r, wy - 8, sx1, wy - 2),
                           (wx - 3, sy0, wx + 3, sy0 + r), (wx - 3, sy1 - r, wx + 3, sy1)]:
        f = f.union(_box(x0, y0, zr0, x1, y1, p.FRAME_Z1))
    return f


# ----------------------------------------------------------------------------
def inserts():
    """Brass M3 heat-set inserts (visual)."""
    out = None
    for x, y in p.HOLES:
        q = _cyl(4.6, 0.0, 5.7, x, y).cut(_cyl(3.0, -1, 7, x, y))
        out = q if out is None else out.union(q)
    for x, y in p.DECK_BOSSES:
        q = _cyl(4.6, p.Z_BACK_IN, p.Z_BACK_IN + 5.7, x, y).cut(_cyl(3.0, p.Z_BACK_IN - 1, 0, x, y))
        out = out.union(q)
    return out


def screws():
    out = None
    for x, y in p.HOLES:
        q = (_cyl(2.9, p.Z_BACK_OUT + 1.6, p.Z_BACK_OUT + 20, x, y)
             .union(cq.Workplane("XY").workplane(offset=p.Z_BACK_OUT).center(x, y).circle(3.0)
                    .workplane(offset=1.65).circle(1.45).loft()))
        out = q if out is None else out.union(q)
    for x, y in p.DECK_BOSSES:
        q = (_cyl(2.9, p.Z_BACK_OUT + 1.6, p.Z_BACK_OUT + 10, x, y)
             .union(cq.Workplane("XY").workplane(offset=p.Z_BACK_OUT).center(x, y).circle(3.0)
                    .workplane(offset=1.65).circle(1.45).loft()))
        out = out.union(q)
    return out
