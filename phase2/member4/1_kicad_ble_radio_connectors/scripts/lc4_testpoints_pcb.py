"""Lecture compliance group 4b: place TP401-TP409 (TestPoint_Pad_D1.0mm, F.Cu) on the board, linked to the schematic
symbols (path = symbol uuid). On-track pads split the track at the pad centre; TP408/TP409 get a 0.25 mm stub to the
existing track corner; GND pads join the pour. Not in BOM / CPL. No pad in the radio corner (x > 137 mm)."""
import os, re, math, pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb"); SCH = os.path.join(PRJ, "team6_ble_connectors.kicad_sch")
MM, mm = pcbnew.FromMM, pcbnew.ToMM
V = lambda p: pcbnew.VECTOR2I(MM(p[0]), MM(p[1])); P = lambda v: (mm(v.x), mm(v.y))
# ref: (net on board, (x, y), mode, stub-to)
TP = {"TP401": ("+5V", (127.00, 128.16), "on", None), "TP402": ("+3V3", (123.90, 117.32), "on", None),
      "TP403": ("GND", (105.50, 125.00), "pour", None), "TP404": ("GND", (123.25, 119.50), "pour", None),
      "TP405": ("/BLE_TX3", (118.22, 116.95), "on", None), "TP406": ("/BLE_RX3", (115.11, 114.28), "on", None),
      "TP407": ("/BLE_STATE3", (133.70, 120.25), "on", None),
      "TP408": ("BLE_TX5", (121.90, 122.90), "stub", (121.0, 122.58)),
      "TP409": ("BLE_RX5", (114.80, 122.80), "stub", (114.0, 122.58))}
sch = open(SCH, encoding="utf8").read()
uuid_of = {}
for m in re.finditer(r'\(symbol\n\t\t\(lib_id "Connector:TestPoint"\).*?\(uuid "([^"]+)"\)\n\t\t\(property "Reference" "(TP\d+)"', sch, re.S):
    uuid_of[m[2]] = m[1]
assert len(uuid_of) == 9, uuid_of
val_of = dict(re.findall(r'\(property "Reference" "(TP\d+)".*?\(property "Value" "([^"]+)"', sch, re.S))
b = pcbnew.LoadBoard(PCB)
LIBDIR = os.path.join(PRJ, "footprints", "TestPoint.pretty")   # project copy: ref text on F.Fab
for ref, (net, pt, mode, stub) in TP.items():
    old = b.FindFootprintByReference(ref)
    if old: raise SystemExit(f"{ref} already on board - revert the board first")
    ni = b.FindNet(net)
    if mode == "on":   # snap to nearest F.Cu segment of the net and split it there
        best = None
        for t in b.GetTracks():
            if t.GetClass() != "PCB_TRACK" or t.GetNetname() != net or t.GetLayer() != pcbnew.F_Cu: continue
            a, c = P(t.GetStart()), P(t.GetEnd()); dx, dy = c[0] - a[0], c[1] - a[1]; L = dx * dx + dy * dy
            u = max(0, min(1, ((pt[0] - a[0]) * dx + (pt[1] - a[1]) * dy) / L)); q = (a[0] + u * dx, a[1] + u * dy)
            if best is None or math.dist(q, pt) < best[0]: best = (math.dist(q, pt), q, t)
        d, q, t = best; assert d < 0.05, (ref, d)
        pt = (round(q[0], 4), round(q[1], 4))
        n = pcbnew.PCB_TRACK(b); n.SetStart(V(pt)); n.SetEnd(t.GetEnd()); n.SetWidth(t.GetWidth())
        n.SetLayer(t.GetLayer()); n.SetNet(t.GetNet()); b.Add(n); t.SetEnd(V(pt))
    fp = pcbnew.FootprintLoad(LIBDIR, "TestPoint_Pad_D1.0mm")   # fresh load = unique uuid
    fp.SetReference(ref); fp.SetValue(val_of[ref]); fp.SetFPIDAsString("TestPoint:TestPoint_Pad_D1.0mm")
    fp.SetPath(pcbnew.KIID_PATH("/" + uuid_of[ref]))
    fp.SetPosition(V(pt))
    b.Add(fp)
    for pd in fp.Pads(): pd.SetNet(ni)
    if mode == "stub":
        s = pcbnew.PCB_TRACK(b); s.SetStart(V(pt)); s.SetEnd(V(stub)); s.SetWidth(MM(0.25)); s.SetLayer(pcbnew.F_Cu)
        s.SetNet(ni); b.Add(s)
    print(f"  {ref} {net:12s} at {pt} ({mode})")
# the TP408 stub + TP pads cut a 34 mm2 F.Cu GND patch (x 117-126, y 118-125) off the main pour:
# stitch it to the B.Cu plane (L14 p.9 "no islands, via stitching"); spots found by build/via_spot.py
for xy in ((123.2, 120.9), (124.0, 123.8)):
    v = pcbnew.PCB_VIA(b); v.SetPosition(V(xy)); v.SetDrill(MM(0.3)); v.SetWidth(MM(0.6)); v.SetNet(b.FindNet("GND")); b.Add(v)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)
