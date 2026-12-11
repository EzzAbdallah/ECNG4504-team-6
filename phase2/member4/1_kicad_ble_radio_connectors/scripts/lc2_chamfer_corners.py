"""Lecture compliance group 2 (pre-approved): P7 (L13 p.98) - replace 90-degree trace corners with 45-degree
chamfers on NON-frozen nets. Corners that sit inside a pad, and every frozen net (RF pair, RF_50/ANT_FEED,
XOSC/X32K crystal nets) are left alone. Same chamfer length c everywhere so nested bus corners keep their gap."""
import os, sys, math, collections
import pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb")
C = float(sys.argv[1]) if len(sys.argv) > 1 else 0.35
FROZEN = {"/RF_P", "/RF_N", "/RF_50", "/ANT_FEED", "/XOSC_Q1", "/XOSC_Q2", "/X32K_Q1", "/X32K_Q2"}
b = pcbnew.LoadBoard(PCB)
mm, MM = pcbnew.ToMM, pcbnew.FromMM
P = lambda v: (mm(v.x), mm(v.y)); V = lambda p: pcbnew.VECTOR2I(MM(p[0]), MM(p[1]))
key = lambda p: (round(p[0], 3), round(p[1], 3))
tracks = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetLength() > 0]
viapts = {key(P(v.GetPosition())) for v in b.GetTracks() if v.GetClass() == "PCB_VIA"}
pads = [p for fp in b.GetFootprints() for p in fp.Pads()]
def in_pad(pt, net):
    return any(p.GetNetname() == net and p.HitTest(V(pt)) for p in pads)
ends = collections.defaultdict(list)
for t in tracks:
    s, e = P(t.GetStart()), P(t.GetEnd())
    ends[(t.GetNetname(), t.GetLayer(), key(s))].append((t, "s", e))
    ends[(t.GetNetname(), t.GetLayer(), key(e))].append((t, "e", s))
plan = []
for (net, lay, pt), lst in ends.items():
    if net in FROZEN or len(lst) != 2 or pt in viapts or in_pad(pt, net): continue
    (t1, w1, o1), (t2, w2, o2) = lst
    v1 = (o1[0] - pt[0], o1[1] - pt[1]); v2 = (o2[0] - pt[0], o2[1] - pt[1]); l1, l2 = math.hypot(*v1), math.hypot(*v2)
    ang = math.degrees(math.acos(max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)))))
    if ang > 90.5: continue
    c = min(C, 0.45 * l1, 0.45 * l2)
    p1 = (pt[0] + v1[0] / l1 * c, pt[1] + v1[1] / l1 * c); p2 = (pt[0] + v2[0] / l2 * c, pt[1] + v2[1] / l2 * c)
    plan.append((net, pt, ang, c, t1, w1, p1, t2, w2, p2))
for net, pt, ang, c, t1, w1, p1, t2, w2, p2 in plan:
    (t1.SetStart if w1 == "s" else t1.SetEnd)(V(p1))
    (t2.SetStart if w2 == "s" else t2.SetEnd)(V(p2))
    n = pcbnew.PCB_TRACK(b); n.SetStart(V(p1)); n.SetEnd(V(p2)); n.SetWidth(t1.GetWidth()); n.SetLayer(t1.GetLayer())
    n.SetNet(t1.GetNet()); b.Add(n)
    print(f"  {net:12s} corner {pt} {ang:.0f} deg -> chamfer {c:.2f} mm")
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)
print("chamfered", len(plan), "corners")
