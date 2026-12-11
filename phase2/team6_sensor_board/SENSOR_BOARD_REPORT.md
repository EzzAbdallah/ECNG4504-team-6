# Team 6 sensor board – Member 3 delivery + merge fixes

Five-channel IR line-sensor board by **Abdel Rahman El Helw (Member 3)**. Merge fixes by Ezz (Member 4).
It is rebuilt by script from `reference/other_members/Member_3_AbdelRahman/`:
- `tools/merge_m3.py sch`, then `tools/merge_m3.py pcb` (KiCad python);
- `tools/merge_m3_outputs.py` for the outputs.

It stays **its own PCB** and connects to the main board's J402 with an 8-wire JST-PH cable.
**Design only: nothing is ordered.**

**Verdict: GOOD after the fixes.**
- ERC: 0 errors, 0 warnings.
- DRC: 0 errors, 0 unconnected, 0 schematic-parity issues. 2 warnings: his fiducial footprints differ from the KiCad 10 library copy.
- As delivered, two errors would have stopped every channel from working (F1, F2).

| Top: every part, including the 10 optics mounted upside down over their holes | Bottom: bare, the floor sees the 10 lenses through Ø2.5 mm holes |
|---|---|
| ![top](renders/team6_sensor_board_top.png) | ![bottom](renders/team6_sensor_board_bottom.png) |

## 1. What Abdel Rahman delivered
- Board: 70.2 × 54.2 mm, 2 layers, 59 parts, all on the top side.
  - Channels: 5 × (IR LED 330 Ω + PT26 phototransistor with a 10 k pull-up).
  - Comparators: LM339 (4 channels) + LM397 (1 channel).
  - Each channel has a 4.7 k / trimmer threshold divider, 1 M hysteresis, a 10 k output pull-up, and a red indicator LED.
- Connector J1: JST S8B-PH-K side entry.
- Files: KiCad 10 project, BOM, placement CSV, Gerbers (MFR.rar). The custom footprint library was not included;
  the footprint was taken out of his board.
- His own check: ERC 0 errors; DRC 0 errors, **5 schematic-parity errors** (RV pin 3). Details in
  `M3_AUDIT_step1.md`.

## 2. Merge fixes (before → after)

| # | Problem | Before | After |
|---|---|---|---|
| F1 | Trimmer had no GND end | RV1 – RV5 = 3314J part on an **0402 2-pad** footprint. Pin 3 (GND) had no pad, so every threshold sat near +5 V and no channel would switch. | `Potentiometer_Bourns_3314J_Vertical` (same part, C36376), 3 pads: pin 1 → 4.7 k, pin 2 (wiper) → comparator +, pin 3 → GND. Placed 5.5 – 17 mm from the old spot (on top, adjustable). Routed: 2 – 21 mm, 0 – 2 vias per net. Old 0402 stubs removed. |
| F2 | Q2 – Q5 reversed | Q1 pin 1 = E, but Q2 – Q5 pin 1 = C, on the same footprint. One group would be fitted backwards. | **Datasheet** Everlight PT26-21C/TR8 (DPT-0000247 Rev 6) p.2 "Package Dimensions": ① Emitter, ② Collector, collector mark at pad ②. All five Q now use `team6_sensor:Q_Photo_NPN_EC` (1 = E, 2 = C). Q2 – Q5 are turned 180°, so the collector pad sits on the existing signal copper. Netlist diff: exactly 8 pin changes (Q2 – Q5, pins 1 and 2). |
| F3 | No mounting holes | none | H1 (108.9, 38.4) and H2 (171.1, 54.9): M3 (3.2 mm) at the two short ends, ≥ 1 mm from copper, clear of the sensor row. **Match to the car's sensor-bar bracket (measure before fabrication).** |
| F4 | Optics looked up, into the board | PT26-21C and IR26-21C are Everlight **reverse packages** (both datasheets p.2, figures in section 2a). On a plain 1206 / PT26 land with no hole, the lens faces the board. | Both stay **on top**, mounted upside down, each lens looking down through a **Ø2.5 mm NPTH** centred under it. New footprints: `team6_sensor:IR26-21C_ReverseMount` and `team6_sensor:PT26-21C_ReverseMount`, with the hole inside the footprint. Same positions and nets: Q pin 1 = E / pin 2 = C. Old copper inside each hole's keep-out was removed (15 track / via pieces), and the 5 LED anode pads were re-joined (1.6 – 2.6 mm on F.Cu, no vias). GND pads connect solidly to the pour. **Single-sided assembly.** |
| F6 | Notes, title block, rules | "220 Ohm", "LM339 + LM393"; title block from 2015; rules 0.152 / 0.152, edge 0.075 | "330 Ohm", "LM339 + LM397". Title "ECNG4504 Team 6 – Sensor Board", rev 1, 2026-12-11, author + merge credits. Rules = Team 6 contract (track / space 0.2, via 0.3 / 0.6, edge 0.3) + the JLC rules from M4. Label "5V" → "+5V" (same net, clears an ERC warning). |
| – | Silk | Q reference labels 0.8 mm | 1.0 / 0.15 mm (JLC minimum). Trimmer labels placed in free spots. |

References stay as delivered. The sensor board is its own PCB, so no 3xx renumbering is needed, and ERC found
no duplicate references.

## 2a. Reverse mount: the datasheet figures used

| PT26-21C/TR8 phototransistor: DPT-0000247 Rev 6, p.2 | IR26-21C/L110/TR8 IR LED: DIR-0000975 Rev 5, p.2 |
|---|---|
| ![PT26](datasheet_figures/PT26-21C_DPT-0000247_Rev6_p2.png) | ![IR26](datasheet_figures/IR26-21C_DIR-0000975_Rev5_p2.png) |

Both drawings show the same "For Reflow Soldering (Propose)" mount:
- the board (PWB) rests on the terminals, and the dome passes through the board;
- the land pattern is a Ø2.5 mm hole with 0.75 × 1.6 mm pads at a 3.25 mm outer span.

How the footprint uses that pattern (side view, part on top, floor below):

```
        terminal      body (upside down)      terminal
        ______________|________________|______________
   ====[pad]=========)    Ø2.5 NPTH     (=========[pad]====   <- board, top copper
                      \      lens      /
                       \_____dome_____/   -> looks at the floor
```

- **Hole.** Ø2.5 mm NPTH, centred, as drawn. It is part of the footprint, so the hole and the part cannot be separated.
- **Pads.** The datasheet's 0.75 mm pads overlap the 2.5 mm hole by 0.375 mm on each side; the drill would cut them.
  Both datasheets say (note 4): "Suggested pad dimension is just for reference only". So each pad:
  - keeps its 1.6 mm height;
  - is cut back to an arc 0.205 mm from the hole edge (JLC hole-to-copper 0.2 mm);
  - is extended outward to ±1.925 mm (0.325 mm past the body end) for a toe fillet.
- **Mask.** The pad mask margin is 0, which keeps a mask web between each pad and the hole.
- **Polarity** (checked on the built board: the silk L-mark is nearest the pad named below on every part):
  - **IR26-21C (D1 – D5):** the package's **cathode mark** is on terminal ② = cathode (DIR-0000975 Rev 5, p.2,
    top and bottom views, "② Cathode"). In our footprint that terminal is **pad 1** (KiCad LED pin 1 = cathode, on GND).
    The silk L-mark sits under pad 1.
  - **PT26-21C (Q1 – Q5):** the package's **collector mark** is on terminal ② = collector (DPT-0000247 Rev 6, p.2,
    "② Collector", "Collector Mark"). In our footprint that terminal is **pad 2** (pad 1 = emitter, on GND).
    The silk L-mark sits under pad 2.

## 2b. Pad check: terminal vs our pad

The terminals come from the body drawings, using the top / bottom views at the PCB end of the part.
- **PT26-21C:** the bottom view dimensions the inner terminal edges at **2.0 mm** apart, so each terminal runs
  |x| = 1.0 – 1.6 mm (0.6 mm long).
- **IR26-21C:** no terminal dimension is given. Scaled from the hatched terminals in the bottom view, each runs
  |x| ≈ 1.07 – 1.6 mm (≈ 0.53 mm).
- Both terminals are the full body width (|y| ≤ 0.8) and end at the body end (|x| = 1.6).

Our pad runs from the hole-clearance arc to |x| = 1.925 (0.325 mm of toe past the body end).
**Overlap** = how far the terminal and the pad overlap along x:

| Part | Terminal (x) | Our pad, inner edge (x) | Overlap, centre line (y = 0) | Overlap, terminal edge (y = ±0.8) | Overlap area |
|---|---|---|---|---|---|
| PT26-21C | 1.00 – 1.60 | 1.455 (y = 0) … 1.209 (y = ±0.8), to 1.925 | **0.15 mm** | 0.39 mm | 0.36 of 0.96 mm² |
| IR26-21C | ≈ 1.07 – 1.60 | same | **0.15 mm** | 0.39 mm | 0.36 of 0.85 mm² |

- **Why outward extension does not help.** The terminal ends at the body end (x = 1.6), so extending the pad outward
  only adds toe-fillet area, not overlap. Overlap can only grow if the hole edge moves inward.
- **With the datasheet's Ø2.5 hole:** at the JLC 0.2 mm hole-to-pad clearance, the centre-line overlap is at most 0.15 mm.
- **Hole options** (same 0.2 mm clearance; the lens dome is Ø1.6 ± 0.1):

| Hole | Centre overlap | Edge overlap | Area (PT26) | Radial room around a 1.7 mm dome |
|---|---|---|---|---|
| Ø2.5 (datasheet, current) | 0.15 | 0.39 | 0.36 mm² | 0.40 mm |
| Ø2.2 | **0.30** | 0.58 | 0.62 mm² | 0.25 mm |
| Ø2.0 | 0.40 | 0.60 | 0.78 mm² | 0.15 mm |

**Decision (Ezz): Ø2.5, as the datasheet draws it.** No geometry change; the pads stay at the 0.2 mm hole clearance.
Reasons:
1. **A small overlap is by design.** Everlight's own Ø2.5 layout allows at most 0.35 mm of centre overlap even at
   zero clearance (terminal end 1.6 − hole radius 1.25).
2. **The joint is still adequate.** The overlap area is 0.36 mm² per terminal (about one full 0402 pad), plus a
   0.325 mm toe fillet past the body end.
3. **Drill tolerance favours the bigger hole.** JLC's NPTH tolerance is ±0.2 mm
   ([JLCPCB capabilities](https://jlcpcb.com/capabilities/Capabilities): "Hole size Tolerance (Non-Plated) ±0.2mm").
   - Ø2.2 could drill at Ø2.0, leaving only 0.15 mm around a 1.7 mm dome.
   - Ø2.5 at its worst case (Ø2.3) still leaves 0.30 mm.
   - At Ø2.7, the pads are still 0.1 mm from the hole edge, so no copper is cut.

## 2c. JLC fixes from the BEFORE preview (2026-12-11)

- **1 kΩ R27 / R30 / R33 / R36 / R39:** C2935237 (Yageo RC0402FR-071KL, Extended, "35 shortfall" on JLC,
  `jlc_screenshots/sensor_board/S3_R27-R39_1k_shortfall_BEFORE.png`) → **C11702** (UNI-ROYAL 0402WGF1001TCE, Basic).
  Only the LCSC / MPN / Manufacturer fields change; same 0402 footprint. ERC 0, DRC 0 / 0 / 0 after the change.
- **CPL rotations:** corrected for JLC on 2026-12-11; checked in JLC preview (before/after screenshots in jlc_screenshots/).
  U1 +270, U2 −90, Q1 – Q5 +180 (JLC's E marker onto pad 1 = emitter), J1 +180, RV1 – RV5 +180 (wiper onto the
  single pad); D1 – D5 unchanged (already correct). Per-part table: `CPL_rotation_corrections.csv`; method in the main
  board's MERGE_REPORT section 7c.
- **CPL centre:** J1 and RV1 – RV5 are placed at the centre of their pads. J1's footprint origin is pin 1, so the
  BEFORE preview drew the housing 7 mm off; the 3314J origin is already the pad centre (shift 0).

## 2d. Final JLC quote (AFTER, 2026-12-11) – design only, NOT ordered

**$92.08** = PCB $21.00 + Economic PCBA $71.08. Qty 5, ENIG, assembly on the top side, **14 parts lines, no shortfall**.
- **Placement:** verified correct in JLC's preview after the CPL fix. The CSVs are written with LF line endings, and
  `CPL_rotation_corrections.csv` is no longer in `jlc_upload/` (JLC had answered "Failed processing the CPL file").
- **Screenshots** (`jlc_screenshots/sensor_board/`): S8_render_top_AFTER, S8b_render_bottom_AFTER_lenses_through_holes,
  S9_placement_2D_top_AFTER, S9b_placement_2D_bottom_AFTER, S10_parts_AFTER_no_shortfall, S11_placement_3D_AFTER,
  S12_quote_FINAL.
- **Main board, for comparison:** $309.26 (MERGE_REPORT section 7c).

## 3. Checks

| Check | Result |
|---|---|
| ERC | **0** violations |
| DRC | **0 errors, 0 unconnected, 0 parity**; 2 warnings (FID1 / FID2 library copy) |
| Copper | tracks 0.2 / 0.25 / 0.4 / 0.6 mm; vias 0.6 / 0.4 (his, 189 left) and 0.6 / 0.3 (new, 18) |
| Board | 70.2 × 54.2 mm, 2 layers, **all 61 footprints on top**; holes: 2 × M3 + 10 × Ø2.5 lens holes |
| BOM / CPL | 14 lines, 57 parts (fiducials and holes are not assembled); CPL **top 57, bottom 0** (single-sided) |
| J1 ↔ main J402 | pin by pin equal (table below) |

**Cable** (8-wire JST-PH 2.0 mm, crimped 1 → 1, both ends PHR-8 housings):

| Pin | Main board J402 | Sensor board J1 | Signal |
|---|---|---|---|
| 1 | +5V | +5V | supply |
| 2 | GND | GND | ground |
| 3 | S_FL → ATmega2560 pin 93 | Out_FL (U1 pin 2) | far left |
| 4 | S_L → pin 94 | Out_L (U1 pin 13) | left |
| 5 | S_C → pin 95 | Out_C (U1 pin 14) | centre |
| 6 | S_R → pin 96 | Out_R (U1 pin 1) | right |
| 7 | S_FR → pin 97 | Out_FR (U2 pin 4) | far right |
| 8 | spare | not connected | – |

The output is LOW = black, HIGH = white, as the submitted firmware expects.

## 4. Outputs (in `team6_sensor_board/`)
- `gerbers/`: 9 layers (both pastes), PTH and NPTH drill with maps.
- `BOM_JLCPCB.csv`, `CPL_JLCPCB.csv`: both sides.
- `renders/`: top, bottom, iso.
- `team6_sensor_board_schematic.pdf`, `team6_sensor_board_layout.pdf`.
- `jlc_upload/` + `HOW_TO_UPLOAD.md`: quote screenshot only, **DO NOT ORDER**.
- Zip: `Team6_Sensor_Board.zip`.

## 5. Known limitations
1. **Fit not measured.** The car sheet has the sensor bar at car x 0 – 15 (about 15 × 90 mm). This board is
   70 × 54 mm. H1 / H2: match to the car's sensor-bar bracket (measure before fabrication).
2. **Pad-to-terminal overlap is 0.15 mm on the centre line** with the Ø2.5 mm hole. This is by design and accepted (section 2b decision).
   JLC places the reverse-mount parts as normal SMT parts (the reel puts the lens toward the board).
3. **13 of 14 LCSC lines are JLC Extended** (only the KT-0603R LED is Basic), so each carries a loading fee.
   Ezz decided to keep his part choices; the Basic equivalents are only a note for him (section 6).
4. **Trimmer routes are 2 – 21 mm long.** They carry DC threshold voltages, with no speed concern.
5. **No 3D models for the reverse-mount footprints.** In the renders, D1 – D5 and Q1 – Q5 show as pads around a hole.
6. **Not tested.** Design only. The IR LED current (330 Ω at 5 V, about 11 mA) and the thresholds are as he
   designed them.

## 6. Notes for Abdel Rahman (please update your own files)
1. **Trimmer footprint.** RV1 – RV5 need a 3-pad 3314J footprint (`Potentiometer_SMD:Potentiometer_Bourns_3314J_Vertical`).
   The 0402 footprint dropped pin 3 (GND), which is the "No pad found for pin 3" parity error.
2. **Phototransistor pins.** PT26 pin 1 = Emitter, pin 2 = Collector (datasheet p.2). Use one symbol for all
   five; Q2 – Q5 had C/E swapped.
3. **Reverse packages.** PT26-21C and IR26-21C are reverse-mount parts: put them on the top side with a Ø2.5 mm hole
   under the lens (datasheet p.2, "For Reflow Soldering"). On the bottom without a hole, the lens faces into the board.
4. **Mounting holes.** Add M3 holes that match the bracket. Decide which side faces the floor before routing.
5. **Small fixes.**
   - Schematic notes: say 330 Ω and LM397.
   - Fill in the title block.
   - Board rules should be the contract's 0.2 / 0.2 / edge 0.3 (yours were 0.152 / 0.075).
   - Ship the custom footprint library with the project.
6. **Optional cost saving (note only; the merged board keeps your parts).** 13 of your 14 lines are JLC Extended.
   Common JLC Basic equivalents (not re-checked on the JLC pages):

   | Your part | Basic equivalent |
   |---|---|
   | 100 nF 0402 C392963 | C1525 |
   | 1 µF 0402 C7500381 | C52923 |
   | 330 Ω 0402 C105875 | C25104 (UNI-ROYAL 0402WGF) |
   | 10 kΩ 0402 C2074114 | C25744 |
   | 4.7 kΩ 0402 C105871 | C25900 |
   | 1 MΩ 0402 C138033 | C26083 |
   | 1 kΩ 0402 C2935237 | C11702 (applied on 2026-12-11, see 2c) |
