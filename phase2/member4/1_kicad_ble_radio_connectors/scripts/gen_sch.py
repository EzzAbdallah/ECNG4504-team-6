"""Generate the Member 4 (BLE + connectors) KiCad schematic for ECNG4504 Team 6.

Output: team6_ble_connectors/{team6_ble_connectors.kicad_sch, .kicad_pro,
        team6_m4.kicad_sym, sym-lib-table}
Connections are made with short wire stubs + labels / power symbols, using the
frozen Phase 2 contract net names (global labels) so the sheet merges by name.
"""
import os, re, uuid, json, sys
from pathlib import Path as _P
_SCRIPTS = _P(__file__).resolve().parent
PROJDIR = _SCRIPTS.parent                      # member4/1_kicad_ble_radio_connectors
WS = PROJDIR.parent.parent                      # workspace root
BUILD = WS / "build"; BUILD.mkdir(exist_ok=True)
sys.path.insert(0, str(WS / 'tools'))
from kan import sexp, kid, find

PROJ = "team6_ble_connectors"
OUT = str(PROJDIR)
def _find_symdir():
    env = os.environ.get("KICAD_SYMBOL_DIR")
    cands = [env] if env else []
    cands += [f"C:/Program Files/KiCad/{v}/share/kicad/symbols" for v in ("10.0", "9.0", "8.0", "7.0")]
    cands += ["/usr/share/kicad/symbols", "/Applications/KiCad/KiCad.app/Contents/SharedSupport/symbols"]
    for c in cands:
        if c and os.path.isdir(c):
            return c
    sys.exit("KiCad symbol library folder not found: set KICAD_SYMBOL_DIR")
LIBDIR = _find_symdir()
os.makedirs(OUT, exist_ok=True)
ROOT = str(uuid.uuid4())
U = lambda: str(uuid.uuid4())

def raw_symbol(lib, name):
    """Return the raw text of a top-level symbol from a KiCad .kicad_sym file."""
    txt = open(f"{LIBDIR}/{lib}.kicad_sym", encoding="utf8").read()
    key = f'(symbol "{name}"'
    i = txt.index("\n  " + key) + 3
    depth, j, instr = 0, i, False
    while True:
        c = txt[j]
        if c == '"' and txt[j - 1] != '\\':
            instr = not instr
        elif not instr:
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if depth == 0:
                    return txt[i:j + 1]
        j += 1

# ---------------- custom symbols (team6_m4 library) ----------------
def pin(kind, x, y, ang, name, num, length=2.54, hidden=False):
    return (f'(pin {kind} line (at {x} {y} {ang}) (length {length}){" hide" if hidden else ""}\n'
            f'        (name "{name}" (effects (font (size 1.27 1.27))))\n'
            f'        (number "{num}" (effects (font (size 1.27 1.27)))))')

def custom_symbol(name, ref, value, fp, rect, pins, desc):
    x1, y1, x2, y2 = rect
    body = "\n      ".join(pins)
    return f'''(symbol "{name}" (in_bom yes) (on_board yes)
    (property "Reference" "{ref}" (at 0 {y1 + 2.54} 0) (effects (font (size 1.27 1.27))))
    (property "Value" "{value}" (at 0 {y2 - 2.54} 0) (effects (font (size 1.27 1.27))))
    (property "Footprint" "{fp}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Datasheet" "" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (property "Description" "{desc}" (at 0 0 0) (effects (font (size 1.27 1.27)) hide))
    (symbol "{name.split(':')[-1]}_0_1"
      (rectangle (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.254) (type default)) (fill (type background))))
    (symbol "{name.split(':')[-1]}_1_1"
      {body}))'''

LDO_PINS = [pin("power_in", -7.62, 2.54, 0, "VIN", 1), pin("input", -7.62, -2.54, 0, "CE", 3),
            pin("power_in", 0, -7.62, 90, "GND", 2), pin("power_out", 7.62, 2.54, 180, "VOUT", 5),
            pin("no_connect", 7.62, -2.54, 180, "NC", 4)]
L, R_ = -20.32, 20.32
def _col(x, ang, ys_pins, kind="passive"):
    out = []
    for yv, nm, num, k in ys_pins:
        out.append(pin(k, x, yv, ang, nm, num))
    return out
_left = [("AVDD1", 28, "power_in"), ("AVDD2", 27, "power_in"), ("AVDD3", 24, "power_in"), ("AVDD4", 29, "power_in"),
         ("AVDD5", 21, "power_in"), ("AVDD6", 31, "power_in"), ("DVDD1", 39, "power_in"), ("DVDD2", 10, "power_in"), None,
         ("DCOUPL", 40, "passive"), ("RBIAS", 30, "passive"), ("RESET_N", 20, "input"), None,
         ("XOSC_Q1", 22, "passive"), ("XOSC_Q2", 23, "passive"), ("P2_4/XOSC32K_Q1", 32, "passive"), ("P2_3/XOSC32K_Q2", 33, "passive"), None,
         ("RF_P", 25, "passive"), ("RF_N", 26, "passive")]
_right = [("P0_0", 19), ("P0_1", 18), ("P0_2", 17), ("P0_3", 16), ("P0_4", 15), ("P0_5", 14), ("P0_6", 13), ("P0_7", 12),
          ("P1_0", 11), ("P1_1", 9), ("P1_2", 8), ("P1_3", 7), ("P1_4", 6), ("P1_5", 5), ("P1_6", 38), ("P1_7", 37),
          ("P2_0", 36), ("P2_1/DD", 35), ("P2_2/DC", 34), ("SCL", 2), ("SDA", 3)]
CC_PINS = []
for i, p in enumerate(_left):
    if p: CC_PINS.append(pin(p[2], L, round(27.94 - 2.54 * i, 2), 0, p[0], p[1]))
for i, (nm, num) in enumerate(_right):
    CC_PINS.append(pin("bidirectional", R_, round(27.94 - 2.54 * i, 2), 180, nm, num))
for x, num in [(-2.54, 1), (0, 4), (2.54, 41)]:
    CC_PINS.append(pin("power_in", x, -33.02, 90, "GND" if num != 41 else "EP", num))
BALUN_PINS = [pin("passive", -10.16, 2.54, 0, "BAL+", 4), pin("passive", -10.16, -2.54, 0, "BAL-", 3),
              pin("passive", 10.16, 0, 180, "UNBAL", 1),
              pin("power_in", -2.54, -7.62, 90, "~", 2), pin("power_in", 0, -7.62, 90, "~", 5), pin("power_in", 2.54, -7.62, 90, "~", 6)]
ANT_PINS = [pin("passive", -7.62, 0, 0, "FEED", 1), pin("passive", 0, -5.08, 90, "~", 2)]
CUSTOM = {
    "ME6211C33M5G-N": custom_symbol("ME6211C33M5G-N", "U", "ME6211C33M5G-N", "Package_TO_SOT_SMD:SOT-23-5",
                                    (-5.08, 5.08, 5.08, -5.08), LDO_PINS, "500 mA 3.3 V LDO, SOT-23-5"),
    "CC2541F256RHAR": custom_symbol("CC2541F256RHAR", "U", "CC2541F256RHAR",
                                    "team6_m4:TI_RHA0040H_VQFN-40-1EP_6x6mm_P0.5mm_EP4.5x4.5mm_ThermalVias",
                                    (-17.78, 30.48, 17.78, -30.48), CC_PINS, "TI CC2541 BLE SoC, the chip inside the HM-10, VQFN-40 6x6"),
    "2450BM15A0002": custom_symbol("2450BM15A0002", "FL", "2450BM15A0002", "team6_m4:Johanson_2450BM15A0002_0805-6",
                                   (-7.62, 5.08, 7.62, -5.08), BALUN_PINS, "Johanson 2.45 GHz balun + low-pass filter matched to CC254x"),
    "PCB_Antenna_IFA": custom_symbol("PCB_Antenna_IFA", "AE", "PCB_Antenna_IFA", "RF_Antenna:Texas_SWRA117D_2.4GHz_Left",
                                     (-5.08, 2.54, 5.08, -2.54), ANT_PINS, "2.4 GHz meander inverted-F PCB antenna (TI AN043 / SWRA117D)"),
}
with open(f"{OUT}/team6_m4.kicad_sym", "w") as f:
    f.write("(kicad_symbol_lib (version 20220914) (generator team6_gen)\n  " +
            "\n  ".join(CUSTOM.values()) + "\n)\n")

# ---------------- library symbols used ----------------
LIBS = {"Device:R": ("Device", "R"), "Device:C": ("Device", "C"),
        "Transistor_FET:BSS138": ("Transistor_FET", "BSS138"),
        "Connector_Generic:Conn_01x04": ("Connector_Generic", "Conn_01x04"),
        "Connector_Generic:Conn_01x05": ("Connector_Generic", "Conn_01x05"),
        "Device:Crystal": ("Device", "Crystal"), "Device:Crystal_GND24": ("Device", "Crystal_GND24"),
        "Connector_Generic:Conn_01x08": ("Connector_Generic", "Conn_01x08"),
        "power:+5V": ("power", "+5V"), "power:+3V3": ("power", "+3V3"),
        "power:GND": ("power", "GND"), "power:PWR_FLAG": ("power", "PWR_FLAG")}
lib_text, pins_of = {}, {}
for lid, (lib, name) in LIBS.items():
    t = raw_symbol(lib, name)
    lib_text[lid] = t.replace(f'(symbol "{name}"', f'(symbol "{lid}"', 1)
for name, t in CUSTOM.items():
    lid = f"team6_m4:{name}"
    lib_text[lid] = t.replace(f'(symbol "{name}"', f'(symbol "{lid}"', 1)
for lid, t in lib_text.items():
    tree = sexp(t)
    pins_of[lid] = {kid(p, 'number')[1]: (float(kid(p, 'at')[1]), float(kid(p, 'at')[2]), int(float(kid(p, 'at')[3])))
                    for p in find(tree, 'pin')}

# ---------------- schematic items ----------------
items, pwr_n = [], [0]
def g(v):  # snap to 1.27 mm grid
    return round(round(v / 1.27) * 1.27, 4)

def eff(just=None, hide=False, size=1.27):
    j = f" (justify {just})" if just else ""
    return f"(effects (font (size {size} {size})){j}{' hide' if hide else ''})"

def symbol(lid, ref, value, x, y, fp="", lcsc="", mpn="", mfr="", dnp=False, extra_fields=None, ref_off=(2.54, -1.27), val_off=(2.54, 1.27)):
    x, y = g(x), g(y)
    fields = [("Reference", ref, ref_off, ref.startswith("#")), ("Value", value, val_off, ref.startswith("#") and lid != "power:PWR_FLAG" and False),
              ("Footprint", fp, (0, 0), True), ("Datasheet", "", (0, 0), True)]
    if not ref.startswith("#"):
        fields += [("LCSC", lcsc, (0, 0), True), ("MPN", mpn, (0, 0), True), ("Manufacturer", mfr, (0, 0), True)]
    for k, v in (extra_fields or {}).items():
        fields.append((k, v, (0, 0), True))
    props = "\n    ".join(
        f'(property "{k}" "{v}" (at {g(x + o[0])} {g(y + o[1])} 0) {eff("left" if k in ("Reference", "Value") and not ref.startswith("#") else None, h)})'
        for k, v, o, h in fields)
    pins = " ".join(f'(pin "{n}" (uuid {U()}))' for n in pins_of[lid])
    items.append(f'''(symbol (lib_id "{lid}") (at {x} {y} 0) (unit 1)
    (in_bom yes) (on_board yes) (dnp {"yes" if dnp else "no"}) (uuid {U()})
    {props}
    {pins}
    (instances (project "{PROJ}" (path "/{ROOT}" (reference "{ref}") (unit 1)))))''')
    return {n: (g(x + px), g(y - py), a) for n, (px, py, a) in pins_of[lid].items()}

def wire(p, q):
    items.append(f'(wire (pts (xy {g(p[0])} {g(p[1])}) (xy {g(q[0])} {g(q[1])})) (stroke (width 0) (type default)) (uuid {U()}))')

def junction(p):
    items.append(f'(junction (at {g(p[0])} {g(p[1])}) (diameter 0) (color 0 0 0 0) (uuid {U()}))')

def noconnect(p):
    items.append(f'(no_connect (at {g(p[0])} {g(p[1])}) (uuid {U()}))')

ANG = {"left": 180, "right": 0, "up": 90, "down": 270}
def label(name, p, d, glob=False):
    a = ANG[d]
    just = "right" if d in ("left", "down") else "left"
    if glob:
        items.append(f'''(global_label "{name}" (shape passive) (at {g(p[0])} {g(p[1])} {a}) (fields_autoplaced)
    {eff(just)} (uuid {U()})
    (property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {g(p[0])} {g(p[1])} 0) {eff(None, True)}))''')
    else:
        items.append(f'(label "{name}" (at {g(p[0])} {g(p[1])} {a}) (fields_autoplaced) {eff(just + " bottom")} (uuid {U()}))')

def power(net, p):
    pwr_n[0] += 1
    lid = {"+5V": "power:+5V", "+3V3": "power:+3V3", "GND": "power:GND", "FLAG": "power:PWR_FLAG"}[net]
    val = "PWR_FLAG" if net == "FLAG" else net
    symbol(lid, f"#PWR04{pwr_n[0]:02d}" if net != "FLAG" else f"#FLG04{pwr_n[0]:02d}", val, p[0], p[1],
           ref_off=(0, 3.81), val_off=(0, -3.81) if net != "GND" else (0, 3.81))

def pin_dir(a):
    """direction away from the symbol body for a pin with library angle a"""
    return {0: "left", 180: "right", 90: "down", 270: "up"}[a % 360]

STEP = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}
def tie(pins, num, what, glob=False, stub=5.08):
    """connect a pin: what = net label name, '+5V'/'+3V3'/'GND' or 'NC'"""
    x, y, a = pins[num]
    if what == "NC":
        noconnect((x, y)); return
    d = pin_dir(a)
    dx, dy = STEP[d]
    if what in ("+5V", "+3V3", "GND") and d in ("left", "right") and stub == 5.08:
        stub = 20.32          # keep power symbols clear of the neighbouring pin labels
    end = (x + dx * stub, y + dy * stub)
    wire((x, y), end)
    if what in ("+5V", "+3V3", "GND"):
        power(what, end)
    else:
        label(what, end, d, glob)

def text(s, x, y, size=1.27, bold=False):
    s = s.replace('"', "'")
    items.append(f'(text "{s}" (at {g(x)} {g(y)} 0) (effects (font (size {size} {size}){" bold" if bold else ""}) (justify left bottom)) (uuid {U()}))')

R_FP, C_FP = "Resistor_SMD:R_0603_1608Metric", "Capacitor_SMD:C_0603_1608Metric"
R10K = dict(fp=R_FP, lcsc="C25804", mpn="0603WAF1002T5E", mfr="UNI-ROYAL")
C1U = dict(fp=C_FP, lcsc="C15849", mpn="CL10A105KB8NNNC", mfr="Samsung Electro-Mechanics")
C100N = dict(fp=C_FP, lcsc="C14663", mpn="CC0603KRX7R9BB104", mfr="YAGEO")

def cap(ref, val, x, y, top, part, dnp=False):
    p = symbol("Device:C", ref, val, x, y, dnp=dnp, **part)
    power(top, p["1"]); power("GND", p["2"])

# ======================= TITLE / NOTES =======================
text("ECNG4504 Team 6 - Phase 2 - Member 4 block: BLE link + connectors", 20.32, 17.78, 2.54, True)
text("Interface nets are GLOBAL labels with the frozen contract names (merge by name). Refs 4xx.", 20.32, 22.86, 1.5)
text("+5V comes from Member 1 (buck); PWR_FLAGs below only make this sheet pass ERC on its own.", 20.32, 26.67, 1.5)

# ======================= 1. 3.3 V RAIL =======================
text("1. 3.3 V rail for the BLE side (ME6211, 500 mA LDO)", 20.32, 38.1, 1.8, True)
u = symbol("team6_m4:ME6211C33M5G-N", "U401", "ME6211C33M5G-N", 60.96, 55.88, fp="Package_TO_SOT_SMD:SOT-23-5",
           lcsc="C82942", mpn="ME6211C33M5G-N", mfr="MICRONE(Nanjing Micro One Elec)", ref_off=(-5.08, -7.62), val_off=(-5.08, -10.16))
vin = u["1"]; ce = u["3"]
wire(vin, (vin[0] - 7.62, vin[1])); power("+5V", (vin[0] - 7.62, vin[1]))
wire(ce, (ce[0] - 7.62, ce[1])); wire((ce[0] - 7.62, ce[1]), (vin[0] - 7.62, vin[1]))
power("GND", u["2"])
vo = u["5"]; wire(vo, (vo[0] + 7.62, vo[1])); power("+3V3", (vo[0] + 7.62, vo[1]))
noconnect(u["4"])
cap("C401", "1uF", 35.56, 58.42, "+5V", C1U)
cap("C402", "1uF", 83.82, 58.42, "+3V3", C1U)
text("CE tied to VIN: always on. C401/C402 next to U401 pins.", 35.56, 71.12)
# PWR flags (standalone ERC only)
wire((25.4, 81.28), (33.02, 81.28)); power("+5V", (25.4, 81.28)); power("FLAG", (33.02, 81.28))
wire((45.72, 81.28), (53.34, 81.28)); power("GND", (45.72, 81.28)); power("FLAG", (53.34, 81.28))

# ======================= 2. LEVEL SHIFTERS =======================
text("2. 5 V <-> 3.3 V level shifters (BSS138, bidirectional, 10k pull-ups both sides)", 104.14, 38.1, 1.8, True)
chans = [(116.84, "BLE_RX3", "BLE_RX5", "Q401", "R401", "R402", ("MCU TX1 (D18)", "-> CC2541 RX")),
         (166.37, "BLE_TX3", "BLE_TX5", "Q402", "R403", "R404", ("CC2541 TX ->", "MCU RX1 (D19)")),
         (215.9, "BLE_STATE3", "BLE_STATE", "Q403", "R405", "R406", ("CC2541 link ->", "MCU D7 (PH4)"))]
for x0, lv, hv, q, rl, rh, note in chans:
    text(note[0], x0 - 7.62, 50.8); text(note[1], x0 - 7.62, 54.61)
    qp = symbol("Transistor_FET:BSS138", q, "BSS138", x0 + 10.16, 76.2, fp="Package_TO_SOT_SMD:SOT-23",
                lcsc="C78284", mpn="BSS138", mfr="Jiangsu Changjing Electronics (CJ)", ref_off=(5.08, -1.27), val_off=(5.08, 1.27))
    G = qp["1"]; S = qp["2"]; D = qp["3"]
    wire(G, (G[0] - 5.08, G[1])); power("+3V3", (G[0] - 5.08, G[1]))
    # low-voltage (source) side
    sn = (S[0], 91.44)
    wire(S, sn)
    r = symbol("Device:R", rl, "10k", x0 + 5.08, 87.63, **R10K)
    power("+3V3", r["1"]); wire(r["2"], sn); junction(sn)
    wire(sn, (sn[0], 99.06)); label(lv, (sn[0], 99.06), "down")
    # high-voltage (drain) side
    dn = (D[0], 63.5)
    wire(D, dn)
    r = symbol("Device:R", rh, "10k", x0 + 20.32, 59.69, **R10K)
    power("+5V", r["1"]); wire(dn, r["2"]); junction(dn)
    wire(dn, (dn[0], 53.34)); label(hv, (dn[0], 53.34), "up", glob=True)
text("3.3 V side nets (BLE_xx3) are local to this sheet. 5 V side nets are contract nets to Member 2.", 104.14, 109.22)

# ======================= 3. CC2541 RADIO (HM-10 parts, chip-down) =======================
text("3. BLE radio: CC2541 chip-down = the parts inside an HM-10 module, placed on our board", 243.84, 38.1, 1.8, True)
text("Powered from +3V3 (U401). UART = P1_6 TX / P1_7 RX, link status = P1_2 (same pins as HM-10 firmware).", 243.84, 41.91)
F04C = "Capacitor_SMD:C_0402_1005Metric"; F04R = "Resistor_SMD:R_0402_1005Metric"
C100N4 = dict(fp=F04C, lcsc="C1525", mpn="CL05B104KO5NNNC", mfr="Samsung Electro-Mechanics")
C1U4 = dict(fp=F04C, lcsc="C52923", mpn="CL05A105KA5NQNC", mfr="Samsung Electro-Mechanics")
C12P = dict(fp=F04C, lcsc="C1547", mpn="0402CG120J500NT", mfr="FH (Guangdong Fenghua)")
C18P = dict(fp=F04C, lcsc="C1549", mpn="0402CG180J500NT", mfr="FH (Guangdong Fenghua)")
CDNP = dict(fp=F04C, lcsc="", mpn="", mfr="")

u = symbol("team6_m4:CC2541F256RHAR", "U402", "CC2541F256RHAR", 330.2, 129.54,
           fp="team6_m4:TI_RHA0040H_VQFN-40-1EP_6x6mm_P0.5mm_EP4.5x4.5mm_ThermalVias", lcsc="C22206",
           mpn="CC2541F256RHAR", mfr="Texas Instruments", ref_off=(-5.08, -34.29), val_off=(6.35, 34.29))
# supply pins -> one +3V3 bus
sup = ["28", "27", "24", "29", "21", "31", "39", "10"]
bx = u[sup[0]][0] - 7.62
for n in sup:
    wire(u[n], (bx, u[n][1]))
pts = [(bx, u[sup[0]][1] - 5.08)] + [(bx, u[n][1]) for n in sup]
for p, q in zip(pts, pts[1:]):
    wire(p, q)
power("+3V3", pts[0])
for n in sup[:-1]:
    junction((bx, u[n][1]))
# ground pins (1, 4, exposed pad 41) -> one GND
gy = u["1"][1] + 2.54
for n in ("1", "4", "41"):
    wire(u[n], (u[n][0], gy))
wire((u["1"][0], gy), (u["4"][0], gy)); wire((u["4"][0], gy), (u["41"][0], gy)); junction((u["4"][0], gy))
wire((u["4"][0], gy), (u["4"][0], gy + 2.54)); power("GND", (u["4"][0], gy + 2.54))
for n, w in [("40", "CC_DCOUPL"), ("30", "CC_RBIAS"), ("20", "CC_RESET_N"), ("22", "XOSC_Q1"), ("23", "XOSC_Q2"),
             ("32", "X32K_Q1"), ("33", "X32K_Q2"), ("25", "RF_P"), ("26", "RF_N"),
             ("38", "BLE_TX3"), ("37", "BLE_RX3"), ("8", "BLE_STATE3"), ("35", "CC_DD"), ("34", "CC_DC")]:
    tie(u, n, w)
for n in ("19", "18", "17", "16", "15", "14", "13", "12", "11", "9", "7", "6", "5", "36", "2", "3"):
    tie(u, n, "NC")
text("P1_3 (HM-10 'PIO0' key) and the other I/O are unused -> no-connect.", 243.84, 184.15)

# decoupling: one 100 nF per supply pin, placed at the pin on the PCB
text("Supply decoupling - one 100 nF next to each AVDD1-6 / DVDD1-2 pin:", 243.84, 50.8)
for i, (ref, pinname) in enumerate(zip(["C403", "C404", "C405", "C406", "C407", "C408", "C409", "C410"],
                                        ["AVDD1", "AVDD2", "AVDD3", "AVDD4", "AVDD5", "AVDD6", "DVDD1", "DVDD2"])):
    x = 248.92 + i * 10.16
    cap(ref, "100nF", x, 63.5, "+3V3", C100N4)
    text(pinname, x - 2.54, 73.66, 1.0)
# DCOUPL 1 uF and RBIAS 56k 1 %
c = symbol("Device:C", "C411", "1uF", 248.92, 91.44, **C1U4)
tie(c, "1", "CC_DCOUPL"); power("GND", c["2"])
r = symbol("Device:R", "R407", "56k 1%", 264.16, 91.44, fp=F04R, lcsc="C25796", mpn="0402WGF5602TCE", mfr="UNI-ROYAL")
tie(r, "1", "CC_RBIAS"); power("GND", r["2"])
text("DCOUPL: internal 1.8 V core rail, do not load.", 243.84, 106.68)
text("RBIAS must be 1 % (sets the RF bias).", 243.84, 110.49)

# 32 MHz crystal
def xtal(lid, ref, val, x, y, n1, n2, net1, net2, cref, cval, cpart, part):
    yy = symbol(lid, ref, val, x, y, **part, ref_off=(11.43, -3.81) if lid.endswith("GND24") else (-2.54, -3.81), val_off=(11.43, -1.27) if lid.endswith("GND24") else (-2.54, 3.81))
    for pn, net, cr in [(n1, net1, cref[0]), (n2, net2, cref[1])]:
        px, py, _ = yy[pn]
        nx = px - 5.08 if pn == n1 else px + 5.08
        wire((px, py), (nx, py)); junction((nx, py))
        wire((nx, py), (nx, py - 5.08)); label(net, (nx, py - 5.08), "up")
        cc = symbol("Device:C", cr, cval, nx, py + 7.62, **cpart)
        wire((nx, py), cc["1"]); power("GND", cc["2"])
    return yy
y1 = xtal("Device:Crystal_GND24", "Y401", "32MHz 10pF", 264.16, 124.46, "1", "3", "XOSC_Q1", "XOSC_Q2",
          ("C412", "C413"), "12pF", C12P,
          dict(fp="Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", lcsc="C113671", mpn="X322532MMB4SI", mfr="YXC"))
tie(y1, "2", "GND"); tie(y1, "4", "GND", stub=2.54)
y2 = xtal("Device:Crystal", "Y402", "32.768kHz", 264.16, 154.94, "1", "2", "X32K_Q1", "X32K_Q2",
          ("C414", "C415"), "18pF", C18P,
          dict(fp="Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm", lcsc="C32346", mpn="Q13FC13500004", mfr="Seiko Epson"))
text("32 MHz: CL 10 pF, 12 pF each side (TI ref). 32.768 kHz: CL 12.5 pF, 18 pF each side (sleep clock).", 243.84, 180.34)

# RF: balun-filter -> 0R/pi pads -> PCB antenna
text("RF path: RF_P/RF_N -> FL401 balun-filter (50 ohm out) -> pi-match pads -> PCB antenna", 243.84, 195.58, 1.5, True)
fl = symbol("team6_m4:2450BM15A0002", "FL401", "2450BM15A0002", 264.16, 213.36,
            fp="team6_m4:Johanson_2450BM15A0002_0805-6", lcsc="C114062", mpn="2450BM15A0002E", mfr="Johanson Technology",
            ref_off=(-5.08, -7.62), val_off=(8.89, 6.35))
tie(fl, "4", "RF_P"); tie(fl, "3", "RF_N"); tie(fl, "1", "RF_50")
gy = fl["2"][1] + 2.54
for n in ("2", "5", "6"):
    wire(fl[n], (fl[n][0], gy))
wire((fl["2"][0], gy), (fl["5"][0], gy)); wire((fl["5"][0], gy), (fl["6"][0], gy)); junction((fl["5"][0], gy))
wire((fl["5"][0], gy), (fl["5"][0], gy + 2.54)); power("GND", (fl["5"][0], gy + 2.54))
c = symbol("Device:C", "C416", "DNP", 292.1, 213.36, dnp=True, **CDNP); tie(c, "1", "RF_50"); power("GND", c["2"])
r = symbol("Device:R", "R408", "0R", 307.34, 213.36, fp=F04R, lcsc="C17168", mpn="0402WGF0000TCE", mfr="UNI-ROYAL")
tie(r, "1", "RF_50"); tie(r, "2", "ANT_FEED")
c = symbol("Device:C", "C417", "DNP", 322.58, 213.36, dnp=True, **CDNP); tie(c, "1", "ANT_FEED"); power("GND", c["2"])
ae = symbol("team6_m4:PCB_Antenna_IFA", "AE401", "IFA 2.4GHz (TI AN043)", 360.68, 213.36,
            fp="team6_m4:TI_SWRA117D_IFA_2.4GHz", lcsc="", mpn="PCB trace", mfr="-",
            ref_off=(-5.08, -6.35), val_off=(7.62, 1.27))
tie(ae, "1", "ANT_FEED"); tie(ae, "2", "GND", stub=2.54)
text("FL401 replaces the HM-10's discrete balun (C/L network): same job, one TI-matched part, no DC block needed.", 243.84, 233.68)
text("C416/C417 = DNP pi-match pads, R408 = 0R. Tune only with a VNA. No copper (any layer) under the antenna.", 243.84, 237.49)

# programming pads (TI 2-wire debug)
j = symbol("Connector_Generic:Conn_01x05", "J401", "CC DEBUG (pads)", 381.0, 63.5,
           fp="Connector_PinHeader_2.54mm:PinHeader_1x05_P2.54mm_Vertical", dnp=True, lcsc="", mpn="", mfr="")
for n, w in [("1", "+3V3"), ("2", "CC_DD"), ("3", "CC_DC"), ("4", "CC_RESET_N"), ("5", "GND")]:
    tie(j, n, w)
text("J401: TI debug pads (DD/DC/RESET)", 363.22, 76.2)

# ======================= 5. CONNECTORS =======================
text("5. Off-board connectors (contract pinouts)", 20.32, 104.14, 1.8, True)
js = symbol("Connector_Generic:Conn_01x08", "J402", "SENSOR (JST-PH 8)", 50.8, 124.46,
            fp="Connector_JST:JST_PH_B8B-PH-K_1x08_P2.00mm_Vertical", lcsc="C157974", mpn="B8B-PH-K-S(LF)(SN)", mfr="JST")
for n, w in [("1", "+5V"), ("2", "GND"), ("3", "S_FL"), ("4", "S_L"), ("5", "S_C"), ("6", "S_R"), ("7", "S_FR"), ("8", "NC")]:
    tie(js, n, w, glob=True)
text("To Member 3's sensor board. Outputs LOW = black.", 20.32, 142.24)
for ref, x, side in [("J403", 50.8, "L"), ("J404", 101.6, "R")]:
    jj = symbol("Connector_Generic:Conn_01x04", ref, f"ENC_{side} (JST-PH 4)", x, 160.02,
                fp="Connector_JST:JST_PH_B4B-PH-K_1x04_P2.00mm_Vertical", lcsc="C131334", mpn="B4B-PH-K-S(LF)(SN)", mfr="JST")
    for n, w in [("1", "+5V"), ("2", "GND"), ("3", f"ENC_{side}_A"), ("4", f"ENC_{side}_B")]:
        tie(jj, n, w, glob=True)
text("Optional wheel-encoder headers (no encoders fitted today). A = interrupt pin (D2 / D3).", 20.32, 172.72)

sch = f'''(kicad_sch (version 20230121) (generator eeschema)
  (uuid {ROOT})
  (paper "A3")
  (title_block (title "Member 4 - BLE link + connectors") (date "2026-12-09") (rev "2")
    (company "ECNG4504 Team 6 - AUC") (comment 1 "Phase 2 main board block, refs 4xx - rev 2: CC2541 chip-down radio + PCB antenna") (comment 2 "Designer: Ezzeldin Sedky"))
  (lib_symbols
    {chr(10).join(lib_text.values())}
  )
  {chr(10).join("  " + i for i in items)}
  (sheet_instances (path "/" (page "1")))
)
'''
open(f"{OUT}/{PROJ}.kicad_sch", "w").write(sch)
json.dump({"meta": {"filename": f"{PROJ}.kicad_pro", "version": 1},
           "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
           "sheets": [[ROOT, ""]]}, open(f"{OUT}/{PROJ}.kicad_pro", "w"), indent=2)
open(f"{OUT}/sym-lib-table", "w").write(
    '(sym_lib_table\n  (lib (name "team6_m4")(type "KiCad")(uri "${KIPRJMOD}/team6_m4.kicad_sym")(options "")(descr "Member 4 custom symbols"))\n)\n')
print("written", len(items), "items")
