# Footprint and pinout verification – Member 4 block (Step 2, 10 Dec 2026)

Every footprint below was compared with the maker's drawing: pin numbering, pin 1 location, pad size and
position. Board values were read from the routed .kicad_pcb with pcbnew (KiCad 10.0.5), not from memory.

| Part | Datasheet ref | What was checked | Result |
|---|---|---|---|
| U402 CC2541F256RHAR | TI SWRS110 (CC2541 datasheet) p.34–36, RHA0040H, drawing 4219055/B | Pin order (1 top of left side, CCW: 1–10 L, 11–20 B, 21–30 R, 31–40 T); EP 4.5 ±0.1 mm; land 40 × (0.6 × 0.25) at (5.8) c-c; stencil 9 × 1.26 mm (70 %) | **Fixed.** Was KiCad QFN-40 EP **4.6**, pads 0.825 × 0.25 at 5.875 c-c, paste 16 × 0.786 (47 %). Now `team6_m4:TI_RHA0040H_…EP4.5x4.5mm_ThermalVias`: EP 4.5, pads 0.6 × 0.25 at 5.8 c-c, paste 9 × 1.26 @ 1.46 mm. 9 thermal vias 0.3/0.6 kept on 1.2 mm grid (under paste → plug/tent, TI note 5). Pin order was already correct. |
| FL401 Johanson 2450BM15A0002 | Johanson datasheet 2450BM15A0002001E rev 2.0, p.3 (terminals), p.4 "PCB Layout" | Terminals 1 unbalanced, 2/5/6 GND, 3/4 balanced; numbering CCW from top; land 0.35 wide × 1.0 long, 0.8 mm between rows, 0.65 pitch | **Fixed.** Pad length and row gap were swapped (0.8 long / 1.0 gap). Now 0.35 × 1.0, rows at ±0.9 (gap 0.8). Pin functions and numbering were correct (4→RF_P, 3→RF_N, 1→RF_50, 2/5/6 GND). Cross-check: KiCad stock `Balun_Johanson_0896BM15A0001` (same BM15 family) uses the same 0.35 × 1.0 at ±0.9. |
| AE401 PCB antenna | TI AN043 / SWRA117D Fig. 3 + Table 1; TI `IFA_USB.dxf` from SWRC062 (CC2511 dongle ref. design 1.3) | All 14 dimensions L1–L6, W1–W2, D1–D6; overlay against the TI DXF; ground-plane edge | **OK.** All 12 DXF rectangles match our copper (mirrored) within 0.01 mm (TI file is in mil). D4 (leg overlap past GND edge) = 0.55 mm on the board vs 0.50 in AN043. Feed = pad 1 at the 0.5 mm leg, short = pad 2 (0.9 mm leg). |
| AE401 design substrate | SWRC062 readme: "1-2 LAYER 0.25 MM, 2-3 0.50 MM, 3-4 0.25 MM … FR4 … Dielectric constant 4.5" | PCB stack of the reference | **Note.** AN043 was designed on a 4-layer ~1.0 mm board with GND 0.25 mm below the top. We use 2-layer 1.6 mm. TI: "To compensate for a thicker/thinner PCB the antenna could be made slightly shorter/longer" → expect a small downward shift; tune with a VNA (C416/C417 pads) if built. |
| Y401 YXC X322532MMB4SI (C113671) | YXC YSX321SL datasheet (LCSC C113671.pdf) | Top view: #1 BL, #2 BR, #3 TR, #4 TL; crystal = 1–3, GND = 2/4; land 1.4 × 1.2, gaps 0.8 / 0.5 | **OK.** Board pads 1.4 × 1.2 at (±1.1, ±0.85), 1 XOSC_Q1, 3 XOSC_Q2, 2/4 GND. ESR 40 Ω max, CL 10 pF. |
| Y402 Epson Q13FC13500004 (C32346) | Epson FC-135 datasheet (LCSC C32346.pdf) §4 Footprint | Land 1.0 × 1.8, 2.5 mm c-c; no copper between the pads | **OK.** Board pads 1.0 × 1.8 at ±1.25. CL 12.5 pF, ESR 70 kΩ max. "No pattern between pads" checked in Step 4. |
| U401 ME6211C33M5G-N (C82942) | Microne ME6211 datasheet V14 p.4 "Pin Assignment" ME6211CXXG SOT23-5 | 1 VIN, 2 VSS, 3 CE, 4 NC, 5 VOUT; pin 5 above pin 1 | **OK.** Symbol pins and board nets: 1 +5V, 2 GND, 3 +5V (CE), 4 NC, 5 +3V3. KiCad SOT-23-5 pin positions match the drawing. |
| Q401–Q403 BSS138 (JSCJ, C78284) | JSCJ BSS138 SOT-23 datasheet p.1 | 1 GATE, 2 SOURCE, 3 DRAIN | **OK.** Q401: 1 +3V3 (G), 2 BLE_RX3 (S, 3.3 V side), 3 BLE_RX5 (D, 5 V side); Q402/Q403 same pattern. Vth 0.8–1.5 V, Ciss 27 pF, Coss 13 pF. |
| J402 JST B8B-PH-K-S | JST PH catalogue (ePH.pdf) p.3 | 2.0 mm pitch, 8 circuits, body 17.9 mm, polarised (PHR No.1 circuit mates with header pin 1) | **OK.** Pin 1 = square pad: 1 +5V, 2 GND, 3 S_FL, 4 S_L, 5 S_C, 6 S_R, 7 S_FR, 8 spare = contract. |
| J403 / J404 JST B4B-PH-K-S | same, body 9.9 mm | pinout 1 +5V, 2 GND, 3 A, 4 B | **OK.** J403 ENC_L_A/B, J404 ENC_R_A/B. |

Proof after the fixes (KiCad 10.0.5): DRC 0 violations, 0 unconnected; ERC unchanged (0 errors);
netlist diff vs rev 2: 49/49 nets identical, only U402's footprint name changed.
Script: `scripts/step2_fix_footprints.py` (edits the routed board in place, refills zones, saves the two footprints to team6_m4.pretty).
