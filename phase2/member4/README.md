# Member 4 – BLE link + connectors + system documents (Ezzeldin Sedky)

ECNG4504 Team 6 · Phase 2 · 10 Dec 2026. Built against the frozen Phase 2 interface contract.

## 1_kicad_ble_radio_connectors (KiCad 10 project: schematic + PCB)
Rev 2: the HM-10 module is gone. Its insides are built on our board (chip-down), with a PCB antenna. References 4xx.
Design only: the board is not fabricated or ordered.

Schematic (team6_ble_connectors.kicad_sch / _schematic.pdf)
- U401 ME6211C33M5G-N: +5V -> +3V3 LDO (500 mA) for the radio.
- Q401-Q403 BSS138 level shifters (10k pull-ups on both sides):
  - BLE_RX5 (MCU TX1, D18) -> CC2541 RX (P1_7)
  - BLE_TX5 (MCU RX1, D19) <- CC2541 TX (P1_6)
  - BLE_STATE (D7) <- P1_2
- U402 CC2541F256RHAR (the chip inside the HM-10):
  - Y401 32 MHz + C412/C413 12 pF
  - Y402 32.768 kHz + C414/C415 18 pF
  - C403-C410 100 nF at each AVDD1-6 / DVDD1-2 pin
  - C411 1 uF on DCOUPL, R407 56k 1 % on RBIAS
- RF chain: FL401 Johanson 2450BM15A0002 balun-filter -> C416 (DNP) / R408 0R / C417 (DNP) pi pads -> AE401 TI AN043 IFA antenna.
- J401 debug pads (DNP). J402 sensor JST-PH 8 SMD top entry (B8B-PH-SM4-TB, C495548), J403/J404 encoder JST-PH 4 SMD top entry (B4B-PH-SM4-TB, C160354), contract pinouts.
- C418 10 uF (C19702) bulk cap at the radio +3V3 entry.
- Contract nets are global labels: BLE_RX5, BLE_TX5, BLE_STATE, S_*, ENC_*, +5V, +3V3, GND.

Checks (KiCad 10.0.5 CLI)
- ERC: 0 errors (erc_report.txt, erc_notes.md). 12 single-label warnings on contract nets are excluded ("contract net, connects at merge").
- DRC with JLC rules + `--schematic-parity`: 0 errors, 0 unconnected, 0 parity (drc_report.txt). 2 silk-to-silk warnings are excluded with comments.
- Netlist: 49/49 existing nets unchanged vs the frozen design; TP401-TP409 and C418 only join existing nets.
- Lecture compliance (L13, L14, charter): lecture_compliance.md, 50 rows with page, method and measured numbers.
  PASS 24, FIXED 11, N/A 4, DOCUMENTED 11, no open questions.
- Footprints checked against datasheets (footprint_verification.md).
- RF/layout review (rf_review.md): 50-ohm grounded CPWG feed, 1.30 mm wide with a 0.25 mm gap, ~50 ohm. Decoupling caps sit at the pins.

PCB (team6_ble_connectors.kicad_pcb / Member4_PCB_Layout.pdf)
- 56 x 38 mm block, 2 layers, 1.6 mm, 1 oz, JLCPCB standard rules (team6_ble_connectors.kicad_dru).
- Antenna in the top-right corner, with a copper keep-out on both layers.
- Bottom layer is GND, with keep-outs under the chip and the RF chain. GND zones: thermal reliefs on THT pads only (J401; all fitted parts are SMD).
- Test pads TP401-TP409 (SMD 1.0 mm, not in BOM/CPL): +5V, +3V3, GND x2, BLE_TX3/RX3/STATE3, BLE_TX5/RX5.
- 2 x M2 mounting holes H401 (103,103) / H402 (153,135), NPTH 2.2 mm; final positions come with the car outline at the merge.

Fab notes (also on the board, layer User.Comments):
1. 2 layers, FR-4 TG130+, 1.6 mm finished, er 4.5 (CPWG 1.30/0.25 mm = 50 ohm on this stack)
2. Copper 1 oz (35 um) finished, both layers
3. Surface finish ENIG (0.5 mm pitch QFN-40, flat pads)
4. Soldermask green both sides, silkscreen white
5. Vias 0.3 mm drill / 0.6 mm pad, tented; U402 EP vias: tent or epoxy-fill + cap
6. Min track / space 0.25 / 0.20 mm, JLCPCB standard capability, no impedance-control order
7. Assembly: top side only, DNP = C416, C417, J401; CPL rotations not confirmed in JLC's viewer
- gerbers/: Gerbers, drill + map, and CPL_JLCPCB_rotations-not-confirmed.csv. The CPL rotations were derived offline, are not checked in JLC's viewer, and nothing was uploaded.
- renders/: 3D views. Member4_PCB_3D_top.png is the charter's 3D screenshot; also bottom, iso, RF corner, chip area before/after.
- footprints/: every footprint used. team6_m4.pretty holds the custom ones: TI RHA QFN-40, Johanson balun, TI IFA antenna.
- scripts/: every scripted edit, step by step (step2_*, step3_*, step4_*, step4b_*, step5_*). Also:
  - rf_review_measure.py, decap_distance.py: measurements
  - make_cpl.py, make_layout_pdf.py: outputs
  - gen_sch.py / gen_pcb.py: the original generators. Do NOT run `gen_pcb.py place`: it rebuilds the board and loses the routing.

## jlc_upload
For the charter's "screenshot from the manufacturer website": Gerber zip, BOM_JLCPCB_M4.csv, CPL and HOW_TO_UPLOAD.md.
Ezz uploads them to the JLCPCB quote page by hand, takes the screenshot, and does NOT order. Regenerate everything with `sh tools/regen_m4.sh`.

## 2_FSM_diagram
Team6_Full_System_FSM.pdf: overview + BLE protocol table, Level 1 car mission FSM, Level 2 motion FSM
(firmware RobotState), Level 3 PC app FSM. Taken from explore_solve_any_v2 + maze_viewer.py.
Sources: Graphviz .dot (render with `dot -Tpdf file.dot -o file.pdf`).

## 3_BOM
- member4_bom.csv: this block, exported from the KiCad 10 schematic. MPN, manufacturer and LCSC are filled for every fitted part; DNP parts are marked.
- stock_check.md: LCSC check. The part numbers were verified on lcsc.com. Stock figures could not be read, because the site loads them with script.
- team6_bom_merge.py: merges every member's BOM CSV into two files:
  - BOM_master_full.csv
  - BOM_JLCPCB.csv (Comment, Designator, Footprint, LCSC Part #)

  Usage: `python team6_bom_merge.py "M1 Mahmoud=m1_bom.csv" "M2 Gehad=m2_bom.csv" "M4 Ezz=member4_bom.csv"`
- Result for M1 + M2 + M4 (M3 pending): 98 parts, 44 JLCPCB lines (merge_report.txt).
  - Open item for M1: the U102/U103 row in m1_bom.csv has shifted columns. The script recovers it, but M1 should fix the file.

## 4_outline
team6_main_board_outline.kicad_pcb / .pdf / .svg – main board (143 x 80 mm) in the car, top view, front up, with the
M1/M2/M4 blocks, tyres, battery, antenna keep-out and 3 x M3 holes. Made by make_main_board_outline.py from
docs/car_outline_spec.md; fit_checks.txt lists the clearances (tyres 3.0, battery 3.0, block gaps 4 mm).
Car_Outline_Measurement_Sheet.pdf – 12 measurements to take on the car; they become the board outline,
mounting holes and keep-outs.

## 5_design_report
Member4_Design_Report.pdf (9 pages) + .md source. Covers:
- the design and its calculations;
- the RF/CPWG review and the decoupling move;
- verification results, known weaknesses, and decisions.
