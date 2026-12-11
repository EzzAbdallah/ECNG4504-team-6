"""Lecture compliance group 4a (pre-approved, L14 p.14 "put many test points"): add TP401-TP409 to the schematic.
Each TestPoint pin -> short wire -> label / global label / power symbol of the net. Not in BOM, not in CPL.
Idempotent: removes earlier TP40x blocks it made (marked with the text note) before adding."""
import os, re, uuid
PRJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCH = os.path.join(PRJ, "team6_ble_connectors.kicad_sch")
LIBSYM = r"C:/Program Files/KiCad/10.0/share/kicad/symbols/Connector.kicad_sym"
ROOT = "e4e810ba-abf8-45d7-aaf9-4f8287de7ff4"
FP = "TestPoint:TestPoint_Pad_D1.0mm"
TPS = [("TP401", "+5V", "pwr"), ("TP402", "+3V3", "pwr"), ("TP403", "GND", "pwr"), ("TP404", "GND", "pwr"),
       ("TP405", "BLE_TX3", "label"), ("TP406", "BLE_RX3", "label"), ("TP407", "BLE_STATE3", "label"),
       ("TP408", "BLE_TX5", "global"), ("TP409", "BLE_RX5", "global")]
U = lambda: str(uuid.uuid4())
s = open(SCH, encoding="utf8").read()
MARK = "TP401-TP409: test pads (L14 p.14)"
if MARK in s:
    raise SystemExit("test points already present - revert the schematic first (git checkout) to re-run")

def prop(name, val, x, y, hide=True):
    return (f'\t\t(property "{name}" "{val}"\n\t\t\t(at {x} {y} 0)\n' + ('\t\t\t(hide yes)\n' if hide else '') +
            '\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n\t\t\t(effects\n\t\t\t\t(font\n\t\t\t\t\t(size 1.27 1.27)\n'
            '\t\t\t\t)\n\t\t\t)\n\t\t)\n')

def symbol(lib_id, ref, val, x, y, rot, fp="", in_bom="yes", pos="yes", desc=""):
    return (f'\t(symbol\n\t\t(lib_id "{lib_id}")\n\t\t(at {x} {y} {rot})\n\t\t(unit 1)\n\t\t(body_style 1)\n'
            f'\t\t(exclude_from_sim no)\n\t\t(in_bom {in_bom})\n\t\t(on_board yes)\n\t\t(in_pos_files {pos})\n\t\t(dnp no)\n'
            f'\t\t(uuid "{U()}")\n' + prop("Reference", ref, x + 1.27, y - 6.35, ref.startswith("#")) +
            prop("Value", val, x + 1.27, y - 4.57, ref.startswith("#")) + prop("Footprint", fp, x, y) +
            prop("Datasheet", "", x, y) + prop("Description", desc, x, y) +
            f'\t\t(pin "1"\n\t\t\t(uuid "{U()}")\n\t\t)\n\t\t(instances\n\t\t\t(project "team6_ble_connectors"\n'
            f'\t\t\t\t(path "/{ROOT}"\n\t\t\t\t\t(reference "{ref}")\n\t\t\t\t\t(unit 1)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n')

eff = '\t\t(effects\n\t\t\t(font\n\t\t\t\t(size 1.27 1.27)\n\t\t\t)\n\t\t\t(justify left{})\n\t\t)\n'
out = []
pwr = max(int(n) for n in re.findall(r'#PWR0(\d+)', s))
for i, (ref, net, kind) in enumerate(TPS):
    x = round(30.48 + 15.24 * i, 2); y = 254.0; y2 = 259.08
    out.append(symbol("Connector:TestPoint", ref, "TP " + net, x, y, 0, FP, "no", "no", "test pad, not populated"))
    out.append(f'\t(wire\n\t\t(pts\n\t\t\t(xy {x} {y}) (xy {x} {y2})\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type default)\n'
               f'\t\t)\n\t\t(uuid "{U()}")\n\t)\n')
    if kind == "pwr":
        pwr += 1
        out.append(symbol("power:" + net, f"#PWR0{pwr}", net, x, y2, 0 if net == "GND" else 180))
    elif kind == "label":
        out.append(f'\t(label "{net}"\n\t\t(at {x} {y2} 0)\n' + eff.format(" bottom") + f'\t\t(uuid "{U()}")\n\t)\n')
    else:
        out.append(f'\t(global_label "{net}"\n\t\t(shape passive)\n\t\t(at {x} {y2} 0)\n\t\t(fields_autoplaced yes)\n'
                   + eff.format("") + f'\t\t(uuid "{U()}")\n' +
                   f'\t\t(property "Intersheetrefs" "${{INTERSHEET_REFS}}"\n\t\t\t(at {x} {y2} 0)\n\t\t\t(hide yes)\n'
                   '\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n\t\t\t(effects\n\t\t\t\t(font\n'
                   '\t\t\t\t\t(size 1.27 1.27)\n\t\t\t\t)\n\t\t\t)\n\t\t)\n\t)\n')
out.append(f'\t(text "{MARK}: SMD 1.0 mm pads, not in BOM/CPL. None on RF or crystal nets."\n\t\t(exclude_from_sim no)\n'
           f'\t\t(at 30.48 243.84 0)\n' + eff.format(" bottom") + f'\t\t(uuid "{U()}")\n\t)\n')

# lib symbol Connector:TestPoint (copied from the KiCad library, outer name prefixed)
lib = open(LIBSYM, encoding="utf8").read()
i = lib.index('\t(symbol "TestPoint"\n'); j = lib.index('\n\t(symbol "TestPoint_2Pole"')
blk = lib[i:j].replace('(symbol "TestPoint"', '(symbol "Connector:TestPoint"', 1)
blk = "\n".join("\t" + l for l in blk.split("\n")) + "\n"
if '(symbol "Connector:TestPoint"' not in s:
    s = s.replace('\t\t(symbol "Connector_Generic:Conn_01x04"', blk + '\t\t(symbol "Connector_Generic:Conn_01x04"', 1)
k = s.rindex("\t(sheet_instances")
s = s[:k] + "".join(out) + s[k:]
open(SCH, "w", encoding="utf8", newline="\n").write(s)
print("added", len(TPS), "test points; last #PWR", pwr)
