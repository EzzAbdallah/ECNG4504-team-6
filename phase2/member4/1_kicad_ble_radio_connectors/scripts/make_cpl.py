"""Step 5: JLCPCB CPL (pick-and-place) from KiCad's position export, offline.
Rotation = KiCad rotation + package correction (EasyEDA/JLC library pin-1 orientation vs KiCad's).
Corrections are the package-family values of the community KiCad->JLC tables (JLCKicadTools,
kicad-jlcpcb-tools), taken from memory: EasyEDA/the APIs could not be reached in this session.
ROTATIONS NOT CONFIRMED IN JLC'S VIEWER. Nothing is uploaded.
Usage: python make_cpl.py <kicad pos csv (mm)> <out csv>"""
import csv, sys

CORR = [  # (package prefix, correction deg, basis, confidence)
    ("C_0402", 0, "2-pad passive, symmetric", "high"), ("C_0603", 0, "2-pad passive, symmetric", "high"),
    ("R_0402", 0, "2-pad passive, symmetric", "high"), ("R_0603", 0, "2-pad passive, symmetric", "high"),
    ("SOT-23-5", 180, "community table ^SOT-23 = 180 (EasyEDA pin 1 opposite to KiCad)", "medium"),
    ("SOT-23", 180, "community table ^SOT-23 = 180 (EasyEDA pin 1 opposite to KiCad)", "medium"),
    ("TI_RHA0040H", 270, "community table ^QFN- = 270 (EasyEDA QFN pin 1 rotated vs KiCad upper-left)", "medium"),
    ("Crystal_SMD_3215", 0, "2-pad, non-polar", "high"),
    ("Crystal_SMD_3225", 0, "no table entry; KiCad pin 1 lower-left as in YXC drawing", "low"),
    ("JST_PH_B", 0, "no table entry; pin 1 at -x, check housing orientation", "low"),
    ("Johanson_2450BM15A0002", 0, "custom footprint, pin 1 lower-left (Johanson drawing); no EasyEDA reference", "low"),
]
rows = []
for r in csv.DictReader(open(sys.argv[1], encoding="utf8")):
    if r["Ref"].startswith("AE"):          # PCB-trace antenna: copper, not a part
        continue
    pk = r["Package"]
    c = next((c for c in CORR if pk.startswith(c[0])), None)
    assert c, f"no rotation rule for {pk}"
    rot = (float(r["Rot"]) + c[1]) % 360
    rows.append([r["Ref"], f"{float(r['PosX']):.3f}mm", f"{float(r['PosY']):.3f}mm",
                 "Top" if r["Side"] == "top" else "Bottom", f"{rot:g}",
                 f"rotations not confirmed in JLC's viewer | KiCad {float(r['Rot']):g} + {c[1]} ({c[2]}; confidence {c[3]})"])
with open(sys.argv[2], "w", newline="", encoding="utf8") as f:
    w = csv.writer(f)
    w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation", "Note"])
    w.writerows(rows)
print(len(rows), "parts ->", sys.argv[2])
