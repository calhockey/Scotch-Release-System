"""Every dimension of the transmitter housing, in one place (mm).

Coordinates are board coordinates: origin at the centre of the 52 x 84 PCB,
+X right, +Y toward the antenna (top) edge, +Z out of the component side
(toward the e-paper and the front face). The board's top copper is z = 0.
KiCad (xk, yk) -> (xk - 126, 142 - yk).
"""

# --- PCB --------------------------------------------------------------------
PCB_W, PCB_H, PCB_T, PCB_R = 52.0, 84.0, 1.6, 2.0
PCB_GAP = 0.6                 # board edge to inside wall

# Proposed M3 mounting holes (board coords). KiCad: H1 (103.5, 115.0),
# H2 (148.5, 145.5), H3 (104.0, 154.0). Each keeps a 7.2 mm circle clear of
# every footprint (bosses come down from the front) and is >= 16 mm from the
# ESP32 antenna strip. The power section at the bottom has no free spot, so
# the bottom edge is held by ribs on the 0.55 mm copper-free edge strip
# (front) and two posts (lid) instead of a fourth screw.
HOLES = [(-22.5, 27.0), (22.5, -3.5), (-22.0, -12.0)]
EDGE_RIB_X = [-22.0, -2.0, 23.5]     # front-shell ribs on the bottom edge strip
EDGE_POST_XY = [(-22.5, -40.4), (22.5, -40.4)]   # lid posts under the board back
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
IN_X = PCB_W / 2 + PCB_GAP    # 26.6
IN_TOP = PCB_H / 2 + PCB_GAP  # 42.6
DECK_LEN = 29.4               # control deck below the board's bottom edge
IN_BOT = -(PCB_H / 2 + DECK_LEN)   # -71.4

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
EPD_CX = 0.0
EPD_BOT = -23.5
EPD_Z = 3.6                   # back face of the glass
EPD_AA = 27.0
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
# ARM: 1/4" (6.35 mm) bushing sub-miniature sealed toggle with a boot, in a
# slot well so the lever can't be knocked. FIRE: 12 mm IP67 momentary
# push button in a guard well. POWER: sealed sub-mini toggle in the bottom end.
ARM_XY = (-13.5, -56.0)
FIRE_XY = (13.5, -56.0)
TOGGLE_HOLE = 6.5
FIRE_HOLE = 12.2
ARM_WELL = (11.0, 22.0, 4.0)  # w, h, depth of the lever slot in the front face
FIRE_WELL_D, FIRE_WELL_DEPTH = 21.0, 3.0
PWR_X, PWR_Z = 0.0, 0.5
PWR_WELL = (12.0, 9.0, 4.0)   # w (x), h (z), depth (y) pocket in the bottom end

# --- Ports ------------------------------------------------------------------
# USB-C: the deck blocks the board's bottom edge, so the housing assumes J2
# moves to the LEFT edge. Change USB_SIDE / USB_Y to follow the layout.
USB_SIDE = -1                 # -1 left wall, +1 right wall
USB_Y = -31.0
USB_Z = 1.63                  # centre of a top-mount USB4105 (3.26 tall)
USB_OPEN = (13.0, 7.2)        # fits common plug overmolds; TPU bung seals it

# SMA bulkhead (IPEX pigtail from the E22) in the left wall, above the E22,
# 20 mm from the ESP32 antenna. Use an angled/swivel 915 MHz whip.
SMA_Y, SMA_Z = 18.0, 8.0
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
DECK_BOSSES = [(-21.0, -66.4), (22.6, -67.4)]
LANYARD_XY = (-25.6, -67.9)   # 3.5 mm Z-through hole in the solid bottom-left corner
LANYARD_D = 3.5

# Lid hooks at the antenna end (no metal there)
HOOK_X = (-14.0, 14.0)
HOOK_W, HOOK_T, HOOK_H, HOOK_BARB = 8.0, 1.6, 6.0, 1.0

# Gasket: 1.5 mm silicone cord in a groove in the lid, under the shell rim
GASKET_CORD = 1.5
GROOVE_W, GROOVE_D = 1.6, 1.1

# Optional magnetic sun cover over the window: 2 x 6 x 2 mm N52 discs each side
MAG_D, MAG_T = 6.1, 2.1  # 6 x 2 mm N52 discs, glued in
MAG_XY = [(-21.6, -2.1), (21.6, -2.1)]  # either side of the window
