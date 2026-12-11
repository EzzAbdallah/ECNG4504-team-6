"""Lecture compliance group 1 (pre-approved): no copper/net change.
 - P11 (L14 p.7): GND zones -> thermal reliefs for through-hole pads only (SMD + EP vias stay solid).
 - P1/P31 (L13 p.76, p.91): physical stack-up (2L, 1.6 mm FR-4 er 4.5, 1 oz, mask both sides, ENIG) + fab notes
   on User.Comments (outside the board outline, not in any Gerber that JLC builds from)."""
import os, re, pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb")
b = pcbnew.LoadBoard(PCB)
for z in b.Zones():
    if not z.GetIsRuleArea() and z.GetNetname() == "GND":
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THT_THERMAL)
NOTES = """FAB NOTES - ECNG4504 T6 Member 4 BLE block (DESIGN ONLY - NOT ORDERED)
1. 2 layers, FR-4 TG130+, 1.6 mm finished, er 4.5 (CPWG 1.30/0.25 mm = 50 ohm on this stack)
2. Copper 1 oz (35 um) finished, both layers
3. Surface finish ENIG (0.5 mm pitch QFN-40, flat pads)
4. Soldermask green both sides, silkscreen white, mask both sides
5. Vias 0.3 mm drill / 0.6 mm pad, tented both sides; U402 EP vias: tent or epoxy-fill + cap
6. Min track / space 0.25 / 0.20 mm, JLCPCB standard capability, no impedance-control order
7. Assembly: top side only, DNP = C416, C417, J401; CPL rotations not confirmed in JLC's viewer"""
for d in list(b.GetDrawings()):
    if d.GetClass() == "PCB_TEXT" and d.GetText().startswith("FAB NOTES"):
        b.Remove(d)
t = pcbnew.PCB_TEXT(b)
t.SetText(NOTES); t.SetLayer(pcbnew.Cmts_User)
t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(100.0), pcbnew.FromMM(142.0)))
t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0))); t.SetTextThickness(pcbnew.FromMM(0.15))
t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT); t.SetVertJustify(pcbnew.GR_TEXT_V_ALIGN_TOP)
b.Add(t)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(PCB)

STACK = """		(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "White"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "Green") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "core") (color "FR4 natural") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "Green") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)
"""
s = open(PCB, encoding="utf8").read()
s = re.sub(r"\t\t\(stackup\n.*?\n\t\t\)\n", "", s, flags=re.S)
s = s.replace("\t(setup\n", "\t(setup\n" + STACK, 1)
open(PCB, "w", encoding="utf8", newline="\n").write(s)
b = pcbnew.LoadBoard(PCB); b.Save(PCB)           # round trip: KiCad must keep the stack-up it parsed
s2 = open(PCB, encoding="utf8").read()
print("stack-up kept after KiCad round trip:", '(copper_finish "ENIG")' in s2 and '(epsilon_r 4.5)' in s2)
print("zone pad connection:", {z.GetNetname() + "/" + b.GetLayerName(z.GetLayer()): int(z.GetPadConnection()) for z in b.Zones() if not z.GetIsRuleArea()})
