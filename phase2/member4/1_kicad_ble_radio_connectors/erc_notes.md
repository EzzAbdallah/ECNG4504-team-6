# ERC notes – Member 4 block (KiCad 10.0.5)

Command: `kicad-cli sch erc --severity-all team6_ble_connectors.kicad_sch`
Reports: `erc_report.txt`, `erc_report.json`

Result: **0 errors**, 21 warnings = 12 excluded + 9 left on purpose. All 21 are on the 12 contract-net
global labels, which by design connect only when the blocks are merged onto one main board.

| Check | Count | Labels | Status | Why |
|---|---|---|---|---|
| `single_global_label` (Global label only appears once) | 12 | BLE_RX5, BLE_TX5, BLE_STATE, S_FL, S_L, S_C, S_R, S_FR, ENC_L_A, ENC_L_B, ENC_R_A, ENC_R_B | excluded, comment "contract net, connects at merge" | The other end is on M2's sheet (MCU). Check was switched from *ignore* (KiCad default) to *warning* so it is visible, then excluded per label. |
| `isolated_pin_label` (Label connected to only one pin) | 9 | S_FL, S_L, S_C, S_R, S_FR, ENC_L_A, ENC_L_B, ENC_R_A, ENC_R_B | **left as warning** | Same cause: connector pin on this sheet, MCU pin on M2's sheet. Not excluded (only `single_global_label` exclusions were approved). BLE_* do not raise it because they touch a pull-up and a MOSFET here. |

Fixed during the KiCad 10 upgrade:
- `lib_symbol_mismatch` ×3 Q401–Q403 (Transistor_FET:BSS138) – cached KiCad 7 copy replaced by the KiCad 10 library
  symbol; pins identical (1 G input, 2 S, 3 D).
- `lib_symbol_mismatch` ×1 Y401 (Device:Crystal_GND24) – KiCad 10 moved GND pin 2 from the top to the bottom, stacked
  on pin 4 (hidden). The old top GND wire and its GND symbol (#PWR0443) were removed; pins 2 and 4 now meet the
  existing bottom GND wire. Netlist diff vs. rev 2 (KiCad 7) netlist: 49/49 nets identical, 38/38 components.

PWR_FLAGs: two, on +5V and GND. Both are needed for a stand-alone ERC (removing them gives
`power_pin_not_driven` on #PWR0401 +5V and #PWR0402 GND). +3V3 needs none: it is driven by U401 VOUT.
