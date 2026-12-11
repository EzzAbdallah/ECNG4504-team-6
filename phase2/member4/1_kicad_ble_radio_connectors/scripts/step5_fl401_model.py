"""Step 5: give FL401 (Johanson 2450BM15A0002, 2.0 x 1.25 mm 0805 body) a 3D body for renders.
No vendor model exists in the KiCad library; KiCad's L_0805_2012Metric body has the same outline.
Board + project library footprint get the same model, so the footprint stays equal to its library copy."""
import os, pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb")
LIB = os.path.join(PRJ, "footprints", "team6_m4.pretty")
MODEL = "${KICAD10_3DMODEL_DIR}/Inductor_SMD.3dshapes/L_0805_2012Metric.step"
b = pcbnew.LoadBoard(PCB)
fp = b.FindFootprintByReference("FL401")
if not any(m.m_Filename == MODEL for m in fp.Models()):
    m = pcbnew.FP_3DMODEL(); m.m_Filename = MODEL
    fp.Add3DModel(m)
b.Save(PCB)
lib = pcbnew.FootprintLoad(LIB, "Johanson_2450BM15A0002_0805-6")
if not any(m.m_Filename == MODEL for m in lib.Models()):
    m = pcbnew.FP_3DMODEL(); m.m_Filename = MODEL
    lib.Add3DModel(m)
    pcbnew.FootprintSave(LIB, lib)
print("FL401 model:", [m.m_Filename for m in fp.Models()])
