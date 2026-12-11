"""Q1 (CH1, approved by Ezz 10 Dec 2026): J402-J404 THT JST PH -> SMD JST PH, same 2 mm pitch, same pin order.
J402: JST S8B-PH-SM4-TB(LF)(SN), LCSC C265121, side entry: opening faces the bottom board edge, cable exits off
      the board. (B8B-PH-SM4-TB C495548 search snapshots showed 327 / 727 in stock, below the ~1000 limit.)
J403/J404: JST B4B-PH-SM4-TB(LF)(SN), LCSC C160354, top entry (S4B side entry C265102 showed 0 in stock).
Side tabs (pads "MP"): no net (JST: fittings are for mechanical strength only).
Re-routes only the connector feeds (+5V); GND pins join the pour; GND vias that collide with the new pads go.
Run once from a clean git state (it refuses to run twice)."""
import os, math, re, pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb"); SCH = os.path.join(PRJ, "team6_ble_connectors.kicad_sch")
KLIB = "C:/Program Files/KiCad/10.0/share/kicad/footprints/Connector_JST.pretty"
PLIB = os.path.join(PRJ, "footprints", "Connector_JST.pretty")
MM, mm = pcbnew.FromMM, pcbnew.ToMM
V = lambda p: pcbnew.VECTOR2I(MM(p[0]), MM(p[1]))
NEW = {  # ref: (footprint, MPN, LCSC, centre)
    "J402": ("JST_PH_S8B-PH-SM4-TB_1x08-1MP_P2.00mm_Horizontal", "S8B-PH-SM4-TB(LF)(SN)", "C265121", (110.6, 132.85)),
    "J403": ("JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical", "B4B-PH-SM4-TB(LF)(SN)", "C160354", (128.0, 134.0)),
    "J404": ("JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical", "B4B-PH-SM4-TB(LF)(SN)", "C160354", (141.8, 134.0))}
OLD_5V = [((104.0, 133.4), (112.17, 125.22)), ((127.0, 132.2), (135.8, 132.2)), ((135.8, 132.2), (137.0, 133.4)),
          ((127.0, 132.2), (127.0, 128.16)), ((126.2, 132.2), (127.0, 132.2)), ((125.0, 133.4), (126.2, 132.2))]
NEW_5V = [[(103.6, 128.6), (104.6, 127.6), (109.8, 127.6), (112.17, 125.22)],          # J402.1
          [(127.0, 128.16), (125.0, 130.16), (125.0, 132.3)],                            # J403.1 (from TP401)
          [(127.0, 128.16), (129.0, 130.16), (137.9, 130.16), (138.8, 131.06), (138.8, 132.3)]]  # J404.1
SILK = [("J402 SENSORS", (111.0, 126.5), "c"), ("ENC-L", (131.6, 128.4), "c"), ("ENC-R", (139.0, 128.4), "c"),
        ("ECNG4504 T6", (101.0, 120.0), "l"), ("M4 BLE rev2", (101.0, 121.7), "l")]

# ---- project footprint library copies
import shutil
for fpname in {v[0] for v in NEW.values()}:
    shutil.copy(os.path.join(KLIB, fpname + ".kicad_mod"), PLIB)

# ---- board
if "SM4-TB" in open(SCH, encoding="utf8").read(): raise SystemExit("already converted - git checkout the project files first")
b = pcbnew.LoadBoard(PCB)
print("..loaded", flush=True)
def near(a, c): return math.dist(a, c) < 0.02
P = lambda v: (mm(v.x), mm(v.y))
REMOVE = []   # SWIG quirk: removing items mid-script corrupts later iteration -> remove everything at the end
fp_by_ref = {f.GetReference(): f for f in b.GetFootprints()}
for t in list(b.GetTracks()):
    if t.GetClass() == "PCB_TRACK" and t.GetNetname() == "+5V":
        e = (P(t.GetStart()), P(t.GetEnd()))
        if any((near(e[0], a) and near(e[1], c)) or (near(e[0], c) and near(e[1], a)) for a, c in OLD_5V):
            REMOVE.append(t)
newpads = []
print("..old tracks removed", flush=True)
for ref, (fpname, mpn, lcsc, c) in NEW.items():
    old = fp_by_ref[ref]
    nets = {p.GetNumber(): p.GetNet() for p in old.Pads()}
    fields = {f.GetName(): f.GetText() for f in old.GetFields() if f.GetName() not in ("Reference", "Value", "Footprint")}
    path, val = old.GetPath(), old.GetValue()
    REMOVE.append(old)
    fp = pcbnew.FootprintLoad(PLIB, fpname)
    fp.SetReference(ref); fp.SetValue(val); fp.SetPath(path); fp.SetFPIDAsString("Connector_JST:" + fpname)
    for k, v in fields.items():
        fp.SetField(k, v)
    fp.SetField("MPN", mpn); fp.SetField("LCSC", lcsc)
    for f in fp.GetFields():
        if f.GetName() not in ("Reference", "Value"):
            f.SetVisible(False); f.SetLayer(pcbnew.F_Fab)
    fp.SetPosition(V(c))
    b.Add(fp)
    fp.Reference().SetLayer(pcbnew.F_Fab)   # silk label is a board text (below); ref on the assembly drawing
    for p in fp.Pads():
        if p.GetNumber() in nets: p.SetNet(nets[p.GetNumber()])
        newpads.append(p)
print("..footprints placed", flush=True)
for pts in NEW_5V:
    for a, c in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(V(a)); t.SetEnd(V(c)); t.SetWidth(MM(0.25)); t.SetLayer(pcbnew.F_Cu)
        t.SetNet(b.FindNet("+5V")); b.Add(t)
# GND vias that collide with a new pad (any net) or a new +5V track
def seg_d(p, a, c):
    dx, dy = c[0] - a[0], c[1] - a[1]; L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L))
    return math.hypot(p[0] - a[0] - u * dx, p[1] - a[1] - u * dy)
gone = []
print("..tracks added", flush=True)
for v in list(b.GetTracks()):
    if v.GetClass() != "PCB_VIA" or v.GetNetname() != "GND": continue
    p = P(v.GetPosition())
    hit = any(pd.HitTest(v.GetPosition(), MM(0.3 + 0.25)) for pd in newpads)
    hit |= any(seg_d(p, a, c) < 0.3 + 0.125 + 0.25 for pts in NEW_5V for a, c in zip(pts, pts[1:]))
    if hit: gone.append(p); REMOVE.append(v)
print("GND vias removed:", gone)
print("..vias done", flush=True)
# board-level silkscreen texts (replaces step5_silk.py texts)
for d in list(b.GetDrawings()):
    if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS: REMOVE.append(d)
for txt, xy, j in SILK:
    t = pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS); t.SetPosition(V(xy))
    t.SetTextSize(V((1.0, 1.0))); t.SetTextThickness(MM(0.15))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT if j == "l" else pcbnew.GR_TEXT_H_ALIGN_CENTER)
    b.Add(t)
print("..silk done", flush=True)
for x in REMOVE: b.Remove(x)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)
# ---- schematic: footprint + MPN + LCSC per symbol block
s = open(SCH, encoding="utf8").read()
s = open(SCH, encoding="utf8").read()
if "SM4-TB" in s: raise SystemExit("already converted - git checkout the project files first")
blocks = list(re.finditer(r"\n\t\(symbol\n.*?\n\t\)(?=\n)", s, re.S))
for b_ in reversed(blocks):
    blk = b_.group(0); m = re.search(r'\(property "Reference" "(J40[234])"', blk)
    if not m: continue
    fpname, mpn, lcsc, _ = NEW[m[1]]
    blk2 = re.sub(r'\(property "Footprint" "[^"]*"', f'(property "Footprint" "Connector_JST:{fpname}"', blk)
    blk2 = re.sub(r'\(property "MPN" "[^"]*"', f'(property "MPN" "{mpn}"', blk2)
    blk2 = re.sub(r'\(property "LCSC" "[^"]*"', f'(property "LCSC" "{lcsc}"', blk2)
    s = s[:b_.start()] + blk2 + s[b_.end():]
open(SCH, "w", encoding="utf8", newline="\n").write(s)

print("connectors swapped:", {k: v[2] for k, v in NEW.items()})
