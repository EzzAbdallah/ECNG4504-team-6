"""Edge-to-edge copper distance from each CC2541 supply pin to its decoupling cap's +3V3 pad,
and from each cap's GND pad to the nearest GND via. Run with KiCad python."""
import os, sys, math
import pcbnew

PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
b = pcbnew.LoadBoard(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PRJ, "team6_ble_connectors.kicad_pcb"))
mm = pcbnew.ToMM
# supply pin -> cap (one cap per pin; pins 27 and 28 get C404 + C406)
MAP = [("21", "AVDD5", "C407"), ("24", "AVDD3", "C405"), ("27", "AVDD2", "C404"), ("28", "AVDD1", "C406"),
       ("29", "AVDD4", "C403"), ("31", "AVDD6", "C408"), ("39", "DVDD1", "C409"), ("10", "DVDD2", "C410")]
u = b.FindFootprintByReference("U402")
vias = [v for v in b.GetTracks() if v.GetClass() == "PCB_VIA" and v.GetNetname() == "GND"]


def edge(pa, pb):
    """gap between the two pads' copper rectangles (all pads here are axis-aligned rectangles)"""
    A, B = pa.GetBoundingBox(), pb.GetBoundingBox()
    dx = max(0, mm(B.GetLeft()) - mm(A.GetRight()), mm(A.GetLeft()) - mm(B.GetRight()))
    dy = max(0, mm(B.GetTop()) - mm(A.GetBottom()), mm(A.GetTop()) - mm(B.GetBottom()))
    return math.hypot(dx, dy)


print(f"{'pin':>4} {'name':6} {'cap':5} {'edge mm':>8} {'ctr mm':>7}  cap GND pad -> nearest GND via (ctr mm)")
for pin, name, ref in MAP:
    pp = [p for p in u.Pads() if p.GetNumber() == pin][0]
    fp = b.FindFootprintByReference(ref)
    p1 = [p for p in fp.Pads() if p.GetNetname() == "+3V3"][0]
    p2 = [p for p in fp.Pads() if p.GetNetname() == "GND"][0]
    c = math.dist((mm(pp.GetPosition().x), mm(pp.GetPosition().y)), (mm(p1.GetPosition().x), mm(p1.GetPosition().y)))
    gv = min(math.dist((mm(p2.GetPosition().x), mm(p2.GetPosition().y)), (mm(v.GetPosition().x), mm(v.GetPosition().y))) for v in vias)
    e = edge(pp, p1)
    print(f"{pin:>4} {name:6} {ref:5} {e:8.2f} {c:7.2f}  {gv:.2f} {'OK' if e <= 1.5 else '>1.5'}")
