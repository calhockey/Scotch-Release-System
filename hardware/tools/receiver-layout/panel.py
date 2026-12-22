"""Join two receiver boards in the panel JLCPCB's Standard assembly needs.

Run inside KiCad 10's Python:
  python3 panel.py hardware/Receiver/Receiver.kicad_pcb hardware/Receiver/panel/Receiver-panel.kicad_pcb

The panel is generated: change the board, then run this again. JLCPCB's rules
it follows: at least 70 x 70 mm, rails at least 5 mm wide with 3 fiducials
(1 mm copper, 2 mm mask) 3.35 mm or more from the edge, 2 mm between boards,
break-off tabs at least 5 mm wide with 0.6 mm holes at least 0.35 mm apart.
"""
import json
import shutil
import sys
from pathlib import Path

import pcbnew

GAP = 2.0              # between boards and rails, cut with a 2 mm router bit
RAIL = 7.0             # rail height
WIDTH = 75.0           # panel width; the board is 69
TABS = (114.0, 147.5)  # tab centres: at the plugs along one edge, clear of ceramic capacitors on the other
TAB = 5.0              # tab width at its narrowest; the round slot ends widen it to 7 at the boards
HOLE, PITCH, HOLES = 0.6, 1.0, 7
FIDUCIAL_IN = 4.4      # fiducial centre to the panel's outer edge
COPY = "@2"            # added to the second board's net names

mm = pcbnew.FromMM


def at(x, y):
    return pcbnew.VECTOR2I(mm(x), mm(y))


class Cutter:
    def __init__(self, board):
        self.board = board

    def _add(self, shape, kind):
        shape.SetLayer(pcbnew.Edge_Cuts)
        shape.SetWidth(mm(0.05))
        self.board.Add(shape)

    def line(self, a, b):
        s = pcbnew.PCB_SHAPE(self.board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(at(*a)); s.SetEnd(at(*b))
        self._add(s, "line")

    def arc(self, a, mid, b):
        s = pcbnew.PCB_SHAPE(self.board, pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(at(*a), at(*mid), at(*b))
        self._add(s, "arc")


def straight_edges(board):
    """The board's long top and bottom edges, as (shape, x0, x1, y)."""
    flat = []
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_SEGMENT and d.GetStart().y == d.GetEnd().y:
            x = sorted((pcbnew.ToMM(d.GetStart().x), pcbnew.ToMM(d.GetEnd().x)))
            flat.append((d, x[0], x[1], pcbnew.ToMM(d.GetStart().y)))
    flat.sort(key=lambda e: e[3])
    assert len(flat) == 2, "expected one straight top edge and one straight bottom edge"
    return flat


def copy_board(board, dy):
    """Add a second copy of everything on the board, dy lower, on its own nets."""
    nets = {}
    for name, net in list(board.GetNetsByName().items()):
        if str(name):
            twin = pcbnew.NETINFO_ITEM(board, str(name) + COPY)
            board.Add(twin)
            nets[net.GetNetCode()] = twin
    items = list(board.GetFootprints()) + list(board.GetTracks()) + list(board.Zones()) + list(board.GetDrawings())
    for item in items:
        grouped = isinstance(item, (pcbnew.FOOTPRINT, pcbnew.ZONE))  # these two want a "keep in group" argument
        twin = (item.Duplicate(False) if grouped else item.Duplicate()).Cast()
        twin.Move(at(0, dy))
        board.Add(twin)
        targets = twin.Pads() if isinstance(twin, pcbnew.FOOTPRINT) else [twin]
        for t in targets:
            if hasattr(t, "GetNetCode") and t.GetNetCode() in nets:
                t.SetNet(nets[t.GetNetCode()])


def gap(cut, y0, y1, upper, lower):
    """Cut the slot between y0 and y1, leaving the tabs. upper and lower are the x ranges of its two sides."""
    r = (y1 - y0) / 2
    mid = (y0 + y1) / 2
    half = TAB / 2 + r
    left, right = TABS[0] - half, TABS[-1] + half
    for y, (x0, x1) in ((y0, upper), (y1, lower)):
        cut.line((x0, y), (left, y))
        cut.line((right, y), (x1, y))
        for a, b in zip(TABS, TABS[1:]):
            cut.line((a + half, y), (b - half, y))
    for x in TABS:
        cut.arc((x - half, y0), (x - half + r, mid), (x - half, y1))
        cut.arc((x + half, y0), (x + half - r, mid), (x + half, y1))


def holes(board, ref, x, y, size, count=1):
    fp = pcbnew.FOOTPRINT(board)
    fp.SetReference(ref)
    fp.Reference().SetVisible(False)
    fp.Value().SetVisible(False)
    fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY)
    fp.SetPosition(at(x, y))
    for i in range(count):
        pad = pcbnew.PAD(fp)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_NPTH)
        pad.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
        pad.SetSize(at(size, size)); pad.SetDrillSize(at(size, size))
        pad.SetLayerSet(pcbnew.PAD.UnplatedHoleMask())
        pad.SetPosition(at(x + (i - (count - 1) / 2) * PITCH, y))
        fp.Add(pad)
    board.Add(fp)


def fiducial(board, ref, x, y):
    fp = pcbnew.FootprintLoad("/usr/share/kicad/footprints/Fiducial.pretty", "Fiducial_1mm_Mask2mm")
    fp.SetReference(ref)
    fp.Reference().SetVisible(False)
    fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_BOARD_ONLY)
    fp.SetPosition(at(x, y))
    board.Add(fp)


def text(board, words, x, y):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(words); t.SetLayer(pcbnew.F_SilkS); t.SetPosition(at(x, y))
    t.SetTextSize(at(1.2, 1.2)); t.SetTextThickness(mm(0.2))
    board.Add(t)


def main(source, target):
    source, target = Path(source), Path(target)
    target.parent.mkdir(exist_ok=True)

    # The second board's nets need the same net classes, or its planes would fill differently.
    project = json.loads(source.with_suffix(".kicad_pro").read_text())
    patterns = project["net_settings"]["netclass_patterns"]
    patterns += [{**p, "pattern": p["pattern"] + COPY} for p in patterns]
    # Expected on a panel: connectors reach over the break lines, and each ESP32's
    # antenna clearance covers part of the next board until the boards are snapped apart.
    for check in ("npth_inside_courtyard", "courtyards_overlap", "items_not_allowed"):
        project["board"]["design_settings"]["rule_severities"][check] = "warning"
    project["meta"]["filename"] = target.with_suffix(".kicad_pro").name
    target.with_suffix(".kicad_pro").write_text(json.dumps(project, indent=2) + "\n")
    shutil.copy(source.with_suffix(".kicad_dru"), target.with_suffix(".kicad_dru"))
    shutil.copy(source, target)

    board = pcbnew.LoadBoard(str(target))
    (top, tx0, tx1, y0), (bottom, bx0, bx1, y1) = straight_edges(board)
    box = board.GetBoardEdgesBoundingBox()
    centre = pcbnew.ToMM(box.GetCenter().x)
    board.Remove(top); board.Remove(bottom)
    step = y1 - y0 + GAP
    copy_board(board, step)

    cut = Cutter(board)
    x0, x1 = centre - WIDTH / 2, centre + WIDTH / 2
    head, foot = y0 - GAP - RAIL, y1 + step + GAP + RAIL
    gap(cut, y0 - GAP, y0, (x0, x1), (tx0, tx1))
    gap(cut, y1, y1 + GAP, (bx0, bx1), (tx0, tx1))
    gap(cut, y1 + step, y1 + step + GAP, (bx0, bx1), (x0, x1))
    for far, near in ((head, y0 - GAP), (foot, foot - RAIL)):
        cut.line((x0, far), (x1, far)); cut.line((x0, far), (x0, near)); cut.line((x1, far), (x1, near))

    # Break holes sit on each board's edge, so a tab snaps off almost flush.
    rows = [y0, y1, y0 + step, y1 + step]
    for i, y in enumerate(rows):
        for j, x in enumerate(TABS):
            holes(board, f"MB{i * len(TABS) + j + 1}", x, y, HOLE, HOLES)

    for i, (x, y) in enumerate(((x0 + 6, head + FIDUCIAL_IN), (x1 - 6, head + FIDUCIAL_IN), (x0 + 10, foot - FIDUCIAL_IN))):
        fiducial(board, f"FID{i + 1}", x, y)
    for i, (x, y) in enumerate(((x0 + 12, head + RAIL / 2), (x1 - 12, head + RAIL / 2), (x0 + 16, foot - RAIL / 2))):
        holes(board, f"TH{i + 1}", x, y, 2.0)
    text(board, "SCOTCH RECEIVER v0.2  PANEL OF 2", centre, head + RAIL / 2)
    text(board, "JLCJLCJLCJLC", centre, foot - RAIL / 2)

    board.BuildConnectivity()
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(str(target))
    print(f"panel {x1 - x0:g} x {foot - head:g} mm, boards {step:g} mm apart")


if __name__ == "__main__":
    main(*sys.argv[1:3])
