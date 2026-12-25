"""Every dimension of the transmitter housing, in one place (mm).

LANDSCAPE layout (Cal, 2026-12-22): held with the antenna end on the RIGHT.
The control strip runs along the board's right long edge (+X in board
coordinates), which is the BOTTOM of the remote as held. In the hand:
board +Y = right, board +X = down. Renders are rotated to match.

Coordinates are board coordinates: origin at the centre of the 52 x 84 PCB,
+X right, +Y toward the antenna (top) edge, +Z out of the component side
(toward the e-paper and the front face). The board's top copper is z = 0.
KiCad (xk, yk) -> (xk - 126, 142 - yk).
"""

# --- PCB --------------------------------------------------------------------
PCB_W, PCB_H, PCB_T, PCB_R = 52.0, 84.0, 1.6, 2.0
PCB_GAP = 0.6                 # board edge to inside wall

# M3 mounting holes (3.2 mm NPTH, 7.2 mm top-side keep-clear), as placed by
# the layout thread 2026-12-21 (KiCad): H1 (104.0, 178.0), H2 (148.5, 145.5),
# H3 (104.0, 154.0), H4 (147.6, 180.1). All >= 15 mm from the antenna strip.
HOLES = [(-22.0, -36.0), (22.5, -3.5), (-22.0, -12.0), (21.6, -38.1)]
EDGE_RIB_X = []                      # not needed with four holes
EDGE_POST_XY = []
HOLE_D = 3.2

# ESP32-S3-WROOM-1 PCB antenna strip (top 6 mm of the module). No metal,
# battery or e-paper within KEEP_ANT of it.
ANT = (-9.0, 36.0, 9.0, 42.0)
KEEP_ANT = 15.0

# --- Shell ------------------------------------------------------------------
WALL = 2.5                    # side walls
WALL_TOP = 3.0                # antenna end (carries the lid hook slots)
FRONT_T = 3.0                 # front face
LID_T = 3.0                   # back lid
CORNER_R = 5.0                # outside corner radius in plan
EDGE_R = 1.5                  # outside edge round

FRONT_CLR = 12.5              # board top to inside of the front face: fits the
                              # mated JST-PH plugs on J3/J5 (~10.5) with wire bend
IN_X = PCB_W / 2 + PCB_GAP    # 26.6 (board edge to wall, left side = top as held)
IN_TOP = PCB_H / 2 + PCB_GAP  # 42.6 (antenna end)
IN_BOT = -IN_TOP              # -42.6
DECK_LEN = 22.0               # control strip beside the board's +X edge
IN_X1 = IN_X + DECK_LEN       # 48.6 (+X inner wall = bottom as held)

# --- Battery (803450, 1500 mAh, with protection PCB) ------------------------
BAT_L, BAT_W, BAT_T = 50.0, 34.0, 8.0
BAT_T_SPACE = 8.5             # allows for swell
BAT_FOAM = 1.0                # foam pad on the lid
BAT_GAP = 0.5                 # air between cell and the board's back
# Portrait, behind the lower board, protection-PCB end down (lead goes round
# the board's bottom edge to J5). Sits between the H3/H4 screw standoffs.
BAT_CX, BAT_CY = -1.25, -17.0

Z_BOARD_BACK = -PCB_T
Z_BACK_IN = Z_BOARD_BACK - BAT_GAP - BAT_T_SPACE - BAT_FOAM   # -11.6
Z_BACK_OUT = Z_BACK_IN - LID_T                               # -14.6
Z_FRONT_IN = FRONT_CLR                                       # 12.5
Z_FRONT_OUT = Z_FRONT_IN + FRONT_T                           # 15.5

# --- E-paper GDEM0154D67WT (31.8 x 37.32 x 1.0, AA 27 x 27) -----------------
# Lies 3.6 mm above the board (clears the 3.0 mm E22) with its FPC folding
# back into J1; its bottom edge is about 1.3 mm past J1's courtyard.
EPD_W, EPD_H, EPD_T = 31.8, 37.32, 1.0
EPD_CX = -0.3                 # 0.3 mm left of J1 so the glass edge clears the J3 header body
EPD_BOT = -23.5
EPD_Z = 3.6                   # back face of the glass
EPD_AA = 27.0
EPD_FPC_W = 12.5              # ribbon width and thickness of its stiffened end (panel drawing)
EPD_FPC_T = 0.3
EPD_FPC_Z = 0.7               # ribbon mid height where it enters J1
EPD_AA_TOP_MARGIN = 2.4
EPD_AA_CY = EPD_BOT + EPD_H - EPD_AA_TOP_MARGIN - EPD_AA / 2    # -2.08

# Window: UV-stabilised polycarbonate, bonded into a pocket in the front face
WIN_W, WIN_H, WIN_T = 35.0, 35.0, 1.5
WIN_TAPE = 0.5                # 3M VHB 4910 ring (or clear neutral-cure silicone)
WIN_POCKET_CLR = 0.2
APERTURE = 28.6               # viewing hole (AA 27 + 0.8 each side)
TUNNEL_WALL = 1.2             # light tunnel from the front face down to the glass
EPD_FOAM = 0.5                # foam ring between tunnel and glass border

# --- Status LED light pipe (D3 red / D4 green) ------------------------------
LED_XY = (16.8, 23.5)
LIGHTPIPE_D = 3.0             # 3 mm clear PC/acrylic rod

# --- Controls ---------------------------------------------------------------
# No waterproofing (Cal, 2026-12-23: "not relevant, drop the gasket"), so
# ordinary switches are fine. ARM: 1/4" (6.35 mm) bushing sub-miniature
# toggle in a slot well so the lever can't be knocked. FIRE: 12 mm panel
# momentary push button in a guard well. The wells stay: they stop accidental
# presses, not water.
DECK_CX = IN_X + DECK_LEN / 2 # 37.6
ARM_XY = (DECK_CX, -28.0)     # bottom-left as held
FIRE_XY = (DECK_CX, 28.0)     # bottom-right as held
TOGGLE_HOLE = 6.5
FIRE_HOLE = 12.2
FIRE_DEPTH = 16.0             # deepest button behind the panel, terminals included (leaves ~5 mm for wires)
ARM_WELL = (20.0, 11.0, 4.0)  # x, y, depth of the lever slot (lever throws along X = up/down as held)
ARM_KEY = (-6.0, 0.0)         # anti-rotation hole offset from the bushing
FIRE_WELL_D, FIRE_WELL_DEPTH = 21.0, 3.0
# POWER: KCD11 snap-in mini rocker (Cal, 2026-12-23: "let's do the kcd11", same
# switch as the receiver), 15 x 10.5 mm face, in the +X end wall (bottom face as
# held), between ARM and FIRE, rocking left/right as held. Hanxia KCD11-2P drawing
# (reference/KCD11-2P_Hanxia_rocker_switch_drawing.pdf): 9 x 14 hole, panel 0.6-1.5,
# body 9 x 13.2 (+-0.2), 17.4 behind the face with terminals. Same hole as the
# receiver: keep them matched, and check a real switch before printing.
PWR_Y, PWR_Z = 0.0, 0.5
PWR_CUT = (14.0, 9.2)         # y, z: panel cutout
PWR_FLANGE = (15.8, 11.3, 1.5)  # y, z, depth of the recess the bezel sits in (keeps it near flush)
PWR_PANEL = 1.4               # wall left for the snap clips (drawing: 0.6-1.5 mm)
PWR_BODY = (13.6, 9.4, 16.5)  # body behind the panel incl. terminals (drawing: 17.4 behind the face)

# --- Ports ------------------------------------------------------------------
# USB-C on the LEFT edge, high, next to the ESP32 USB pins (layout thread
# 2026-12-21: KiCad y 121.8). Change USB_SIDE / USB_Y to follow the layout.
USB_SIDE = -1                 # -1 left wall, +1 right wall
USB_Y = 20.2
USB_Z = 1.63                  # centre of a top-mount USB4105 (3.26 tall)
USB_OPEN = (13.0, 7.2)        # fits common plug overmolds; left open (no bung)
# The receptacle's face is only 0.03 mm inside the wall, so a shallow channel in
# the wall runs from the opening to the back rim: the board drops straight in.
USB_RELIEF = (10.2, 0.6, 0.5) # y width (shell is 8.94), depth into the wall, z margin above the shell
USB_SHELL_H = 3.26

# SMA bulkhead (Taoglas CAB.011 pigtail from the E22) in the -X wall (top face
# as held); the Taoglas TI.08.C.0111 54 mm stub stands straight up. At y = 0 the
# bulkhead's crimp ferrule and 17 mm heat-shrink tail ran into the light tunnel
# and screen frame, so it sits below the screen at y -27: about 1 mm clear of
# the frame and of the H1 boss whichever way the hex turns, and the antenna's
# hinge base is 47 mm from USB-C instead of 20.
SMA_Y, SMA_Z = -27.0, 8.0
SMA_HOLE = 6.5                # 1/4-36 UNS thread, 6.35 mm
SMA_FLAT = 5.8                # D-flat across (anti-rotation), set None for round

# --- Fasteners --------------------------------------------------------------
INSERT_HOLE = 4.0             # M3 x 5.7 brass heat-set insert (4.6 knurl)
INSERT_DEPTH = 6.5
BOSS_D = 7.0
STANDOFF_D = 5.8              # lid standoffs at the board holes
SCREW_CLR = 3.4
CSK_D = 6.4                   # M3 countersunk head (ISO 10642), 90 deg

# Lid screws through the board: M3 x 20 CSK, lid -> standoff -> board -> insert
# in the front-shell boss. Deck corners: M3 x 10 CSK into inserts.
DECK_BOSSES = [(IN_X1 - 3.8, -36.5), (IN_X1 - 3.8, IN_TOP - 3.8)]
LANYARD_XY = (IN_X1 - 3.5, IN_BOT + 1.0)   # 3.5 mm Z-through hole, bottom-left corner as held
LANYARD_D = 3.5

# Lid hooks at the antenna end (no metal there)
HOOK_X = (-14.0, 14.0)
HOOK_W, HOOK_T, HOOK_H, HOOK_BARB = 8.0, 1.6, 6.0, 1.0

# Optional magnetic sun cover over the window: 2 x 6 x 2 mm N52 discs each side
MAG_D, MAG_T = 6.1, 2.1  # 6 x 2 mm N52 discs, glued in
MAG_XY = [(-21.6, -2.1), (21.6, -2.1)]  # either side of the window

# Screen frame: clips over the end of the light tunnel (crush ribs) and holds
# the glass by its edges. Open on the FPC side and notched round J3.
FRAME_WALL = 0.85             # two 0.4 mm nozzle lines; the frame's outside is as it was at 1.0 with 0.2 clearance
FRAME_GLASS_CLR = 0.35        # glass to frame pocket, each side (the panel itself is +-0.2)
FRAME_FPC_OPEN = 14.5         # gap in the bottom wall for the 12.5 mm ribbon
FRAME_SLEEVE_CLR = 0.1        # tunnel to sleeve, each side (crush ribs take up the rest)
FRAME_RIB = 0.2               # crush-rib interference; PETG is tougher than ASA, so keep it small
FRAME_Z0 = 3.8                # frame underside (E22 top is 3.0); the glass back is 0.2 lower
FRAME_Z1 = 8.5                # top of the sleeve
