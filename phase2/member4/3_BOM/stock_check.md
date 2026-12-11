# Member 4 BOM – LCSC check (10 Dec 2026)

Method: each LCSC product page `https://www.lcsc.com/product-detail/<LCSC>.html` was fetched (HTTP 200 for all 16 original parts). Update 10 Dec 2026: the THT JST parts were replaced (Q1) and C418 was added (Q2); the new parts' figures below are search-result snapshots, not live.

**Result**
- **Part identity: verified.** The manufacturer part number on every page matches the BOM's MPN column.
- **Stock and JLC Basic/Extended: NOT verified.** LCSC loads stock figures and the JLC library type with JavaScript, so the fetched pages had no numbers in them. The Chrome extension was not connected, so there was no live view either. Check stock on lcsc.com, or in JLC's parts library, before any order. (Phase 2 is design-only, so nothing is ordered.)

| LCSC | MPN on LCSC page | Maker on page | Matches BOM | Stock | JLC type |
|---|---|---|---|---|---|
| C22206 | CC2541F256RHAR | Texas Instruments | yes | not readable | not readable |
| C114062 | 2450BM15A0002E | Johanson | yes | not readable | not readable |
| C113671 | X322532MMB4SI | YXC | yes | not readable | not readable |
| C32346 | Q13FC13500004 | Epson | yes | not readable | not readable |
| C82942 | ME6211C33M5G-N | MICRONE | yes | not readable | not readable |
| C78284 | BSS138 | JSCJ (CJ) | yes | not readable | not readable |
| C1525 | CL05B104KO5NNNC | Samsung EM | yes | "In Stock" label, no figure | not readable |
| C52923 | CL05A105KA5NQNC | Samsung EM | yes | not readable | not readable |
| C1547 | 0402CG120J500NT | FH | yes | not readable | not readable |
| C1549 | 0402CG180J500NT | FH | yes | not readable | not readable |
| C15849 | CL10A105KB8NNNC | Samsung EM | yes | not readable | not readable |
| C25804 | 0603WAF1002T5E | UNI-ROYAL | yes | not readable | not readable |
| C25796 | 0402WGF5602TCE | UNI-ROYAL | yes | not readable | not readable |
| C17168 | 0402WGF0000TCE | UNI-ROYAL | yes | not readable | not readable |
| C495548 | B8B-PH-SM4-TB(LF)(SN) | JST | per search result | snapshot 327 / 727 | Extended |
| C160354 | B4B-PH-SM4-TB(LF)(SN) | JST | per search result | snapshot ≈ 24 925 | Extended |
| C19702 | CL10A106KP8NNNC | Samsung EM | per search result | snapshot ≈ 1.5 M | Basic |

J402 history: first S8B-PH-SM4-TB C265121 (side entry, better stock), then B8B C495548 (top entry): in the car outline a side-entry plug would point into M1; stock > 0 is enough for one board (Ezz). Rejected: C265102 S4B-PH-SM4-TB (snapshot 0). Removed: C157974 / C131334 (THT). Live check: JLC's assembly step shows stock for every part (jlc_upload/HOW_TO_UPLOAD.md step 4).

## Merge (`team6_bom_merge.py`, see merge_report.txt)
- 99 main-board parts (96 fitted, 3 DNP), 45 JLC BOM lines, 45 unique LCSC numbers (M4: 38 parts incl. C418). No duplicate designators.
- Open item for M1 (not edited – it is Mahmoud's file): the U102/U103 row in `m1_bom.csv` has shifted columns (unquoted comma). The script recovers C141517, but the CSV should be fixed at the source.
- M4 BOM is now exported from the KiCad 10 schematic. U402 uses the corrected TI RHA footprint. AE401 (copper antenna) is excluded from the BOM.

## Stock exception FL401 (2026-12-11)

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

**If the fallback is used.**
- **Layout:** copy TI's CC2541EM layout as closely as possible. TI warns that a changed layout needs re-tuning.
- **Footprint:** it replaces FL401's 6-pad footprint with 9 × 0402. That is a schematic + PCB change in the M4 RF
  corner, to be made only on Ezz's decision.
