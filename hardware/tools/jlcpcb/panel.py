"""Join two boards in the panel JLCPCB's Standard assembly needs.

order_files.py runs this. On its own, inside KiCad 10's Python from the repo root:
  python3 hardware/tools/jlcpcb/panel.py Receiver
  python3 hardware/tools/jlcpcb/panel.py ReceiverServo
  python3 hardware/tools/jlcpcb/panel.py Scotch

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

# Tab centres along each board's top and bottom edge. They stay clear of ceramic
# capacitors, mounting holes and parts that hang over the edge.
BOARDS = {
    "Receiver": {"title": "SCOTCH RECEIVER v0.2", "side_by_side": False, "top": (114.0, 147.5), "bottom": (114.0, 147.5)},
    "ReceiverServo": {"title": "SCOTCH RECEIVER PULL-PIN v0.2.1", "side_by_side": False, "top": (114.0, 147.5), "bottom": (114.0, 147.5)},
    # The transmitter's top tabs also stay clear of its antenna notch.
    "Scotch": {"title": "SCOTCH TRANSMITTER v0.2", "side_by_side": True, "top": (108.5, 143.5), "bottom": (112.5, 127.0)},
}

GAP = 2.0              # between boards and rails, cut with a 2 mm router bit
RAIL = 7.0             # rail height
MARGIN = 3.0           # the rails reach this far past the boards at each end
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
    """The straight parts of the board's top and bottom edges, each as (shape, x0, x1, y).

    The transmitter's top edge is in two parts, either side of the antenna notch. The
    notch's own edges are neither at the top nor at the bottom, so they are left alone.
    """
    flat = []
    for d in board.GetDrawings():
        if d.GetLayer() == pcbnew.Edge_Cuts and d.GetShape() == pcbnew.SHAPE_T_SEGMENT and d.GetStart().y == d.GetEnd().y:
            x = sorted((pcbnew.ToMM(d.GetStart().x), pcbnew.ToMM(d.GetEnd().x)))
            flat.append((d, x[0], x[1], pcbnew.ToMM(d.GetStart().y)))
    y0, y1 = min(e[3] for e in flat), max(e[3] for e in flat)
    return [e for e in flat if e[3] == y0], [e for e in flat if e[3] == y1]


def copy_board(board, dx, dy):
    """Add a second copy of everything on the board, dx right and dy down, on its own nets."""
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
        twin.Move(at(dx, dy))
        board.Add(twin)
        targets = twin.Pads() if isinstance(twin, pcbnew.FOOTPRINT) else [twin]
        for t in targets:
            if hasattr(t, "GetNetCode") and t.GetNetCode() in nets:
                t.SetNet(nets[t.GetNetCode()])


def slot(cut, y0, y1, upper, lower, tabs):
    """Cut the slot between y0 and y1, leaving the tabs. upper and lower are the x ranges of its two sides."""
    r = (y1 - y0) / 2
    half = TAB / 2 + r
    for y, sides in ((y0, upper), (y1, lower)):
        for x0, x1 in sides:
            x = x0
            for tab in sorted(t for t in tabs if x0 < t < x1):
                cut.line((x, y), (tab - half, y))
                x = tab + half
            cut.line((x, y), (x1, y))
    for tab in tabs:
        cut.arc((tab - half, y0), (tab - half + r, y0 + r), (tab - half, y1))
        cut.arc((tab + half, y0), (tab + half - r, y0 + r), (tab + half, y1))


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


def main(name):
    shape = BOARDS[name]
    folder = Path("hardware") / name
    source, target = folder / f"{name}.kicad_pcb", folder / "panel" / f"{name}-panel.kicad_pcb"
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
    top, bottom = straight_edges(board)
    y0, y1 = top[0][3], bottom[0][3]
    box = board.GetBoardEdgesBoundingBox()
    left, right = (round(pcbnew.ToMM(v), 2) for v in (box.GetCenter().x - box.GetWidth() / 2, box.GetCenter().x + box.GetWidth() / 2))
    left, right = left + 0.05, right - 0.05  # the box includes the width of the edge line
    for edge in top + bottom:
        board.Remove(edge[0])
    dx, dy = (right - left + GAP, 0) if shape["side_by_side"] else (0, y1 - y0 + GAP)
    copy_board(board, dx, dy)

    cut = Cutter(board)
    x0, x1 = left - MARGIN, right + dx + MARGIN
    head, foot = y0 - GAP - RAIL, y1 + dy + GAP + RAIL
    copies = (0, dx) if dx else (0,)
    top_edges, bottom_edges = ([(e[1] + d, e[2] + d) for d in copies for e in side] for side in (top, bottom))
    top_tabs, bottom_tabs = ([t + d for d in copies for t in shape[side]] for side in ("top", "bottom"))
    slot(cut, y0 - GAP, y0, [(x0, x1)], top_edges, top_tabs)
    if dy:
        assert top_tabs == bottom_tabs, "stacked boards share their tabs"
        slot(cut, y1, y1 + GAP, bottom_edges, top_edges, top_tabs)
    slot(cut, y1 + dy, y1 + dy + GAP, bottom_edges, [(x0, x1)], bottom_tabs)
    for far, near in ((head, y0 - GAP), (foot, foot - RAIL)):
        cut.line((x0, far), (x1, far)); cut.line((x0, far), (x0, near)); cut.line((x1, far), (x1, near))

    for y, sides, tabs in ((y0, top_edges, top_tabs), (y1, bottom_edges, bottom_tabs)):
        for tab in tabs:
            assert any(a <= tab - TAB / 2 - GAP / 2 and tab + TAB / 2 + GAP / 2 <= b for a, b in sides), f"tab {tab} is not on a straight edge"

    # Break holes sit on each board's edge, so a tab snaps off almost flush.
    rows = [(y0, top_tabs), (y1, bottom_tabs)]
    if dy:
        rows += [(y0 + dy, top_tabs), (y1 + dy, bottom_tabs)]
    spots = [(x, y) for y, tabs in rows for x in tabs]
    for i, (x, y) in enumerate(spots):
        holes(board, f"MB{i + 1}", x, y, HOLE, HOLES)

    for i, (x, y) in enumerate(((x0 + 6, head + FIDUCIAL_IN), (x1 - 6, head + FIDUCIAL_IN), (x0 + 10, foot - FIDUCIAL_IN))):
        fiducial(board, f"FID{i + 1}", x, y)
    for i, (x, y) in enumerate(((x0 + 12, head + RAIL / 2), (x1 - 12, head + RAIL / 2), (x0 + 16, foot - RAIL / 2))):
        holes(board, f"TH{i + 1}", x, y, 2.0)
    text(board, f"{shape['title']}  PANEL OF 2", (x0 + x1) / 2, head + RAIL / 2)
    text(board, "JLCJLCJLCJLC", (x0 + x1) / 2, foot - RAIL / 2)

    board.BuildConnectivity()
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(str(target))
    print(f"{target}: {x1 - x0:g} x {foot - head:g} mm")
    return target


if __name__ == "__main__":
    main(sys.argv[1])
