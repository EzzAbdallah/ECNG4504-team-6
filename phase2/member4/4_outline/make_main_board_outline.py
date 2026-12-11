"""Team 6 main board in the car (docs/car_outline_spec.md, 10 Dec 2026) -> team6_main_board_outline.kicad_pcb
+ fit checks printed for the design report.

Car coordinates (spec): x = toward the back from the front edge of the plate, y = toward the car's right, mm.
Drawing = TRUE TOP VIEW, front up:  KiCad X = 110 + y,  KiCad Y = 40 + x  (fits an A4 portrait sheet).
(Same convention as docs/car_outline_spec.md, confirmed by Ezz 10 Dec 2026.)
With this mapping the M4 block is only translated (no rotation, no mirror): KiCad X = bx - 6, Y = by - 53, so its
antenna (block top-right) lands on the main board's front-right corner and J402-J404 face back, toward M1.
Layers: Edge.Cuts = main board; User.Drawings = car (plate, tyres, battery, sensor bar);
User.Comments = blocks + labels; User.Eco1 = keep-outs.  Run with KiCad's python."""
import os, math, pcbnew
HERE = os.path.dirname(os.path.abspath(__file__))
M4 = os.path.join(HERE, "..", "1_kicad_ble_radio_connectors")
OUT = os.path.join(HERE, "team6_main_board_outline.kicad_pcb")
MM = pcbnew.FromMM
def K(x, y): return (110.0 + y, 40.0 + x)                   # car (x back, y right) -> KiCad mm
def V(p): return pcbnew.VECTOR2I(MM(p[0]), MM(p[1]))
B = pcbnew.CreateEmptyBoard() if hasattr(pcbnew, "CreateEmptyBoard") else pcbnew.BOARD()
L_EDGE, L_CAR, L_TXT, L_KO = pcbnew.Edge_Cuts, pcbnew.Dwgs_User, pcbnew.Cmts_User, pcbnew.Eco1_User

def seg(a, c, layer, w=0.15):
    s = pcbnew.PCB_SHAPE(B); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(a)); s.SetEnd(V(c))
    s.SetLayer(layer); s.SetWidth(MM(w)); B.Add(s)
def poly(pts, layer, w=0.15, closed=True):
    for a, c in zip(pts, pts[1:] + (pts[:1] if closed else [])): seg(a, c, layer, w)
def rect_car(x0, x1, y0, y1, layer, w=0.15):
    poly([K(x0, y0), K(x0, y1), K(x1, y1), K(x1, y0)], layer, w)
def arc(centre, start, deg, layer, w=0.15):
    s = pcbnew.PCB_SHAPE(B); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetCenter(V(centre)); s.SetStart(V(start))
    s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(deg, pcbnew.DEGREES_T), True); s.SetLayer(layer); s.SetWidth(MM(w)); B.Add(s)
def circle(c, r, layer, w=0.15):
    s = pcbnew.PCB_SHAPE(B); s.SetShape(pcbnew.SHAPE_T_CIRCLE); s.SetCenter(V(c)); s.SetEnd(V((c[0] + r, c[1])))
    s.SetLayer(layer); s.SetWidth(MM(w)); B.Add(s)
def text(t, p, layer=L_TXT, h=2.0, just="c"):
    x = pcbnew.PCB_TEXT(B); x.SetText(t); x.SetPosition(V(p)); x.SetLayer(layer)
    x.SetTextSize(pcbnew.VECTOR2I(MM(h), MM(h))); x.SetTextThickness(MM(h * 0.15))
    x.SetHorizJustify({"c": pcbnew.GR_TEXT_H_ALIGN_CENTER, "l": pcbnew.GR_TEXT_H_ALIGN_LEFT}[just]); B.Add(x)

# ---------------- car (spec table; photo values +-5 mm)
PLATE_L, BODY_Y, TYRE_IN, TYRE_OUT = 221.0, 65.0, 43.0, 71.5
FRONT_T, REAR_T, NARROW = (37.0, 95.0), (132.0, 189.0), 40.0
half = [(0, BODY_Y), (FRONT_T[0], BODY_Y), (FRONT_T[0], NARROW), (FRONT_T[1], NARROW), (FRONT_T[1], BODY_Y),
        (REAR_T[0], BODY_Y), (REAR_T[0], NARROW), (REAR_T[1], NARROW), (REAR_T[1], BODY_Y), (PLATE_L, BODY_Y)]
plate = [K(x, y) for x, y in half] + [K(x, -y) for x, y in reversed(half)]
poly(plate, L_CAR, 0.2)
for (x0, x1) in (FRONT_T, REAR_T):
    for sgn in (1, -1):
        rect_car(x0, x1, sgn * TYRE_IN, sgn * TYRE_OUT, L_CAR, 0.2)
        text("tyre", K((x0 + x1) / 2, sgn * (TYRE_IN + TYRE_OUT) / 2), L_CAR, 2.0)
rect_car(151, PLATE_L, -35, 35, L_CAR, 0.2); text("BATTERY (on top, width assumed |y|<=35)", K(186, 0), L_CAR, 2.0)
rect_car(0, 15, -45, 45, L_CAR, 0.2); text("line-sensor bar under the plate, x 0..15", K(7.5, -45), L_CAR, 1.3, "l")
text("FRONT", K(-7, 0), L_CAR, 3.0); text("BACK", K(PLATE_L + 8, 0), L_CAR, 3.0)
seg(K(-3, 0), K(3, 0), L_CAR); seg(K(0, -3), K(0, 3), L_CAR)
text("origin (0,0): x -> back, y -> car right", K(-3, -48), L_CAR, 1.5, "l")

# ---------------- main board: x 5..148, y -40..40, corner radius 3
X0, X1, Y0, Y1, R = 5.0, 148.0, -40.0, 40.0, 3.0
seg(K(X0, Y0 + R), K(X0, Y1 - R), L_EDGE); seg(K(X1, Y0 + R), K(X1, Y1 - R), L_EDGE)
seg(K(X0 + R, Y0), K(X1 - R, Y0), L_EDGE); seg(K(X0 + R, Y1), K(X1 - R, Y1), L_EDGE)
for cx, cy, sx, sy in ((X0 + R, Y0 + R, X0, Y0 + R), (X0 + R, Y1 - R, X0 + R, Y1),
                       (X1 - R, Y1 - R, X1, Y1 - R), (X1 - R, Y0 + R, X1 - R, Y0)):
    want = [K(X0 + R, Y0), K(X0, Y1 - R), K(X1 - R, Y1), K(X1, Y0 + R)][[(X0 + R, Y0 + R), (X0 + R, Y1 - R), (X1 - R, Y1 - R), (X1 - R, Y0 + R)].index((cx, cy))]
    c_, st = K(cx, cy), K(sx, sy)                            # arc by 3 points: start, mid (45 deg), end
    mx, my = (st[0] + want[0]) / 2 - c_[0], (st[1] + want[1]) / 2 - c_[1]; n = math.hypot(mx, my)
    mid = (c_[0] + R * mx / n, c_[1] + R * my / n)
    s_ = pcbnew.PCB_SHAPE(B); s_.SetShape(pcbnew.SHAPE_T_ARC); s_.SetArcGeometry(V(st), V(mid), V(want))
    s_.SetLayer(L_EDGE); s_.SetWidth(MM(0.15)); B.Add(s_)
text("TEAM 6 MAIN BOARD 143 x 80 mm, r 3 (x 5..148, y -40..40) - top view, front up", K(-16, 0), L_TXT, 2.2)

# ---------------- blocks
# M4: real outline + parts translated from the M4 PCB (block x 100..156, y 100..138 -> car x 7..45, y -16..40)
b4 = pcbnew.LoadBoard(os.path.join(M4, "team6_ble_connectors.kicad_pcb")); mm = pcbnew.ToMM
T = lambda v: (mm(v.x) - 6.0, mm(v.y) - 53.0)
def bbox_rect(bb, layer, w=0.15):
    a, c = T(pcbnew.VECTOR2I(bb.GetLeft(), bb.GetTop())), T(pcbnew.VECTOR2I(bb.GetRight(), bb.GetBottom()))
    poly([a, (c[0], a[1]), c, (a[0], c[1])], layer, w)
    return a, c
e = b4.GetBoardEdgesBoundingBox()
bbox_rect(pcbnew.BOX2I(pcbnew.VECTOR2I(MM(100), MM(100)), pcbnew.VECTOR2L(MM(56), MM(38))), L_TXT, 0.3)
text("M4 BLE radio + connectors 56 x 38 (Ezz)", K(26, 12), L_TXT, 1.8)
parts = {}
for f in b4.GetFootprints():
    r = f.GetReference()
    if r in ("AE401", "U402", "J402", "J403", "J404", "H401", "H402", "U401"):
        a, c = bbox_rect(f.GetCourtyard(pcbnew.F_CrtYd).BBox() if r[0] != "A" else f.GetBoundingBox(False), L_TXT, 0.1)
        parts[r] = (a, c); text(r, ((a[0] + c[0]) / 2, (a[1] + c[1]) / 2), L_TXT, 1.0)
for z in b4.Zones():
    if z.GetIsRuleArea() and z.GetZoneName() == "ANTENNA_KEEPOUT":
        ka, kc = T(pcbnew.VECTOR2I(z.GetBoundingBox().GetLeft(), z.GetBoundingBox().GetTop())), \
                 T(pcbnew.VECTOR2I(z.GetBoundingBox().GetRight(), z.GetBoundingBox().GetBottom()))
# antenna keep-out on the main board: block keep-out extended to the main-board edges (front strip x 5..7 too)
ko = (ka[0], K(X0, 0)[1], K(0, Y1)[0], kc[1])
poly([(ko[0], ko[1]), (ko[2], ko[1]), (ko[2], ko[3]), (ko[0], ko[3])], L_KO, 0.3)
for i in range(1, 12):                                       # hatch
    x = ko[0] + i * (ko[2] - ko[0]) / 12; seg((x, ko[1]), (x - 2.0, ko[3]), L_KO, 0.1)
text("ANTENNA KEEP-OUT (no copper, both layers)", ((ko[0] + ko[2]) / 2, ko[3] + 2.0), L_KO, 1.2)
rect_car(49, 94, -27.5, 27.5, L_TXT, 0.3); text("M1 power + motor drivers 55 x 45 (Mahmoud)", K(71.5, 0), L_TXT, 1.8)
rect_car(98, 148, -25, 25, L_TXT, 0.3); text("M2 MCU + USB-C 50 x 50 (Gehad)", K(123, 0), L_TXT, 1.8)
for sgn in (1, -1):
    rect_car(100, 130, sgn * 37, sgn * 40, L_KO, 0.2)
    text("USB-C zone (either side)", K(115, sgn * 34.5), L_KO, 1.2)
# ---------------- mounting holes (3 x M3 + optional 4th)
HOLES = [(9, -28), (144, -36), (144, 36)]   # front-left at y -28: clear of the sensor-bar bolt (y ~ -37.5)
for i, (x, y) in enumerate(HOLES):
    fp = pcbnew.FootprintLoad(os.path.join(M4, "footprints", "MountingHole.pretty"), "MountingHole_3.2mm_M3")
    fp.SetReference(f"H{i + 1}"); fp.SetValue("M3"); fp.SetPosition(V(K(x, y))); fp.Reference().SetLayer(pcbnew.F_Fab); B.Add(fp)
    text(f"M3 ({x:g}, {y:g})", (K(x, y)[0], K(x, y)[1] + 4.5), L_TXT, 1.2)
circle(K(50, -36), 1.6, L_TXT, 0.15); circle(K(50, -36), 3.0, L_TXT, 0.1)
text("opt. M3 (50, -36)", (K(50, -36)[0], K(50, -36)[1] + 4.5), L_TXT, 1.2)
B.Save(OUT)
import re as _re                                              # A4 portrait (PAGE_INFO is not exposed to Python)
_t = open(OUT, encoding="utf8").read(); _t, _n = _re.subn(r'\(paper "[^"]*"( portrait)?\)', '(paper "A4" portrait)', _t)
assert _n == 1; open(OUT, "w", encoding="utf8", newline="\n").write(_t)

# ---------------- fit checks (car coordinates)
def car(p): return (p[1] - 40.0, p[0] - 110.0)
print("FIT CHECKS (mm)")
print(" board vs tyres: |y|max 40 vs inner tyre face 43 -> clearance", TYRE_IN - Y1)
print(" board end x 148 vs battery x 151 -> gap", 151 - X1, "| board front x 5 vs plate front x 0 ->", X0)
print(" blocks: M4 x 7..45, M1 x 49..94, M2 x 98..148 -> gaps", 49 - 45, 98 - 94, "| M2 end vs board end", X1 - 148)
ae = parts["AE401"]; ae_c = car((ae[1][0], ae[0][1]))           # antenna copper front-right point
cc = (X0 + R, Y1 - R); d = math.dist((ae[0][1] - 40, ae[1][0] - 110), cc)
print(" AE401 copper front-right point (car x, y):", tuple(round(v, 2) for v in (ae[0][1] - 40, ae[1][0] - 110)),
      "| distance to corner-arc centre", round(d, 2), "-> copper to rounded edge", round(R - d, 2), "(rule 0.5)")
blk_corner = (7.0, 40.0); print(" M4 block corner (7, 40) to arc centre", round(math.dist(blk_corner, cc), 2),
      "-> block corner trimmed by", round(math.dist(blk_corner, cc) - R, 2), "(edge only, no copper)")
for r in ("J402", "J403", "J404"):
    a, c = parts[r]; print(f" {r} courtyard car x {a[1]-40:.1f}..{c[1]-40:.1f}, y {a[0]-110:.1f}..{c[0]-110:.1f}"
                           f" -> gap to M1 (x 49): {49 - (c[1]-40):.1f}")
for h in ("H401", "H402"):
    a, c = parts[h]; print(f" {h} (M4 M2 hole) at car ({(a[1]+c[1])/2-40:.1f}, {(a[0]+c[0])/2-110:.1f})")
for (x, y) in HOLES + [(50, -36)]:
    blocks = {"M4": (7, 45, -16, 40), "M1": (49, 94, -27.5, 27.5), "M2": (98, 148, -25, 25)}
    gaps = {k: round(math.hypot(max(0, b[0] - x, x - b[1]), max(0, b[2] - y, y - b[3])), 1) for k, b in blocks.items()}
    edge = min(x - X0, X1 - x, y - Y0, Y1 - y)
    print(f" hole ({x:g}, {y:g}): centre to nearest board edge {edge:g}, to blocks {gaps}")
j = parts["J402"]; print(" J402 to sensor bar (x 15): cable run ~", round((j[0][1] - 40) - 15, 1), "mm forward")
