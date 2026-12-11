"""Member 4 PCB layout document -> Member4_PCB_Layout.pdf (+ .md source next to it in build/).
KiCad 10 only + Microsoft Edge (tools/md2pdf.py): no reportlab needed.
Images: renders/*.png (kicad-cli pcb render) and 2D plots (kicad-cli pcb export svg) made here.
Numbers that come from the board are measured here, not typed."""
import math, os, subprocess, sys
from pathlib import Path

PROJ = Path(__file__).resolve().parent.parent           # member4/1_kicad_ble_radio_connectors
WS = PROJ.parent.parent
KCLI = r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe"
KPY = r"C:\Program Files\KiCad\10.0\bin\python.exe"
PCB = PROJ / "team6_ble_connectors.kicad_pcb"
OUT = WS / "build" / "layout_pdf"; OUT.mkdir(parents=True, exist_ok=True)
REND = PROJ / "renders"


def run(*a):
    subprocess.run(a, check=True, capture_output=True)


# ---- 2D plots ----
run(KCLI, "pcb", "export", "svg", "--mode-single", "--page-size-mode", "2", "--exclude-drawing-sheet",
    "-l", "F.Cu,F.Silkscreen,Edge.Cuts", "-o", str(OUT / "top_cu.svg"), str(PCB))
run(KCLI, "pcb", "export", "svg", "--mode-single", "--page-size-mode", "2", "--exclude-drawing-sheet", "-m",
    "-l", "B.Cu,Edge.Cuts", "-o", str(OUT / "bot_cu.svg"), str(PCB))
run(KCLI, "pcb", "export", "svg", "--mode-single", "--page-size-mode", "2", "--exclude-drawing-sheet",
    "--black-and-white", "--sp", "--cdnp", "-l", "F.Fab,F.Courtyard,Edge.Cuts", "-o", str(OUT / "assembly.svg"), str(PCB))

# ---- numbers from the board (KiCad python) ----
meas = subprocess.run([KPY, "-c", r'''
import pcbnew, math
b = pcbnew.LoadBoard(r"%s"); mm = pcbnew.ToMM
T = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK"]
L = lambda n: sum(mm(t.GetLength()) for t in T if t.GetNetname() == n)
vias = [v for v in b.GetTracks() if v.GetClass() == "PCB_VIA"]
u = b.FindFootprintByReference("U402"); f = b.FindFootprintByReference("FL401")
tip = max(mm(p.GetBoundingBox().GetRight()) for p in u.Pads() if p.GetNumber() in ("25", "26"))
fl = min(mm(p.GetBoundingBox().GetLeft()) for p in f.Pads() if p.GetNumber() in ("3", "4"))
bl = lambda n: sum(mm(t.GetLength()) for t in T if t.GetNetname() == n and t.GetLayer() == pcbnew.B_Cu)
print(L("/RF_P"), L("/RF_N"), fl - tip, L("/XOSC_Q1"), L("/XOSC_Q2"), L("/X32K_Q1"), L("/X32K_Q2"),
      sum(1 for v in vias if v.GetNetname() == "GND"), bl("+3V3"), bl("/CC_RESET_N"))
''' % PCB], capture_output=True, text=True).stdout.split()
rfp, rfn, fl_gap, xq1, xq2, kq1, kq2, ngnd, b33, brst = map(float, meas[-10:])

md = f"""# Member 4 PCB layout – BLE radio (CC2541 chip-down) + connectors

ECNG4504 Team 6 · Phase 2 (design only) · KiCad 10 · 56 × 38 mm, 2 layers, 1.6 mm FR-4, 1 oz · JLCPCB standard rules

![Top, 3D render](../../member4/1_kicad_ble_radio_connectors/renders/top.png "92%")

| Item | Value |
|---|---|
| Track / space | 0.25 / 0.20 mm (RF pair 0.30; 50-ohm CPWG 1.30 / gap 0.25) |
| Vias | 0.3 mm drill / 0.6 mm pad; {ngnd:.0f} GND vias (grid, antenna fence, CPWG fence ≤ 2 mm, one per decoupling cap, 9 under the EP) |
| Bottom layer | GND plane; +3V3 ({b33:.1f} mm) and CC_RESET_N ({brst:.1f} mm) runs outside the chip / RF keep-outs |
| Antenna | top-right, copper keep-out on both layers x 135.5–156, y 100–105.7 mm |
| Checks | ERC 0 errors · DRC 0 errors / 0 unconnected / 0 parity (JLC `.kicad_dru`) · netlist 49/49 |

![Top copper + silkscreen (2D)](../../build/layout_pdf/top_cu.svg "92%")

<!-- pagebreak -->

## Bottom side – ground plane

![Bottom, 3D render](../../member4/1_kicad_ble_radio_connectors/renders/bottom.png "80%")

![Bottom copper (2D, mirrored)](../../build/layout_pdf/bot_cu.svg "80%")

The inverted-F antenna works against the ground plane, and the 2.4 GHz return current flows right under the RF traces. B.Cu keep-outs under the chip (x 137.6–146.4, y 114.6–123.4) and under the RF chain (x ≥ 146.4) keep the plane there free of slots. 9 vias (0.3 mm) tie the CC2541 exposed pad to the plane.

Two nets do run on the bottom, outside those areas, and cut slots in the plane:
- **+3V3, {b33:.1f} mm:** J401.1 along y 102.4, a 45° run to the via at C409, and a branch along y 112.3 to the via at the C406/C408 feed. Above it on F.Cu cross BLE_RX3/TX3, CC_DD/DC and the 32 kHz X32K_Q1/Q2.
- **CC_RESET_N, {brst:.1f} mm:** J401.4 down x 125.6, then a 45° run to the via at (140.1, 124.3). Above it cross +3V3, BLE_RX3, BLE_STATE3 and CC_DD/DC.

Both are slow or DC nets. On a real build, move the J401 debug pads next to the chip.

<!-- pagebreak -->

## RF corner and chip area

![RF corner: CPWG feed (3D render)](../../member4/1_kicad_ble_radio_connectors/renders/rf_corner_cpwg.png "62%")

1. **RF pair RF_P / RF_N:** 0.30 mm wide, {rfp:.2f} / {rfn:.2f} mm long, no vias, straight to the balun ({fl_gap:.1f} mm from the pin tips).
2. **FL401 balun-filter:** two RF pins → one 50 Ω port. Its GND pads 2/5/6 have vias within 1 mm.
3. **50 Ω grounded CPW:** 1.30 mm wide, 0.25 mm gap, ≈ 50 Ω, tapered into the 0402 pi-pads C416 / R408 / C417. GND vias on both sides at ≤ 2 mm pitch.
4. **Antenna feed:** AE401 pad 1 (0.5 mm leg) and the short to GND (pad 2). Keep-out: no copper on either layer.
5. **Y401 32 MHz crystal:** traces {xq1:.1f} mm (XOSC_Q1) and {xq2:.1f} mm (XOSC_Q2). That is longer than TI's reference; it is a known weakness, documented in the design report.
6. **Y402 32.768 kHz crystal:** traces {kq1:.1f} / {kq2:.1f} mm, with no foreign track between its pads.

![Chip area: decoupling at the pins](../../member4/1_kicad_ble_radio_connectors/renders/chip_area_after.png "62%")

- **Decoupling:** a 100 nF cap at each AVDD/DVDD pin, each with its own GND via. 6 of 8 caps sit within 1.5 mm (pad edge to pin). C405 (AVDD3) and C408 (AVDD6) are boxed in by frozen RF/crystal traces and R407.
- **RBIAS / DCOUPL:** R407 56 kΩ 1 % at pin 30 and C411 1 µF at pin 40, both about 2 mm from their pins.

<!-- pagebreak -->

## Assembly drawing (F.Fab) and RF rules

![Assembly drawing: F.Fab refs, courtyards, pad outlines; DNP crossed out](../../build/layout_pdf/assembly.svg "100%")

DNP (crossed out): C416/C417 antenna-tuning pads and the J401 debug pads. AE401 is copper, not a part.

| Rule | How this layout meets it |
|---|---|
| Balun right at the RF pins | FL401 {fl_gap:.1f} mm from pins 25/26; the pair is straight and equal length |
| 50-ohm grounded CPW | balun → antenna 12.3 mm = 0.16 λg (λg ≈ 77 mm on FR-4), so Z0 matters: 1.30 mm with a 0.25 mm gap = 50 Ω (KiCad Calculator algorithm: 50.8 Ω), GND vias on both sides |
| No copper near the antenna | keep-out on both layers over the whole antenna and up to the board corner |
| Solid ground reference | no bottom traces under the chip / RF (keep-outs); 9 EP vias + via fences |
| Decoupling at every supply pin | 8 × 100 nF + 1 µF DCOUPL, own GND via each; 6 of 8 within 1.5 mm |
| Crystals | load caps beside the pads; Y402 short; Y401 longer than ideal (known weakness) |
| Antenna tuning option | C416 / C417 unfitted, R408 = 0 Ω; fit values only after a VNA measurement |

**One change from the real HM-10:** the module builds its balun from about 9 discrete 0402 parts. This board uses the Johanson 2450BM15A0002, a single part made for CC254x. It does the same job (balanced-to-50 Ω conversion plus a harmonic low-pass filter) and needs no DC-block capacitor. It is pending the instructor's OK. Everything else is the HM-10 circuit: CC2541, both crystals and their load caps, decoupling, RBIAS, DCOUPL, UART on P1_6/P1_7, link pin P1_2.
"""
src = OUT / "Member4_PCB_Layout.md"
src.write_text(md, encoding="utf8")
subprocess.run([sys.executable, str(WS / "tools" / "md2pdf.py"), str(src), str(PROJ / "Member4_PCB_Layout.pdf")], check=True)
