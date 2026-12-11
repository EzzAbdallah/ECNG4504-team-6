# Member 4 – BLE radio (CC2541 chip-down) + connectors: design report

ECNG4504 Embedded Systems for Wireless Communication · AUC · Fall 2026 · Team 6 · Phase 2 (design only, not fabricated) · Member 4: Ezzeldin Sedky · KiCad 10.0.5 · 10 Dec 2026

> **Verdict: good. The block is complete and consistent.** ERC has 0 errors. DRC (JLCPCB rules) has 0 errors, 0 unconnected and 0 schematic-parity issues. The netlist matches the frozen design, 49/49 nets. The 50 Ω RF feed is now a real 50 Ω line. Known weaknesses are listed in §7. None of them blocks the design, but each would matter on a real board.

## 1. What this block does

The HM-10 module is replaced by its insides, built directly on our board: a TI CC2541 BLE SoC, two crystals, a balun-filter and a PCB antenna. The block also holds the 3.3 V supply, the 5 V ↔ 3.3 V level shifters and the three sensor/encoder connectors. It talks to the Arduino Mega only through the frozen interface-contract nets.

```
 +5V ─► U401 ME6211 ─► +3V3 ──────────────────┐
                                              ▼
 BLE_RX5  (D18 TX1) ─► Q401 ─► P1_7 (37) ┌─────────────┐ RF_P 25 ┌───────┐
 BLE_TX5  (D19 RX1) ◄─ Q402 ◄─ P1_6 (38) │ U402 CC2541 │─────────┤ FL401 │ pin 1, 50 Ω
 BLE_STATE (D7)     ◄─ Q403 ◄─ P1_2 (8)  │ RHA QFN-40  │ RF_N 26 │ balun │════╗ CPWG 1.30 mm
                    (BSS138 + 10k ×2)    └─────────────┘         └───────┘    ║
   Y401 32 MHz → pins 22/23   Y402 32.768 kHz → pins 32/33   C416 ┤ R408 0R ├ C417 (pi pads)
   J401 debug DD 35 / DC 34 / RESET_N 20 (DNP)                                 ║
                                                         AE401 TI AN043 IFA antenna (keep-out)
 J402 JST-PH 8 SMD top : +5V GND S_FL..S_FR    J403/J404 JST-PH 4 SMD top : +5V GND ENC_x_A ENC_x_B
```

Contract nets (global labels, frozen): BLE_RX5, BLE_TX5, BLE_STATE, S_FL, S_L, S_C, S_R, S_FR, ENC_L_A, ENC_L_B, ENC_R_A, ENC_R_B, +5V, +3V3, GND. Reference designators are 4xx.

## 2. Schematic design

### 2.1 Power – U401 ME6211C33M5G-N (LDO, 500 mA)
The CC2541 needs 2.0–3.6 V, and all supply pins must sit at the same voltage (SWRS110D, Absolute Maximum Ratings). Its worst-case current is 20.2 mA (RX, high-gain mode); TX at 0 dBm draws 18.2 mA. LDO loss = (5 − 3.3) V × 21 mA ≈ 36 mW, which is negligible in SOT-23-5. C401/C402 are the 1 µF input/output caps from the ME6211 datasheet.

### 2.2 CC2541 support parts (same as HM-10 / TI CC2541EM)

| Function | Parts | Check |
|---|---|---|
| 32 MHz crystal | Y401 YXC X322532MMB4SI, CL = 10 pF; C412/C413 12 pF | CL = 12·12/24 + C_par (3–4 pF) ≈ 9–10 pF ✓. ESR 40 Ω < 60 Ω max (SWRS110D) ✓ |
| 32.768 kHz crystal | Y402 Epson Q13FC13500004, CL = 12.5 pF; C414/C415 18 pF | 18·18/36 + ≈3.5 pF = 12.5 pF ✓. ESR: Epson FC-135 "R1 80 kΩ Max." ≤ 130 kΩ (SWRS110D) ✓. Required for BLE sleep modes (SWRS110D Fig. 22 note) |
| Decoupling | C403–C410 100 nF 0402, one per AVDD1–6 / DVDD1–2; **C418 10 µF 0603 (C19702)** bulk at the radio +3V3 entry | layout in §4.3. L13 p.100 small cap: 100 pF at AVDD 27/28 has no room (0/1 032 spots). With 0402 ESL ≈ 0.45 nH, 100 pF self-resonates at 0.75 GHz; ≈ 10 pF C0G is the value that resonates at 2.4 GHz – use it on a re-spin |
| DCOUPL | C411 1 µF | "1 µF" (SWRS110D Table 3) ✓ |
| RBIAS | R407 56 kΩ 1 % | "Precision resistor 1 %, 56 kΩ" (Table 3) ✓ |
| Debug | J401 pads: DD = P2_1 (35), DC = P2_2 (34), RESET_N (20) | DNP; for flashing the HM-10 firmware |

Pin use is fixed to the HM-10 firmware: UART TX = P1_6 (38), RX = P1_7 (37), link status = P1_2 (8). There are 16 unused I/O pins, each marked no-connect.

### 2.3 Level shifters – Q401–Q403 BSS138 + R401–R406 10 kΩ
This is the classic bidirectional N-MOSFET shifter. The gate sits at 3.3 V, and Vth is 0.8–1.5 V, so the FET switches fully. The worst-case edge is the 10 kΩ pull-up into roughly 13 pF (Coss) plus about 25 pF (pins and trace): τ ≈ 0.4 µs, so a rise takes about 0.9 µs. A bit lasts 104 µs at the HM-10's 9600 baud and 8.7 µs at 115200, so there is a large margin.

### 2.4 RF chain
- **FL401 Johanson 2450BM15A0002E** (LCSC C114062) is a matched balun plus low-pass filter for CC254x. Pin 4 → RF_P (25), pin 3 → RF_N (26), pin 1 → 50 Ω, pins 2/5/6 → GND. It replaces the HM-10's 9-part discrete balun and needs no DC-block capacitor. *Pending the instructor's OK.*
- **C416 / R408 / C417** form a pi-match: R408 = 0 Ω, both capacitors DNP. On a real board they let the antenna be retuned without a re-spin.
- **AE401** is TI's AN043 (SWRA117D) inverted-F antenna. It is copied as a net-tie footprint and matches TI's `IFA_USB.dxf` within 0.01 mm (footprint_verification.md). **Thickness (item B):** TI's reference board is 4-layer, about 1.0 mm thick (0.25 / 0.5 / 0.25 mm), εr 4.5. Ours is 2-layer, 1.6 mm. The IFA was tuned for TI's stack-up, so on 1.6 mm FR-4 it will resonate somewhat lower, and it is **untuned**. Measuring it and fitting the pi-pads is a bring-up task, out of scope here.

<!-- pagebreak -->

## 3. PCB overview

![PCB top (KiCad 10 3D render)](../1_kicad_ble_radio_connectors/renders/top.png "78%")

| Item | Value |
|---|---|
| Board / stack-up | 56 × 38 mm, 2 layers, 1.6 mm FR-4 (εr 4.5), 1 oz, green mask both sides, **ENIG** (for the 0.5 mm QFN). Physical stack-up filled in KiCad; fab notes on User.Comments |
| Rules (`team6_ble_connectors.kicad_dru` + board setup) | track 0.25 mm (JLC min 0.127), space 0.2, via 0.3/0.6 mm, PTH ring ≥ 0.18, hole-to-hole 0.2/0.45, copper-to-edge 0.5, silk text ≥ 1.0/0.15, silk-to-pad 0.15 |
| Antenna | top-right corner. Copper keep-out on F.Cu + B.Cu: x 135.5–156, y 100–105.7 |
| Bottom layer | GND plane. B.Cu keep-outs under the chip (x 137.6–146.4, y 114.6–123.4) and under the RF chain (x ≥ 146.4) |
| GND vias | 164: grid, antenna fence, CPWG fence (≤ 2 mm pitch), one beside every decoupling cap, 9 under the EP, 2 stitching a pour patch near the test pads |
| Zones | GND both layers; thermal reliefs on through-hole pads only, SMD pads and the EP solid (L14 p.7) |
| Test pads | TP401–TP409, SMD 1.0 mm, not in BOM/CPL: +5V, +3V3, GND ×2, BLE_TX3/RX3/STATE3, BLE_TX5/RX5. None on RF or crystal nets |
| Connectors / holes | J402 B8B-PH-SM4-TB, J403/J404 B4B-PH-SM4-TB, all SMD top entry in one row on the bottom edge. 2 × M2 NPTH H401/H402 |

### 3.1 Fit in the car

![Main board in the car, top view, front up (4_outline/team6_main_board_outline)](../4_outline/team6_main_board_outline.svg "80%")

From docs/car_outline_spec.md (tyre gap measured; lengths from a photo scaled to 220 mm, ±5 mm). Car x = back, y = car right; the drawing is a true top view, front up (KiCad X = 110 + y, Y = 40 + x).

| Check | Result |
|---|---|
| Main board | 143 × 80 mm, x 5–148, y ±40, corner radius 3 |
| Tyres | board half-width 40 vs inner tyre face 43 → 3.0 mm clearance (both tyre zones) |
| Battery | starts at x 151, board ends at 148 → 3.0 mm |
| Blocks | M4 x 7–45 (front-right corner, antenna = board corner), M1 x 49–94, M2 x 98–148 → 4 mm gaps |
| Antenna | AE401 copper 1.59 mm inside the 3 mm corner arc (rule 0.5). Keep-out extended to the board edges, incl. the 2 mm strip in front of the block |
| Connectors | J402–J404 top entry, facing back toward M1, courtyards 4.2 mm from M1. J402 → sensor bar ≈ 21 mm cable run forward |
| Holes | 3 × M3 (9, −28), (144, −36), (144, 36) + optional (50, −36): ≥ 4 mm from the edge, ≥ 8.5 mm from every block. The front-left hole is at y −28 to clear the sensor-bar bolt (≈ y −37.5, 9.5 mm away). The M4 block keeps its 2 × M2 H401/H402 (they would land at (10, −13) / (42, 37)); **they are dropped at the merge** |
| Open | battery width, real plate-hole positions, M2 USB-C side |

## 4. RF and layout review (Step 4, details in `rf_review.md`)

### 4.1 The 50 Ω feed is now a grounded coplanar waveguide (fixed)
The old layout said the 12 mm balun → antenna line was "< λ/10, so width is not critical". **That was wrong.** λg = 122.9 mm / √εeff = 122.9 / √2.57 ≈ 77 mm, so λ/10 ≈ 7.7 mm, and the line is 12.3 mm = 0.16 λg. At that length the impedance matters.

| Line | w / gap | Z0 Simons/Qucs (35 µm) | Z0 KiCad Calculator algorithm, 2.44 GHz |
|---|---|---|---|
| Before | 0.50 / 0.25 mm | 68.4 Ω | 69.5 Ω |
| **After** | **1.30 / 0.25 mm** | **50.0 Ω** | **50.8 Ω** |

`tools/cpwg.py` implements the grounded CPW conformal-mapping formula. It also contains a line-by-line port of KiCad's `coplanar.cpp`, the code behind Calculator Tools → Transmission lines → grounded CPW, used here as the cross-check. The gap equals the GND zone clearance (0.25 mm), so the pour gap is equal along the whole line: measured 0.26 mm on both sides at 5 points. The path and parts are unchanged. The line tapers over 0.6 mm into the balun pad, the 0402 pads and the 0.5 mm antenna feed. GND vias run on both sides at ≤ 2 mm pitch.

![RF corner after the CPWG change](../1_kicad_ble_radio_connectors/renders/rf_corner_cpwg.png "48%")

### 4.2 Things checked and fine
- **RF pair:** RF_P/RF_N are 3.87 mm each, 0.30 mm wide, 0.000 mm length mismatch, no vias.
- **Balun:** each FL401 GND pad has a via within 0.96 mm.
- **32 kHz crystal:** no foreign track between Y402's pads.
- **RBIAS / DCOUPL:** R407 and C411 sit 1.9–2.2 mm from their pins.
- **Bottom plane:** no B.Cu track under the chip or the RF chain.

<!-- pagebreak -->

### 4.3 Decoupling moved to the pins (approved, separate commit `4dcc567`)
The distance is copper edge to copper edge, cap +3V3 pad to QFN pin; the target was ≤ 1.5 mm. Every cap now has its own GND via beside its GND pad (0.70–0.85 mm). C402, C407 and C413 also got GND vias.

| Pin | Supply | Cap | Before (mm) | After (mm) |
|---|---|---|---|---|
| 21 | AVDD5 | C407 | 1.86 | **1.47** |
| 24 | AVDD3 | C405 | 2.76 | 2.76 – boxed in |
| 27 / 28 / 29 | AVDD2 / 1 / 4 | C404 / C406 / C403 | 2.62 / 3.56 / 2.94 | **0.60 / 1.44 / 0.60** |
| 31 | AVDD6 | C408 | 2.64 | 2.64 – boxed in |
| 39 | DVDD1 | C409 | 2.47 | **1.46** |
| 10 | DVDD2 | C410 | 1.04 | 1.04 |

![Chip area after the decoupling move](../1_kicad_ble_radio_connectors/renders/chip_area_after.png "46%")

## 5. Verification

| Check | Tool | Result |
|---|---|---|
| ERC | `kicad-cli sch erc` (KiCad 10) | **0 errors.** 21 warnings: 12 "global label appears only once" on contract nets, excluded with "contract net, connects at merge"; 9 isolated-pin-label on S_* / ENC_* (connector-only nets), documented in erc_notes.md |
| DRC + parity | `kicad-cli pcb drc --schematic-parity` + JLC `.kicad_dru` | **0 errors, 0 unconnected, 0 parity.** 2 silk-to-silk warnings excluded with comments (C411 library-silk override; C403/C404 at 0.11 mm) |
| Netlist | `tools/netdiff.py` / `netdiff_tp.py` vs. the frozen design netlist | **49/49 existing nets unchanged**; 38 parts + 9 test pads + C418 that only join existing nets; H401/H402 board-only |
| Lectures L13/L14 + charter | `lecture_compliance.md` (50 rows, every number measured by `scripts/compliance_measure.py`) | PASS 24 · FIXED 11 · N/A 4 · DOCUMENTED 11 · open questions 0 |
| Footprints | datasheets (footprint_verification.md) | U402 → TI RHA land pattern (EP 4.5 mm, 9 paste windows). FL401 pads → Johanson 0.35 × 1.0 mm. Others match |
| Impedance | `tools/cpwg.py` (2 methods), `tools/cpwg_mask.py` | 50.0 / 50.8 Ω bare; ≈ 48.9 Ω with 30 µm mask (kept, RL ≈ 30 dB, L14 p.13) |

## 6. Manufacturing outputs (prepared, nothing uploaded)
- `gerbers/`: F/B Cu, Mask, Paste, Silkscreen, Edge.Cuts (Protel names, mask subtracted from silk). The drill file is Excellon, mm, with a drill map.
- `CPL_JLCPCB_rotations-not-confirmed.csv`: fitted parts (35). Rotation = KiCad + package-family correction (SOT-23 / SOT-23-5 +180°, QFN +270°, passives 0°). Every row carries the label **"rotations not confirmed in JLC's viewer"**. JST, the 3225 crystal and FL401 are low-confidence.
- BOM (`3_BOM`): exported from the schematic, with MPN, manufacturer and LCSC on every fitted part. LCSC pages confirm each part number; stock figures could not be read (loaded by script). Team merge: 99 parts (96 fitted, 3 DNP), 45 JLC lines, 45 unique LCSC numbers.
- 3D renders in `renders/`. Models point to `${KICAD10_3DMODEL_DIR}` (.step). Stand-ins: FL401 (0805 body) and the JST SM4 connectors (VRML boxes in `footprints/3d/`, KiCad 10 ships no SM4 model).

<!-- pagebreak -->

## 7. Known weaknesses (documented, not fixed)

| # | Weakness | Why it stays | Effect / what a real build would do |
|---|---|---|---|
| W1 | **Y401 32 MHz crystal far from the chip:** 6.1 / 7.0 mm centre to centre from pins 23 / 22. Traces 9.7 mm (XOSC_Q2) and 11.5 mm (XOSC_Q1); TI places it right at the pins | Pins 22/23 sit between AVDD5 and AVDD3/RF_P/RF_N. Moving the crystal closer would crowd the frozen RF corner (Ezz's decision) | ≈ 0.1 pF/mm adds ~1 pF per side to CL, so C412/C413 may need 10 pF. Check the frequency at bring-up; slightly more noise pick-up |
| W2 | C405 (AVDD3, pin 24) 2.76 mm from its pin | Pin 24 sits between RF_P and the Y401 XOSC_Q2 trace, both frozen; the first free 0402 spot is ≥ 1.9 mm away | Slightly more supply noise on AVDD3 |
| W3 | C408 (AVDD6, pin 31) 2.64 mm from its pin | Pin 31's corridor lies between X32K_Q1 (frozen) and RBIAS/R407. A cap fits there, but then the +3V3 feed has no way out (0.38 mm gap, a track needs 0.65 mm) | Move R407 on a re-spin |
| W4 | B.Cu runs: **+3V3 34.1 mm** (J401 → via at C409, branch to the C406/C408 feed) and **CC_RESET_N 27.9 mm** (J401.4 → via at (140.1, 124.3)) cut slots in the GND plane | J401 debug pads sit far from the chip | Slots lie under BLE_RX3/TX3, CC_DD/DC, X32K_Q1/Q2 (+3V3 run) and BLE_STATE3, +3V3 (RESET_N run), outside the chip/RF keep-outs. Move J401 next to the chip |
| W5 | Antenna untuned; board is 1.6 mm, TI's AN043 reference is about 1.0 mm | Design only; no VNA | Resonance shifts down; retune with the C416/R408/C417 pads |
| W6 | GND pour 3.4 mm from the IFA open end (TI: board edge) | Changing it means changing the keep-out, which is frozen | Small detuning; extend the keep-out on a re-spin |
| W7 | 9 EP vias sit under paste | – | Fab note: tent or plug them (JLC via-in-pad option) |
| W8 | FL401 is pending the instructor's OK | Contract decision | – |
| W9 | Block holes 2 × M2 (H401/H402) are not the main-board holes | The main board uses 3 × M3 from the car outline (§3.1); plate-hole positions are not measured yet | H401/H402 stay on the M4 block and are dropped at the merge (Ezz); match the M3 holes to the plate |
| W10 | C416/C417 (DNP) keep their paste openings; U402 courtyard touches 4 decaps (rework room 0 mm, target 0.5) | KiCad 10 has no "no paste on DNP" option; decaps at the pins win (L13 p.100) | Pads only get tinned; rework with hot air |
| W11 | 9 corners ≤ 90° stay on frozen crystal/RF_50 traces (17 others chamfered) | Frozen nets | Negligible at 32 MHz; RF_50 corner is at the π pad |

## 8. Decisions (one line each)
- 50 Ω feed: grounded CPWG, 1.30 mm wide, 0.25 mm gap, GND vias both sides ≤ 2 mm (Ezz, Step 4).
- Decoupling: moved to ≤ 1.5 mm where no frozen item blocks it; C405/C408 stay and are documented (Ezz).
- Y401 is not moved and is documented as weakness W1 (Ezz).
- ERC: only the contract-net single-label warnings are excluded; library-symbol mismatches were fixed from the KiCad 10 library (Ezz).
- CPL: rotations derived offline, labelled "rotations not confirmed in JLC's viewer", nothing uploaded (Ezz).
- Silk-to-silk DRC warnings are excluded with comments; JLC's rule is pad-to-silk only.
- FSM document (2_FSM_diagram): unchanged, still describes only explore_solve_any_v2.
- Lecture pre-approved fixes done: test pads, THT-only thermal reliefs, 45° corners on non-frozen nets, stack-up + ENIG + fab notes, pin-1 marks; 2 × M2 holes added (free radius 4.9–5.7 mm).
- Q1: J402 → JST B8B-PH-SM4-TB (C495548, top entry: a side-entry plug would point into M1 in the car layout; stock > 0 is enough); J403/J404 → B4B-PH-SM4-TB (C160354); tabs unconnected (Ezz).
- Q2: C418 10 µF C19702 at the +3V3 entry; 100 pF documented, no room without touching frozen items (Ezz).
- Q3: soldermask kept over the CPWG; 50.4 → ≈ 48.9 Ω, RL ≈ 30 dB (Ezz).
