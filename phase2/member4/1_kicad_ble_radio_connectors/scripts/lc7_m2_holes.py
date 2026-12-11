"""P20 (L14 p.18, Ezz 10 Dec 2026: optional 2x M2): H401/H402 MountingHole_2.2mm_M2 (NPTH), board-only.
Spots from build/m2_search_novia.py: free radius to non-GND copper >= 2.3 mm (5.67 / 4.92 mm), courtyard clear,
diagonal corners, far from the antenna. GND stitching vias within 1.75 mm of a hole centre (JLC hole-to-hole 0.5)
are moved to a ring at r = 2.1 mm (kept only where clear)."""
import os, math, pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb")
MM, mm = pcbnew.FromMM, pcbnew.ToMM
V = lambda p: pcbnew.VECTOR2I(MM(p[0]), MM(p[1])); P = lambda v: (mm(v.x), mm(v.y))
HOLES = {"H401": (103.0, 103.0), "H402": (153.0, 135.0)}
b = pcbnew.LoadBoard(PCB)
if any(f.GetReference() in HOLES for f in b.GetFootprints()): raise SystemExit("holes already placed")
def seg_d(p, a, c):
    dx, dy = c[0]-a[0], c[1]-a[1]; L = dx*dx+dy*dy
    u = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.hypot(p[0]-a[0]-u*dx, p[1]-a[1]-u*dy)
REMOVE = []
gvias = [v for v in b.GetTracks() if v.GetClass() == "PCB_VIA" and v.GetNetname() == "GND"]
others = [(t.GetNetname(), P(t.GetStart()), P(t.GetEnd()), mm(t.GetWidth()) / 2) for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
for fp in b.GetFootprints():
    for pd in fp.Pads():
        bb = pd.GetBoundingBox(); others.append((pd.GetNetname(), P(bb.GetCenter()), P(bb.GetCenter()), max(mm(bb.GetWidth()), mm(bb.GetHeight())) / 2))
edge = b.GetBoardEdgesBoundingBox(); ex0, ey0, ex1, ey1 = mm(edge.GetLeft()), mm(edge.GetTop()), mm(edge.GetRight()), mm(edge.GetBottom())
lib = os.path.join(PRJ, "footprints", "MountingHole.pretty")
ngnd = b.FindNet("GND"); kept_xy = [P(v.GetPosition()) for v in gvias]
for ref, c in HOLES.items():
    fp = pcbnew.FootprintLoad(lib, "MountingHole_2.2mm_M2")
    fp.SetReference(ref); fp.SetValue("M2"); fp.SetFPIDAsString("MountingHole:MountingHole_2.2mm_M2")
    fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    fp.SetPosition(V(c)); fp.Reference().SetLayer(pcbnew.F_Fab); b.Add(fp)   # ref on the assembly drawing (silk would hit the edge)
    gone = [v for v in gvias if math.dist(P(v.GetPosition()), c) < 1.75]
    for v in gone: REMOVE.append(v); kept_xy.remove(P(v.GetPosition()))
    added = []
    for ang in (45, 135, 225, 315):
        q = (c[0] + 2.1 * math.cos(math.radians(ang)), c[1] + 2.1 * math.sin(math.radians(ang)))
        if not (ex0 + 0.8 < q[0] < ex1 - 0.8 and ey0 + 0.8 < q[1] < ey1 - 0.8): continue
        if min((seg_d(q, o[1], o[2]) - o[3] - 0.3 for o in others if o[0] != "GND"), default=9) < 0.25: continue
        if min((math.dist(q, k) for k in kept_xy), default=9) < 1.0: continue
        v = pcbnew.PCB_VIA(b); v.SetPosition(V(q)); v.SetDrill(MM(0.3)); v.SetWidth(MM(0.6)); v.SetNet(ngnd); b.Add(v)
        kept_xy.append(q); added.append(tuple(round(x, 2) for x in q))
    print(ref, c, "vias removed:", [tuple(round(x, 2) for x in P(v.GetPosition())) for v in gone], "ring vias added:", added)
for x in REMOVE: b.Remove(x)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)
