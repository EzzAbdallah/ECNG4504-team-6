# Step 4 – RF / layout review (Member 4 BLE block)

Evidence: `scripts/rf_review_measure.py` (measures the board file), `tools/cpwg.py` (impedance),
CC2541 datasheet SWRS110D, TI AN043 / SWRA117D + SWRC062C reference files, Johanson 2450BM15A0002 sheet.
TI's own rule (SWRS110D p.25): *"TI provides a compact reference design that should be followed very closely."*

## Verdict: **good.** The must item is fixed. S1/S3 are fixed for 6 of 8 pins; the 2 that remain are boxed in by frozen items. S2 is a documented weakness.

```
          U402 CC2541                FL401 balun        pi-pads           AE401 IFA
 pin25 RF_P ──0.30 mm 3.87 mm──┐   ┌────────┐  50 Ω   C416  R408  C417    ┌──────────────┐
 pin26 RF_N ──0.30 mm 3.87 mm──┴──>│ 4/3  1 │══ CPWG 1.30 mm, gap 0.25 ══>│ feed  (keep-  │
                                   └────────┘  GND vias both sides       │  out, no Cu) │
                                    2/5/6 GND  12.3 mm = 0.16 λg         └──────────────┘
```

## 1. MUST (fixed – approved by Ezz)

| # | Item | Before | After | Evidence |
|---|------|--------|-------|----------|
| M1 | 50-ohm line FL401.1 → C416/R408/C417 → AE401 | 0.50 mm, gap 0.25: **69.5 Ω** (KiCad algorithm) / 68.4 Ω (Qucs) | **1.30 mm, gap 0.25: 50.8 Ω / 50.0 Ω** | `python tools/cpwg.py` |
| M2 | Wrong claim "< λ/10, width not critical" (layout PDF) | 12.3 mm vs λ/10 = 7.7 mm → false | sentence replaced (line is 0.16 λg, so Z0 matters) | λg = 122.9 mm / √2.57 = 76.7 mm |

CPWG numbers (1.6 mm FR-4, εr 4.5, 1 oz = 35 µm, 2.44 GHz):

| w (mm) | gap s (mm) | Z0 Simons/Qucs + t | Z0 KiCad Calculator algorithm | εeff |
|---|---|---|---|---|
| 0.50 | 0.25 | 68.4 Ω | 69.5 Ω | 2.45 |
| 1.07 | 0.20 | 50.0 Ω | 51.0 Ω | 2.48 |
| **1.30** | **0.25** | **50.0 Ω** | **50.8 Ω** | **2.57** |

*Cross-check:* the right-hand column is a line-for-line port of KiCad's `common/transline_calculations/coplanar.cpp`. That file is the code behind Calculator Tools → Transmission lines → Grounded coplanar waveguide, and the port includes its dispersion term. I could not open the GUI from the CLI. Please confirm by typing w = 1.30, s = 0.25, h = 1.6, t = 0.035, εr = 4.5, f = 2.44 GHz into the Calculator. It should show ≈ 50.8 Ω.

*Gap choice:* the gap is 0.25 mm rather than 0.20 mm. 0.25 mm is the GND zone clearance, so the pour gap stays equal along the whole line without a special zone rule. Measured gap: 0.26 mm on both sides at 5 points, which is 0.25 plus the 0.005 mm probe step.

*Implementation:* the path is the same and no part moved. The new copper is filled F.Cu polygons that carry the net, with the old 0.5 mm tracks kept inside them as the connectivity spine. The line tapers over 0.6 mm into the balun pad, the 0402 pads and the 0.5 mm antenna feed leg. GND stitching vias run on both sides at ≤ 2 mm pitch: 7 vias added and 3 moved out of the gap. B.Cu under the line is solid GND.

## 2. SHOULD – outcome after Ezz's answers

### S1 + S3 – decoupling moved to the pins, GND via at every cap (approved, commit `4dcc567`, revertable alone)
The distance is copper edge to copper edge between the cap's +3V3 pad and the QFN supply pin (`scripts/decap_distance.py`). The target was ≤ 1.5 mm.

| Pin | Supply | Cap | Before (edge / ctr) | After (edge / ctr) | GND via from cap GND pad | Result |
|---|---|---|---|---|---|---|
| 21 | AVDD5 | C407 | 1.86 / 2.27 | **1.47 / 1.87** | 2.46 → **0.73** | OK |
| 24 | AVDD3 | C405 | 2.76 / 3.48 | 2.76 / 3.48 (not moved) | 0.72 | **left: see below** |
| 27 | AVDD2 | C404 | 2.62 / 3.35 | **0.60 / 1.19** | 0.70 | OK |
| 28 | AVDD1 | C406 | 3.56 / 4.29 | **1.44 / 2.15** | 0.70 | OK |
| 29 | AVDD4 | C403 | 2.94 / 3.56 | **0.60 / 1.19** | 0.77 | OK |
| 31 | AVDD6 | C408 | 2.64 / 3.24 | 2.64 / 3.24 (not moved) | 0.72 | **left: see below** |
| 39 | DVDD1 | C409 | 2.47 / 3.14 | **1.46 / 2.19** | 0.85 | OK |
| 10 | DVDD2 | C410 | 1.04 / 1.62 | 1.04 / 1.62 (already OK) | 0.72 | OK |

S3 vias: C402 0603 (GND via now 1.21 mm centre to centre, ~0.5 mm from the pad edge; was 2.69), C407 (0.73 mm), C413 (0.75 mm). None of them touches a Y401 trace.

Not moved, and why:
- **C405 / pin 24 (AVDD3).** Pin 24 sits between RF_P (pin 25) and XOSC_Q2 (pin 23). The only exit is a 0.25 mm track squeezed between those two frozen traces. The first free spot for a 0402 pad is right of the XOSC_Q2 riser at x = 146.75, which is ≥ 1.9 mm from the pin. Getting closer means moving RF_P or a Y401 trace, and both are frozen.
- **C408 / pin 31 (AVDD6).** Pin 31 leaves upward in a 1.45 mm corridor between X32K_Q1 (frozen Y402 trace) and the CC_RBIAS track + R407. A cap there fits, but then pin 31's +3V3 feed has no way out past the cap's GND pad: the gap to R407 is 0.38 mm, and a track needs 0.65 mm. Fixing it would mean moving R407 / RBIAS. That counts as a bigger re-route, so per your rule I did not do it.

Before/after renders: `renders/chip_area_before.png`, `renders/chip_area_after.png`.
Checks after the move: DRC 0 errors / 0 unconnected / 0 parity. There are 2 commented exclusions, both silk-to-silk (C411, and C403/C404 at 0.11 mm). ERC 0 errors. Netlist 49/49 identical.

### S2 – 32 MHz crystal Y401: known weakness, not moved (Ezz's decision)
- Y401 sits 6.1 mm (pin 23) and 7.0 mm (pin 22) from the chip, centre to centre. The routed traces are 9.7 mm (XOSC_Q2) and 11.5 mm (XOSC_Q1). TI's reference places the crystal right at pins 22/23.
- Why it was not moved: pins 22/23 sit between pin 21 (AVDD5) and pins 24–26 (AVDD3, RF_P, RF_N). The space right of them is the RF corner (balun, RF pair) and the frozen keep-outs. A crystal there would crowd the RF path you froze.
- Effect: extra trace capacitance of about 1 pF per side (≈ 0.1 pF/mm) adds to the load. C412/C413 (12 pF) may need 10 pF on a real board, so check the frequency at bring-up. The longer loop also picks up more noise.

### B.Cu runs (left as they are, listed for the record)
B.Cu is otherwise solid GND. These two nets run on it and cut slots in the plane:

| Net | B.Cu length | Route | F.Cu signals that cross above the slot |
|---|---|---|---|
| +3V3 | 34.1 mm (8 segments) | J401.1 (118.0, 103.6) → along y = 102.4 to x = 128.7 → 45° diagonal to via (139.49, 114.06) at C409/DVDD1. Branch along y = 112.31 to via (145.68, 112.31) at C406/C408 feed | BLE_RX3, BLE_TX3, CC_DD, CC_DC, X32K_Q1, X32K_Q2 |
| CC_RESET_N | 27.9 mm (3 segments) | J401.4 (125.62, 103.6) down x = 125.62 to y = 112.0 → 45° diagonal to (137.88, 124.27) → via (140.06, 124.27) | +3V3, BLE_RX3, BLE_STATE3, CC_DD, CC_DC |

Neither run enters the B.Cu keep-outs under the chip (x 137.6–146.4, y 114.6–123.4) or under the RF path (x ≥ 146.4). The worst crossing is +3V3 under the 32 kHz X32K_Q1/Q2 traces: a slow, high-impedance node, but it loses its return plane there. CC_RESET_N is a slow, static line. Acceptable for this design-only board. On a real build, move the J401 debug header next to the chip, or route these on F.Cu.

## 3. FINE (checked, no action)

| # | Item | Measured / evidence |
|---|------|---------------------|
| F1 | RF_P / RF_N pair | both 3.87 mm, 0.30 mm wide, F.Cu, mismatch 0.000 mm, no vias |
| F2 | Balun GND pads 2/5/6 | GND via within 0.85–0.96 mm of each pad (Johanson: GND vias at the balun) |
| F3 | Ground under RF and chip | B.Cu keep-outs BCU_KEEPOUT_RF / _CHIP. The only B.Cu tracks are +3V3 and CC_RESET_N, outside both |
| F4 | Antenna keep-out | F.Cu + B.Cu, x 135.5–156, y 100–105.7: no copper except the antenna (unchanged) |
| F5 | Y402 32 kHz | no foreign track between its pads (Epson: no pattern under the crystal) |
| F6 | RBIAS / DCOUPL | R407 1.92 mm from pin 30 (2.35 mm routed). C411 2.24 mm from pin 40 (2.88 mm routed) |
| F7 | EP thermal vias | 9 × 0.3 mm under the EP. Fab note for a real build: tent or plug them (they sit under paste) |
| F8 | AN043 board thickness (item B) | TI's reference is 4-layer, ~1.0 mm (0.25 / 0.5 / 0.25), εr 4.5. Ours is 2-layer 1.6 mm, so the IFA will resonate a little lower and is **untuned**. The C416 / R408 / C417 pi-pads are there to retune it on a real board |
| F9 | Antenna open end ↔ ground | GND pour 3.4 mm from the IFA open end (the TI layout has board edge there). Changing it would mean changing the frozen keep-out, so it is left as is and documented |

## Verification after Step 4 (CPWG + decoupling)
- DRC (KiCad 10, JLC .kicad_dru, `--schematic-parity`): 0 errors, 0 unconnected, 0 parity. 2 silk-to-silk warnings are excluded with comments.
- ERC: 0 errors. Netlist: 49/49 nets identical (schematic unchanged in Step 4).
- Render of the RF corner: `renders/rf_corner_cpwg.png`.
