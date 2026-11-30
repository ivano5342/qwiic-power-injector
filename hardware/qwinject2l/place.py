"""Place every footprint from a table (board closed, KiCad's Python).

    "C:/Program Files/KiCad/10.0/bin/python.exe" hardware/qwinject2l/place.py

Coordinates are mm from the board's top-left corner, x right, y down; rotation in
degrees counter-clockwise as drawn. The reference text offset is in board axes
(not rotated with the part). Fails if a part is missing from the table, or if any
pad ends up closer than EDGE_MARGIN to the outline (connector shells excepted via
`edge_ok`).
"""
import os
import sys
import zlib

import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, "qwinject2l.kicad_pcb")
ORIGIN = (100.0, 100.0)
SIZE = (40.0, 30.0)
EDGE_MARGIN = 0.5
MM = pcbnew.FromMM

# ref: (x, y, rot, (ref text dx, dy), ref text rot)
PLACEMENT = {
    # USB-C: opening faces the left edge, board edge at footprint y +4.58 (HRO drawing).
    "J1": (4.58, 15.0, 270, (2.0, -6.3), 0),
    "R1": (10.0, 13.3, 0, (0.0, -1.2), 0),     # CC pull-downs beside their pads
    "R2": (10.0, 16.7, 0, (0.0, 1.2), 0),
    "F1": (14.0, 7.0, 0, (0.0, -2.0), 0),
    "C1": (18.0, 4.5, 0, (0.0, -1.4), 0),      # buck input caps
    "C2": (18.0, 7.0, 0, (0.0, 1.3), 0),
    "U1": (22.0, 8.0, 0, (0.0, -2.6), 0),
    "L1": (27.5, 6.0, 0, (0.0, -3.0), 0),
    "C4": (28.0, 10.5, 0, (-3.2, 0.0), 0),
    "C5": (28.0, 13.0, 0, (-2.3, 0.0), 0),
    "R3": (20.0, 12.0, 0, (-2.3, 0.0), 0),     # feedback divider and feed-forward cap
    "C3": (20.0, 13.5, 0, (-2.3, 0.0), 0),
    "R4": (20.0, 15.0, 0, (-2.3, 0.0), 0),
    "D1": (8.0, 24.0, 0, (0.0, -1.4), 0),
    "R5": (11.0, 24.0, 0, (0.0, -1.4), 0),
    "SW1": (22.0, 23.0, 0, (0.0, -4.0), 0),
    "U2": (30.0, 18.0, 0, (2.6, 0.0), 90),
    "C6": (26.5, 17.0, 90, (-1.6, 0.0), 90),
    "C7": (28.0, 22.0, 90, (-1.6, 0.0), 90),
    "R6": (31.0, 22.0, 90, (1.4, 0.0), 90),
    "R7": (33.5, 15.0, 0, (0.0, 1.2), 0),
    "R8": (31.0, 12.0, 0, (0.0, -1.2), 0),
    "R9": (31.0, 13.5, 0, (0.0, 1.2), 0),
    # JST SH: opening faces the right edge
    "J2": (36.5, 7.0, 90, (-1.0, -4.6), 0),
    "J3": (36.5, 21.0, 90, (-1.0, 4.6), 0),
}
TITLE = ("QWINJECT 2L r0", 22.0, 28.0)


def main():
    # Repeatable UUIDs for the items this script adds, so a rebuild is byte-identical
    # (see seed_uuids in scripts/sync_pcb.py; each tool has its own seed).
    pcbnew.KIID.SeedGenerator(zlib.crc32(b"place:qwinject2l.kicad_pcb"))
    board = pcbnew.LoadBoard(PCB)
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    missing = sorted(set(fps) - set(PLACEMENT))
    if missing:
        sys.exit(f"error: no placement for {', '.join(missing)}")
    ox, oy = ORIGIN
    problems = []
    for ref, (x, y, rot, (dx, dy), trot) in PLACEMENT.items():
        fp = fps[ref]
        fp.SetOrientationDegrees(0)
        fp.SetPosition(pcbnew.VECTOR2I(MM(ox + x), MM(oy + y)))
        fp.SetOrientationDegrees(rot)
        r = fp.Reference()
        r.SetLayer(pcbnew.F_SilkS)
        r.SetVisible(True)
        r.SetTextSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0)))
        r.SetTextThickness(MM(0.15))
        r.SetPosition(pcbnew.VECTOR2I(MM(ox + x + dx), MM(oy + y + dy)))
        r.SetTextAngleDegrees(trot)
        r.SetKeepUpright(True)
        v = fp.Value()
        v.SetPosition(fp.GetPosition())
        v.SetTextSize(pcbnew.VECTOR2I(MM(0.5), MM(0.5)))
        v.SetTextThickness(MM(0.08))
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            l, t = pcbnew.ToMM(bb.GetLeft()) - ox, pcbnew.ToMM(bb.GetTop()) - oy
            rr, b = pcbnew.ToMM(bb.GetRight()) - ox, pcbnew.ToMM(bb.GetBottom()) - oy
            if min(l, t, SIZE[0] - rr, SIZE[1] - b) < EDGE_MARGIN:
                problems.append(f"{ref}.{pad.GetNumber()} is {min(l, t, SIZE[0] - rr, SIZE[1] - b):.2f} mm from the edge")
        cy = fp.GetCourtyard(pcbnew.F_CrtYd).BBox()
        print(f"{ref:<3} at ({x:5.2f},{y:5.2f}) rot {rot:>3}  courtyard x {pcbnew.ToMM(cy.GetLeft()) - ox:6.2f}..{pcbnew.ToMM(cy.GetRight()) - ox:6.2f}"
              f"  y {pcbnew.ToMM(cy.GetTop()) - oy:6.2f}..{pcbnew.ToMM(cy.GetBottom()) - oy:6.2f}   pads: "
              + " ".join(f"{p.GetNumber()}({pcbnew.ToMM(p.GetPosition().x) - ox:.2f},{pcbnew.ToMM(p.GetPosition().y) - oy:.2f})"
                         for p in fp.Pads()))

    for d in list(board.GetDrawings()):          # replace the title text on re-runs
        if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS:
            board.Delete(d)
    text, tx, ty = TITLE
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetLayer(pcbnew.F_SilkS)
    t.SetTextSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0)))
    t.SetTextThickness(MM(0.15))
    t.SetPosition(pcbnew.VECTOR2I(MM(ox + tx), MM(oy + ty)))
    board.Add(t)

    pcbnew.SaveBoard(PCB, board)
    if problems:
        sys.exit("error: pads too close to the board edge:\n  " + "\n  ".join(problems))
    print(f"placed {len(PLACEMENT)} footprints")


if __name__ == "__main__":
    main()
