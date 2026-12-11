"""Step 3: silkscreen text to JLC minimum (height 1.0 mm, stroke 0.15 mm) on every visible silk field."""
import os, pcbnew
BRD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "team6_ble_connectors.kicad_pcb")
b = pcbnew.LoadBoard(BRD); M = pcbnew.FromMM; n = 0
for fp in b.GetFootprints():
    for f in fp.GetFields():
        if f.IsVisible() and f.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
            if pcbnew.ToMM(f.GetTextHeight()) < 1.0 or pcbnew.ToMM(f.GetTextThickness()) < 0.15:
                f.SetTextSize(pcbnew.VECTOR2I(M(1.0), M(1.0))); f.SetTextThickness(M(0.15)); n += 1
                print(fp.GetReference(), f.GetName())
for d in b.GetDrawings():
    if d.GetClass() == "PCB_TEXT" and d.GetLayer() in (pcbnew.F_SilkS, pcbnew.B_SilkS):
        if pcbnew.ToMM(d.GetTextHeight()) < 1.0 or pcbnew.ToMM(d.GetTextThickness()) < 0.15:
            d.SetTextSize(pcbnew.VECTOR2I(M(1.0), M(1.0))); d.SetTextThickness(M(0.15)); n += 1
b.Save(BRD); print(n, "texts resized")

# C409/C411 (0402, 0.95 mm apart): their facing silk lines are 0.11 mm apart (< 0.15).
# Drop C411's upper silk line (y ~ 114.89); C409's line still separates the two parts.
b = pcbnew.LoadBoard(BRD)
fp = b.FindFootprintByReference("C411")
kill = [g for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_SilkS and g.GetClass() == "PCB_SHAPE"
        and abs(pcbnew.ToMM(g.GetStart().y) - 114.89) < 0.02 and abs(pcbnew.ToMM(g.GetEnd().y) - 114.89) < 0.02]
print("C411 silk segments removed:", len(kill))
for g in kill:
    fp.Remove(g)
b.Save(BRD)
