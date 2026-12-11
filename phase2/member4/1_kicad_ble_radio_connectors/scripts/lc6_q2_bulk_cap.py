"""Q2 (S7, approved by Ezz 10 Dec 2026): add the lecture's large+small decoupling pair (L13 p.100).
C418 10 uF X5R 10 V 0603 (Samsung CL10A106KP8NNNC, LCSC C19702, JLC Basic) on the +3V3 entry track of the
radio, outside the radio corner: pad 1 on the diagonal +3V3 feed at (135.837, 123.013), pad 2 down, own GND via.
The 100 pF C0G (C1546) at AVDD pins 27/28 does NOT fit (build/cap_search.py: 0 of 1032 placements; 1027 hit an
existing courtyard, 742 come within 0.3 mm of frozen RF/crystal copper) -> documented, not added."""
import os, re, uuid, math, pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb"); SCH = os.path.join(PRJ, "team6_ble_connectors.kicad_sch")
MM, mm = pcbnew.FromMM, pcbnew.ToMM
V = lambda p: pcbnew.VECTOR2I(MM(p[0]), MM(p[1])); P = lambda v: (mm(v.x), mm(v.y))
P1, VIA = (135.837, 123.013), (135.837, 125.513)
FIELDS = {"Value": "10uF", "LCSC": "C19702", "MPN": "CL10A106KP8NNNC", "Manufacturer": "Samsung Electro-Mechanics"}

# ---------- schematic: clone C401 + one +3V3 and one GND power symbol
s = open(SCH, encoding="utf8").read()
if '"C418"' in s: raise SystemExit("C418 already present - git checkout first")
blocks = {}
for m in re.finditer(r"\n\t\(symbol\n.*?\n\t\)(?=\n)", s, re.S):
    ref = re.search(r'\(property "Reference" "([^"]+)"', m.group(0))[1]
    lib = re.search(r'\(lib_id "([^"]+)"', m.group(0))[1]
    blocks.setdefault(ref, (lib, m.group(0)))
def clone(ref_src, ref_new, at, fields=None):
    lib, blk = blocks[ref_src]
    x0, y0 = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+)', blk).groups())
    dx, dy = at[0] - x0, at[1] - y0
    blk = re.sub(r'\(at ([-\d.]+) ([-\d.]+)', lambda m: f'(at {round(float(m[1]) + dx, 2)} {round(float(m[2]) + dy, 2)}', blk)
    blk = re.sub(r'\(uuid "[^"]+"\)', lambda m: f'(uuid "{uuid.uuid4()}")', blk)
    blk = blk.replace(f'"{ref_src}"', f'"{ref_new}"')
    for k, v in (fields or {}).items():
        blk = re.sub(rf'\(property "{k}" "[^"]*"', f'(property "{k}" "{v}"', blk)
    return blk
pwr = max(int(n) for n in re.findall(r'#PWR0(\d+)', s))
p33 = next(r for r, (lib, _) in blocks.items() if lib == "power:+3V3" and r.startswith("#PWR"))
gnd = next(r for r, (lib, _) in blocks.items() if lib == "power:GND" and r.startswith("#PWR"))
X, Y = 175.26, 254.0                    # free strip next to the test points; C pin 1 at Y-3.81, pin 2 at Y+3.81
new = clone("C401", "C418", (X, Y), FIELDS)
new += clone(p33, f"#PWR0{pwr + 1}", (X, Y - 3.81))
new += clone(gnd, f"#PWR0{pwr + 2}", (X, Y + 3.81))
new += (f'\n\t(text "C418 10 uF bulk at the radio +3V3 entry (L13 p.100 large+small pair). 100 pF C0G at AVDD 27/28: no room, see lecture_compliance.md S7"'
        f'\n\t\t(exclude_from_sim no)\n\t\t(at 168.91 243.84 0)\n\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n'
        f'\t\t\t(justify left bottom)\n\t\t)\n\t\t(uuid "{uuid.uuid4()}")\n\t)')
k = s.rindex("\n\t(sheet_instances")
s = s[:k] + new + s[k:]
open(SCH, "w", encoding="utf8", newline="\n").write(s)
sym_uuid = re.search(r'\(lib_id "Device:C"\)\s*\(at [^)]*\)(?:.|\n)*?\(uuid "([^"]+)"\)\s*\(property "Reference" "C418"', s)[1]

# ---------- board
b = pcbnew.LoadBoard(PCB)
n33, ngnd = b.FindNet("+3V3"), b.FindNet("GND")
# split the +3V3 entry track at P1
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK" and t.GetNetname() == "+3V3" and t.GetLayer() == pcbnew.F_Cu:
        a, c = P(t.GetStart()), P(t.GetEnd())
        if abs(math.dist(a, P1) + math.dist(P1, c) - math.dist(a, c)) < 0.002 and min(math.dist(a, P1), math.dist(c, P1)) > 0.01:
            n = pcbnew.PCB_TRACK(b); n.SetStart(V(P1)); n.SetEnd(t.GetEnd()); n.SetWidth(t.GetWidth())
            n.SetLayer(pcbnew.F_Cu); n.SetNet(n33); b.Add(n); t.SetEnd(V(P1)); break
else:
    raise SystemExit("entry track not found")
fp = pcbnew.FootprintLoad(os.path.join(PRJ, "footprints", "Capacitor_SMD.pretty"), "C_0603_1608Metric")
fp.SetReference("C418"); fp.SetValue("10uF"); fp.SetFPIDAsString("Capacitor_SMD:C_0603_1608Metric")
fp.SetPath(pcbnew.KIID_PATH("/" + sym_uuid))
for k_, v_ in FIELDS.items():
    if k_ != "Value": fp.SetField(k_, v_)
fp.SetField("Description", ""); fp.SetField("Datasheet", "")
for f in fp.GetFields():
    if f.GetName() not in ("Reference", "Value"): f.SetVisible(False); f.SetLayer(pcbnew.F_Fab)
fp.Reference().SetLayer(pcbnew.F_Fab)            # like the other 0402/0603 parts
b.Add(fp)
for rot in (-90, 90):                               # pick the orientation that puts pad 1 on P1
    fp.SetOrientationDegrees(rot); fp.SetPosition(V((P1[0], P1[1] + 0.775)))
    pads = {p.GetNumber(): p for p in fp.Pads()}
    if math.dist(P(pads["1"].GetPosition()), P1) < 0.01: break
pads["1"].SetNet(n33); pads["2"].SetNet(ngnd)
print("C418 rot", fp.GetOrientationDegrees(), "pad1", P(pads["1"].GetPosition()), "pad2", P(pads["2"].GetPosition()))
v = pcbnew.PCB_VIA(b); v.SetPosition(V(VIA)); v.SetDrill(MM(0.3)); v.SetWidth(MM(0.6)); v.SetNet(ngnd); b.Add(v)
t = pcbnew.PCB_TRACK(b); t.SetStart(pads["2"].GetPosition()); t.SetEnd(V(VIA)); t.SetWidth(MM(0.3))
t.SetLayer(pcbnew.F_Cu); t.SetNet(ngnd); b.Add(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)
