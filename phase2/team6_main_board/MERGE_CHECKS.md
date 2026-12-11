# Team 6 main board – Step 4 checks (merge)

Board: `team6_main_board.kicad_pcb`, 143 × 80 mm, 2 layers. Numbers come from `tools/merge_checks.py`
(`build/merge_checks.txt`) and KiCad 10.0.5 DRC (`build/merge_drc.json`), run after `tools/merge_polish.py`.

**Verdict: GOOD.** Fit, charter and electrical checks pass. What is left is documented (known limitations) or
needs a hand check by Ezz on the LCSC website (stock numbers cannot be read by script).

## 1. ERC / DRC

| Check | Result |
|---|---|
| ERC (root + 3 sheets) | 0 errors, 5 warnings `lib_symbol_issues` (M2 symbols have no library: Gehad's own symbols, kept) |
| Netlist proof (`merge_netcheck.py`) | PASS: every contract net joins the same pins as the member blocks |
| DRC errors | **0** |
| DRC unconnected | **0** |
| Schematic parity | **0** |
| DRC warnings | 57: lib_footprint_mismatch 34, silk_overlap 11, silk_over_copper 6, text_height 5, silk_edge_clearance 1 |

The warnings are cosmetic, and every one comes from M1 / M2 footprints as delivered:
- **lib_footprint_mismatch 34.** Their 0603 / crystal / USB footprints differ from the KiCad 10 library copies. The copper is the same.
- **silk_overlap 11, text_height 5.** These come from M1 and M2 reference labels and footprint silk lines (e.g. R204 / J202, C209 / C210).
- **silk_over_copper 6.** Silk lines cross J201's USB pads (Gehad's footprint) and the R205 / D204 reference labels.
- **silk_edge_clearance 1.** Silk on the board-edge segment at J201's mouth.

## 2. Fit in the car (car mm: x → back, y → right)

| Check | Result |
|---|---|
| Board | x 5.0 – 148.1, y −40.0 – 40.1 (143 × 80) |
| Tyres (inner face abs(y) = 43) | clearance **2.9 mm** – PASS |
| Battery (starts x = 151) | gap **2.9 mm** – PASS |
| Sensor-bar bolt (7.5, −37.5) | no part within 6 mm – PASS |
| Antenna corner (front-right) | AE401 at x 7.4 – 13.8, y 22.7 – 38.3; 2.4 mm to the front edge, 1.8 mm to the right edge; keep-out on both layers, no foreign track or via inside – PASS |
| USB-C zone (x 100 – 130, at a side edge) | J201 centre (121.1, 36.8), mouth at the right edge (courtyard 1.0 mm past the edge on purpose, so a plug fits) – PASS |
| M3 holes | H1 (9, −28), H2 (144, −36), H3 (144, 36), H4 (50, −36); each 4.0 mm from the nearest edge |
| XT30 J101 | vertical, at car (68.8, −13.3); the cable leaves upward and runs back to the battery (x ≥ 151), away from the antenna corner (front-right) |

## 3. Charter

**All parts SMD except the listed exceptions.** These parts have plated through-holes:

| Ref | Part | Why it is THT | Charter |
|---|---|---|---|
| J101 | XT30UPB-M (C428721) | battery current 3 – 5 A, cable pull | exception (XT30), swapped from M1's PW to vertical UPB-M – merge change approved by Ezz |
| J102 – J105 | JST XH B2B-XH-A (C20079) | motor cables | exception (XH × 4) |
| J202 | ICSP 2×3 header (C55213914) | ISP programming | exception (ICSP) |
| J401 | CC debug pads 1×5 | debug only | exception, **DNP** |
| J201 | USB4105-GF-A-060 (C3025063) | the 4 shell pegs are plated holes; all 16 signal pads are SMD | SMD part with mechanical THT shell – note it |
| U402 | CC2541 | the 9 "PTH pads" are the thermal vias of the QFN exposed pad | SMD – not a THT part |

The sensor and encoder connectors are SMD: J402 = B8B-PH-SM4-TB (C495548), J403 / J404 = B4B-PH-SM4-TB
(C160354).

**Every part has an LCSC number.** There are 45 unique LCSC numbers covering 96 placed parts (DNP excluded: C416,
C417, J401). No part lacks one. J201 and R201 – R207 got their fields in the merge (`merge_sch.py`, documented).

**Stock.** jlcpcb.com part pages do not show a stock number to a script, and the site rate-limited 17 of the
45 requests. MPN and manufacturer were confirmed for 28 parts: C113671, C13738, C141517, C1547, C15849, C15850,
C160354, C17168, C176672, C19702, C2071056, C21190, C22460, C2286, C23186, C25796, C25803, C25804, C2733655,
C3025063, C4216, C428721, C45783, C5261088, C52923, C55213914, C64885, C81598. The JLC upload in Step 5 shows
stock for every BOM line at once. **Ezz checks it there by hand** (CH2).

**Within JLC capabilities.** DRC passes with the JLC rules. Outside M2: track/space 0.2/0.2, via 0.3/0.6.
Inside M2: the 0.10/0.10 JLC 2-layer minimum, through the `M2_FINE` rule area.

**No modules.** The CC2541 radio is chip-down (no HM-10). The buck regulator and motor drivers are bare ICs.

## 4. L13 / L14 rows that change with a merge

| Row | Result |
|---|---|
| Segmentation | 3 blocks in a column: M4 (front) → M1 (middle) → M2 (back), with 4 mm channels between them. The radio sits in the far front corner from the motor drivers. |
| Return paths at seams | One GND pour per layer (F 9376 mm², B 9831 mm²; no islands – KiCad removes unconnected pieces). **Added in the merge:** 37 GND stitching vias along the two seams (M4-M1 seam: 19, M1-M2 seam: 18; seams now have 21 and 19 GND vias), plus 3 island vias and 4 next to J201's shield pegs. 268 GND vias in all. |
| Connectors at edges | J201 USB-C 3.2 mm from the edge (mouth at the edge). SW201 reset 4.2 mm. XT30, motor XH and JST PH are inside their blocks (wires plug in from the top; cable lengths are short on a 143 mm board). |
| Test points | TP401 – TP409 (M4) kept. M1 and M2 have none of their own. |
| Mounting | 4 × M3 (3 + the optional 4th at (50, −36)), 4 mm from the edges, clear of tyres and the sensor-bar bolt |
| Silk refs after rotation | M2 is turned 180°. The J201 reference and the "ICSP" label came out upside-down and **were turned upright** (`merge_polish.py`). No visible reference is upside-down now. `merge_silk.py`: board title "ECNG4504 Team 6 - Main Board rev 1" replaces the M4 block text; H1 – H4 labels inside the board (H3 off SW201's label); Y201 label 1.0 mm in a free spot; "ICSP" 1.0 mm right above J202. |
| Fiducials | FID1 (74, 55), FID2 (74, 176), FID3 (146.5, 93): three, not in a line. M1's and M2's own fiducials and holes were removed (merge change table). |
| Thermal reliefs | Pour: solid connection to SMD pads; thermal relief only on THT pads (THT_THERMAL) |

## 5. Known limitations (design only – no change)

1. **+5V has two sources.**
   - M1: AP63205 buck. M2: USB VBUS through the B5819W.
   - With USB only, USB +5V feeds back into the buck output (VOUT). That can lift +VBAT a little through the
     buck's internal path.
   - With the battery on, the buck (5.0 V) and USB (≈ 4.7 V after the Schottky diode) share the load.
   - No change, design only. A real board would add an ideal diode or a load switch on one source.
2. **M2 copper at 0.10 mm.**
   - Gehad's routing is kept. It uses 0.10 mm track / space, the JLC 2-layer minimum, allowed by one area rule
     (`M2_FINE`) inside the M2 block only.
   - The new MOT_L_IN1 escape is also 0.10 mm, **3.37 mm** long on B.Cu, inside M2_FINE only. The old J3 header
     pin left no wider exit. It becomes 0.25 mm outside M2.
   - Everywhere else on the board the minimum is 0.2 / 0.2.
3. **Double-sided assembly.** M2's C202 – C206 (0603 100 nF) are on the bottom side. JLC assembles both sides,
   at an extra cost.
4. **Long side-channel routes.**
   - BLE UART, the encoders, the IR comparator outputs and the motor inputs run 45 – 160 mm, along the left and
     right channels beside the GND pour.
   - They are slow signals: UART 9600 baud, encoder pulses below 1 kHz, comparator levels, Arduino PWM about 0.5 – 1 kHz.
   - Accepted by Ezz.
5. **M2 GND via (130.04, 161.16) removed.** After the merge, signal copper boxed it in and no pour reached it.
   Removing it did not change the unconnected count (0).
6. **M1 / M2 footprints differ from the KiCad 10 library** (34 warnings). They were left as delivered.
7. **Antenna untuned.** M4's PCB antenna (TI AN043) is design only.

## 6. Decisions (one line each)
- J201 stays the GCT USB4105-GF-A-060, C3025063 – no swap.
- The XT30 is the vertical XT30UPB-M, C428721 (pad 1 GND, pad 2 VIN_RAW "+").
- GND stitching at the seams: 37 new vias, new copper only.
- Upside-down M2 silk (J201, ICSP) turned upright; silk labels tidied by `merge_silk.py` – silk only.
- PCB title block: revision 1 (Gerber job file says rev 1).
