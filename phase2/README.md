# ECNG4504 Team 6 – Phase 2: PCB design

KiCad 10 design of the maze robot's electronics as two PCBs, plus the full-system FSM and the BOM.
**Design only: the boards are not fabricated or ordered.**

| Board | Size | ERC | DRC | Assembly |
|---|---|---|---|---|
| Main board (power + motors, MCU, BLE radio + connectors) | 143 × 80 mm, 2 layers | 0 errors | 0 errors / 0 unconnected / 0 parity | JLCPCB SMT, 45 BOM lines / 96 parts |
| Sensor board (5-channel IR line sensor) | 70 × 54 mm, 2 layers | 0 errors | 0 errors / 0 unconnected / 0 parity | JLCPCB SMT, top side only, 14 lines / 57 parts |

The two boards are joined by an 8-wire JST-PH cable, main J402 to sensor J1, wired pin 1 to pin 1.

## JLC quotes (2026-12-11, qty 5, ENIG) – design only, not ordered

The quote page only: "Save to cart" was not pressed. Placement was checked in JLC's preview after the CPL fix (both boards).

- **Main board: $309.26** (PCB $28.30 + Standard PCBA $280.96). Both sides, 44 lines, FL401 "Do not place" (out of stock).
  Screenshot: `docs/jlc_screenshots/main_board/M12_quote_FINAL.png` (AFTER set: M8 – M12).
- **Sensor board: $92.08** (PCB $21.00 + Economic PCBA $71.08). Top side, 14 lines, no shortfall.
  Screenshot: `docs/jlc_screenshots/sensor_board/S12_quote_FINAL.png` (AFTER set: S8 – S12).

## Folders

| Folder / file | What it is |
|---|---|
| `team6_main_board/` | The merged main board (M1 + M2 + M4 blocks). Contents: KiCad project, `gerbers/`, `BOM_JLCPCB.csv`, `CPL_JLCPCB.csv`, `renders/`, schematic and layout PDFs, `jlc_upload/` (quote only), `MERGE_REPORT.md/.pdf` (checks, fit, known weak points, system section) |
| `team6_sensor_board/` | The M3 sensor board with merge fixes. Contents: KiCad project, gerbers, BOM/CPL, renders, PDFs, `jlc_upload/`, `SENSOR_BOARD_REPORT.md/.pdf`, `M3_AUDIT_step1.md/.pdf`, datasheet figures |
| `member4/` | Member 4's block (BLE radio CC2541 + PCB antenna, LDO, level shifters, connectors). Also: the FSM sources, the BOM master and merge script (`3_BOM/`, including `BOM_team_all_boards.csv`), the car outline sheet (`4_outline/`), and the design report |
| `docs/` | `Team6_Full_System_FSM.pdf` (full-system FSM of the submitted firmware), `Team6_Phase2_Contributions.docx`, `jlc_screenshots/` (JLC quote, parts and placement-preview screenshots) |
| `docs/Team6_details.txt` | Team details: team number, names, IDs, emails |
| `Team6_Main_Board.zip`, `Team6_Sensor_Board.zip` | One-file packages of each board folder |

## Team

| Member | Block |
|---|---|
| M1 – Mahmoud | Power + motor drivers |
| M2 – Gehad | MCU (ATmega2560), USB, reset, ICSP |
| M3 – Abdel Rahman El Helw | Sensor board (5-channel IR) |
| M4 – Ezzeldin (Ezz) | BLE radio + connectors, FSM, BOM, main-board merge, sensor-board merge fixes |
