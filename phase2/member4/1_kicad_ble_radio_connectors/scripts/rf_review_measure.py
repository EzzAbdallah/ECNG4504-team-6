"""Step 4: measure the RF corner from the board file (evidence for the RF/layout review).
Run with KiCad python. Prints one block per review item."""
import os, math, collections
import pcbnew

PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = pcbnew.LoadBoard(os.path.join(PRJ, "team6_ble_connectors.kicad_pcb"))
mm = pcbnew.ToMM
P = lambda v: (mm(v.x), mm(v.y))
dist = lambda a, c: math.hypot(a[0] - c[0], a[1] - c[1])

pads = {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetNumber():
            pads.setdefault((fp.GetReference(), p.GetNumber()), []).append(p)
pad = lambda r, n: pads[(r, n)][0]
tracks = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]


def net_tracks(n):
    return [t for t in tracks if t.GetNetname() == n]


def length(n):
    return sum(mm(t.GetLength()) for t in net_tracks(n))


def seg_point_dist(p, a, c):
    ax, ay = a; cx, cy = c; px, py = p
    dx, dy = cx - ax, cy - ay
    L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - (ax + u * dx), py - (ay + u * dy))


print("=== 1. RF pair RF_P / RF_N (pins 25/26 -> FL401 4/3)")
for n, pin, bp in (("/RF_P", "25", "4"), ("/RF_N", "26", "3")):
    ts = net_tracks(n)
    print(f"  {n}: {len(ts)} seg, widths {sorted({round(mm(t.GetWidth()),2) for t in ts})}, routed length {length(n):.2f} mm,"
          f" pin->pad centre {dist(P(pad('U402',pin).GetPosition()), P(pad('FL401',bp).GetPosition())):.2f} mm, layers "
          f"{sorted({t.GetLayerName() for t in ts})}")
print(f"  length mismatch |P-N| = {abs(length('/RF_P')-length('/RF_N')):.3f} mm")
fl = b.FindFootprintByReference("FL401"); u = b.FindFootprintByReference("U402")
print(f"  FL401 centre {P(fl.GetPosition())}, rot {fl.GetOrientationDegrees()}; U402 centre {P(u.GetPosition())}")

print("=== 2. 50-ohm path: FL401.1 -> C416/R408/C417 -> AE401 feed")
for n in ("/RF_50", "/ANT_FEED"):
    for t in net_tracks(n):
        print(f"  {n}: {t.GetLayerName()} w={mm(t.GetWidth()):.2f} {tuple(round(x,3) for x in P(t.GetStart()))} -> "
              f"{tuple(round(x,3) for x in P(t.GetEnd()))} L={mm(t.GetLength()):.2f}")
print(f"  total routed: RF_50 {length('/RF_50'):.2f} mm + ANT_FEED {length('/ANT_FEED'):.2f} mm")
for r in ("C416", "R408", "C417"):
    f = b.FindFootprintByReference(r)
    print(f"  {r} at {tuple(round(x,3) for x in P(f.GetPosition()))} rot {f.GetOrientationDegrees()} pads "
          + ", ".join(f"{p.GetNumber()}:{p.GetNetname()}" for p in f.Pads()))

# gap from the 50-ohm track edge to the nearest F.Cu GND copper (sample along the line)
gnd_zone_F = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND" and z.IsOnLayer(pcbnew.F_Cu)][0]
gnd_zone_B = [z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND" and z.IsOnLayer(pcbnew.B_Cu)][0]
fF = gnd_zone_F.GetFilledPolysList(pcbnew.F_Cu); fB = gnd_zone_B.GetFilledPolysList(pcbnew.B_Cu)
print(f"  GND zone clearance setting: {mm(gnd_zone_F.GetLocalClearance() or 0):.3f} mm")


def in_fill(poly, x, y):
    return poly.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))


for t in net_tracks("/RF_50") + net_tracks("/ANT_FEED"):
    a, c = P(t.GetStart()), P(t.GetEnd()); w = mm(t.GetWidth())
    L = math.hypot(c[0] - a[0], c[1] - a[1])
    if L < 0.3: continue
    nx, ny = -(c[1] - a[1]) / L, (c[0] - a[0]) / L
    gaps = []
    for s in (0.25, 0.5, 0.75):
        mx, my = a[0] + s * (c[0] - a[0]), a[1] + s * (c[1] - a[1])
        for sign in (1, -1):
            g = None
            for k in range(1, 400):
                d = w / 2 + k * 0.005
                if in_fill(fF, mx + sign * nx * d, my + sign * ny * d):
                    g = d - w / 2; break
            gaps.append(round(g, 3) if g is not None else None)
        under = in_fill(fB, mx, my)
    print(f"  {t.GetNetname()} seg L={L:.2f}: F.Cu gap to GND each side (samples) {gaps}; B.Cu GND under line: {under}")

print("=== 3. GND vias within 1.5 mm of the 50-ohm path")
segs = [(P(t.GetStart()), P(t.GetEnd())) for t in net_tracks("/RF_50") + net_tracks("/ANT_FEED")]
near = [v for v in vias if v.GetNetname() == "GND" and min(seg_point_dist(P(v.GetPosition()), a, c) for a, c in segs) < 1.5]
print(f"  {len(near)} GND vias: " + ", ".join(str(tuple(round(x, 2) for x in P(v.GetPosition()))) for v in near))

print("=== 4. Crystals")
for xt, pins in (("Y401", (("1", "22"), ("3", "23"))), ("Y402", (("1", "32"), ("2", "33")))):
    for xp, up in pins:
        n = pad(xt, xp).GetNetname()
        print(f"  {xt}.{xp} ({n}) -> U402.{up}: centre distance {dist(P(pad(xt,xp).GetPosition()), P(pad('U402',up).GetPosition())):.2f} mm,"
              f" routed {length(n):.2f} mm")
y2 = b.FindFootprintByReference("Y402"); c1, c2 = P(pad("Y402", "1").GetPosition()), P(pad("Y402", "2").GetPosition())
between = [t for t in tracks if t.GetLayer() == pcbnew.F_Cu and t.GetNetname() not in ("/X32K_Q1", "/X32K_Q2") and
           min(seg_point_dist(((c1[0]+c2[0])/2, (c1[1]+c2[1])/2), P(t.GetStart()), P(t.GetEnd())), 9) < 0.6]
print(f"  foreign F.Cu tracks between Y402 pads (Epson: no pattern there): {[t.GetNetname() for t in between]}")
y1 = b.FindFootprintByReference("Y401"); yc = P(y1.GetPosition())
foreign = sorted({t.GetNetname() for t in tracks if t.GetNetname() not in ("/XOSC_Q1", "/XOSC_Q2", "GND") and
                  min(seg_point_dist(yc, P(t.GetStart()), P(t.GetEnd())), 99) < 2.5})
print(f"  foreign nets within 2.5 mm of Y401 centre: {foreign}")

print("=== 5. Decoupling: each supply pin -> nearest +3V3 cap pad")
supply = {"21": "AVDD5", "24": "AVDD3", "27": "AVDD2", "28": "AVDD1", "29": "AVDD4", "31": "AVDD6", "39": "DVDD1", "10": "DVDD2"}
cap3 = [(r, n, p) for (r, n), ps in pads.items() for p in ps if r.startswith("C") and p.GetNetname() == "+3V3"]
for pin, name in supply.items():
    pp = P(pad("U402", pin).GetPosition())
    r, n, p = min(cap3, key=lambda x: dist(pp, P(x[2].GetPosition())))
    print(f"  pin {pin} {name}: nearest {r} pad {n} at {dist(pp, P(p.GetPosition())):.2f} mm")
for r, rp, up in (("C411", None, "40"), ("R407", None, "30")):
    n = pad("U402", up).GetNetname(); f = b.FindFootprintByReference(r)
    d = min(dist(P(pad("U402", up).GetPosition()), P(q.GetPosition())) for q in f.Pads() if q.GetNetname() == n)
    print(f"  {r} ({n}) to pin {up}: {d:.2f} mm, routed {length(n):.2f} mm")
gv = collections.Counter()
for (r, n), ps in pads.items():
    if r.startswith("C") and ps[0].GetNetname() == "GND":
        q = P(ps[0].GetPosition()); best = min(dist(q, P(v.GetPosition())) for v in vias if v.GetNetname() == "GND")
        gv[r] = round(best, 2)
print("  cap GND pad -> nearest GND via (mm):", dict(sorted(gv.items())))

print("=== 6. EP thermal vias")
print(f"  U402 pad-41 vias: {sum(1 for p in u.Pads() if p.GetNumber()=='41' and p.GetAttribute()==pcbnew.PAD_ATTRIB_PTH)}")

print("=== 7. Antenna surroundings")
ae = b.FindFootprintByReference("AE401"); ab = ae.GetBoundingBox(False)
print(f"  AE401 copper bbox x {mm(ab.GetLeft()):.2f}..{mm(ab.GetRight()):.2f} y {mm(ab.GetTop()):.2f}..{mm(ab.GetBottom()):.2f}")
eb = b.GetBoardEdgesBoundingBox()
print(f"  board edges x {mm(eb.GetLeft()):.2f}..{mm(eb.GetRight()):.2f} y {mm(eb.GetTop()):.2f}..{mm(eb.GetBottom()):.2f}")
for name, poly in (("F.Cu", fF), ("B.Cu", fB)):
    pts = []
    for i in range(poly.OutlineCount()):
        o = poly.Outline(i)
        for k in range(o.PointCount()):
            pts.append(P(o.CPoint(k)))
    # nearest GND fill to the antenna open end (left leg tip) and to the top bar
    tip = (mm(ab.GetLeft()) + 0.25, mm(ab.GetTop()) + 0.25)
    d = min(dist(tip, q) for q in pts)
    left = [q for q in pts if q[1] < mm(ab.GetBottom()) - 0.5]
    print(f"  {name} GND fill: nearest vertex to antenna open-end corner {tip}: {d:.2f} mm;"
          f" fill above y={mm(ab.GetBottom())-0.5:.1f} exists left of x={min((q[0] for q in left), default=float('nan')):.2f}..max x {max((q[0] for q in left), default=float('nan')):.2f}")
print("  B.Cu tracks:", [(t.GetNetname(), round(mm(t.GetLength()), 1)) for t in tracks if t.GetLayer() == pcbnew.B_Cu])
