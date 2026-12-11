"""Step 4b (approved by Ezz): move CC2541 decoupling caps next to their supply pins + GND vias.
Frozen and not touched: RF pair, FL401, CPWG, C416/R408/C417, AE401, keep-outs, Y401/Y402 + traces.
  pins 27/28/29 : C404 / C406 / C403 moved beside the pins, +3V3 spine at x=145.65
  pin 21        : C407 moved up 0.48 mm, its +3V3 ring re-routed parallel to CC_RESET_N
  pin 39        : C409 moved into the gap between BLE_TX3 and CC_DCOUPL
  pins 24 / 31  : not reachable without touching frozen items / R407 (documented)
  + GND vias for C402, C407, C413 (S3) and each moved cap.
Run with KiCad python from the project folder."""
import os
import pcbnew

PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb")
b = pcbnew.LoadBoard(PCB)
MM, mm = pcbnew.FromMM, pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
N = b.GetNetsByName()
TOL = MM(0.015)

# ---- tracks / vias to delete (exact endpoints, from the board dump) ----
DEL_T = [((144.94, 118.25), (147.45, 118.25)), ((144.94, 117.75), (147.45, 117.75)),
         ((144.94, 117.25), (147.45, 117.25)), ((147.45, 118.25), (147.45, 116.08)),
         ((147.45, 116.70), (148.42, 116.70)), ((148.42, 116.70), (148.42, 115.30)),
         ((147.45, 115.12), (147.45, 114.32)),                       # old C404 GND stub
         ((149.38, 116.70), (149.80, 116.70)), ((149.38, 115.30), (149.80, 115.30)),  # old C403/C406 GND stubs
         ((144.90, 123.00), (144.90, 123.52)),                       # C407 pad stub
         ((144.90, 123.26), (142.46, 125.70)), ((142.46, 125.70), (142.25, 125.70)),  # old +3V3 ring
         ((140.25, 114.30), (137.68, 114.30)), ((139.49, 114.06), (139.49, 114.30)),  # old C409 route
         ((136.72, 114.30), (136.00, 114.30))]                       # old C409 GND stub (via kept)
DEL_V = [(147.45, 114.32)]                                           # old C404 GND via

# ---- footprint moves: ref -> (x, y, rot) ----
MOVES = {"C404": (146.56, 118.09, 0), "C403": (146.56, 117.14, 0), "C406": (146.40, 115.73, 90),
         "C407": (144.90, 123.60, -90), "C409": (138.52, 114.30, 180)}

P3, G = "+3V3", "GND"
ADD_T = [  # (net, width, start, end)
    (P3, 0.25, (144.94, 118.25), (146.08, 118.25)), (P3, 0.25, (144.94, 117.25), (146.08, 117.25)),
    (P3, 0.25, (144.94, 117.75), (145.65, 117.75)), (P3, 0.25, (145.65, 117.25), (145.65, 118.25)),
    (P3, 0.25, (146.08, 117.14), (146.40, 116.21)),                  # C403.1 -> C406.1
    (P3, 0.25, (148.42, 115.30), (148.42, 116.21)), (P3, 0.25, (148.42, 116.21), (146.40, 116.21)),  # feed
    (G, 0.30, (147.04, 118.09), (147.70, 117.85)), (G, 0.30, (147.04, 117.14), (147.80, 117.00)),
    (G, 0.30, (146.40, 115.25), (147.10, 115.25)),
    (P3, 0.25, (144.90, 123.12), (144.40, 123.12)), (P3, 0.25, (144.40, 123.12), (141.82, 125.70)),  # ring
    (G, 0.30, (144.90, 124.08), (144.90, 124.48)), (G, 0.30, (144.90, 124.08), (144.20, 124.30)),
    (P3, 0.25, (140.25, 114.30), (139.00, 114.30)),  # C409
    (G, 0.30, (138.04, 114.30), (137.20, 114.20)),
]
ADD_V = [(147.70, 117.85), (147.80, 117.00), (147.10, 115.25), (144.20, 124.30), (137.20, 114.20)]
S3_VIAS = {"C402": None, "C413": None}  # placed beside the GND pad, see below


def near(a, bpt):
    return (a - V(*bpt)).EuclideanNorm() < TOL


# 1. deletions (collect first, remove last: SWIG-safe)
dead = []
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK":
        for s, e in DEL_T:
            if (near(t.GetStart(), s) and near(t.GetEnd(), e)) or (near(t.GetStart(), e) and near(t.GetEnd(), s)):
                dead.append(t)
    elif t.GetClass() == "PCB_VIA" and any(near(t.GetPosition(), p) for p in DEL_V):
        dead.append(t)
assert len(dead) == len(DEL_T) + len(DEL_V), f"matched {len(dead)} of {len(DEL_T) + len(DEL_V)}"

# 2. footprint moves
for ref, (x, y, r) in MOVES.items():
    fp = b.FindFootprintByReference(ref)
    fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(r)

# 3. S3 vias beside the GND pad, on the side away from the +3V3 pad
for ref in S3_VIAS:
    fp = b.FindFootprintByReference(ref)
    g = [p for p in fp.Pads() if p.GetNetname() == G][0].GetPosition()
    q = [p for p in fp.Pads() if p.GetNetname() != G][0].GetPosition()
    gx, gy, qx, qy = mm(g.x), mm(g.y), mm(q.x), mm(q.y)
    d = ((gx - qx) / 0.96, (gy - qy) / 0.96)
    S3_VIAS[ref] = (round(gx + d[0] * 0.75, 3), round(gy + d[1] * 0.75, 3))
    ADD_T.append((G, 0.30, (gx, gy), S3_VIAS[ref]))
    ADD_V.append(S3_VIAS[ref])

for net, w, s, e in ADD_T:
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(V(*s)); t.SetEnd(V(*e)); t.SetWidth(MM(w)); t.SetLayer(pcbnew.F_Cu); t.SetNet(N[net])
    b.Add(t)
for x, y in ADD_V:
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(x, y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(N[G])
    b.Add(v)
for t in dead:
    b.Remove(t)

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)
print("moved", list(MOVES), "| deleted", len(dead), "| tracks +", len(ADD_T), "| vias +", len(ADD_V), "| S3 vias", S3_VIAS)
