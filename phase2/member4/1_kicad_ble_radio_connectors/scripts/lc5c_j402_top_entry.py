"""Ezz 10 Dec 2026: J402 side entry S8B-PH-SM4-TB (C265121) -> top entry B8B-PH-SM4-TB(LF)(SN) (LCSC C495548).
Why: docs/car_outline_spec.md puts M4 in the front-right corner of the main board, so J402's edge faces M1 inside
the board; a side-entry plug would point into M1. Same pinout (pin 1 +5V ... pin 8 NC), same 2 mm pitch.
Placement: same row as J403/J404 (centre y 134.0). x = 110.7 keeps the left fitting 0.55 mm from the board edge
(rule 0.5). The B8B courtyard is 21.4 mm wide, so J403 moves 0.2 mm right (128.0 -> 128.2) to keep courtyards
apart. Only the +5V feeds of J402 / J403 are re-routed; GND vias under the new copper are removed.
Also writes the B8B stand-in VRML model (KiCad 10 ships none) and updates the schematic fields."""
import os, re, math, shutil, pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb"); SCH = os.path.join(PRJ, "team6_ble_connectors.kicad_sch")
KLIB = "C:/Program Files/KiCad/10.0/share/kicad/footprints/Connector_JST.pretty"
PLIB = os.path.join(PRJ, "footprints", "Connector_JST.pretty")
OLDFP, NEWFP = "JST_PH_S8B-PH-SM4-TB_1x08-1MP_P2.00mm_Horizontal", "JST_PH_B8B-PH-SM4-TB_1x08-1MP_P2.00mm_Vertical"
MPN, LCSC = "B8B-PH-SM4-TB(LF)(SN)", "C495548"
J402_C, J403_DX = (110.7, 134.0), 0.2
MM, mm = pcbnew.FromMM, pcbnew.ToMM
V = lambda p: pcbnew.VECTOR2I(MM(p[0]), MM(p[1])); P = lambda v: (mm(v.x), mm(v.y))
near = lambda a, c: math.dist(a, c) < 0.02
OLD_5V = [((103.6, 128.6), (104.6, 127.6)), ((127.0, 128.16), (125.0, 130.16)), ((125.0, 130.16), (125.0, 132.3))]
NEW_5V = [[(103.7, 132.3), (103.7, 128.5), (104.6, 127.6)],                 # J402.1 -> existing (104.6,127.6)
          [(127.0, 128.16), (125.2, 129.96), (125.2, 132.3)]]                # J403.1 (pad x 125.2 after the move)

# ---- 3D stand-in (same style as lc5b: VRML units 0.1 inch, model y = -footprint y)
U = 2.54; WHITE, DARK, TIN = "0.93 0.92 0.88", "0.12 0.12 0.12", "0.75 0.75 0.78"
def box(x0, x1, y0, y1, z0, z1, col):
    cx, cy, cz = (x0 + x1) / 2, -(y0 + y1) / 2, (z0 + z1) / 2
    return (f"Transform {{ translation {cx/U:.4f} {cy/U:.4f} {cz/U:.4f} children [ Shape {{ appearance Appearance "
            f"{{ material Material {{ diffuseColor {col} }} }} geometry Box {{ size {(x1-x0)/U:.4f} {(y1-y0)/U:.4f} "
            f"{(z1-z0)/U:.4f} }} }} ] }}\n")
body = box(-8.6, 8.6, -4.30, 0.80, 0.0, 6.0, WHITE) + box(-7.9, 7.9, -3.6, 0.2, 6.0, 6.05, DARK)
for i in range(8):
    x = -7 + 2 * i; body += box(x - 0.32, x + 0.32, 0.80, 3.0, 0.0, 0.25, TIN)
for x in (-9.4, 9.4):
    body += box(x - 0.6, x + 0.6, -3.0, -0.5, 0.0, 2.0, TIN)
os.makedirs(os.path.join(PRJ, "footprints", "3d"), exist_ok=True)
open(os.path.join(PRJ, "footprints", "3d", NEWFP + "_standin.wrl"), "w").write(
    "#VRML V2.0 utf8\n# stand-in, approximate heights (top entry, 6.0 mm)\n" + body)
shutil.copy(os.path.join(KLIB, NEWFP + ".kicad_mod"), PLIB)
f = os.path.join(PLIB, NEWFP + ".kicad_mod"); s = open(f, encoding="utf8").read()
s = re.sub(r'\(model "[^"]*"', f'(model "${{KIPRJMOD}}/footprints/3d/{NEWFP}_standin.wrl"', s)
open(f, "w", encoding="utf8", newline="\n").write(s)

# ---- board
b = pcbnew.LoadBoard(PCB)
fps = {x.GetReference(): x for x in b.GetFootprints()}
if fps["J402"].GetFPIDAsString().endswith(NEWFP): raise SystemExit("J402 already B8B")
REMOVE = []
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK" and t.GetNetname() == "+5V":
        e = (P(t.GetStart()), P(t.GetEnd()))
        if any((near(e[0], a) and near(e[1], c)) or (near(e[0], c) and near(e[1], a)) for a, c in OLD_5V): REMOVE.append(t)
assert len(REMOVE) == 3, len(REMOVE)
old = fps["J402"]
nets = {p.GetNumber(): p.GetNet() for p in old.Pads()}
fields = {x.GetName(): x.GetText() for x in old.GetFields() if x.GetName() not in ("Reference", "Value", "Footprint")}
path, val = old.GetPath(), old.GetValue(); REMOVE.append(old)
fp = pcbnew.FootprintLoad(PLIB, NEWFP)
fp.SetReference("J402"); fp.SetValue(val); fp.SetPath(path); fp.SetFPIDAsString("Connector_JST:" + NEWFP)
for k, v in fields.items(): fp.SetField(k, v)
fp.SetField("MPN", MPN); fp.SetField("LCSC", LCSC)
for x in fp.GetFields():
    if x.GetName() not in ("Reference", "Value"): x.SetVisible(False); x.SetLayer(pcbnew.F_Fab)
fp.SetPosition(V(J402_C)); b.Add(fp); fp.Reference().SetLayer(pcbnew.F_Fab)
for p in fp.Pads():
    if p.GetNumber() in nets: p.SetNet(nets[p.GetNumber()])
j403 = fps["J403"]; j403.SetPosition(V((P(j403.GetPosition())[0] + J403_DX, P(j403.GetPosition())[1])))
n5 = b.FindNet("+5V")
for pts in NEW_5V:
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(a)); t.SetEnd(V(c)); t.SetWidth(MM(0.25)); t.SetLayer(pcbnew.F_Cu)
        t.SetNet(n5); b.Add(t)
# GND vias that now collide with J402 / J403 pads (0.3 mm via radius + 0.2 mm clearance)
def seg_d(p, a, c):
    dx, dy = c[0]-a[0], c[1]-a[1]; L = dx*dx+dy*dy
    u = 0 if L == 0 else max(0, min(1, ((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L))
    return math.hypot(p[0]-a[0]-u*dx, p[1]-a[1]-u*dy)
pads = [p for p in fp.Pads()] + [p for p in j403.Pads()]
gone = []
for v in b.GetTracks():
    if v.GetClass() != "PCB_VIA" or v.GetNetname() != "GND": continue
    q = P(v.GetPosition())
    for p in pads:
        bb = p.GetBoundingBox()
        dx = max(0, mm(bb.GetLeft()) - q[0], q[0] - mm(bb.GetRight())); dy = max(0, mm(bb.GetTop()) - q[1], q[1] - mm(bb.GetBottom()))
        if math.hypot(dx, dy) < 0.3 + 0.2: gone.append(v); break
    else:
        if any(seg_d(q, a, c) < 0.3 + 0.125 + 0.2 for pts in NEW_5V for a, c in zip(pts, pts[1:])): gone.append(v)
print("GND vias removed:", [tuple(round(x, 2) for x in P(v.GetPosition())) for v in gone])
REMOVE += gone
for x in REMOVE: b.Remove(x)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)
# board model path (fp.Models() is a SWIG copy -> text edit)
t = open(PCB, encoding="utf8").read()
t, n = re.subn(r'\(model "[^"]*' + re.escape(NEWFP) + r'[^"]*"', f'(model "${{KIPRJMOD}}/footprints/3d/{NEWFP}_standin.wrl"', t)
open(PCB, "w", encoding="utf8", newline="\n").write(t); print("board model paths:", n)

# ---- schematic J402 fields
s = open(SCH, encoding="utf8").read()
m = [m for m in re.finditer(r"\n\t\(symbol\n.*?\n\t\)(?=\n)", s, re.S) if '(property "Reference" "J402"' in m.group(0)]
assert len(m) == 1
blk = m[0].group(0)
blk2 = blk.replace("Connector_JST:" + OLDFP, "Connector_JST:" + NEWFP)
blk2 = re.sub(r'\(property "MPN" "[^"]*"', f'(property "MPN" "{MPN}"', blk2)
blk2 = re.sub(r'\(property "LCSC" "[^"]*"', f'(property "LCSC" "{LCSC}"', blk2)
assert blk2 != blk
s = s[:m[0].start()] + blk2 + s[m[0].end():]
open(SCH, "w", encoding="utf8", newline="\n").write(s)
print("done")
