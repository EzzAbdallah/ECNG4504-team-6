"""Step 5: board-level silkscreen (JLC: text >= 1.0 mm high, 0.15 mm stroke).
Title block + function labels next to the connector references. Idempotent (old step5 texts removed)."""
import os, pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb")
b = pcbnew.LoadBoard(PCB)
MM = pcbnew.FromMM
TEXTS = [("ECNG4504 T6", 101.0, 126.9), ("M4 BLE rev2", 101.0, 128.5),
         ("SENSORS", 113.3, 130.5), ("ENC-L", 130.3, 130.5), ("ENC-R", 142.3, 130.5)]
for d in list(b.GetDrawings()):
    if d.GetClass() == "PCB_TEXT" and d.GetLayer() == pcbnew.F_SilkS:
        b.Remove(d)
for s, x, y in TEXTS:
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s); t.SetLayer(pcbnew.F_SilkS); t.SetPosition(pcbnew.VECTOR2I(MM(x), MM(y)))
    t.SetTextSize(pcbnew.VECTOR2I(MM(1.0), MM(1.0))); t.SetTextThickness(MM(0.15))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    b.Add(t)
b.Save(PCB)
print("silk texts:", [t for t, _, _ in TEXTS])
