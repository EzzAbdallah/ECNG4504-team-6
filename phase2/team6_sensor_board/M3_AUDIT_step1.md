# M3 sensor board (Abdel Rahman El Helw) – Step 1 audit (read-only)

Source: `reference/other_members/Member_3_AbdelRahman/`. Copies are in `build/audit/m3/` and the Gerbers in
`build/m3_mfr/MFR/`. KiCad 10.0.5 CLI.

**Verdict: needs changes.** F1 and F2 are confirmed and would make the board fail. F3, F4 and F6 are confirmed.
F5 passes: J1 matches J402 pin by pin.

## 1. Tool results (as delivered)

| Check | Result |
|---|---|
| Board | 70.2 × 54.2 mm, 2 layers, 59 footprints, **all on F.Cu**, no mounting holes; zones +5V and GND on F.Cu only |
| ERC | **0 errors**, 7 warnings: footprint_link_issues 5 (library `Team6_Sensors_Fixed` not delivered), lib_symbol_mismatch 1 (Q1), multiple_net_names 1 (label "5V" on +5V) |
| DRC (+ refill) | **0 errors**, 0 unconnected; 7 warnings (5 lib_footprint_issues, 2 lib_footprint_mismatch); **5 schematic-parity errors**: "No pad found for pin 3 (GND)" on RV1 – RV5 |
| Rules in the file | track 0.152, clearance 0.152, copper-edge 0.075 mm (contract 0.2 / 0.2 / 0.3) |
| Copper used | tracks 0.2 / 0.25 / 0.4 / 0.6 mm; 193 vias 0.6 / 0.4 mm |
| Gerbers (MFR.rar) | F/B Cu, F/B Mask, F Paste, F Silk, Edge, PTH + NPTH drill. The NPTH file is empty (no holes). |

## 2. Findings F1 – F6 with evidence

| # | Verdict | Evidence |
|---|---|---|
| F1 | **CONFIRMED – critical** | Netlist: RV1 pin 1 → Net-(R25-Pad2), pin 2 → Net-(U2-+), pin 3 → **GND**. The footprint `R_0402_1005Metric` has pads 1 and 2 only, and DRC parity reports "No pad found for pin 3 (GND)" × 5. The divider 4k7 → RV has no bottom end, so every threshold sits near +5 V. A 3314J (4.5 × 4.5 mm body) cannot sit on 0402 pads. |
| F2 | **CONFIRMED – critical** | Q1's symbol has pin 1 = E (GND) and pin 2 = C (FL_ref). Q2 – Q5 use `Device:Q_Photo_NPN_CE`, with pin 1 = C and pin 2 = E. On the PCB, Q1 pad 1 = GND and Q2 – Q5 pad 1 = the sensor signal, on the same footprint. **Datasheet:** Everlight PT26-21C/TR8 (DPT-0000247 Rev 6), page 2 "Package Dimensions": "① Emitter, ② Collector", "Collector Mark" at pad ②. So **Q1 is right and Q2 – Q5 are reversed.** His footprint's fab text says "1=E", "2=C", which agrees. |
| F3 | **CONFIRMED – high** | No H / MH footprints; NPTH drill file empty. |
| F4 | **CONFIRMED – medium** | All 59 footprints on F.Cu. The IR LEDs, phototransistors, trimmers and indicator LEDs all sit on one side. |
| F5 | **PASS** | J1 (S8B-PH-K-S, C157915, THT side entry) pins: 1 +5V, 2 GND, 3 /Out_FL, 4 /Out_L, 5 /Out_C, 6 /Out_R, 7 /Out_FR, 8 not connected. This matches J402 (table below). |
| F6 | **CONFIRMED – low** | Schematic text says "220 Ohm current limiting resistor" (R1, R3, R5, R7 and R9 are 330 Ω, RC0402FR-07330RL) and "LM339 + LM393" / "LM339 / LM393" (U2 is an **LM397**, LM397MF/NOPB). The title block has only "mar. 31 mars 2015", with no title or revision. Rules are as in section 1. |

**Datasheet note (affects F4).** The PT26 is a "Reverse Package" part. Everlight's proposed reflow layout puts
the dome **through a Ø2.5 mm hole** in the board, with pads 0.75 × 1.6 mm, 3.25 mm apart. His footprint has the
right pads but no hole, so the part sits dome-up on its own side. That means moving it to B.Cu (F4) makes it
face the floor. A reverse mount, with the part on top and the hole looking down, is another way to do it
(note only).

## 3. Cable J402 (main board) ↔ J1 (sensor board), 8-wire JST-PH 2.0 mm

| Pin | J402 (main) | J1 (sensor) | Match |
|---|---|---|---|
| 1 | +5V | +5V | ✓ |
| 2 | GND | GND | ✓ |
| 3 | S_FL → U201.93 | /Out_FL (U1 pin 2) | ✓ |
| 4 | S_L → U201.94 | /Out_L (U1 pin 13) | ✓ |
| 5 | S_C → U201.95 | /Out_C (U1 pin 14) | ✓ |
| 6 | S_R → U201.96 | /Out_R (U1 pin 1) | ✓ |
| 7 | S_FR → U201.97 | /Out_FR (U2 pin 4) | ✓ |
| 8 | spare | not connected | ✓ |

The output level is LOW = black and HIGH = white (schematic note). That matches the submitted firmware.

## 4. LCSC parts (jlcpcb.com part pages, 11 Dec 2026; stock numbers are not shown to a script)

| LCSC | Part | Use | JLC class |
|---|---|---|---|
| C392963 | TCC0402X7R104K160AT 100 nF 0402 | C1, C2 | Extended |
| C7500381 | CC0402KRX7R6BB105 1 µF 0402 | C3, C4 | Extended |
| C73929 | IR26-21C/L110/TR8 | D1 – D5 IR LED | Extended |
| C2286 | KT-0603R red LED | D6 – D10 | **Basic** |
| C157915 | S8B-PH-K-S(LF)(SN) | J1 | Extended |
| C73930 | PT26-21C/TR8 | Q1 – Q5 | Extended |
| C105875 | RC0402FR-07330RL 330 Ω | R1, R3, R5, R7, R9 | Extended |
| C2074114 | CRG0402F10K 10 kΩ | 10 × | Extended |
| C105871 | RC0402FR-074K7L 4.7 kΩ | R25 … | Extended |
| C138033 | RC0402FR-071ML 1 MΩ | R26 … | Extended |
| C2935237 | RC0402FR-071KL 1 kΩ | R27 … | Extended |
| C36376 | Bourns 3314J-1-103E 10 kΩ trimmer | RV1 – RV5 | Extended |
| C71036 | LM339DT | U1 | Extended |
| C105497 | LM397MF/NOPB | U2 | Extended |

These are notes only; nothing is swapped without asking.
- The passives have common JLC Basic equivalents:
  - 0402: 100 nF C1525, 1 µF C52923 (both used on M4);
  - UNI-ROYAL 0402WGF: 330 Ω C25104, 10 k C25744, 4.7 k C25900, 1 M C26083, 1 k C11702.
- These Basic numbers have not been re-checked on the JLC pages in this audit.
- Extended parts cost a loading fee per line on JLC. That changes cost, not function.

## 5. Other observations
- The Q1 – Q5 footprint has no 3D model, so they show as bare pads in renders.
- **Fit not checked against the car.** The car sheet has the sensor bar at car x 0 – 15 (15 mm deep, about
  90 mm wide). This board is 70 × 54 mm. Mounting and position must match the car's sensor-bar bracket
  (to measure).

Decisions:
- F1: keep the Bourns 3314J (C36376). `Potentiometer_SMD:Potentiometer_Bourns_3314J_Vertical` (5.1 × 6.6 mm
  courtyard) fits on this board.
- F2: PT26 pin 1 = Emitter, pin 2 = Collector (datasheet p.2). All five Q get this mapping; Q2 – Q5 are turned
  180° so the collector pad lands on the existing signal copper.
