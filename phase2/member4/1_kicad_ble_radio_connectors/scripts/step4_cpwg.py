"""Step 4 (approved by Ezz): make the FL401.1 -> C416/R408/C417 -> AE401 feed a 50-ohm grounded CPW.
Same path, no part moves. Width from tools/cpwg.py: w = 1.30 mm, s = 0.25 mm (= GND zone clearance)
-> 50.0 ohm (Qucs/Simons + 35 um), 50.8 ohm (KiCad Calculator algorithm, 2.44 GHz).
Copper is added as filled F.Cu polygons carrying the net (the old 0.5 mm tracks stay inside them as
the connectivity spine); 0.6 mm tapers into the 0402 pads / balun pad / antenna feed leg.
GND stitching vias 0.6/0.3 on both sides, <= 2 mm pitch; 3 existing GND vias moved out of the gap.
Run with KiCad python from the project folder."""
import os
import pcbnew

PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb")
b = pcbnew.LoadBoard(PCB)
MM = pcbnew.FromMM
V = lambda x, y: pcbnew.VECTOR2I(MM(x), MM(y))
nets = b.GetNetsByName()

L, R = 150.35, 151.65          # 1.30 mm wide strip centred on x = 151.0
RF50 = [  # FL401.1 pad (x 149.575..149.925, y 117.6..118.6) -> bend -> C416.1 -> R408.1
    (149.75, 118.60), (149.75, 117.60), (149.925, 117.60), (L, 117.45),      # taper out of balun pad
    (L, 115.50), (150.72, 114.91), (150.72, 114.29), (L, 113.69),            # taper through C416.1
    (L, 112.98), (150.68, 112.38), (150.68, 112.11),                         # taper into R408.1
    (151.32, 112.11), (151.32, 112.38), (R, 112.98), (R, 113.69),
    (151.28, 114.29), (151.28, 114.91), (R, 115.50),
    (R, 118.30), (151.20, 118.75),                                           # 45 deg outer-corner chamfer
    (L, 118.75), (149.925, 118.60)]
FEED = [  # R408.2 -> C417.1 -> AE401 feed leg (x 150.75..151.25, ends y 106.25)
    (150.68, 111.09), (150.68, 110.82), (L, 110.22), (L, 109.51),
    (150.72, 108.91), (150.72, 108.29), (L, 107.69), (L, 106.85),
    (150.75, 106.25), (150.75, 106.00), (151.25, 106.00), (151.25, 106.25),
    (R, 106.85), (R, 107.69), (151.28, 108.29), (151.28, 108.91), (R, 109.51),
    (R, 110.22), (151.32, 110.82), (151.32, 111.09)]

MOVE = {(150.10, 115.30): (149.80, 115.30),   # C406.2 via, was 0.05 mm from the new line edge
        (150.10, 116.70): (149.80, 116.70),   # C403.2 via
        (152.10, 106.95): (152.30, 107.00)}   # antenna-GND via
NEW_VIAS = [(149.75, 113.50), (149.75, 109.80), (149.75, 108.20),   # (149.30,106.95) existing
            (152.30, 118.00), (152.30, 115.60), (152.30, 113.20), (152.30, 110.00)]

# --- 1. move vias (and the GND track ends that land on them) ---
for t in list(b.GetTracks()):
    for old, new in MOVE.items():
        o = V(*old)
        if t.GetClass() == "PCB_VIA" and (t.GetPosition() - o).EuclideanNorm() < MM(0.02):
            t.SetPosition(V(*new))
        elif t.GetClass() == "PCB_TRACK":
            if (t.GetStart() - o).EuclideanNorm() < MM(0.02): t.SetStart(V(*new))
            if (t.GetEnd() - o).EuclideanNorm() < MM(0.02): t.SetEnd(V(*new))

# --- 2. new stitching vias ---
gnd = nets["GND"]
for x, y in NEW_VIAS:
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(x, y)); v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3)); v.SetNet(gnd)
    b.Add(v)

# --- 3. CPWG copper polygons ---
for name, pts in (("/RF_50", RF50), ("/ANT_FEED", FEED)):
    s = pcbnew.PCB_SHAPE(b)
    s.SetShape(pcbnew.SHAPE_T_POLY)
    s.SetPolyPoints([V(x, y) for x, y in pts])
    s.SetFilled(True); s.SetWidth(0); s.SetLayer(pcbnew.F_Cu); s.SetNet(nets[name])
    b.Add(s)

pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)
print("CPWG polygons added, vias moved:", len(MOVE), "added:", len(NEW_VIAS))
