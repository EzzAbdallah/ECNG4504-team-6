"""Lecture-compliance measurements (L13/L14 checklist). Run with KiCad python from the project folder:
   python.exe scripts/compliance_measure.py <netlist.net> [out.json]
Prints one block per check ID and writes the numbers to JSON (used by lecture_compliance.md)."""
import json, math, os, re, sys, collections
import pcbnew

PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = pcbnew.LoadBoard(os.path.join(PRJ, "team6_ble_connectors.kicad_pcb"))
mm = pcbnew.ToMM
NET = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else None
R = {}
P = lambda v: (mm(v.x), mm(v.y))
tracks = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
vias = [t for t in b.GetTracks() if t.GetClass() == "PCB_VIA"]
FROZEN_NETS = {"/RF_P", "/RF_N", "/RF_50", "/ANT_FEED", "/XOSC_Q1", "/XOSC_Q2", "/X32K_Q1", "/X32K_Q2"}

# ---------- S1 + S3: pin -> pad mapping by number (netlist vs board) ----------
txt = open(NET, encoding="utf8").read()
net_nodes = collections.defaultdict(list)
for blk in re.split(r"\(net\s*\(code", txt[txt.index("(nets"):])[1:]:
    name = re.search(r'\(name "([^"]*)"\)', blk)[1]
    for n in re.finditer(r'\(node\s*\(ref "([^"]+)"\)\s*\(pin "([^"]+)"\)', blk):
        net_nodes[name].append((n[1], n[2]))
sch_pin = {(r, p): n for n, nodes in net_nodes.items() for r, p in nodes}
mism, checked = [], 0
for fp in b.GetFootprints():
    for pd in fp.Pads():
        k = (fp.GetReference(), pd.GetNumber())
        if k in sch_pin:
            checked += 1
            bn = pd.GetNetname()
            if bn != sch_pin[k] and not (sch_pin[k].startswith("unconnected-") and bn.startswith("unconnected-")):
                mism.append((k, sch_pin[k], bn))
refs = sorted({fp.GetReference() for fp in b.GetFootprints()})
R["S1"] = {"pads_checked": checked, "mismatches": mism, "footprints": len(refs)}
print("S1 pin<->pad by number:", checked, "pads on", len(refs), "footprints, mismatches:", mism)
single = sorted(n for n, nodes in net_nodes.items() if len(nodes) == 1 and not n.startswith("unconnected-"))
R["S2_single_pin_nets"] = single
print("S2 nets with one pin (not NC):", single)

# ---------- P2: current per net vs min width (IPC-2221 external, 1 oz, dT = 10 C) ----------
I_NET = {"+5V": 0.30, "GND": 0.30, "+3V3": 0.03}   # A, from the current table (see compliance doc)
def ipc_width_mm(I, dT=10.0, oz=1.0):
    area = (I / (0.048 * dT ** 0.44)) ** (1 / 0.725)   # mil^2
    return area / (oz * 1.378) * 0.0254
widths = collections.defaultdict(list)
for t in tracks:
    widths[t.GetNetname()].append(mm(t.GetWidth()))
p2 = {}
for n in sorted(widths):
    I = I_NET.get(n, 0.01)
    p2[n] = {"I_A": I, "need_mm": round(ipc_width_mm(I), 3), "min_mm": min(widths[n])}
R["P2"] = p2
print("P2 (net: I, IPC-2221 width needed @10C, min routed):",
      {n: (v["I_A"], v["need_mm"], v["min_mm"]) for n, v in p2.items() if n in ("+5V", "+3V3", "GND", "/BLE_TX3", "S_FL")})
print("   any net below need:", [n for n, v in p2.items() if v["min_mm"] < v["need_mm"]])

# ---------- P4: long tracks ----------
tot = collections.Counter()
for t in tracks: tot[t.GetNetname()] += mm(t.GetLength())
R["P4_longest_nets"] = [(n, round(l, 1)) for n, l in tot.most_common(10)]
print("P4 10 longest nets (routed mm):", R["P4_longest_nets"])

# ---------- P5: clearance from HF nets to any other signal copper (GND pour excluded) ----------
def seg_d(p, a, c):
    ax, ay = a; cx, cy = c; px, py = p; dx, dy = cx - ax, cy - ay; L = dx * dx + dy * dy
    u = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - u * dx, py - ay - u * dy)
def seg_seg(a, c, d, e):
    return min(seg_d(a, d, e), seg_d(c, d, e), seg_d(d, a, c), seg_d(e, a, c))
items = []
for t in tracks: items.append(("seg", t.GetNetname(), P(t.GetStart()), P(t.GetEnd()), mm(t.GetWidth()) / 2))
for v in vias: items.append(("seg", v.GetNetname(), P(v.GetPosition()), P(v.GetPosition()), mm(v.GetWidth(pcbnew.F_Cu)) / 2))
for fp in b.GetFootprints():
    for pd in fp.Pads():
        bb = pd.GetBoundingBox(); x0, y0, x1, y1 = mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom())
        r = min(x1 - x0, y1 - y0) / 2
        if x1 - x0 >= y1 - y0: a, c = (x0 + r, (y0 + y1) / 2), (x1 - r, (y0 + y1) / 2)
        else: a, c = ((x0 + x1) / 2, y0 + r), ((x0 + x1) / 2, y1 - r)
        items.append(("pad", pd.GetNetname(), a, c, r))
p5 = {}
for hf in ("/RF_P", "/RF_N", "/XOSC_Q1", "/XOSC_Q2", "/X32K_Q1", "/X32K_Q2"):
    mine = [i for i in items if i[1] == hf and i[0] == "seg"]
    w = max(i[4] for i in mine) * 2
    best = (99, None)
    for i in mine:
        for o in items:
            if o[1] in (hf, "GND") or o[1].startswith("unconnected"): continue
            if hf in ("/RF_P", "/RF_N") and o[1] in ("/RF_P", "/RF_N"): continue   # the pair itself
            d = seg_seg(i[2], i[3], o[2], o[3]) - i[4] - o[4]
            if d < best[0]: best = (round(d, 3), o[1])
    p5[hf] = {"width": round(w, 2), "min_gap_mm": best[0], "to": best[1], "x_width": round(best[0] / w, 1)}
R["P5"] = p5
print("P5 HF net -> nearest other signal (gap mm, net, gap/width):", {k: (v["min_gap_mm"], v["to"], v["x_width"]) for k, v in p5.items()})

# ---------- P6: differential pair ----------
lp = sum(mm(t.GetLength()) for t in tracks if t.GetNetname() == "/RF_P")
ln = sum(mm(t.GetLength()) for t in tracks if t.GetNetname() == "/RF_N")
R["P6"] = {"RF_P": round(lp, 3), "RF_N": round(ln, 3), "diff": round(abs(lp - ln), 3)}
print("P6 RF_P / RF_N mm:", R["P6"])

# ---------- P7: corners <= 90 deg (interior angle) between two segments of the same net ----------
ends = collections.defaultdict(list)
key = lambda p: (round(p[0], 3), round(p[1], 3))
for t in tracks:
    if t.GetLength() == 0: continue
    s, e = P(t.GetStart()), P(t.GetEnd())
    ends[(t.GetNetname(), t.GetLayer(), key(s))].append((t, e))
    ends[(t.GetNetname(), t.GetLayer(), key(e))].append((t, s))
padpts = {key(P(pd.GetPosition())) for fp in b.GetFootprints() for pd in fp.Pads()}
viapts = {key(P(v.GetPosition())) for v in vias}
corners = []
for (net, lay, pt), lst in ends.items():
    if len(lst) != 2 or pt in viapts: continue
    (t1, o1), (t2, o2) = lst
    v1 = (o1[0] - pt[0], o1[1] - pt[1]); v2 = (o2[0] - pt[0], o2[1] - pt[1])
    a = math.degrees(math.acos(max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))))))
    if a <= 90.5:
        corners.append({"net": net, "at": pt, "angle": round(a, 1), "frozen": net in FROZEN_NETS, "on_pad": pt in padpts})
R["P7_corners"] = corners
print(f"P7 corners <= 90 deg: {len(corners)} (frozen {sum(c['frozen'] for c in corners)})")
for c in corners: print("   ", c)

# ---------- P12: zone islands / fill ----------
p12 = []
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for lay in z.GetLayerSet().Seq():
        fp_ = z.GetFilledPolysList(lay)
        p12.append({"net": z.GetNetname(), "layer": b.GetLayerName(lay), "fill_outlines": fp_.OutlineCount(),
                    "island_removal": int(z.GetIslandRemovalMode()), "min_width": mm(z.GetMinThickness()),
                    "pad_connection": int(z.GetPadConnection())})
R["P12"] = p12
print("P12 zones:", p12)

# ---------- P22: room around the QFN ----------
u = b.FindFootprintByReference("U402"); ub = u.GetCourtyard(pcbnew.F_CrtYd).BBox()
ux0, uy0, ux1, uy1 = mm(ub.GetLeft()), mm(ub.GetTop()), mm(ub.GetRight()), mm(ub.GetBottom())
gaps = []
for fp in b.GetFootprints():
    if fp.GetReference() in ("U402",): continue
    cb = fp.GetCourtyard(pcbnew.F_CrtYd)
    if not cb.OutlineCount(): continue
    c = cb.BBox(); x0, y0, x1, y1 = mm(c.GetLeft()), mm(c.GetTop()), mm(c.GetRight()), mm(c.GetBottom())
    dx = max(0, x0 - ux1, ux0 - x1); dy = max(0, y0 - uy1, uy0 - y1)
    gaps.append((round(math.hypot(dx, dy), 2), fp.GetReference()))
gaps.sort()
R["P22_qfn_courtyard_gap"] = gaps[:4]
print("P22 U402 courtyard -> nearest courtyards (mm):", gaps[:4])

# ---------- P9: pin-1 marks (silk + fab) ----------
pin1 = {}
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if not re.match(r"(U|Q|Y|FL|J)\d", ref): continue
    p1 = [p for p in fp.Pads() if p.GetNumber() == "1"]
    if not p1: continue
    c1 = P(p1[0].GetPosition())
    others = [P(p.GetPosition()) for p in fp.Pads() if p.GetNumber() not in ("1",)]
    res = {}
    for lay, nm in ((pcbnew.F_SilkS, "silk"), (pcbnew.F_Fab, "fab")):
        hit = False
        for g in list(fp.GraphicalItems()) + [d for d in b.GetDrawings()]:
            if g.GetLayer() != lay or g.GetClass() not in ("PCB_SHAPE",): continue
            gc = P(g.GetBoundingBox().GetCenter())
            bb = g.GetBoundingBox()
            small = max(mm(bb.GetWidth()), mm(bb.GetHeight())) < 2.0
            d1 = math.dist(gc, c1); do = min((math.dist(gc, o) for o in others), default=99)
            if small and d1 < 2.0 and d1 < do: hit = True
        res[nm] = hit
    pin1[ref] = res
R["P9_pin1"] = pin1
print("P9 pin-1 mark near pad 1 (small graphic closer to pad 1 than to any other pad):", pin1)

# ---------- P27: pads on HF nets ----------
hfpads = collections.defaultdict(list)
for fp in b.GetFootprints():
    for pd in fp.Pads():
        if pd.GetNetname() in FROZEN_NETS: hfpads[pd.GetNetname()].append(f"{fp.GetReference()}.{pd.GetNumber()}")
R["P27"] = dict(hfpads)
print("P27 pads on HF nets:", dict(hfpads))

# ---------- P25 / P28 ----------
R["P25_ep_vias"] = sum(1 for p in u.Pads() if p.GetNumber() == "41" and p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH)
R["vias_total"] = len(vias); R["gnd_vias"] = sum(1 for v in vias if v.GetNetname() == "GND")
R["vias_by_net"] = dict(collections.Counter(v.GetNetname() for v in vias))
print("P25 EP vias:", R["P25_ep_vias"], "| vias by net:", R["vias_by_net"])
if OUT:
    json.dump(R, open(OUT, "w"), indent=1, default=str)

# ---------- extra: P5 location, P14 edge, P26 cap GND via, P10 paste ----------
def p5_where(hf):
    mine = [i for i in items if i[1] == hf and i[0] == "seg"]; best = (99, None, None)
    for i in mine:
        for o in items:
            if o[1] in (hf, "GND") or o[1].startswith("unconnected"): continue
            if hf in ("/RF_P", "/RF_N") and o[1] in ("/RF_P", "/RF_N"): continue
            d = seg_seg(i[2], i[3], o[2], o[3]) - i[4] - o[4]
            if d < best[0]: best = (round(d, 3), o[1], (round(i[2][0], 2), round(i[2][1], 2)))
    return best
R["P5_where"] = {h: p5_where(h) for h in p5}
in_qfn = lambda p: 139.0 <= p[0] <= 145.6 and 115.6 <= p[1] <= 122.4
# same, but only for segments outside the QFN pin field (pad pitch 0.5 mm forces 0.2 mm there)
def p5_out(hf):
    best = (99, None)
    for i in [i for i in items if i[1] == hf and i[0] == "seg" and not (in_qfn(i[2]) and in_qfn(i[3]))]:
        for o in items:
            if o[1] in (hf, "GND") or o[1].startswith("unconnected") or (o[0] == "pad" and in_qfn(o[2])): continue
            if hf in ("/RF_P", "/RF_N") and o[1] in ("/RF_P", "/RF_N"): continue
            d = seg_seg(i[2], i[3], o[2], o[3]) - i[4] - o[4]
            if d < best[0]: best = (round(d, 3), o[1])
    return best
R["P5_outside_qfn"] = {h: p5_out(h) for h in p5}
print("P5 min gap location:", R["P5_where"]); print("P5 outside the QFN pin field:", R["P5_outside_qfn"])
ds = b.GetDesignSettings()
R["P14_copper_edge_clearance"] = mm(ds.m_CopperEdgeClearance)
ebox = b.GetBoardEdgesBoundingBox(); ex0, ey0, ex1, ey1 = mm(ebox.GetLeft()), mm(ebox.GetTop()), mm(ebox.GetRight()), mm(ebox.GetBottom())
edge_d = lambda p: min(p[0] - ex0, ex1 - p[0], p[1] - ey0, ey1 - p[1])
R["P14_gnd_vias_within_2mm_of_edge"] = sum(1 for v in vias if v.GetNetname() == "GND" and edge_d(P(v.GetPosition())) <= 2.0)
sig_edge = min(edge_d(p) - w for k, n, a, c, w in items if n not in ("GND",) and k == "seg" for p in (a, c))
R["P14_min_signal_copper_to_edge"] = round(sig_edge, 2)
print("P14 copper-edge rule", R["P14_copper_edge_clearance"], "| GND vias <=2 mm from edge", R["P14_gnd_vias_within_2mm_of_edge"],
      "| min non-GND track/via to edge", R["P14_min_signal_copper_to_edge"])
gv = [P(v.GetPosition()) for v in vias if v.GetNetname() == "GND"]
p26 = {}
for ref in ["C401", "C402"] + [f"C4{i:02d}" for i in range(3, 16)]:
    fp = b.FindFootprintByReference(ref)
    if not fp: continue
    g = [p for p in fp.Pads() if p.GetNetname() == "GND"]
    if not g: continue
    c = P(g[0].GetPosition()); p26[ref] = round(min(math.dist(c, v) for v in gv), 2)
R["P26_gnd_pad_to_nearest_gnd_via"] = p26
print("P26 cap GND pad centre -> nearest GND via (mm):", p26)
paste = {}
for fp in b.GetFootprints():
    if fp.IsDNP() or fp.GetReference().startswith("TP"):
        paste[fp.GetReference()] = sum(1 for p in fp.Pads() if p.IsOnLayer(pcbnew.F_Paste))
R["P10_paste_pads_on_dnp_or_tp"] = paste
print("P10 paste pads on DNP / TP footprints:", paste)
if OUT:
    json.dump(R, open(OUT, "w"), indent=1, default=str)
