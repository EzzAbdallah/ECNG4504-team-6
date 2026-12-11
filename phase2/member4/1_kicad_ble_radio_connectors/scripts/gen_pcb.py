"""Build the Member 4 PCB block (CC2541 chip-down BLE + PCB antenna + shifters + connectors).

Stage A (this file, mode=place): footprints from the netlist, placement, board edge, GND pours,
antenna keep-out, hand-routed RF path -> writes .kicad_pcb and .dsn for Freerouting.
Stage B (mode=ses): reads Freerouting's .ses, adds the routed tracks/vias, refills zones, DRC.
"""
import sys, os, re, shutil
from pathlib import Path as _P
_SCRIPTS = _P(__file__).resolve().parent
PROJDIR = _SCRIPTS.parent                      # member4/1_kicad_ble_radio_connectors
WS = PROJDIR.parent.parent                      # workspace root
BUILD = WS / "build"; BUILD.mkdir(exist_ok=True)
sys.path.insert(0, str(WS / 'tools'))
import pcbnew
from kan import sexp, kid, find

PROJ = "team6_ble_connectors"
OUT = str(PROJDIR)
FPDIR = str(PROJDIR / "footprints")
NET = str(BUILD / "m4.net")        # kicad-cli sch export netlist -o build/m4.net <sch>
PCB = f"{OUT}/{PROJ}.kicad_pcb"
MM = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
mode = sys.argv[1] if len(sys.argv) > 1 else "place"

# ---------------- board edge ----------------
X0, Y0, X1, Y1 = 100.0, 100.0, 156.0, 138.0

# ---------------- placement: ref -> (x, y, rot) ----------------
P = {
    # 3.3 V LDO
    "U401": (106.0, 110.0, 0), "C401": (102.6, 110.0, 90), "C402": (109.6, 110.0, 90),
    # level shifters: 3 channels, low side (3V3) pull-up above, high side (5V) pull-up below
    "Q401": (113.0, 120.0, 0), "R401": (113.0, 115.6, 90), "R402": (113.0, 124.4, 90),
    "Q402": (120.0, 120.0, 0), "R403": (120.0, 115.6, 90), "R404": (120.0, 124.4, 90),
    "Q403": (127.0, 120.0, 0), "R405": (127.0, 115.6, 90), "R406": (127.0, 124.4, 90),
    # CC2541 and its parts (chip at 142,119; RF side faces right)
    "U402": (142.0, 119.0, 0),
    "C407": (144.9, 124.0, 270), "C405": (147.45, 122.6, 270),          # AVDD5 (pin 21), AVDD3 (pin 24)
    "C404": (147.45, 115.6, 90), "C403": (148.9, 116.7, 0), "C406": (148.9, 115.3, 0),   # AVDD2/1/4 (27-29)
    "R407": (145.45, 114.4, 90),                                          # RBIAS (pin 30)
    "C411": (137.2, 115.25, 180), "C409": (137.2, 114.3, 180),           # DCOUPL (40), DVDD1 (39)
    "C410": (137.0, 121.25, 180),                                         # DVDD2 (pin 10)
    "C408": (144.6, 112.4, 90),                                           # AVDD6 (pin 31)
    "Y401": (145.65, 126.9, 0), "C412": (142.9, 128.0, 90), "C413": (148.4, 126.6, 90),
    "Y402": (141.6, 109.3, 0), "C414": (144.6, 109.3, 90), "C415": (138.6, 109.3, 90),
    # RF chain: balun -> right -> up x=151 -> C416 shunt, R408 series, C417 shunt -> antenna feed
    "FL401": (149.1, 119.0, 180),
    "C416": (151.48, 114.6, 0), "R408": (151.0, 111.6, 90), "C417": (151.48, 108.6, 0),
    "AE401": (151.0, 106.0, 0),
    # debug pads, connectors
    "J401": (118.0, 103.6, 90),
    "J402": (104.0, 133.4, 0), "J403": (125.0, 133.4, 0), "J404": (137.0, 133.4, 0),
}

def parse_net():
    t = sexp(open(NET).read())
    comps = {}
    for c in find(t, 'comp'):
        ref = kid(c, 'ref')[1]
        fpk = kid(c, 'footprint')
        comps[ref] = (kid(c, 'value')[1], fpk[1] if fpk else "")
    nets = {kid(n, 'name')[1]: [(kid(x, 'ref')[1], kid(x, 'pin')[1]) for x in find(n, 'node')] for n in find(t, 'net')}
    return comps, nets

def netname(n):
    return n[1:] if n.startswith('/') else n

def build():
    comps, nets = parse_net()
    board = pcbnew.NewBoard(PCB)
    ds = board.GetDesignSettings()
    ds.SetCopperLayerCount(2)
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetClearance(MM(0.2)); nc.SetTrackWidth(MM(0.25)); nc.SetViaDiameter(MM(0.6)); nc.SetViaDrill(MM(0.3))
    ds.m_TrackMinWidth = MM(0.15); ds.m_ViasMinSize = MM(0.6); ds.m_MinThroughDrill = MM(0.3)
    ds.m_CopperEdgeClearance = MM(0.3); ds.m_HoleClearance = MM(0.25)
    # footprints
    fps = {}
    for ref, (val, fpid) in comps.items():
        lib, name = fpid.split(':')
        fp = pcbnew.FootprintLoad(f"{FPDIR}/{lib}.pretty", name)
        assert fp, fpid
        fp.SetFPID(pcbnew.LIB_ID(lib, name))
        fp.SetReference(ref); fp.SetValue(val)
        x, y, r = P[ref]
        fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(r)
        fp.Reference().SetTextSize(V(0.8, 0.8)); fp.Reference().SetTextThickness(MM(0.12))
        if any(k in name for k in ("0402", "0603", "SOT-23", "Johanson", "TI_SWRA")) or ref == "Y401":
            fp.Reference().SetLayer(pcbnew.F_Fab)      # dense RF area: refs on the assembly (Fab) drawing
        fp.Value().SetVisible(False)
        board.Add(fp); fps[ref] = fp
    # nets
    nis = {}
    for n, nodes in nets.items():
        name = netname(n)
        ni = pcbnew.NETINFO_ITEM(board, name); board.Add(ni); nis[name] = ni
        for ref, pin in nodes:
            hit = [p for p in fps[ref].Pads() if p.GetNumber() == pin]
            assert hit, (ref, pin)
            for p in hit:
                p.SetNet(ni)
    # thermal-via pads of the QFN carry number 41 too -> already on GND via loop above
    # board edge
    for a, b in [((X0, Y0), (X1, Y0)), ((X1, Y0), (X1, Y1)), ((X1, Y1), (X0, Y1)), ((X0, Y1), (X0, Y0))]:
        s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetLayer(pcbnew.Edge_Cuts)
        s.SetStart(V(*a)); s.SetEnd(V(*b)); s.SetWidth(MM(0.1)); board.Add(s)
    # antenna keep-out (both copper layers): no pour, tracks or vias around the radiator
    ax, ay = P["AE401"][:2]
    ko = pcbnew.ZONE(board); ko.SetIsRuleArea(True)
    ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu); ko.SetLayerSet(ls)
    ko.SetDoNotAllowCopperPour(True); ko.SetDoNotAllowTracks(True); ko.SetDoNotAllowVias(True)
    ko.SetDoNotAllowPads(False); ko.SetDoNotAllowFootprints(False)
    ol = ko.Outline(); ol.NewOutline()
    for x, y in [(ax - 15.5, Y0), (X1, Y0), (X1, ay - 0.3), (ax - 15.5, ay - 0.3)]:
        ol.Append(MM(x), MM(y))
    ko.SetZoneName("ANTENNA_KEEPOUT"); board.Add(ko)
    for name, (xa, ya, xb, yb) in {"BCU_KEEPOUT_CHIP": (137.6, 114.6, 146.4, 123.4),
                                   "BCU_KEEPOUT_RF": (146.4, 106.0, X1, 121.6)}.items():
        k = pcbnew.ZONE(board); k.SetIsRuleArea(True); k.SetLayer(pcbnew.B_Cu)
        k.SetDoNotAllowTracks(True); k.SetDoNotAllowCopperPour(False); k.SetDoNotAllowVias(False)
        k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
        o = k.Outline(); o.NewOutline()
        for x, y in [(xa, ya), (xb, ya), (xb, yb), (xa, yb)]:
            o.Append(MM(x), MM(y))
        k.SetZoneName(name); board.Add(k)
    # GND pours on both layers
    for layer, prio in [(pcbnew.F_Cu, 0), (pcbnew.B_Cu, 0)]:
        z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(nis["GND"])
        ol = z.Outline(); ol.NewOutline()
        for x, y in [(X0 + 0.3, Y0 + 0.3), (X1 - 0.3, Y0 + 0.3), (X1 - 0.3, Y1 - 0.3), (X0 + 0.3, Y1 - 0.3)]:
            ol.Append(MM(x), MM(y))
        z.SetLocalClearance(MM(0.25)); z.SetMinThickness(MM(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetThermalReliefGap(MM(0.25)); z.SetThermalReliefSpokeWidth(MM(0.3))
        z.SetAssignedPriority(prio)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        board.Add(z)
    return board, fps, nis

def pad_xy(fp, num):
    p = [q for q in fp.Pads() if q.GetNumber() == num][0].GetPosition()
    return pcbnew.ToMM(p.x), pcbnew.ToMM(p.y)

def track(board, net, pts, w, layer=pcbnew.F_Cu):
    for a, b in zip(pts, pts[1:]):
        t = pcbnew.PCB_TRACK(board); t.SetStart(V(*a)); t.SetEnd(V(*b)); t.SetWidth(MM(w))
        t.SetLayer(layer); t.SetNet(net); board.Add(t)

def via(board, net, xy, size=0.6, drill=0.3):
    v = pcbnew.PCB_VIA(board); v.SetPosition(V(*xy)); v.SetWidth(MM(size)); v.SetDrill(MM(drill))
    v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetNet(net); board.Add(v)

def rf_route(board, fps, nis):
    """Hand routing of the RF corner. Pins 21-24 fan out downward and 27-30 upward in nested L's,
    so the RF pair (25/26) runs straight to the balun without trapping any supply pin."""
    u = fps["U402"]
    pp = lambda ref, n: pad_xy(fps[ref], n)
    N = lambda n: nis[n]
    T = lambda net, pts, w=0.25: track(board, N(net), pts, w)
    tip = 145.45                                  # just past the right pad row (pad tips at 145.35)
    # --- RF differential pair to the balun (0.3 mm, ~3.5 mm long) ---
    b3, b4, b1 = pp("FL401", "3"), pp("FL401", "4"), pp("FL401", "1")
    p25, p26 = pp("U402", "25"), pp("U402", "26")
    T("RF_P", [p25, (b4[0] - 0.5, p25[1]), (b4[0], p25[1] + 0.5), b4], 0.3)
    T("RF_N", [p26, (b3[0] - 0.5, p26[1]), (b3[0], p26[1] - 0.5), b3], 0.3)
    # --- lower fan-out: 21 AVDD5, 22 XOSC_Q1, 23 XOSC_Q2, 24 AVDD3 ---
    p = {n: pp("U402", n) for n in ("21", "22", "23", "24", "27", "28", "29", "30", "39", "40", "10")}
    c407 = pp("C407", "1")
    T("+3V3", [p["21"], (tip, p["21"][1]), (tip, 122.45), (c407[0], 123.0), c407])
    y1 = pp("Y401", "1"); y3 = pp("Y401", "3")
    T("XOSC_Q1", [p["22"], (146.15, p["22"][1]), (146.15, 123.75), (145.65, 124.25), (145.65, y1[1]), y1])
    T("XOSC_Q2", [p["23"], (y3[0], p["23"][1]), y3])
    T("+3V3", [p["24"], (147.45, p["24"][1]), pp("C405", "1")])
    # --- upper fan-out: 27/28/29 (AVDD2/1/4) onto one short bus at x=147.45, 30 RBIAS straight up ---
    for n in ("27", "28", "29"):
        T("+3V3", [p[n], (147.45, p[n][1])])
    T("+3V3", [(147.45, p["27"][1]), pp("C404", "1")])
    c403, c406 = pp("C403", "1"), pp("C406", "1")
    T("+3V3", [(147.45, c403[1]), c403, c406])
    T("CC_RBIAS", [p["30"], (tip, p["30"][1]), pp("R407", "1")])
    # --- top-left: 40 DCOUPL and 39 DVDD1 to their caps; 10 DVDD2 ---
    c411, c409 = pp("C411", "1"), pp("C409", "1")
    T("CC_DCOUPL", [p["40"], (p["40"][0], c411[1]), c411])
    T("+3V3", [p["39"], (p["39"][0], c409[1]), c409])
    T("+3V3", [p["10"], pp("C410", "1")])
    # --- top row escapes: 31 AVDD6, 32/33 32k crystal, 34/35 DC/DD, 37/38 RX/TX (nested, no crossings) ---
    t = {n: pp("U402", n) for n in ("31", "32", "33", "34", "35", "37", "38")}
    T("+3V3", [t["31"], (t["31"][0], 113.4), pp("C408", "1")])
    q1, q2 = pp("Y402", "1"), pp("Y402", "2")
    T("X32K_Q1", [t["32"], (t["32"][0], 110.6), (q1[0], 110.6), q1])
    T("X32K_Q2", [t["33"], (t["33"][0], 111.15), (q2[0], 111.15), q2])
    T("X32K_Q1", [pp("C414", "1"), (q1[0], pp("C414", "1")[1])])
    T("X32K_Q2", [pp("C415", "1"), (q2[0], pp("C415", "1")[1])])
    xl = 135.4
    for n, net, yy in (("34", "CC_DC", 111.9), ("35", "CC_DD", 112.4), ("37", "BLE_RX3", 112.9), ("38", "BLE_TX3", 113.4)):
        T(net, [t[n], (t[n][0], yy), (xl, yy)])
    # --- balun 50-ohm port -> right -> up to the antenna (0.5 mm spine; widened to a 1.30 mm 50-ohm CPWG by step4_cpwg.py) ---
    xr = pp("AE401", "1")[0]
    c416, r1, r2, c417, ant = pp("C416", "1"), pp("R408", "1"), pp("R408", "2"), pp("C417", "1"), pp("AE401", "1")
    lo, hi = (r1, r2) if r1[1] > r2[1] else (r2, r1)
    T("RF_50", [b1, (xr, b1[1]), c416, lo], 0.5)
    T("ANT_FEED", [hi, c417, ant], 0.5)
    # --- GND vias right at every ground pad in the RF corner ---
    def gv(ref, n, dx, dy):
        x, y = pp(ref, n); via(board, N("GND"), (x + dx, y + dy))
        if dx or dy:
            T("GND", [(x, y), (x + dx, y + dy)], 0.3)
    for ref, n, dx, dy in [("C405", "2", 0, 0.72), ("C404", "2", 0, -0.8),
                           ("C403", "2", 0.72, 0), ("C406", "2", 0.72, 0), ("R407", "2", 0, -0.75),
                           ("C411", "2", -0.72, 0), ("C409", "2", -0.72, 0), ("C410", "2", -0.72, 0),
                           ("C416", "2", 0.72, 0), ("C417", "2", 0.72, 0), ("FL401", "2", 0, -0.85),
                           ("C408", "2", 0, -0.72), ("C414", "2", 0, -0.8), ("C415", "2", 0, -0.8),
                           ("AE401", "2", 0, 1.15)]:
        gv(ref, n, dx, dy)
    c4 = pp("C407", "2"); y4 = pp("Y401", "4")
    T("GND", [c4, (c4[0], y4[1] - 0.4), y4], 0.3)          # C407 ground straight into the crystal GND pad
    f5, f6 = pp("FL401", "5"), pp("FL401", "6")
    mid = ((f5[0] + f6[0]) / 2, f5[1] + 0.9)
    T("GND", [f5, (f5[0], f5[1] + 0.45), mid], 0.3); T("GND", [f6, (f6[0], f6[1] + 0.45), mid], 0.3)
    via(board, N("GND"), mid)
    # --- stitching: along the antenna ground edge and around the RF section ---
    ax, ay = P["AE401"][:2]
    for i in range(10):
        x = ax - 11.5 + 1.4 * i
        if abs(x - ax) > 1.0:
            via(board, N("GND"), (x, ay + 0.95))
    via(board, N("GND"), (ax + 2.9, ay + 0.95))
    for y in (110.0, 113.0, 116.0, 119.0, 122.0, 125.0):
        via(board, N("GND"), (154.3, y))

if mode == "place":
    board, fps, nis = build()
    rf_route(board, fps, nis)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    print("DSN:", pcbnew.ExportSpecctraDSN(board, str(BUILD / f"{PROJ}.dsn")))
    # report pad positions that matter
    for ref, num in [("U402", "25"), ("U402", "26"), ("FL401", "1"), ("FL401", "3"), ("FL401", "4"),
                     ("R408", "1"), ("R408", "2"), ("C416", "1"), ("C417", "1"), ("AE401", "1"), ("AE401", "2")]:
        print(ref, num, pad_xy(fps[ref], num))

if mode == "ses":
    board = pcbnew.LoadBoard(PCB)
    nets = {n.GetNetname(): n for n in board.GetNetsByName().values()}
    t = sexp(open(sys.argv[2]).read())
    res = 10000.0          # session resolution: um x10 -> mm
    nw = nv = 0
    for n in find(t, 'net'):
        net = nets[n[1]]
        for w in find(n, 'wire'):
            p = kid(w, 'path')
            layer = pcbnew.F_Cu if p[1] == "F.Cu" else pcbnew.B_Cu
            wid = float(p[2]) / res
            pts = [(float(p[i]) / res, -float(p[i + 1]) / res) for i in range(3, len(p) - 1, 2)]
            if len(pts) == 2 and abs(pts[0][0] - pts[1][0]) < 1e-3 and abs(pts[0][1] - pts[1][1]) < 1e-3:
                continue                      # zero-length stub
            track(board, net, pts, wid, layer); nw += 1
        for v in find(n, 'via'):
            via(board, net, (float(v[2]) / res, -float(v[3]) / res)); nv += 1
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    print("wires", nw, "vias", nv)
    pcbnew.WriteDRCReport(board, f"{OUT}/drc_report.txt", pcbnew.EDA_UNITS_MILLIMETRES, True)

if mode == "stitch":
    # GND stitching: a via on a 2 mm grid wherever both pours are solid around it (ties every top-pour patch to the bottom plane)
    board = pcbnew.LoadBoard(PCB)
    gnd = board.GetNetsByName()["GND"]
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    zf = [z for z in board.Zones() if not z.GetIsRuleArea() and z.GetNetname() == "GND"]
    def solid(x, y, r=0.75):
        for z in zf:
            fill = z.GetFilledPolysList(z.GetLayer())
            for dx, dy in [(0, 0), (r, 0), (-r, 0), (0, r), (0, -r), (r * .7, r * .7), (-r * .7, r * .7), (r * .7, -r * .7), (-r * .7, -r * .7)]:
                if not fill.Contains(V(x + dx, y + dy)):
                    return False
        return True
    holes = [(pcbnew.ToMM(v.GetPosition().x), pcbnew.ToMM(v.GetPosition().y)) for v in board.GetTracks()
             if v.GetClass() == "PCB_VIA"]
    holes += [(pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)) for f in board.GetFootprints()
              for p in f.Pads() if p.GetDrillSize().x > 0]
    far = lambda x, y: all((x - hx) ** 2 + (y - hy) ** 2 > 1.3 ** 2 for hx, hy in holes)
    n = 0
    step = 2.54
    for i in range(int((X1 - X0 - 2) / step) + 1):
        for j in range(int((Y1 - Y0 - 2) / step) + 1):
            x, y = X0 + 1.5 + step * i, Y0 + 1.5 + step * j
            if far(x, y) and solid(x, y):
                via(board, gnd, (x, y)); holes.append((x, y)); n += 1
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    # any top-pour patch still not tied to a via / TH pad gets a via at the most interior point we can find
    def pinned(poly_idx, fill):
        return any(fill.Contains(V(hx, hy), poly_idx) for hx, hy in holes)
    for z in zf:
        if z.GetLayer() != pcbnew.F_Cu:
            continue
        fill = z.GetFilledPolysList(pcbnew.F_Cu)
        for k in range(fill.OutlineCount()):
            if pinned(k, fill):
                continue
            bb = fill.Outline(k).BBox()
            xa, ya, xb, yb = map(pcbnew.ToMM, (bb.GetX(), bb.GetY(), bb.GetRight(), bb.GetBottom()))
            best = None
            for a in range(21):
                for b in range(21):
                    x, y = xa + (xb - xa) * a / 20, ya + (yb - ya) * b / 20
                    if all(fill.Contains(V(x + dx, y + dy), k) for dx, dy in [(0, 0), (.32, 0), (-.32, 0), (0, .32), (0, -.32)]) and far(x, y):
                        best = (x, y); break
                if best: break
            print("orphan top-pour patch", round(xa, 2), round(ya, 2), round(xb, 2), round(yb, 2), "-> via", best)
            if best:
                via(board, gnd, best); holes.append(best); n += 1
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    pcbnew.SaveBoard(PCB, board)
    pcbnew.WriteDRCReport(board, f"{OUT}/drc_report.txt", pcbnew.EDA_UNITS_MILLIMETRES, True)
    print("stitch vias", n)
