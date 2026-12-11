# JLCPCB quote screenshot – sensor board – DO NOT ORDER

Phase 2 is design only. This folder is only for the charter screenshot ("from the manufacturer website before ordering").

1. Go to jlcpcb.com → **Order now**. Upload `team6_sensor_board_gerbers.zip`.
2. Check the detected board: 2 layers, **70.2 × 54.1 mm**, 1.6 mm, 1 oz.
3. Turn on **PCB Assembly**, **top side only** (single-sided: every part is on top). Upload `BOM_JLCPCB.csv` and `CPL_JLCPCB.csv`.
4. **Reverse-mount parts:** D1 – D5 (IR26-21C/L110/TR8) and Q1 – Q5 (PT26-21C/TR8) are Everlight reverse packages, placed by JLC
   as normal SMT parts (the reel already puts the lens toward the board); each lens looks down through a 2.5 mm hole.
   CPL rotations: corrected for JLC on 2026-12-11; checked in JLC preview (before/after screenshots in jlc_screenshots/).
   Corrections per part, with the BEFORE-preview status: `../CPL_rotation_corrections.csv` (board folder, do not upload it). J1 and RV1 – RV5 are placed at the
   centre of their pads. Zoom on these in the AFTER preview (not visible in BEFORE): D6, D7, D8, D9, D10.
   In JLC's placement preview, check the marks (one line per part):
   - IR26-21C (D1 – D5): the package's cathode mark is on terminal ② = cathode (DIR-0000975 p.2) = our pad 1, under the silk L-mark.
   - PT26-21C (Q1 – Q5): the package's collector mark is on terminal ② = collector (DPT-0000247 p.2) = our pad 2, under the silk L-mark (emitter = pad 1).
     The CPL turns Q1 – Q5 by 180° so that JLC's E marker sits on pad 1 (it was on pad 2 in the BEFORE preview).
   On the parts page, note any line that is out of stock (LCSC check).
5. Take the screenshot of the quote page. **Stop there: do not press "Save to cart" or pay.**
