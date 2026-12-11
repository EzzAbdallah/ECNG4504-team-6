"""Lecture compliance group 3 (pre-approved): P9/P29 (L13 p.80-84, L14 p.109) pin-1 marks.
U402 (custom RHA QFN): silkscreen pin-1 dot outside the body, next to pad 1 (it had 4 identical corner marks).
FL401 (custom Johanson balun): F.Fab pin-1 dot inside the body outline (silk dot already present).
Added in footprint-local coordinates to BOTH the project library and the board copy (no lib mismatch)."""
import os, pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb"); LIB = os.path.join(PRJ, "footprints", "team6_m4.pretty")
MM = pcbnew.FromMM
MARKS = {  # ref: (lib footprint name, layer, local x, local y, radius)
    "U402": ("TI_RHA0040H_VQFN-40-1EP_6x6mm_P0.5mm_EP4.5x4.5mm_ThermalVias", pcbnew.F_SilkS, -3.65, -2.70, 0.20),
    "FL401": ("Johanson_2450BM15A0002_0805-6", pcbnew.F_Fab, -0.70, 0.40, 0.15)}


def add_dot(fp, lay, x, y, r):
    # local -> board: rotate by footprint orientation, then translate
    s = pcbnew.PCB_SHAPE(fp)
    s.SetShape(pcbnew.SHAPE_T_CIRCLE); s.SetLayer(lay); s.SetFilled(True); s.SetWidth(MM(0.1))
    s.SetCenter(pcbnew.VECTOR2I(MM(x), MM(y))); s.SetEnd(pcbnew.VECTOR2I(MM(x + r), MM(y)))
    s.Rotate(pcbnew.VECTOR2I(0, 0), fp.GetOrientation()); s.Move(fp.GetPosition())
    fp.Add(s)


def strip(fp, lay, r):   # idempotent: remove an earlier dot of this radius on this layer
    for g in list(fp.GraphicalItems()):
        if g.GetClass() == "PCB_SHAPE" and g.GetLayer() == lay and g.GetShape() == pcbnew.SHAPE_T_CIRCLE \
                and abs(pcbnew.ToMM(g.GetRadius()) - r) < 0.005 and g.IsSolidFill():
            fp.Remove(g)


b = pcbnew.LoadBoard(PCB)
for ref, (name, lay, x, y, r) in MARKS.items():
    fp = b.FindFootprintByReference(ref); strip(fp, lay, r); add_dot(fp, lay, x, y, r)
    lib = pcbnew.FootprintLoad(LIB, name); strip(lib, lay, r); add_dot(lib, lay, x, y, r)
    pcbnew.FootprintSave(LIB, lib)
b.Save(PCB)
print("pin-1 dots added:", list(MARKS))
