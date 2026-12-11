# JLCPCB quote screenshot (charter deliverable 3e) – do NOT order

Files here (regenerate with `sh tools/regen_m4.sh`):
- `Member4_Gerbers_JLCPCB.zip`: 9 Gerber layers + Excellon drill, Member 4 block, 56 × 38 mm, 2 layers.
- `BOM_JLCPCB_M4.csv`: fitted parts only (DNP, test pads and mounting holes left out).
- `CPL_JLCPCB_rotations-not-confirmed.csv`: same parts, top side.

Steps (about 5 minutes; nothing is paid or ordered unless you press "Save to cart" / "Place order"):
1. Open jlcpcb.com → **Order now / Instant quote** → **Add gerber file** → choose `Member4_Gerbers_JLCPCB.zip`. Check that the viewer shows 56 × 38 mm and 2 layers.
2. Set to match the fab notes: thickness 1.6 mm, 1 oz outer copper, **surface finish ENIG**, green mask, white silk; leave impedance control off.
3. **Take the screenshot** of the quote page: board viewer + parameters + price. Save it as `member4/jlc_upload/JLCPCB_quote_screenshot.png`.
4. For the CPL check and live stock (CH2): switch on **PCB Assembly** (top side) → upload `BOM_JLCPCB_M4.csv` and the CPL file → in the placement viewer, look at U402, U401, Q401–Q403, Y401, FL401 and J402–J404. Pin-1 dots must sit on pad 1. Write any wrong rotation in `scripts/make_cpl.py` (CORR table). A second screenshot of the viewer is useful.
   In the assembly step, JLC shows live stock for every part. Screenshot that page too (covers CH2).
5. Close the tab **without** "Save to cart" / "Place order". Phase 2 is design only.
