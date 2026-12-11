"""Stand-in 3D models (VRML) for the SMD JST PH connectors - KiCad 10 ships no SM4 models and LCSC/EasyEDA
could not be reached. Outline = KiCad footprint F.Fab body; heights approximate (S8B side entry 4.8 mm,
B4B top entry 6.0 mm). Dark face = cable opening (S8B: front, toward +y footprint = board edge; B4B: top).
Writes footprints/3d/*.wrl and points the project-library footprints AND the board footprints at them."""
import os, re, pcbnew
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(PRJ, "footprints", "3d"); os.makedirs(OUT, exist_ok=True)
U = 2.54   # VRML units in KiCad: 0.1 inch; model y = -footprint y
WHITE, DARK, TIN = "0.93 0.92 0.88", "0.12 0.12 0.12", "0.75 0.75 0.78"

def box(x0, x1, y0, y1, z0, z1, col):   # footprint mm coordinates
    cx, cy, cz = (x0 + x1) / 2, -(y0 + y1) / 2, (z0 + z1) / 2
    return (f"Transform {{ translation {cx/U:.4f} {cy/U:.4f} {cz/U:.4f} children [ Shape {{ appearance Appearance "
            f"{{ material Material {{ diffuseColor {col} }} }} geometry Box {{ size {(x1-x0)/U:.4f} {(y1-y0)/U:.4f} "
            f"{(z1-z0)/U:.4f} }} }} ] }}\n")

def s8b():
    out = box(-8.4, 8.4, -3.25, 4.45, 0.0, 4.8, WHITE)                     # housing
    out += box(-7.6, 7.6, 4.45, 4.50, 0.6, 4.2, DARK)                       # cable opening (front)
    for i in range(8):                                                       # SMT leads behind the body
        x = -7 + 2 * i; out += box(x - 0.32, x + 0.32, -4.4, -3.25, 0.0, 0.25, TIN)
    for x in (-9.35, 9.35):                                                  # fittings (side tabs)
        out += box(x - 0.6, x + 0.6, 1.4, 4.4, 0.0, 2.0, TIN)
    return out

def b4b():
    out = box(-4.6, 4.6, -4.30, 0.80, 0.0, 6.0, WHITE)                     # housing
    out += box(-3.9, 3.9, -3.6, 0.2, 6.0, 6.05, DARK)                       # cable opening (top)
    for i in range(4):                                                       # SMT leads in front of the body
        x = -3 + 2 * i; out += box(x - 0.32, x + 0.32, 0.80, 3.0, 0.0, 0.25, TIN)
    for x in (-5.4, 5.4):
        out += box(x - 0.6, x + 0.6, -3.0, -0.5, 0.0, 2.0, TIN)
    return out

MODELS = {"JST_PH_S8B-PH-SM4-TB_1x08-1MP_P2.00mm_Horizontal": s8b(),
          "JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical": b4b()}
for name, body in MODELS.items():
    open(os.path.join(OUT, name + "_standin.wrl"), "w").write("#VRML V2.0 utf8\n# stand-in, approximate heights\n" + body)
    # project library footprint -> stand-in model
    f = os.path.join(PRJ, "footprints", "Connector_JST.pretty", name + ".kicad_mod")
    s = open(f, encoding="utf8").read()
    s = re.sub(r'\(model "[^"]*"', f'(model "${{KIPRJMOD}}/footprints/3d/{name}_standin.wrl"', s)
    open(f, "w", encoding="utf8", newline="\n").write(s)
PCB = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb")
# board copies: plain text edit (assigning through fp.Models() only changes a SWIG copy)
t = open(PCB, encoding="utf8").read()
for name in MODELS:
    t, n = re.subn(r'\(model "[^"]*' + re.escape(name) + r'[^"]*"', f'(model "${{KIPRJMOD}}/footprints/3d/{name}_standin.wrl"', t)
    print(name, "board models replaced:", n)
open(PCB, "w", encoding="utf8", newline="\n").write(t)
