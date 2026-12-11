"""Step 2 footprint fixes, applied IN PLACE to the routed board (no re-placement, routing kept),
then the fixed footprints are saved to the project library team6_m4.pretty.

Run with KiCad's python:  "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" scripts/step2_fix_footprints.py

U402 CC2541 -> TI RHA0040H (CC2541 datasheet SWRS110, pages 34-36, drawing 4219055/B):
   exposed pad 4.5 x 4.5 (was 4.6), 40 pads 0.6 x 0.25 at 5.8 mm centre-to-centre (was 0.825 x 0.25 at 5.875),
   paste on EP = 9 x 1.26 mm squares on a 1.46 mm grid (TI stencil, 70 % coverage; was 16 x 0.786 = 47 %).
   9 thermal vias 0.3/0.6 on the existing 1.2 mm grid are kept (they sit under paste: plug/tent, TI note 5).
FL401 Johanson 2450BM15A0002 -> datasheet p.4 'PCB Layout': pads 0.35 x 1.0, 0.8 gap between rows
   (was 0.35 x 0.8 with a 1.0 gap: length and gap swapped). Pad centres stay at +/-0.9 mm.
"""
import os, math, pcbnew

HERE = os.path.dirname(os.path.abspath(__file__))
PRJ = os.path.dirname(HERE)
BRD = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb")
LIB = os.path.join(PRJ, "footprints", "team6_m4.pretty")
U402_NAME = "TI_RHA0040H_VQFN-40-1EP_6x6mm_P0.5mm_EP4.5x4.5mm_ThermalVias"
MM = pcbnew.FromMM
L = pcbnew.F_Cu  # normal pad stacks keep their shape/size on the 'all layers' slot


class Frame:
    """footprint origin/angle cached as plain numbers (SWIG wrappers of KiCad 10 can lose their type
    after pads are removed, so never call fp.GetPosition() again once editing has started)"""
    def __init__(self, fp):
        p = fp.GetPosition(); self.x, self.y = int(p.x), int(p.y)
        self.a = math.radians(fp.GetOrientationDegrees())

    def local(self, pad):
        p = pad.GetPosition(); vx, vy = int(p.x) - self.x, int(p.y) - self.y; a = -self.a
        return (pcbnew.ToMM(vx * math.cos(a) - vy * math.sin(a)), pcbnew.ToMM(vx * math.sin(a) + vy * math.cos(a)))

    def place(self, pad, x, y):
        a = self.a
        pad.SetPosition(pcbnew.VECTOR2I(self.x + int(MM(x * math.cos(a) - y * math.sin(a))),
                                        self.y + int(MM(x * math.sin(a) + y * math.cos(a)))))


def fix_u402(fp):
    fr = Frame(fp)
    pads = list(fp.Pads())
    paste = [p for p in pads if p.GetNumber() == ""]          # old 4x4 paste array (16)
    for p in pads:
        n = p.GetNumber()
        if n == "41" and p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD:
            p.SetSize(L, pcbnew.VECTOR2I(MM(4.5), MM(4.5)))
        elif n.isdigit() and 1 <= int(n) <= 40:
            x, y = fr.local(p)
            if abs(x) > abs(y):                                  # left/right rows
                p.SetSize(L, pcbnew.VECTOR2I(MM(0.6), MM(0.25))); fr.place(p, math.copysign(2.9, x), y)
            else:
                p.SetSize(L, pcbnew.VECTOR2I(MM(0.25), MM(0.6))); fr.place(p, x, math.copysign(2.9, y))
    # reuse 9 of the 16 paste pads as TI's 3x3 x 1.26 mm array, delete the other 7
    grid = [(ix, iy) for ix in (-1.46, 0, 1.46) for iy in (-1.46, 0, 1.46)]
    for q, (ix, iy) in zip(paste[:9], grid):
        q.SetShape(L, pcbnew.PAD_SHAPE_ROUNDRECT)
        q.SetSize(L, pcbnew.VECTOR2I(MM(1.26), MM(1.26)))
        q.SetRoundRectRadiusRatio(L, 0.05 / 1.26)
        fr.place(q, ix, iy)
    fp.SetFPID(pcbnew.LIB_ID("team6_m4", U402_NAME))
    fp.SetLibDescription("TI RHA0040H VQFN-40 6x6 mm, 0.5 mm pitch, EP 4.5 x 4.5 mm (CC2541 datasheet SWRS110 p.34-36, "
                         "drawing 4219055/B): pads 0.6x0.25 at 5.8 mm c-c, 9 x 1.26 mm paste (70 %), 9 x 0.3/0.6 thermal vias")
    return paste[9:]          # removed by the caller, last (see main)


def fix_fl401(fp):
    for p in fp.Pads():
        if p.GetNumber() in ("1", "2", "3", "4", "5", "6"):
            p.SetSize(L, pcbnew.VECTOR2I(MM(0.35), MM(1.0)))
    fp.SetLibDescription("Johanson 2450BM15A0002 2.45 GHz balun-filter for TI CC254x, EIA 0805, 6 terminals, 0.65 mm pitch. "
                         "Land per datasheet p.4 'PCB Layout': pads 0.35 x 1.0 mm, 0.8 mm between rows. "
                         "1 = 50 ohm unbalanced, 3/4 = balanced, 2/5/6 = GND")


def save_to_lib(fp, name):
    c = pcbnew.FOOTPRINT(fp)
    c.SetOrientationDegrees(0); c.SetPosition(pcbnew.VECTOR2I(0, 0))
    c.SetReference("REF**"); c.SetValue(name); c.SetFPID(pcbnew.LIB_ID("", name))
    for p in c.Pads():
        p.SetNetCode(0)
    pcbnew.FootprintSave(LIB, c)


b = pcbnew.LoadBoard(BRD)
f = b.FindFootprintByReference("FL401")
fix_fl401(f); save_to_lib(f, "Johanson_2450BM15A0002_0805-6")
u = b.FindFootprintByReference("U402")
extra = fix_u402(u)
for q in extra:                       # removing pads breaks later SWIG wrappers -> do it last
    u.Remove(q)
save_to_lib(u, U402_NAME)
f = u = None
filler = pcbnew.ZONE_FILLER(b)          # refill: pad sizes changed
filler.Fill(b.Zones())
b.Save(BRD)
print("U402 -> team6_m4:" + U402_NAME, "| FL401 pads -> 0.35 x 1.0 | board saved, library updated")
