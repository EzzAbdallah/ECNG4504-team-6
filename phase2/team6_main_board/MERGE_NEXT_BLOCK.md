# Adding a later block (sensor board, or any late delivery)

> **Status: the sensor board (Member 3, Abdel Rahman El Helw) is DONE.** It was added as case A.
> - Project: `team6_sensor_board/`, rebuilt by `tools/merge_m3.py`.
> - Report: `SENSOR_BOARD_REPORT.md`.
> - J1 ↔ J402 checked pin by pin.
>
> The steps below stay as the recipe for any later block.

The main board is built by script, so a late block is added by changing data and re-running the pipeline.
Nothing on the board is edited by hand.

**Two cases:**

```
 A) its own PCB (sensor board)                 B) a block that goes ON the main board
 team6_sensor_board/  (separate project)        team6_main_board/ gets one more sheet
        │ cable, 8-pin JST-PH                          │ merge_sch.py BLOCKS + merge_layout.json
        ▼                                              ▼
 J402 on the main board (M4)                    tools/merge_all.sh rebuilds the whole board
```

## A. Sensor board = its own project (expected case)

A KiCad project holds one PCB, so the sensor board lives in `team6_sensor_board/` in this repo.

**Its cable connector must match J402** (JST-PH, 2.0 mm pitch, pin 1 = square pad):

| Pin | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| Net | +5V | GND | S_FL | S_L | S_C | S_R | S_FR | spare |

- Sensor output: **LOW = black line** (what the submitted firmware expects; the FSM is frozen).
- Nets on the main board: S_FL → U201.93, S_L → .94, S_C → .95, S_R → .96, S_FR → .97 (ATmega2560).
- Wire direction: a crimped PH cable is pin-to-pin (1→1). If the sensor board uses a mirrored header, check
  that its pin 1 still carries +5V.

**Steps**
1. Copy the delivery into `reference/other_members/<name>/` (read-only from then on).
2. Audit it like Step 1 (`tools/audit_blocks.py` / `tools/audit_boards.py`). Check:
   - ERC 0 errors, and DRC 0 errors with the JLC rules (track/space ≥ 0.2 mm, via 0.3 / 0.6 mm);
   - every part has LCSC, MPN and Manufacturer, is in stock, and is SMD (THT only for the cable connector);
   - references in a free range (5xx), no modules.
3. Check the J402 pinout above, net by net, against its connector. Any difference is a STOP: ask Ezz.
4. Run its own ERC and DRC (kicad-cli `sch erc`, `pcb drc --schematic-parity`).
5. Add its BOM:
   - `member4/3_BOM/team6_bom_merge.py "... " "M5 <name>=<its bom.csv>"`;
   - append it as a second board in the report (the main-board BOM stays one file per PCB).
6. Add a section to `MERGE_REPORT.md`:
   - block summary;
   - the J402 pin table with ✓ per pin;
   - its ERC/DRC results;
   - "Notes for members".

## B. A late block that must go ON the main board

1. Copy it to `reference/other_members/<name>/`, then audit it (step 2 above). Its contract nets must use the
   frozen names: BLE_*, S_*, ENC_*, MOT_*, VBAT_SENSE, +5V, +3V3, GND.
2. `tools/merge_sch.py`:
   - add one entry to `BLOCKS`: key, sheet name, file, source dir/stem, connectors to `remove`, `renum` (e.g.
     500), `pwr`, PWR_FLAGs to drop, sheet position;
   - add any part fixes to `PATCH`.
3. `tools/merge_layout.json`: add the block with `src`, `rot`, `kicad_topleft`, `remove`, and `drop_text`.
4. **The board has no free area for a large block today.** Adding one means one of these, and both are a STOP
   (ask Ezz):
   - a bigger board, which changes the fit checks (tyres 2.9 mm, battery 2.9 mm);
   - moving a block.
5. `tools/merge_route.py`: add the new inter-block nets to `ORDER`; add keep-outs for sensitive parts
   (`KEEP_GROUPS`).
6. Run `sh tools/merge_all.sh` from the workspace root. It runs each stage as its own process: schematic → ERC +
   netlist proof → PCB → route → cleanup → stitching → silk → DRC → outputs. Target: ERC 0 errors; DRC 0 errors,
   0 unconnected, 0 parity.
7. Re-run `tools/merge_checks.py` (fit, charter, L13/L14 rows), update `MERGE_CHECKS.md` and `MERGE_REPORT.md`,
   then commit.

## Rules that stay
- Never edit `reference/` or the M4 project (`member4/`); never change the FSM; never order.
- Ask Ezz before:
  - swapping a part;
  - changing a contract net name or the board size;
  - turning a connector toward another block;
  - touching another member's routing.
- The rebuild re-creates `team6_main_board.kicad_pcb` from scratch. Hand edits in KiCad are lost: put every
  change in a script.
