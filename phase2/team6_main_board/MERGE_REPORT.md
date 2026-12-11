# Team 6 main board – merge report (ECNG4504 Phase 2)

Blocks: **M1** power + motor drivers (Mahmoud), **M2** ATmega2560 MCU + USB-C (Gehad), **M4** BLE radio +
connectors (Ezz). Merged by script (`tools/merge_sch.py`, `merge_pcb.py`, `merge_route.py`, `merge_finish.py`,
`merge_polish.py`, `merge_silk.py`, `merge_outputs.py`; whole rebuild = `tools/merge_all.sh`). KiCad 10.0.5. **Design only: nothing is ordered.**

**Verdict: GOOD.**
- ERC: 0 errors.
- DRC: 0 errors, 0 unconnected, 0 schematic-parity issues.
- Fits the car, with 2.9 mm to the tyres and 2.9 mm to the battery.
- Every fitted part has an LCSC number.
- Known weak points are listed in section 7.

The full system is two PCBs: this main board, plus the **sensor board** (Member 3) on an 8-wire cable. See
section 10.

![top](renders/team6_main_board_top.png)

## 1. Block diagram (car top view, front up)

```
            FRONT (line-sensor bar under the plate)
 +-----------------------------------------------------+  y -40 ............ y +40
 | H1                 M4  BLE + connectors   [AE401 ]  |  car x 5
 |                    U401 3V3, Q401-3 shift [antenna]  |
 |                    J402 sensors J403/J404 enc U402   |
 |  - - - - - - - - - - seam: 19 GND vias - - - - - -  |  car x 47
 | H4                 M1  power + motors                |
 |   J101 XT30 (vertical)   U101 buck 5V, U102/U103     |
 |   J102-J105 motor XH      TB6612 x2                   |
 |  - - - - - - - - - - seam: 18 GND vias - - - - - -  |  car x 96
 |  left channel     M2  ATmega2560 U201      J201 USB-C|
 |  (signals)        U202 USB-UART, J202 ICSP   SW201   |
 | H2                                              H3   |  car x 148
 +-----------------------------------------------------+
            BACK (battery from car x 151)
 Signals between blocks run down the left and right channels beside the GND pour.
```

## 2. Merge changes per block

| Block | Change | Why |
|---|---|---|
| all | One 143 × 80 mm outline (r = 3); new M3 holes H1 – H4, new fiducials FID1 – FID3; one GND pour per layer | one board |
| M4 | Translated (−6, −53); block holes H401 / H402, block outline, block GND zones and fab notes removed. Copper, parts and routing are unchanged. | block → main board |
| M1 | Rotated −90°, placed at (82.5, 89). H101 – H104 and FID1 – 3 removed. **J106** 2×6 header removed: its nets now go straight to M2. | header was only for the stand-alone board |
| M1 | **J101 XT30PW → XT30UPB-M vertical (C428721)**. Same pads (pad 1 GND, pad 2 VIN_RAW "+"), so no re-route was needed. | approved by Ezz: vertical plug, cable runs back to the battery |
| M2 | Rotated 180°, placed at (100, 138). H1 – H4 and FID1 – 3 removed. **J3 – J6** headers removed: their nets now go to M1 / M4. | as above |
| M2 | Renumbered to 2xx: C1 → C201, R1 → R201, U1 → U201, J1 → J201, J2 → J202, SW1 → SW201 … M1 keeps 1xx, M4 keeps 4xx. | unique references |
| M2 | Fields added: J201 LCSC C3025063; R201/R202 C23186, R203 C25804, R204 – R207 C21190 (UNI-ROYAL, MPN = their value) | charter: every part on LCSC |
| M2 | Silk "J201" and "ICSP" turned upright (they were upside-down after the 180° rotation). Stale silk labels for the removed headers were dropped. Y201 label 1.0 mm in a free spot; "ICSP" right above J202. | readability |
| all | Board title "ECNG4504 Team 6 - Main Board rev 1" replaces the M4 block text "ECNG4504 T6 / M4 BLE rev2"; H1 – H4 labels inside the board edge (H3 off SW201's label); PCB title block revision 1 (`merge_silk.py`) | one board, one revision |
| M1 | U102 / U103 MPN completed: "TB6612FNG(O,C,8,EL)" (M1 delivered it without the closing bracket) | correct MPN |
| M2 | GND via at (130.04, 161.16) removed: signal copper boxed it in and no pour reached it. Unconnected stayed at 0. | dangling via |
| new | 20 nets routed between the blocks (MOT ×6, VBAT_SENSE, +5V, BLE ×3, S ×5, ENC ×4). Track 0.25 mm; +5V 0.8 mm; 85 new vias. | join the blocks |
| new | **MOT_L_IN1 escape: 0.10 mm, 3.37 mm on B.Cu, inside M2 only** (from the old J3 pin, which left no wider exit) | approved by Ezz |
| new | 44 GND stitching vias: 37 along the seams, 4 next to J201's shield pegs (fixes a starved thermal), 3 in pour islands | return paths |

**Rule exceptions** (file `team6_main_board.kicad_dru`):
- Outside M2: track 0.2 mm, space 0.2 mm, via 0.3 / 0.6 mm (custom rules).
- Inside the **M2_FINE** rule area: track and space 0.10 mm, via 0.2 / 0.4 mm. These are JLC's 2-layer minimums, kept for Gehad's routing.
- M1 width floors are kept: VBAT_BRANCH 1.13 mm, MOTOR 0.26 mm, BUCK_SW 0.56 mm.
- The M4 RF rule is kept.
- No new copper enters the antenna keep-out, the RF corner, or the Y401 / Y402 / CC2541 decoupling keep-outs.

## 3. Contract nets → pins (from the merged netlist)

| Net | Pins | Net | Pins |
|---|---|---|---|
| BLE_RX5 | Q401.3, R402.2, TP409, U201.46 | MOT_L_PWM | U103.15/.23, U201.17 |
| BLE_TX5 | Q402.3, R404.2, TP408, U201.45 | MOT_L_IN1 | U103.17/.21, U201.23 |
| BLE_STATE | Q403.3, R406.2, U201.16 | MOT_L_IN2 | U103.16/.22, U201.18 |
| S_FL | J402.3, U201.93 | MOT_R_PWM | U102.15/.23, U201.26, R204.1 (M2 LED) |
| S_L | J402.4, U201.94 | MOT_R_IN1 | U102.17/.21, U201.25 |
| S_C | J402.5, U201.95 | MOT_R_IN2 | U102.16/.22, U201.24 |
| S_R | J402.6, U201.96 | VBAT_SENSE | R104.2, R105.1, C114.1, U201.90 |
| S_FR | J402.7, U201.97 | ENC_L_A / _B | J403.3 / .4, U201.6 / .1 |
| +5V, +3V3, GND | power – all blocks | ENC_R_A / _B | J404.3 / .4, U201.7 / .5 |

`tools/merge_netcheck.py` gives **PASS**: every contract net joins the same pins as in the member blocks.

## 4. ERC / DRC

| Check | Result |
|---|---|
| ERC | **0 errors**, 5 warnings: `lib_symbol_issues`. M2's own symbols are embedded with no library. |
| DRC | **0 errors, 0 unconnected, 0 parity** |
| DRC warnings (57) | lib_footprint_mismatch 34, silk_overlap 11, silk_over_copper 6, text_height 5, silk_edge_clearance 1. All are cosmetic and come from the M1 / M2 footprints as delivered. |

## 5. Fit checks (car mm)

| Check | Result |
|---|---|
| Tyres (inner face abs(y) 43) | 2.9 mm clearance – PASS |
| Battery (x ≥ 151) | 2.9 mm gap – PASS |
| Sensor-bar bolt (7.5, −37.5) | no part within 6 mm – PASS |
| Antenna corner | AE401 2.4 mm from the front edge and 1.8 mm from the right edge; keep-out on both layers is clean – PASS |
| USB-C zone (x 100 – 130, side edge) | J201 at (121.1, 36.8), mouth at the right edge – PASS |
| M3 holes | 4, each 4 mm from an edge |

Full charter and L13/L14 tables: `MERGE_CHECKS.md`.

## 6. Outputs

| File | What |
|---|---|
| `gerbers/` | 9 Gerber layers (JLC/Protel extensions) + `team6_main_board.drl` + drill map |
| `BOM_JLCPCB.csv`, `CPL_JLCPCB.csv` | 45 lines / 96 parts; Comment = value; DNP C416, C417, J401 excluded; both sides |
| `renders/` | top, bottom, iso (3D, for the charter) |
| `team6_main_board_schematic.pdf`, `team6_main_board_layout.pdf` | schematic (root + 3 sheets); layout (F.Cu, B.Cu, silk top / bottom) |
| `jlc_upload/` + `HOW_TO_UPLOAD.md` | quote screenshot only – **DO NOT ORDER** |
| `MERGE_NEXT_BLOCK.md` | how to add the sensor board or a late block |

## 7. Known limitations (design only – no change)

1. **+5V has two sources**: the M1 AP63205 buck and USB VBUS through the M2 B5819W.
   - With USB only, +5V feeds back into the buck output, which can lift +VBAT a little through the buck.
   - A real board would add an ideal diode or a load switch.
2. **M2 copper at 0.10 mm.** This is JLC's 2-layer minimum, with no margin, allowed by the M2_FINE area rule.
   The new MOT_L_IN1 escape is also 0.10 mm, 3.37 mm long. It is 0.25 mm outside M2.
3. **Double-sided assembly**: C202 – C206 (M2 decoupling) are on the bottom.
4. **Long side-channel routes** (45 – 160 mm) for the BLE UART (9600 baud), encoders, IR comparator outputs and
   motor PWM / IN lines. These are slow signals, running beside the GND pour. Accepted by Ezz.
5. **MOT_R_PWM also drives M2's D13 LED** (R204 → D202). This is Gehad's design and the Arduino "L" LED: the LED
   glows with the motor PWM. Harmless.
6. **LCSC stock** could not be read by script. Ezz checks it on the JLC upload page (HOW_TO_UPLOAD step 4).
   **FL401 is out of stock: see 7a.**
7. **CPL rotations** corrected for JLC on 2026-12-11; checked in JLC preview (before/after screenshots in jlc_screenshots/). Per-part table: `CPL_rotation_corrections.csv`; method in section 7c.
   AFTER placement is correct on both boards; final quotes in section 7c (main $309.26, sensor $92.08).
8. **The XT30UPB-M has no 3D model** in the render: only its pads show.
9. **Antenna untuned** (M4, TI AN043 inverted-F): design only.

### 7a. Stock exception FL401

**FL401 = Johanson 2450BM15A0002E (LCSC C114062): stock 0 on 2026-12-11.**
- JLC's BOM step shows "2 shortfall" and LCSC shows Out of Stock (Ezz's JLC screenshot, 2026-12-11).
- The part is **active, not discontinued**. It is the integrated balun TI recommends for the CC254x. It stays in the
  design; nothing in the schematic or PCB changes now.

**Fallback = TI's discrete CC254x balun and match (9 × 0402).**
- **Source.** TI SWRS172A (CC2540T datasheet, same CC254x RF front end), Table 6-1
  "Overview of External Components", p.26.
  - The CC2541 datasheet (SWRS110D p.24) does not list the parts itself: "See reference design, CC2541EM, for
    recommended balun".
  - TI AN107 (SWRA380) confirms that an integrated balun "replaces 9 discrete 0402 components in the recommended
    discrete balun / filter design".
- **Roles.** TI: "The recommended balun shown consists of C262, L261, C252, and L252". The rest completes the match
  and the harmonic low-pass filter.

| TI ref | Role (TI Table 6-1: "Part of the RF matching network") | Value | LCSC 0402 candidate | MPN |
|---|---|---|---|---|
| C251 | match, RF_P side | 18 pF | C126499 | Murata GCM1555C1H180JA16D (C0G, 5 %, 50 V) |
| C261 | match, RF_N side | 18 pF | C126499 | same |
| C252 | balun | 1 pF | C2168674 | Murata GCM1555C1H1R0CA16J (C0G, ±0.25 pF, 50 V) |
| C253 | low-pass filter | 1 pF | C2168674 | same |
| C262 | balun | 1 pF | C2168674 | same |
| L251 | match, RF_P side | 2 nH | C18216 | Murata LQG15HS2N0S02D |
| L261 | balun | 2 nH | C18216 | same |
| L252 | balun | 1 nH | C18222 | Murata LQG15HS1N0S02D |
| L253 | low-pass filter | 3 nH | C19898 | Murata LQG15HS3N0S02D |

**Stock for the fallback parts** (checked on lcsc.com by Ezz/Claude, 2026-12-11):

| LCSC | Part | Stock |
|---|---|---|
| C2168674 | 1 pF | 2,480 |
| C18216 | 2 nH | 89,300 |
| C126499 | 18 pF | 16,950 |
| C19898 | 3 nH | 100,040 (page snapshot Oct 2026) |
| C18222 | 1 nH | 107,700 (page snapshot Nov 2026) |

Second choices if one runs out: 18 pF Murata GRM1555C1H180FA01D (C161534, ±1 %); any C0G 0402 1 pF ±0.25 pF; any
LQG15HS of the same value.

The JLC quote (M7_quote.png) prices 44 component lines; FL401 is excluded as shortfall.
**Final quote (AFTER, 2026-12-11): $309.26**, with FL401 set to **"Do not place"** in JLC's shortfall prompt
(`jlc_screenshots/main_board/M9b_parts_2_AFTER_FL401_shortfall.png`, `M9c_FL401_info_AFTER.png`,
`M9d_FL401_do_not_place_prompt.png`). Full breakdown in section 7c.

**If the fallback is used.**
- **Layout:** copy TI's CC2541EM layout as closely as possible. TI warns that a changed layout needs re-tuning.
- **Footprint:** it replaces FL401's 6-pad footprint with 9 × 0402. That is a schematic + PCB change in the M4 RF
  corner, to be made only on Ezz's decision.

### 7b. JLC part count (45 detected / 46 confirmed)

Our files agree with each other:
- `BOM_JLCPCB.csv` has 45 lines and 96 designators, with no duplicates and 45 distinct LCSC numbers.
- `CPL_JLCPCB.csv` has 96 rows.
- No designator is in one file but not the other.

So the 46th "confirmed" part is added on JLC's side, not by a missing or extra designator in our files. Possible
causes: JLC adding a substitute or extra line for the FL401 shortfall, or a line split while matching. The only
unusual field in our BOM is the quoted TB6612 MPN "TB6612FNG(O,C,8,EL)", which contains commas. To pin it down, read
the 46th line's name in JLC's "confirmed" list.


### 7c. JLC CPL rotation and centre correction (2026-12-11)

**Method.**
- `tools/jlc_rotations.py` uses the kicad-jlcpcb-tools convention: JLC rotation = (KiCad rotation + correction) mod 360.
  The default corrections are that tool's database, `cpl_rotations_db.csv` (matthewlai/JLCKicadTools, commit 500a9ff),
  copied to `tools/jlc_cpl_rotations_db.csv`.
- **Every part is decided on its own** against JLC's BEFORE previews
  (`jlc_screenshots/main_board/M6_render_top_BEFORE_rotation_errors.jpg`,
  `jlc_screenshots/sensor_board/S6_render_top_BEFORE_rotation_errors.jpg`). A part that already sat right keeps its
  rotation even when a database rule matches it. The script stops with an error if a rule would turn a part that has
  no per-part decision.
- **Centre:** for JST PH/XH, XT30, USB-C, pin headers and 3314J trimmers, CPL Mid X/Y = the centre of the pads'
  bounding box (their KiCad origin is often pin 1).
- Column "BEFORE": correct / wrong / not visible. "n/a" = 2-pad non-polar part (R, C, L, F, 2-pin crystal); those are
  left out of the table below. All rows are in `CPL_rotation_corrections.csv` of each board (also in `jlc_upload/`).

**Where the database and the preview disagree (preview wins):**
1. `^SOT-23` −90: wrong for the main board's Q401 – Q403, U203, U401 (right at 0), but right for the sensor board's
   U2 (C105497 model). The decision is per part, not per rule.
2. `^TSOT-23` +180 (U101) and `^SW_SPST_B3` +90 (SW201): not applied; both are right at 0.
3. J403 / J404 (B4B-PH-SM4-TB, C160354): no database rule (only `^JST_PH_S`), but the preview shows them reversed.
   Their pad-box centre equals the footprint origin, so the fault is rotation, not offset: +180.
4. U402 (CC2541 QFN-40): no database rule matches the `TI_RHA0040H_VQFN-40` name; it is pinned at 0 (pin-1 dot on the
   silk dot in BEFORE).

| Board | Ref | Footprint | Old rot | New rot | BEFORE | Centre shift (mm) | Reason |
|---|---|---|---|---|---|---|---|
| main | C101 | CP_Elec_10x10 | 0 | 180 | wrong |  | database ^CP_Elec_10x10 +180 (applied): electrolytic polarity reversed in BEFORE |
| main | D101 | D_SOD-123 | 0 | 0 | correct |  | per-part +0: cathode band on the silk cathode mark |
| main | D201 | D_SOD-123 | 180 | 180 | not visible |  | per-part +0: band hidden under the ref text |
| main | D202 | LED_0603_1608Metric | 90 | 90 | not visible |  | per-part +0: 0603 LED, polarity mark too small |
| main | D203 | LED_0603_1608Metric | 90 | 90 | not visible |  | per-part +0: 0603 LED, polarity mark too small |
| main | D204 | D_SOD-123 | 0 | 0 | correct |  | per-part +0: cathode band on the silk cathode mark |
| main | FL401 | Johanson_2450BM15A0002_0805-6 | 180 | 180 | not visible |  | per-part +0: 0805 6-pad balun, too small (excluded as shortfall) |
| main | J101 | AMASS_XT30UPB-M_1x02_P5.0mm_Vertical | 270 | 270 | not visible | +0.000,-2.500 | per-part +0: model was 2.5 mm off (origin = pin 1); centre fixed, check rotation in AFTER |
| main | J102 | JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | 0 | 0 | not visible | +1.250,-0.000 | per-part +0: XH box has no visible pin-1 mark; centre fixed |
| main | J103 | JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | 0 | 0 | not visible | +1.250,-0.000 | per-part +0: XH box has no visible pin-1 mark; centre fixed |
| main | J104 | JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | 180 | 180 | not visible | -1.250,-0.000 | per-part +0: XH box has no visible pin-1 mark; centre fixed |
| main | J105 | JST_XH_B2B-XH-A_1x02_P2.50mm_Vertical | 180 | 180 | not visible | -1.250,-0.000 | per-part +0: XH box has no visible pin-1 mark; centre fixed |
| main | J201 | USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal | 90 | 90 | correct | -1.140,-0.000 | per-part +0: opening at the board edge; centre moved to the pad-box centre |
| main | J202 | PinHeader_2x03_P2.54mm_Vertical | 0 | 0 | not visible | +1.270,-2.540 | per-part +0: 2x3 header, no pin-1 mark on the model; centre fixed |
| main | J402 | JST_PH_B8B-PH-SM4-TB_1x08-1MP_P2.00mm_Vertical | 0 | 0 | correct |  | per-part +0: B8B model (C495548) legs on the signal pads |
| main | J403 | JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical | 0 | 180 | wrong |  | per-part +180: B4B-PH-SM4-TB model (C160354) drawn legs over the MP pads, body over the signal pads (opposite of J402's B8B); pad-box centre = footprint origin, so this is rotation, not offset. Database has no JST_PH_B rule |
| main | J404 | JST_PH_B4B-PH-SM4-TB_1x04-1MP_P2.00mm_Vertical | 0 | 180 | wrong |  | per-part +180: B4B-PH-SM4-TB model (C160354) drawn legs over the MP pads, body over the signal pads (opposite of J402's B8B); pad-box centre = footprint origin, so this is rotation, not offset. Database has no JST_PH_B rule |
| main | Q101 | SOIC-8_3.9x4.9mm_P1.27mm | 270 | 180 | wrong |  | database ^SOIC- +270 (applied): JLC pin-1 dot 90 deg from the silk pin-1 mark |
| main | Q401 | SOT-23 | 0 | 0 | correct |  | database ^SOT-23 -90 NOT applied, per-part +0: leads on the pads, body dot on pad 1; database ^SOT-23 -90 not applied (it would be wrong for these models) |
| main | Q402 | SOT-23 | 0 | 0 | correct |  | database ^SOT-23 -90 NOT applied, per-part +0: leads on the pads, body dot on pad 1; database ^SOT-23 -90 not applied (it would be wrong for these models) |
| main | Q403 | SOT-23 | 0 | 0 | correct |  | database ^SOT-23 -90 NOT applied, per-part +0: leads on the pads, body dot on pad 1; database ^SOT-23 -90 not applied (it would be wrong for these models) |
| main | SW201 | SW_SPST_B3S-1000 | 90 | 90 | correct |  | database ^SW_SPST_B3 +90 NOT applied, per-part +0: leads on the pads; database ^SW_SPST_B3 +90 not applied |
| main | U101 | TSOT-23-6 | 0 | 0 | correct |  | database ^TSOT-23 +180 NOT applied, per-part +0: body dot on pad 1; database ^TSOT-23 +180 not applied |
| main | U102 | SSOP-24_5.3x8.2mm_P0.65mm | 90 | 0 | wrong |  | database ^SSOP- +270 (applied): JLC pin-1 dot 90 deg from the silk pin-1 mark |
| main | U103 | SSOP-24_5.3x8.2mm_P0.65mm | 270 | 180 | wrong |  | database ^SSOP- +270 (applied): JLC pin-1 dot 90 deg from the silk pin-1 mark |
| main | U201 | TQFP-100_14x14mm_P0.5mm | 0 | 270 | wrong |  | database ^TQFP- +270 (applied): JLC pin-1 dot 90 deg from the silk pin-1 mark |
| main | U202 | SOIC-16_3.9x9.9mm_P1.27mm | 270 | 180 | wrong |  | database ^SOIC- +270 (applied): JLC pin-1 dot 90 deg from the silk pin-1 mark |
| main | U203 | SOT-23-6 | 180 | 180 | correct |  | database ^SOT-23 -90 NOT applied, per-part +0: leads on the pads, body dot on pad 1; database ^SOT-23 -90 not applied (it would be wrong for these models) |
| main | U401 | SOT-23-5 | 0 | 0 | correct |  | database ^SOT-23 -90 NOT applied, per-part +0: leads on the pads, body dot on pad 1; database ^SOT-23 -90 not applied (it would be wrong for these models) |
| main | U402 | TI_RHA0040H_VQFN-40-1EP_6x6mm_P0.5mm_EP4.5x4.5mm_ThermalVias | 0 | 0 | correct |  | per-part +0: JLC pin-1 dot on the silk pin-1 dot (no database rule matches TI_RHA0040H_VQFN-40; pinned to 0) |
| main | Y201 | Crystal_SMD_3225-4Pin_3.2x2.5mm | 270 | 270 | correct |  | per-part +0: JLC pin-1 dot on the silk pin-1 corner |
| main | Y401 | Crystal_SMD_3225-4Pin_3.2x2.5mm | 0 | 0 | correct |  | per-part +0: JLC pin-1 dot on the silk pin-1 corner |
| sensor | D1 | IR26-21C_ReverseMount | 0 | 0 | correct |  | per-part +0: cathode mark on pad 1 |
| sensor | D2 | IR26-21C_ReverseMount | 0 | 0 | correct |  | per-part +0: cathode mark on pad 1 |
| sensor | D3 | IR26-21C_ReverseMount | 0 | 0 | correct |  | per-part +0: cathode mark on pad 1 |
| sensor | D4 | IR26-21C_ReverseMount | 0 | 0 | correct |  | per-part +0: cathode mark on pad 1 |
| sensor | D5 | IR26-21C_ReverseMount | 0 | 0 | correct |  | per-part +0: cathode mark on pad 1 |
| sensor | D6 | LED_0603_1608Metric | 180 | 180 | not visible |  | per-part +0: 0603 LED, polarity mark too small |
| sensor | D7 | LED_0603_1608Metric | 90 | 90 | not visible |  | per-part +0: 0603 LED, polarity mark too small |
| sensor | D8 | LED_0603_1608Metric | 0 | 0 | not visible |  | per-part +0: 0603 LED, polarity mark too small |
| sensor | D9 | LED_0603_1608Metric | 0 | 0 | not visible |  | per-part +0: 0603 LED, polarity mark too small |
| sensor | D10 | LED_0603_1608Metric | 0 | 0 | not visible |  | per-part +0: 0603 LED, polarity mark too small |
| sensor | J1 | JST_PH_S8B-PH-K_1x08_P2.00mm_Horizontal | 180 | 0 | wrong | -7.000,-0.000 | database ^JST_PH_S +180 (applied): housing drawn below the pins and centred on pin 1; +180 and centre = pad-box centre |
| sensor | Q1 | PT26-21C_ReverseMount | 180 | 0 | wrong |  | per-part +180: JLC E marker must sit on pad 1 = emitter; it was on pad 2 |
| sensor | Q2 | PT26-21C_ReverseMount | 180 | 0 | wrong |  | per-part +180: JLC E marker must sit on pad 1 = emitter; it was on pad 2 |
| sensor | Q3 | PT26-21C_ReverseMount | 180 | 0 | wrong |  | per-part +180: JLC E marker must sit on pad 1 = emitter; it was on pad 2 |
| sensor | Q4 | PT26-21C_ReverseMount | 180 | 0 | wrong |  | per-part +180: JLC E marker must sit on pad 1 = emitter; it was on pad 2 |
| sensor | Q5 | PT26-21C_ReverseMount | 180 | 0 | wrong |  | per-part +180: JLC E marker must sit on pad 1 = emitter; it was on pad 2 |
| sensor | RV1 | Potentiometer_Bourns_3314J_Vertical | 0 | 180 | wrong |  | per-part +180: 3314J wiper tab on the 2-pad side; must land on the single pad |
| sensor | RV2 | Potentiometer_Bourns_3314J_Vertical | 0 | 180 | wrong |  | per-part +180: 3314J wiper tab on the 2-pad side; must land on the single pad |
| sensor | RV3 | Potentiometer_Bourns_3314J_Vertical | 270 | 90 | wrong |  | per-part +180: 3314J wiper tab on the 2-pad side; must land on the single pad |
| sensor | RV4 | Potentiometer_Bourns_3314J_Vertical | 90 | 270 | wrong |  | per-part +180: 3314J wiper tab on the 2-pad side; must land on the single pad |
| sensor | RV5 | Potentiometer_Bourns_3314J_Vertical | 90 | 270 | wrong |  | per-part +180: 3314J wiper tab on the 2-pad side; must land on the single pad |
| sensor | U1 | SOIC-14_3.9x8.7mm_P1.27mm | 180 | 90 | wrong |  | database ^SOIC- +270 (applied): JLC body 90 deg from the pads (leads across the pad rows) |
| sensor | U2 | SOT-23-5 | 90 | 0 | wrong |  | per-part -90: JLC body 90 deg from the pads; the database ^SOT-23 -90 is right for this model (C105497), unlike the main board's SOT-23 models |

**Zoom on these in the AFTER upload (not visible in BEFORE):** main: D201, D202, D203, FL401, J101, J102, J103, J104, J105, J202;
sensor: D6, D7, D8, D9, D10.

**AFTER check (2026-12-11).** The corrected `CPL_JLCPCB.csv` (LF line endings) and `BOM_JLCPCB.csv` were uploaded again.
Placement was checked in JLC's preview and is **correct on both boards**.
- JLC rejected the first AFTER upload with "Failed processing the CPL file". Causes: CRLF line endings, and the extra
  `CPL_rotation_corrections.csv` file in `jlc_upload/`. Fix: the CSVs are written with LF, and the corrections table
  stays in the board folder only (`tools/merge_outputs.py`, `tools/merge_m3_outputs.py`).

**Final JLC quotes (design only, NOT ordered: the quote page only, "Save to cart" not pressed).**

| Board | Total | PCB | PCBA | Options | Parts lines | Screenshots |
|---|---|---|---|---|---|---|
| Main board | **$309.26** | $28.30 | $280.96 (Standard) | qty 5, ENIG, both sides | 44 (FL401 "Do not place", shortfall) | `jlc_screenshots/main_board/` M8, M8b, M9 – M9d, M10, M10b, M11 – M11d, M12_quote_FINAL (AFTER) |
| Sensor board | **$92.08** | $21.00 | $71.08 (Economic) | qty 5, ENIG, top side | 14 (no shortfall) | `jlc_screenshots/sensor_board/` S8, S8b, S9, S9b, S10, S11, S12_quote_FINAL (AFTER) |
| **System** | **$401.34** | | | | | |

## 8. Notes for members (do not fix here)

- **Mahmoud (M1)**
  - XT30 swapped by the merge to the vertical XT30UPB-M (C428721). The pinout is unchanged: pad 1 GND,
    pad 2 VIN_RAW "+". Please use this part in your own files too.
  - Calc PDF, row "wheel held stalled": it says firmware stall detection should stop PWM. The submitted firmware
    has no stall detection and the FSM is frozen. Reword to: *"TB6612 thermal shutdown protects the chip; the
    submitted firmware has no stall detection."*
  - Your fp-lib-table points to `footprints/Koppar.pretty`, which is not in the delivery (FID1 – 3 warnings).
- **Gehad (M2)**
  - Please widen the 0.10 mm tracks to 0.2 mm where possible. Your project rules are 0.1 / 0.1 (vias 0.4 / 0.2),
    but the contract is 0.2 / 0.2 (vias 0.6 / 0.3).
  - J1 had no LCSC number. It is C3025063 (GCT USB4105-GF-A-060).
  - R1 – R7 had no LCSC / MPN fields. Add C23186 / C25804 / C21190.
  - (Mahmoud, too) the TB6612 MPN in your schematic lacks the closing bracket: "TB6612FNG(O,C,8,EL)".
  - Your `circuit.drc.json` is stale, and the zone fill was stale (54 errors until a refill).
  - 5 symbols come from "NO_LIB". The board values equal the reference names (26 parity warnings).
  - C2 – C6 are on the bottom side.
- **Ezz (M4)**: the member-level BOM merge (`member4/3_BOM`) now uses Gehad's v2 BOM, applies the same field fixes as
  the merge, and its `BOM_JLCPCB.csv` is a copy of the final `team6_main_board/BOM_JLCPCB.csv` (main-board refs).

## 9. Decisions (one line each)
- M2 routing kept at 0.10 mm under one area rule (M2_FINE); everything else 0.2 / 0.2.
- J101 = XT30UPB-M vertical, C428721, pad 2 = VIN_RAW "+".
- J201 = GCT USB4105-GF-A-060, C3025063 (no swap).
- MOT_L_IN1 escape 0.10 mm inside M2 only; +5V 0.8 mm.
- Long side-channel slow-signal routes accepted.
- M2 GND via (130.04, 161.16) removed (dangling; unconnected stayed 0).

## 10. System: main board + sensor board

```
  MAIN BOARD (143 x 80 mm, on the chassis plate)            SENSOR BOARD (70 x 54 mm, under the plate, front)
 +--------------------------------------+                  +----------------------------------------------+
 | M4  J402 JST-PH 8 (top entry)        |  8-wire JST-PH   | J1 JST-PH 8 (side entry)    U1 LM339, U2 LM397 |
 |     +5V GND S_FL S_L S_C S_R S_FR    |==================|  RV1-RV5 trimmers (top), D6-D10 indicators    |
 | M2  ATmega2560 pins 93..97           |  cable 1 -> 1    |  D1-D5 IR + Q1-Q5 PT26 reverse-mount -> floor |
 +--------------------------------------+                  +----------------------------------------------+
```

| Pin | Main board J402 | Sensor board J1 | Signal |
|---|---|---|---|
| 1 | +5V | +5V | supply (the sensor board draws from the main +5V) |
| 2 | GND | GND | ground |
| 3 | S_FL → U201.93 | Out_FL (U1.2) | far left |
| 4 | S_L → U201.94 | Out_L (U1.13) | left |
| 5 | S_C → U201.95 | Out_C (U1.14) | centre |
| 6 | S_R → U201.96 | Out_R (U1.1) | right |
| 7 | S_FR → U201.97 | Out_FR (U2.4) | far right |
| 8 | spare | not connected | – |

**Cable.** 8 wires, JST-PH 2.0 mm, PHR-8 housings at both ends, crimped pin 1 to pin 1. Length depends on the
car (to measure from J402 to the sensor bar). Output: LOW = black, HIGH = white, as the submitted firmware
expects.

**Sensor board status.** Built in `team6_sensor_board/` (see `SENSOR_BOARD_REPORT.md`):
- ERC 0; DRC 0 errors, 0 unconnected, 0 parity.
- Merge fixes:
  - F1: 3-pad 3314J trimmers, so the threshold divider gets its GND end;
  - F2: phototransistor pin 1 = E, pin 2 = C for all five (datasheet p.2);
  - F3: 2 × M3 holes;
  - F4: optics reverse-mounted on top, each lens looking at the floor through a 2.5 mm hole (single-sided assembly);
  - F6: notes, title and rules.

**Team BOM.** `member4/3_BOM/BOM_team_all_boards.csv` lists both boards:
- main board: 45 lines, 96 parts;
- sensor board: 14 lines, 57 parts.

Each board keeps its own `BOM_JLCPCB.csv` for upload.

