# JLCPCB quote screenshot – DO NOT ORDER

Phase 2 is design only. This folder exists only for the charter screenshot ("from the manufacturer website before ordering").

1. Go to jlcpcb.com → **Order now**. Upload `team6_main_board_gerbers.zip`.
2. Check the detected board: 2 layers, **143 × 80 mm**, 1.6 mm, 1 oz.
   Choose **ENIG**, which gives flat pads for the 0.5 mm pitch parts: the CC2541 QFN-40 and the ATmega2560 TQFP-100.
3. Turn on **PCB Assembly** and choose **both sides**, because M2's C202 – C206 sit on the bottom.
   Upload `BOM_JLCPCB.csv` and `CPL_JLCPCB.csv`.
4. On the parts page, note any line that shows as out of stock. This is the LCSC stock check (CH2).
   CPL rotations: corrected for JLC on 2026-12-11; checked in JLC preview (before/after screenshots in jlc_screenshots/).
   Corrections per part, with the BEFORE-preview status: `../CPL_rotation_corrections.csv` (board folder, do not upload it).
   Connectors and trimmers are placed at the centre of their pads (JST, XT30, USB-C, headers).
   Zoom on these in the AFTER preview (not visible in BEFORE): D201, D202, D203, FL401, J101, J102, J103, J104, J105, J202.
5. Take the screenshot of the quote page. **Stop there: do not press "Save to cart" or pay.**
