# Merge Step 1 – audit of the three blocks (10 Dec 2026, KiCad 10.0.5 CLI, copies in build/audit/)

**Verdict: good for the schematic merge (all 19 contract nets land on the right pins in every block).
Needs a decision before the PCB merge: M2's copper uses 0.1 mm tracks/gaps (below the 0.2 contract; exactly at
JLC's 2-layer minimum 0.10 mm).**

## Contract nets → pins (scripts: tools/audit_blocks.py)
| Net | M1 | M2 | M2 expected | M4 | OK |
|---|---|---|---|---|---|
| MOT_R_PWM | J106.5 Pin_5_5; U102.15 PWMB_15; U102.23 PWMA_23 | J3.8 Pin_8_8; R4.1; U1.26 MOT_R_PWM_26 | U1.26 | - | yes |
| MOT_R_IN1 | J106.6 Pin_6_6; U102.17 BIN1_17; U102.21 AIN1_21 | J3.7 Pin_7_7; U1.25 MOT_R_IN1_25 | U1.25 | - | yes |
| MOT_R_IN2 | J106.7 Pin_7_7; U102.16 BIN2_16; U102.22 AIN2_22 | J3.6 Pin_6_6; U1.24 MOT_R_IN2_24 | U1.24 | - | yes |
| MOT_L_IN1 | J106.9 Pin_9_9; U103.17 BIN1_17; U103.21 AIN1_21 | J3.5 Pin_5_5; U1.23 MOT_L_IN1_23 | U1.23 | - | yes |
| MOT_L_IN2 | J106.10 Pin_10_10; U103.16 BIN2_16; U103.22 AIN2_22 | J3.4 Pin_4_4; U1.18 MOT_L_IN2_18 | U1.18 | - | yes |
| MOT_L_PWM | J106.8 Pin_8_8; U103.15 PWMB_15; U103.23 PWMA_23 | J3.3 Pin_3_3; U1.17 MOT_L_PWM_17 | U1.17 | - | yes |
| VBAT_SENSE | C114.1; J106.11 Pin_11_11; R104.2; R105.1 | J4.8 Pin_8_8; U1.90 VBAT_SENSE_90 | U1.90 | - | yes |
| S_FR | - | J4.3 Pin_3_3; U1.97 S_FR_97 | U1.97 | J402.7 Pin_7_7 | yes |
| S_R | - | J4.4 Pin_4_4; U1.96 S_R_96 | U1.96 | J402.6 Pin_6_6 | yes |
| S_C | - | J4.5 Pin_5_5; U1.95 S_C_95 | U1.95 | J402.5 Pin_5_5 | yes |
| S_L | - | J4.6 Pin_6_6; U1.94 S_L_94 | U1.94 | J402.4 Pin_4_4 | yes |
| S_FL | - | J4.7 Pin_7_7; U1.93 S_FL_93 | U1.93 | J402.3 Pin_3_3 | yes |
| BLE_TX5 | - | J5.4 Pin_4_4; U1.45 BLE_TX5_45 | U1.45 | Q402.3 D_3; R404.2; TP408.1 1_1 | yes |
| BLE_RX5 | - | J5.3 Pin_3_3; U1.46 BLE_RX5_46 | U1.46 | Q401.3 D_3; R402.2; TP409.1 1_1 | yes |
| BLE_STATE | - | J5.5 Pin_5_5; U1.16 BLE_STATE_16 | U1.16 | Q403.3 D_3; R406.2 | yes |
| ENC_L_A | - | J6.3 Pin_3_3; U1.6 ENC_L_A_6 | U1.6 | J403.3 Pin_3_3 | yes |
| ENC_L_B | - | J6.5 Pin_5_5; U1.1 ENC_L_B_1 | U1.1 | J403.4 Pin_4_4 | yes |
| ENC_R_A | - | J6.4 Pin_4_4; U1.7 ENC_R_A_7 | U1.7 | J404.3 Pin_3_3 | yes |
| ENC_R_B | - | J6.6 Pin_6_6; U1.5 ENC_R_B_5 | U1.5 | J404.4 Pin_4_4 | yes |

M1 drives each motor with both TB6612 channels in parallel (AIN1+BIN1, AIN2+BIN2, PWMA+PWMB).
ENC_* pins come from the contract text "D2/D4, D3/D5" (PE4/6, PG5/1, PE5/7, PE3/5); the submitted firmware does not use them.

## Blocks
| | M1 Mahmoud (final) | M2 Gehad v2 | M4 Ezz (990b458) |
|---|---|---|---|
| Size | 45 × 55 mm | 50 × 50 mm | 56 × 38 mm |
| Refs | 1xx (32 parts + H101–H104, FID1–3) | unprefixed (34 parts + H1–H4, FID1–3) | 4xx (48 incl. 9 TP + H401/H402) |
| Nets | 26 | 41 (schematic) / 113 (board incl. unconnected-pad nets) | 49 |
| Rules | track 0.2, clearance 0.2, via 0.6/0.3, edge 0.3; netclasses VBAT_TRUNK 2.5, VBAT_BRANCH 1.5, MOTOR 1.5, BUCK_SW 0.8, P5V 0.5 | **track 0.1, clearance 0.1, via 0.4/0.2**, edge 0.3 | track 0.25, clearance 0.2, via 0.6/0.3, edge 0.5 |
| Copper used | widths 0.2–2.5 mm | **130 segments 0.1 mm, 50 × 0.15, 12 × 0.19**; 29 vias 0.4/0.2 | 0.25 / 0.3 / 0.5 |
| ERC | 0 | 0 errors, 5 warnings (U1, U2, J1, Y1, U3 symbols from "NO_LIB": embedded only) | 0 errors, 21 warnings (contract labels, by design) |
| DRC (own rules) | 0 errors; 3 warnings: library "Koppar" missing (FID1–3) | as delivered 54 clearance errors (USB_DP/DM vs GND zone) = **stale zone fill**: 0 after refill. 1 warning: J1 footprint differs from library. Parity: 26 "value" (board value = ref name), 72 "no pin in schematic" (pads of unused U1/U2/J1 pins: the symbols have no such pins) | 0 errors, 2 excluded warnings |
| DRC with 0.2/0.2 rules | – | **192 track-width + 121 clearance** violations (min 0.10 mm). Without the removed J3–J6: 102 clearance, 38 of them < 0.15 mm | – |
| THT parts | J101 XT30PW, J102–J105 JST XH, J106 2×6 header (removed at merge) | J2 ICSP 2×3; J3–J6 headers (removed at merge) | J401 (DNP debug pads) |
| Bottom-side parts | none | C2–C6 (5 caps) | none |
| No LCSC number | none | **J1** USB4105-GF-A-060 (Mouser only); **R1–R7** (no LCSC/MPN fields; value = UNI-ROYAL MPN: 0603WAF5101T5E, 0603WAF1002T5E, 0603WAF1001T5E) | none fitted (C416/C417 DNP, AE401 copper, TPs) |
| Stock | members' BOM snapshots: all "Yes" (lowest: J101 C30170178 9 684, L101 C2044594 1 534, U102/U103 C141517 7 407) | snapshots: lowest SW1 C2733655 243, J2 C55213914 437, U1 C22460 1 411; R1–R7 no match | as in member4/3_BOM/stock_check.md |

Live stock could not be read by script (LCSC loads it with JavaScript). Hand check `https://www.lcsc.com/product-detail/<LCSC>.html` for the lowest ones: C2733655, C55213914, C22460, C2044594, C30170178, C141517.

## M2 copper below 0.2 mm (needed for Step 3, rule 6)
- Track widths: 0.10 mm × 130 segments, 0.15 × 50, 0.19 × 12 (nets: RESET 26, BLE_RX5 12, CH340_TXD 11, S_R 10, …).
- Gaps: 121 below 0.2 (min 0.100). Ignoring the removed J3–J6: 102, of which 38 below 0.15 (min 0.105: U1 pad 25 ↔ MOT_L_PWM).
- JLC capabilities page (jlcpcb.com/capabilities/pcb-capabilities, read 10 Dec 2026): "1- and 2-layer: 0.10 / 0.10 mm (4 / 4 mil)";
  vias "2-layer: 0.15mm hole size / 0.25mm via diameter"; routed edge copper "≧0.2 mm". **M2 is at JLC's minimum, zero margin** (an earlier draft said 0.127 – wrong).
- MERGE_PROMPT rule 6 allows an area rule only if every violation is ≥ 0.15 → **this is a STOP for Step 3.**

## Notes for members (found here)
- M1: fp-lib-table points to footprints/Koppar.pretty, which is not in the delivery (FID1–3 warnings).
- M2: rules 0.1/0.1 vs contract 0.2/0.2; 0.1 mm tracks at JLC's 0.10 minimum (no margin); vias 0.4/0.2 vs contract 0.6/0.3; stale zone fill (54 DRC errors until refilled); stale circuit.drc.json; J1 no LCSC; R1–R7 no LCSC/MPN fields; 5 symbols from "NO_LIB"; board values = reference names (26 parity); 5 caps on the bottom side (double-sided assembly).
