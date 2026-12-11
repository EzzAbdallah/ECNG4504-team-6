"""Step 3: bring the routed board in line with the KiCad 10 schematic (= 'Update PCB from Schematic'
for names, fields and attributes only). Footprints, copper and connectivity are not touched.

1. Local nets: KiCad 10 names them with the sheet path ('/ANT_FEED'); the board (made by gen_pcb.py)
   used 'ANT_FEED'. Renamed in the board file by exact '(net "X")' match, only for names whose
   '/X' form exists in the schematic netlist. Global contract nets have no '/' and are not touched.
2. Symbol fields (LCSC, MPN, Manufacturer, ...) copied onto the footprints, hidden on F.Fab.
3. DNP / exclude-from-BOM copied from the schematic.
Usage (KiCad python):  python.exe scripts/step3_sync_parity.py <netlist.net>
"""
import os, re, sys
import pcbnew

HERE = os.path.dirname(os.path.abspath(__file__)); PRJ = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PRJ, "..", "..", "tools"))
from kan import sexp, find, kid

BRD = os.path.join(PRJ, "team6_ble_connectors.kicad_pcb")
NET = sys.argv[1]
SKIP = {"Footprint", "Datasheet", "Description", "Reference", "Value"}

t = sexp(open(NET, encoding="utf8").read())
sch_nets = {kid(n, "name")[1] for n in find(t, "net") if kid(n, "name")}
comps = {}
for c in find(t, "comp"):
    ref = kid(c, "ref")[1]
    fields = {}
    fl = kid(c, "fields")
    for f in (fl[1:] if fl else []):
        name = kid(f, "name")[1]
        val = f[2] if len(f) > 2 and isinstance(f[2], str) else ""
        if name not in SKIP:
            fields[name] = val
    props = {kid(p, "name")[1] for p in c if isinstance(p, list) and p and p[0] == "property"}
    comps[ref] = (fields, "dnp" in props, "exclude_from_bom" in props)

# 1. net renames (text, exact match)
txt = open(BRD, encoding="utf8").read()
board_nets = set(re.findall(r'\(net "([^"]*)"\)', txt))
renames = {n: "/" + n for n in board_nets if not n.startswith("/") and ("/" + n) in sch_nets and n not in sch_nets}
for old, new in sorted(renames.items()):
    txt, k = re.subn(r'\(net "%s"\)' % re.escape(old), '(net "%s")' % new, txt)
    print(f"net {old!r} -> {new!r}: {k} refs")
open(BRD, "w", encoding="utf8", newline="\n").write(txt)

# 2./3. fields + attributes
b = pcbnew.LoadBoard(BRD)
nf = 0
for fp in b.GetFootprints():
    ref = fp.GetReference()
    if ref not in comps:
        print("not in schematic:", ref); continue
    fields, dnp, excl = comps[ref]
    for k, v in fields.items():
        if not fp.HasField(k) or fp.GetFieldText(k) != v:
            fp.SetField(k, v); nf += 1
            f = fp.GetField(k); f.SetVisible(False); f.SetLayer(pcbnew.F_Fab)
    if fp.IsDNP() != dnp:
        fp.SetDNP(dnp); print(f"{ref}: DNP -> {dnp}")
    if fp.IsExcludedFromBOM() != excl:
        fp.SetExcludedFromBOM(excl); print(f"{ref}: exclude_from_bom -> {excl}")
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
b.Save(BRD)
print(f"{len(renames)} nets renamed, {nf} fields written, board saved")
