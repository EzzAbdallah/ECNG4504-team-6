# Member 4 – lecture + charter compliance matrix (L13, L14, Phase 2 charter)

ECNG4504 Team 6 · Member 4 block (CC2541 BLE radio + connectors) · 10 Dec 2026 · design only, nothing ordered.

Sources: **L13** = ECNG4504_L13_PCB_Pt1_3.pdf, **L14** = ECNG4504_L14_PCB_Pt2_3.pdf, **CH** = Project Charter Fall 2026
(Phase 2 section p.3, rubric p.4). "p." = PDF page. Checklist: docs/lecture_checklist_L13_L14.md (50 rows).

Result codes: **PASS** (evidence given) · **FIXED** (changed, commit named) · **N/A** (does not apply, why) ·
**DOCUMENTED** (known weakness / deliberate choice).

Evidence tools (all re-runnable):
- `tools/verify_m4.sh`: ERC + DRC (`--schematic-parity`, JLC rules in .kicad_dru) + netlist diff.
- `tools/netdiff_tp.py`: proves existing nets are unchanged when new parts (TP) join.
- `scripts/compliance_measure.py`: every layout number below, saved to build/compliance_final.json.
- `tools/cpwg.py`, `tools/cpwg_mask.py`: CPWG impedance with/without soldermask.

Final verification (after all changes, KiCad 10.0.5 CLI):

| Check | Result |
|---|---|
| ERC | **0 errors**, 21 warnings (12 single global label on contract nets + 9 isolated pin label, all "connects at merge") |
| DRC | **0 errors**, 0 warnings not excluded, **0 unconnected**, **0 parity** (2 excluded with comments: C411 lib copy, C403/C404 silk 0.11 mm) |
| Netlist | **49/49** existing nets unchanged; new parts TP401–TP409 and C418 only join existing nets; H401/H402 board-only |

Commits for this task:

| Group | Commit | What |
|---|---|---|
| G1 | 8f61144 | THT-only thermal reliefs, physical stack-up (ENIG), fab notes, audit script |
| G2 | c63029a | 17 × 90° corners chamfered to 45° (non-frozen nets) |
| G3 | e8c270f | pin-1 dots: U402 silk, FL401 fab (board + project library) |
| G4 | 1ac482f | test pads TP401–TP409 (schematic + board) + 2 GND stitching vias |
| G5 | 4d0c304 | Q1: SMD JST PH connectors (C265121, C160354), connector +5V re-route, stand-in 3D models |
| G5b | e908b4e | J402 → top-entry B8B-PH-SM4-TB C495548 (car outline: side entry would point into M1); J403 +0.2 mm |
| G6 | 0601d99 | Q2: C418 10 µF at the radio +3V3 entry (100 pF: no room, documented) |
| G7 | b942961 | 2 × M2 mounting holes H401/H402 |
| G8 | (this commit) | Q3 + Y402 ESR + matrix, report, jlc_upload/, regenerated outputs |

## A. Charter (Phase 2)

| ID | Requirement | Source | How checked | Numbers / evidence | Result |
|---|---|---|---|---|---|
| CH1 | SMD parts, not THT ("with exceptions") | CH p.3 | BOM footprint column + stock snapshots | J402 → JST **B8B-PH-SM4-TB(LF)(SN), C495548**; J403/J404 → JST **B4B-PH-SM4-TB(LF)(SN), C160354**. All three are top entry: in docs/car_outline_spec.md M4 sits in the front-right corner of the main board, so J402's edge faces M1 and a side-entry plug would point into M1 (Ezz). Same 2 mm pitch and pin order; contract pinout unchanged. Stock: C495548 snapshots 327 / 727 (> 0 is enough for one board, Ezz); C160354 ≈ 24 925. Side tabs (MP) unconnected: JST fittings are mechanical only. Now every fitted BOM part is SMD; J401 (THT) is DNP debug pads only | **FIXED** (4d0c304, J402 top entry in G5b) |
| CH2 | Every part in stock on LCSC | CH p.3 | LCSC/JLC pages fetched; search snapshots | MPN matches on every LCSC number. Live stock loads by JavaScript and could not be read by script (the browser extension was not connected). Snapshot stock: C495548 327 / 727, C160354 ≈ 24 925, C19702 ≈ 1.5 M (JLC Basic). Hand check: `https://www.lcsc.com/product-detail/<LCSC>.html` for C22206, C114062, C113671, C32346, C82942, C78284, C1525, C52923, C1547, C1549, C15849, C19702, C25804, C25796, C17168, C495548, C160354. JLC's assembly step shows live stock for every part: screenshot it (HOW_TO_UPLOAD.md step 4) | **DOCUMENTED** (hand check / JLC screenshot open) |
| CH3 | Within JLCPCB capabilities | CH p.3 | DRC with team6_ble_connectors.kicad_dru (JLC 2-layer rules) | 0 errors after every group (G1–G7). Min track 0.25, min space 0.20, via 0.3/0.6, NPTH 2.2 mm | **PASS** |
| CH4 | No ready-made modules | CH p.3 | schematic / BOM | CC2541F256RHAR chip-down (U402), PCB antenna AE401, no HM-10 socket or footprint | **PASS** |
| CH5 | Screenshot from the manufacturer website before ordering | CH p.4 (rubric 3e) | `member4/jlc_upload/` prepared | Gerber zip + BOM_JLCPCB_M4.csv + CPL + HOW_TO_UPLOAD.md. Nothing was uploaded: Ezz uploads it and takes the screenshots (quote page + assembly stock page) | **DOCUMENTED** (Ezz action) |
| CH6 | 3D view of the PCB in KiCad | CH p.4 (3e) | `kicad-cli pcb render` | renders/Member4_PCB_3D_top.png (+ bottom, iso), regenerated after G7. JST SM4 bodies are stand-in VRML models (KiCad 10 ships none) | **PASS** |
| CH7 | Gerber files | CH p.4 (3e) | `kicad-cli pcb export gerbers/drill` | gerbers/ regenerated after G7 (9 layers + PTH/NPTH drill + map + job) | **PASS** |
| CH8 | Fits the car used in Phase 1 | CH p.3 | 4_outline/team6_main_board_outline (KiCad drawing + PDF/SVG) from docs/car_outline_spec.md; `make_main_board_outline.py` prints the fit checks (fit_checks.txt) | Main board 143 × 80 mm (x 5–148, y ±40, r 3). Tyres: board \|y\| 40 vs inner tyre face 43 → **3.0 mm** clearance. Battery x ≥ 151 vs board end 148 → **3.0 mm**. M4 block at the front-right corner (x 7–45, y −16…40), M1 x 49–94, M2 x 98–148: **4 mm** gaps. AE401 copper 1.59 mm inside the rounded corner (rule 0.5); antenna keep-out extended to the board edges. J402–J404 top entry, courtyards 4.2 mm from M1. Inputs: tyre gap measured; lengths from a photo scaled to 220 mm (±5 mm); battery width assumed | **PASS** (photo values ±5 mm, battery width open) |
| CH9 | Diagrams reflect what was implemented | CH p.4 | git: no change under 2_FSM_diagram | FSM frozen to explore_solve_any_v2; 0 files touched in this task | **PASS** |

## B. Schematic

| ID | Rule | Source | How checked | Numbers / evidence | Result |
|---|---|---|---|---|---|
| S1 | Symbol pin ↔ footprint pad by number | L14 p.1–2 | compliance_measure.py: netlist (ref, pin) vs board pad number → net | 161 pads on 50 footprints, **0 mismatches**. Datasheet pin maps for U402 / U401 / Q / Y / FL401 / JST are in footprint_verification.md; JST SM4 pads 1–n keep the PH pin order (pin 1 left), tabs "MP" have no symbol pin | **PASS** |
| S2 | Wires / labels / power symbols used correctly | L14 p.3–5 | ERC + netlist: nets with one pin | Nets with one pin: S_FL, S_L, S_C, S_R, S_FR, ENC_L_A/B, ENC_R_A/B (9). All are contract nets that connect to M1/M2 at the merge. ERC warnings are only the 12 single global labels + 9 isolated pin labels on those contract nets. No other single-use label | **PASS** |
| S3 | Netlist is the truth | L14 p.4 | netdiff_tp.py after every group | 49/49 existing nets identical after G1–G7; new parts TP401–TP409 and C418 only join existing nets; H401/H402 are board-only | **PASS** |
| S4 | Resistors: value, tolerance, power | L13 p.24–26 | BOM MPN codes + I²R | R401–R406 10k 1 % 0603 (0603WAF1002T5E, 100 mW): worst case 5 V across → 2.5 mW (2.5 %). R407 56k **1 %** 0402 (0402WGF5602TCE, 62.5 mW): < 3.3²/56k = 0.19 mW. R408 0R 0402: RF 0 dBm = 1 mW → 4.5 mA rms | **PASS** |
| S5 | Capacitors: V rating ≥ 2× working, dielectric | L13 p.30–33 | BOM MPN codes | C401/C402 1 µF X5R 50 V 0603 at 5 V / 3.3 V (10×/15×). C403–C410 100 nF **X7R** 16 V at 3.3 V (4.8×). C411 1 µF X5R 25 V at 1.8 V DCOUPL (14×). **C418 10 µF X5R 10 V 0603 at 3.3 V (3.0×)**; X5R DC-bias loss not modelled. C412/C413 12 pF **C0G** 50 V, C414/C415 18 pF **C0G** 50 V (crystal, 15×). C416/C417 DNP: must be C0G when tuned | **PASS** |
| S6 | Crystals: CL match, IC amplifier | L13 p.39–40 | CC2541 datasheet SWRS110D: 32 MHz CL 10–16 pF, ESR ≤ 60 Ω; 32 kHz CL 12–16 pF, ESR ≤ 130 kΩ. Epson FC-135 datasheet table | Y401: 12·12/24 + 4 pF stray = 10 pF = CL 10 pF; ESR 40 Ω ≤ 60 ✓. Y402: 18·18/36 + 3.5 = 12.5 pF = CL 12.5 pF ✓; Epson FC-135: "Motional resistance (ESR) R1 80 kΩ Max." (70 kΩ max in the other column) ≤ 130 kΩ ✓. Both oscillators use the CC2541's internal amplifiers (pins 22/23, 32/33) | **PASS** |
| S7 | Decoupling: large + small pair close to the IC | L13 p.100 | schematic + build/cap_search.py | **Added C418 10 µF X5R 0603 (C19702)** on the radio +3V3 entry track (135.84, 123.01), outside the radio corner, own GND via 0.95 mm from its pad. Plus 8 × 100 nF at the pins, 1 µF DCOUPL, 1 µF at the LDO. **100 pF C0G (C1546) at AVDD 27/28: no room.** 0 of 1 032 placements pass (1 027 hit a courtyard: U402/C403/C404/C406; 742 within 0.3 mm of frozen RF/crystal copper). Note on value: with 0402 ESL ≈ 0.45 nH, 100 pF self-resonates at **0.75 GHz** (\|Z\| ≈ 6.2 Ω at 2.44 GHz vs 6.9 Ω for 100 nF); the cap that resonates in the BLE band is **≈ 9.5–10 pF C0G** (2.37 GHz, ≈ 0.4 Ω). A re-spin that frees space at pins 27/28 should use ≈ 10 pF | **FIXED** (0601d99) + 100 pF **DOCUMENTED** |
| S8 | Diode polarity | L13 p.34, 82 | BOM | No diodes in the M4 block | **N/A** |
| S9 | Values exist in the fitted part | L14 p.108, 112 | MPN value codes | 1002 = 10k, 5602 = 56k 1 %, 0000 = 0R, 120 = 12 pF, 180 = 18 pF, 104 = 100 nF, 105 = 1 µF. All are E-series values present in the named LCSC part | **PASS** |
| S10 | Test points on important nets | L14 p.14, 19, 73 | schematic | TP401–TP409 added (see P17) | **FIXED** (1ac482f) |

## C. PCB layout

| ID | Rule | Source | How checked | Numbers / evidence | Result |
|---|---|---|---|---|---|
| P1 | Stack-up, thickness, dielectric, finish, mask defined | L13 p.76, 90–91 | .kicad_pcb `(stackup)` after a KiCad load/save round trip | 2 layers, 1.6 mm (35 µm + 1.51 mm FR-4 εr 4.5 tanδ 0.02 + 35 µm), green mask 10 µm both sides, white silk, **ENIG** | **FIXED** (8f61144) |
| P2 | Trace width vs current, < 10 °C rise | L13 p.94; L14 p.44–49 | IPC-2221 external, 1 oz, ΔT 10 °C | +5V 0.30 A (sensor board + 2 encoders + LDO, design value) needs 0.057 mm; min routed 0.25 mm (carries 0.87 A at 10 °C). +3V3 0.03 A needs 0.002 mm; routed 0.25. GND 0.30 A; routed ≥ 0.30 + pours. Signals ≤ 10 mA. No net below its need | **PASS** |
| P3 | Pours for high-current nets | L13 p.94 | same table | Highest net current 0.30 A < 0.5 A; GND is already two pours | **N/A** |
| P4 | Short traces, small loops, no dangling stubs | L13 p.94–95 | compliance_measure.py + DRC track_dangling | Longest nets: +3V3 162.9 mm (whole tree), +5V 68.4, BLE_RX3 38.8, CC_RESET_N 33.4, BLE_TX3 31.0. Dangling tracks: 0. B.Cu +3V3 run 34.1 mm and CC_RESET_N 27.9 mm cut the B.Cu plane (listed in Member4_PCB_Layout.pdf) | **DOCUMENTED** |
| P5 | HF traces away from others (≥ 3× width target) | L13 p.96 | compliance_measure.py (edge-to-edge, GND excluded) | RF_P 0.225 mm and RF_N 0.20 mm to +3V3, at the QFN pin row (144.94, 119.25), where pin pitch is 0.5 mm. XOSC_Q1/Q2 and X32K 0.25 mm (= 1.0× width). Below 3× only at the chip pins and short crystal runs; frozen nets | **DOCUMENTED** (frozen) |
| P6 | Diff pair: adjacent, symmetric, equal length | L13 p.97; L14 p.24, 110 | track length per net | RF_P 3.870 mm, RF_N 3.870 mm, **Δ = 0.000 mm**; mirror-symmetric pin 25/26 → FL401 pads 4/3 | **PASS** |
| P7 | No 90° corners (chamfer) | L13 p.98 | compliance_measure.py: angle between joined segments | Before: 31 corners ≤ 90°. Chamfered 17 on non-frozen nets (+3V3 ×7, BLE_RX3 ×2, CC_DD ×2, CC_DC ×2, BLE_TX3, BLE_STATE3, CC_RBIAS, CC_DCOUPL). Left: 9 on frozen crystal/RF nets (XOSC ×4, X32K ×4, RF_50 ×1) and 5 that sit inside a pad (no copper corner) | **FIXED** (c63029a) + frozen DOCUMENTED |
| P8 | Vias: ring, drill, clearance | L13 p.73; L14 p.17 | DRC with JLC rules | 167 vias, all 0.3 / 0.6 mm (ring 0.15 mm); 0 DRC errors | **PASS** |
| P9 | Pin-1 marks on silk + fab, EP vias | L13 p.80–84; L14 p.109 | footprint graphics listing + render | U402: silk dot outside the body at pad 1 (**added**) + F.Fab chamfer. FL401: silk dot + F.Fab dot (**added**). U401, Q401–Q403: KiCad SOT extended silk line at pin 1 + fab chamfer. Y401: silk L-mark + fab chamfer. J402 (B8B SM4) and J403/J404 (B4B SM4): 2.4 mm silk line beside pad 1 only + fab mark. J401: square pad 1 + silk L. Y402 is 2-pin, non-polar. EP: 9 vias | **FIXED** (e8c270f) |
| P10 | Paste / stencil correct | L13 p.84–86 | F.Paste pad count per footprint | Test pads: 0 paste. Vias: no paste. J401: 0. QFN EP paste 70 % (custom footprint). JST side tabs: paste (they are soldered). **C416/C417 (DNP): 2 paste openings each**. KiCad 10 CLI has no "exclude DNP from paste" option; the pads only get tinned | **DOCUMENTED** |
| P11 | Thermal reliefs: THT yes, SMD solid | L14 p.7 | zone pad-connection setting | Both GND zones: `ZONE_CONNECTION_THT_THERMAL` (spoke 0.3, gap 0.25) → J401 (the only THT part) GND pin gets reliefs; SMD (incl. the SMD JST GND pins) + EP stay solid (U402 EP pad override solid kept) | **FIXED** (8f61144) |
| P12 | Full pour, no islands, stitching | L14 p.9 | zone fill + DRC unconnected | F.Cu GND: 9 fill pieces, all tied to GND by pads/vias (island removal = always; DRC unconnected 0). B.Cu GND: 1 piece. 164 GND vias (12 removed under the SMD JST pads, 2 moved to rings around H401/H402, 1 added at C418). The TP408 stub cut off one 33.9 mm² F.Cu patch: 2 stitching vias added | **FIXED** (1ac482f) |
| P13 | Split grounds only when needed | L14 p.10 | design choice | One solid GND on purpose: 56 × 38 mm board, the radio needs one RF reference (TI AN043 / CC2541 EM), no high-current motor return on this block | **DOCUMENTED** |
| P14 | Edge effects, 10H rule | L14 p.11 | board settings + compliance_measure.py | 10H = 16 mm is not possible on a 38 mm board. Copper-to-edge rule 0.5 mm; nearest non-GND copper 2.35 mm from the edge; 37 GND vias within 2 mm of the edge. Antenna at the edge by design (AN043) | **DOCUMENTED** |
| P15 | Shielding | L14 p.12 | design choice | No shield can (the HM-10 has none either); antenna must radiate | **DOCUMENTED** |
| P16 | Soldermask removal on RF traces | L14 p.13, 20–21 | tools/cpwg_mask.py | **Mask kept (Ezz, 10 Dec 2026).** CPWG 1.30 / 0.25: Z0 50.4 Ω (εeff 2.575) without mask; cover-layer model with 10–30 µm mask → 50.4 to **≈ 48.9 Ω** (−0 to −1.5 Ω; lower bound, the gaps fill too). Even −3 Ω gives Γ = 0.03, **return loss ≈ 30 dB**: small next to the untuned antenna, and opening the mask would expose copper beside the π pads | **DOCUMENTED** |
| P17 | Test points, many, not on RF | L14 p.14, 19, 73 | schematic + board + netlist | TP401 +5V, TP402 +3V3, TP403/TP404 GND, TP405 BLE_TX3, TP406 BLE_RX3, TP407 BLE_STATE3, TP408 BLE_TX5, TP409 BLE_RX5. SMD 1.0 mm, not in BOM / CPL, F.Cu. None on RF / crystal nets (P27 list) | **FIXED** (1ac482f) |
| P18 | Connectors at the edge, rated, strong | L14 p.15, 71–72 | placement + JST PH spec | J402–J404 in one row at the bottom edge of the block (pads end 0.75 mm inside it), top entry: cables leave upward, so nothing points into M1 after the merge. Pin 1 left on all three. JST PH: 2 A / 100 V per contact vs ≤ 0.3 A / 5 V. SMD attachment: 2 soldered side tabs per connector (JST fittings) | **PASS** |
| P19 | DRC: clearances, widths, pads on nets | L14 p.16 | DRC | 0 errors / 0 unconnected / 0 parity | **PASS** |
| P20 | Mechanical first: mounting features | L14 p.18 | build/m2_search_novia.py, m3_search_novia.py | **Added 2 × M2 (2.2 mm NPTH, board-only): H401 (103, 103) and H402 (153, 135)**, diagonal corners, ≈ 30 mm from the antenna. Free radius to non-GND copper 5.67 / 4.92 mm (≥ 2.3 asked). 2 grid GND vias inside 1.75 mm moved to a ring at r = 2.1 mm. Correction: the earlier "2.07–2.28 mm, no room for M3" was a combined score dominated by the grid stitching vias, not free radius to signal copper. With those vias movable, **3 × M3 also fit** (584 spots; e.g. (103, 103), (153, 135), (122, 109.25)) Main board (spec): 3 × M3 at (9, −28), (144, −36), (144, 36) + optional (50, −36), each ≥ 4 mm from the board edge (front-left at y −28: clear of the sensor-bar bolt) and clear of all blocks (≥ 8.5 mm); none at the antenna corner. H401/H402 stay on the M4 block and are dropped at the merge (Ezz) | **FIXED** (b942961) + main-board holes drawn |
| P21 | Segment the board | L14 p.19 | placement | Left (x < 137 mm): LDO, level shifters, connectors, test pads. Right (x > 137 mm): CC2541, crystals, balun, CPWG, antenna. No TP and no digital trace in the antenna keep-out | **PASS** |
| P22 | Room for assembly / rework | L14 p.19 | DRC courtyard + courtyard gap | Courtyard overlaps 0. U402 courtyard touches C403, C404, C407, R407 (gap 0.00 mm, target 0.5). Chosen in Step 4b: decaps as close as possible (L13 p.100) wins; hot-air rework still possible on 0402 | **DOCUMENTED** |
| P23 | HV clearance / creepage | L14 p.28–38 | max voltage | Max 5 V. IPC-2221 B2 (external, 0–15 V) minimum 0.1 mm vs our 0.2 mm | **N/A** |
| P24 | Thermal model of hot parts | L14 p.44–47, 59 | P = V·I, ΔT = P·θJA | ME6211: (5 − 3.3) V × 21 mA = 36 mW; θJA 250 °C/W (typical SOT-23-5, assumed) → ΔT ≈ 9 °C. CC2541: 3.3 V × 18.2 mA = 60 mW; θJA ≈ 35 °C/W (typical 6×6 VQFN with EP, assumed) → ΔT ≈ 2 °C. θ values are typical package numbers, not from the part datasheets | **PASS** |
| P25 | Thermal vias | L14 p.60 | footprint pad count | U402 EP: 9 × 0.3 mm vias. Lecture: one 10 mil via ≈ 180 °C/W → 9 in parallel ≈ 20 °C/W into the B.Cu plane, for 60 mW | **PASS** |
| P26 | Small current-loop (decap → GND via) | L14 p.63–66 | compliance_measure.py + decap_distance.py | Cap pad edge → supply pin: 0.60–1.47 mm (6 caps), 2.64 / 2.76 mm (C408 / C405, boxed in). Cap GND pad → own GND via: 0.70–0.85 mm (C403–C411), 0.95 (C418), 1.10 / 1.21 (C401 / C402), 1.45 (C412). CPWG: GND vias on both sides | **PASS** (2 caps DOCUMENTED) |
| P27 | Small parasitic C on HF nodes | L14 p.69 | pads per HF net | XOSC_Q1/Q2: crystal + cap + pin only. X32K_Q1/Q2: same. RF_P/RF_N: pin + balun only. RF_50: FL401, R408, C416 (DNP π pad). ANT_FEED: R408, C417, AE401. No test pad or stub on any of them | **PASS** |
| P28 | Parallel vias for high current | L14 p.52 | via current | 0.3 mm via, 25 µm plating: barrel ≈ 36 mil² → ≈ 1.8 A (IPC-2221 at 10 °C). Max via current: +3V3 2 vias, ≤ 30 mA | **N/A** |
| P29 | Orientation of symmetric parts vs CPL | L14 p.109 | make_cpl.py | Pin-1 marks present (P9). CPL rotations derived offline (SOT-23 +180, QFN +270, passives / JST 0), **not confirmed in JLC's viewer**. Confirm during the CH5 upload (HOW_TO_UPLOAD.md step 4) | **DOCUMENTED** |
| P30 | Silkscreen readable, not on pads | L13 p.75 | DRC silk checks | 0 silk-over-copper and 0 silk-overlap not excluded. 1 excluded (C403/C404 0.11 mm). 0402/0603/SOT refs on F.Fab (assembly drawing). TP refs on F.Fab | **PASS** |
| P31 | Fab notes: stack-up, copper, finish | L14 p.79– | board text + README | 7-line FAB NOTES block on User.Comments (below the outline, not in fab Gerbers) + member4/README.md | **FIXED** (8f61144) |

## D. Ezz's decisions (10 Dec 2026)
- Q1 (CH1): swap to SMD JST PH → done (G5). J402 first S8B side entry (stock), then top-entry B8B C495548 (G5b, car outline: side entry would point into M1; stock > 0 is enough).
- Q2 (S7): 10 µF added (G6); 100 pF does not fit without touching frozen items → documented (≈ 10 pF is the BLE-band value).
- Q3 (P16): keep the soldermask over the CPWG → documented with numbers.

## Summary count
50 rows (CH1–CH9, S1–S10, P1–P31; the checklist header says 49): **PASS 24 · FIXED 11 · N/A 4 · DOCUMENTED 11**.
