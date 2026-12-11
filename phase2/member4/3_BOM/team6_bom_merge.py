"""
team6_bom_merge.py - merge the members' BOMs into one JLCPCB-ready BOM.

ECNG4504 Team 6, Phase 2 (Member 4 deliverable).

Reads any number of BOM CSV files, whatever columns each member's tool wrote
(KiCad / Koppar / JLC style), and writes:
  BOM_master_full.csv   every part, with source member, MPN, maker, LCSC, DNP
  BOM_JLCPCB.csv        what JLCPCB assembles: Comment, Designator, Footprint, LCSC Part #
                        (DNP parts and parts removed by the merge are left out)
and prints a check report: duplicate designators, missing LCSC numbers, the same
LCSC number with different values/footprints, parts removed by the merge.

usage:
  python team6_bom_merge.py "M1 Mahmoud=path/to/bom.csv" "M2 Gehad=path/to/bom.csv" \
                            "M4 Ezz=path/to/member4_bom.csv" [--remove J106,J3,J4,J5,J6]

--remove: designators that only existed for a member's stand-alone board and are
deleted when the blocks are merged onto the main board. Default (Dec 2026 merge):
  J106 (M1 2x6 header), J3 + J4 (M2 motor / sensor headers),
  J5 + J6 (M2 BLE / encoder headers - replaced by M4's J401, J403, J404).
"""
import csv, re, sys, collections

DEFAULT_REMOVE = {"J106", "J3", "J4", "J5", "J6"}
# Field fixes made by the main-board merge (tools/merge_sch.py PATCH), keyed by (member label prefix, member ref).
# Applied here too so this member-level view agrees with the final main-board BOM.
MERGE_FIX = {("M1", "J101"): dict(value="XT30UPB-M", footprint="Connector_AMASS:AMASS_XT30UPB-M_1x02_P5.0mm_Vertical",
                                  mpn="XT30UPB-M", manufacturer="Changzhou Amass Elec", lcsc="C428721"),
             ("M1", "U102"): dict(mpn="TB6612FNG(O,C,8,EL)"), ("M1", "U103"): dict(mpn="TB6612FNG(O,C,8,EL)"),
             ("M2", "J1"): dict(lcsc="C3025063"),
             **{("M2", r): dict(value="5.1k", lcsc="C23186", mpn="0603WAF5101T5E", manufacturer="UNI-ROYAL(Uniroyal Elec)") for r in ("R1", "R2")},
             ("M2", "R3"): dict(value="10k", lcsc="C25804", mpn="0603WAF1002T5E", manufacturer="UNI-ROYAL(Uniroyal Elec)"),
             **{("M2", r): dict(value="1k", lcsc="C21190", mpn="0603WAF1001T5E", manufacturer="UNI-ROYAL(Uniroyal Elec)") for r in ("R4", "R5", "R6", "R7")}}
# The final, uploadable BOM is the one built from the merged board itself (renumbered refs, DNP excluded):
FINAL_BOM = "../../team6_main_board/BOM_JLCPCB.csv"
# The sensor board (Member 3) is its own PCB: its BOM is kept as a second board, never mixed into the main board.
SENSOR_BOM = "../../team6_sensor_board/BOM_JLCPCB.csv"
BROKEN = []

ALIASES = {
    "designator": ["designator", "reference", "references", "ref", "refs"],
    "value": ["value", "comment", "val"],
    "footprint": ["footprint", "package"],
    "mpn": ["mpn", "manufacturer part number", "mfr part", "mfr. part #"],
    "manufacturer": ["manufacturer", "mfr", "maker"],
    "lcsc": ["lcsc", "lcsc part #", "lcsc part", "jlcpcb part #", "seller pn", "supplier part"],
    "dnp": ["dnp", "do not populate", "fitted"],
}

def pick(row, key):
    low = {k.strip().lower(): v for k, v in row.items() if k}
    for a in ALIASES[key]:
        if a in low and low[a] is not None:
            return low[a].strip()
    return ""

def split_refs(s):
    return [r for r in re.split(r"[,\s;]+", s) if r]

def read_bom(label, path):
    parts = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        rd = csv.DictReader(f)
        fields = rd.fieldnames
        for row in rd:
            fix_mpn = fix_mfr = None
            refs = split_refs(pick(row, "designator"))
            if not refs or refs[0].upper() == "TOTAL":
                continue
            lcsc = pick(row, "lcsc").upper()
            if not re.fullmatch(r"C\d{3,}", lcsc):
                # broken row (e.g. an unquoted comma in the MPN shifts the columns):
                # find the LCSC number anywhere in the row and report it
                cells = [v for k, v in row.items() if k is not None and isinstance(v, str)]
                cells += [v for v in (row.get(None) or [])]
                hit = [c.strip().upper() for c in cells if re.fullmatch(r"\s*C\d{3,}\s*", c or "")]
                if hit:
                    vals = [row[k] for k in fields] + list(row.get(None) or [])
                    h = [i for i, v in enumerate(vals) if (v or "").strip().upper() == hit[0]][0]
                    mi = [i for i, k in enumerate(fields) if k.strip().lower() in ALIASES["mpn"]]
                    if mi and h - 1 > mi[0]:
                        fix_mpn, fix_mfr = ",".join(vals[mi[0]:h - 1]), vals[h - 1]
                    BROKEN.append(f"{label}: row for {','.join(refs)} has shifted columns (unquoted comma?) "
                                  f"- LCSC read as '{lcsc}', recovered {hit[0]}. Fix the CSV before uploading.")
                    lcsc = hit[0]
            dnp_txt = pick(row, "dnp").lower()
            dnp = dnp_txt in ("dnp", "yes", "true", "1", "no-fit") or dnp_txt == "no" and "fitted" in [k.lower() for k in row]
            for r in refs:
                parts.append(dict(member=label, ref=r, value=pick(row, "value"), footprint=pick(row, "footprint"),
                                  mpn=fix_mpn or pick(row, "mpn"), manufacturer=fix_mfr or pick(row, "manufacturer"),
                                  lcsc=lcsc, dnp=dnp))
    return parts

def refkey(r):
    m = re.match(r"([A-Za-z_#]+)(\d*)", r)
    return (m.group(1), int(m.group(2) or 0)) if m else (r, 0)

def main(argv):
    remove = set(DEFAULT_REMOVE)
    files = []
    i = 0
    while i < len(argv):
        if argv[i] == "--remove":
            remove = set(split_refs(argv[i + 1])); i += 2; continue
        label, _, path = argv[i].partition("=")
        files.append((label, path)); i += 1
    if not files:
        print(__doc__); return 1

    parts = []
    for label, path in files:
        p = read_bom(label, path)
        print(f"read {len(p):3d} parts from {label}  ({path})")
        parts += p

    for p in parts:
        fx = MERGE_FIX.get((p["member"][:2], p["ref"]))
        if fx:
            p.update(fx)
            BROKEN.append(f"fixed by the merge: {p['ref']} ({p['member']}) " + ", ".join(f"{k} {v}" for k, v in fx.items() if k != "footprint"))
    report = list(BROKEN)
    seen = collections.defaultdict(list)
    for p in parts:
        seen[p["ref"]].append(p["member"])
    for r, ms in seen.items():
        if len(ms) > 1:
            report.append(f"DUPLICATE designator {r}: {', '.join(ms)}  -> renumber before merging")

    kept, removed = [], []
    for p in parts:
        (removed if p["ref"] in remove else kept).append(p)
    for p in removed:
        report.append(f"removed by merge: {p['ref']} ({p['member']}, {p['value']})")

    for p in kept:
        if not p["dnp"] and not p["lcsc"]:
            report.append(f"NO LCSC number: {p['ref']} ({p['member']}, {p['value']}, {p['footprint']})"
                          + ("  [solder jumper - no part needed]" if p["ref"].startswith("JP") else ""))

    by_lcsc = collections.defaultdict(set)
    for p in kept:
        if p["lcsc"]:
            by_lcsc[p["lcsc"]].add(p["footprint"].split(":")[-1])
    for l, s in by_lcsc.items():
        if len(s) > 1:
            report.append(f"CHECK {l}: same LCSC part with different footprints {sorted(s)}")

    with open("BOM_master_full.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Value", "Footprint", "MPN", "Manufacturer", "LCSC", "DNP", "Member", "Merge"])
        for p in sorted(parts, key=lambda p: refkey(p["ref"])):
            w.writerow([p["ref"], p["value"], p["footprint"], p["mpn"], p["manufacturer"], p["lcsc"],
                        "DNP" if p["dnp"] else "", p["member"], "removed" if p["ref"] in remove else ""])

    groups = collections.OrderedDict()
    for p in sorted(kept, key=lambda p: refkey(p["ref"])):
        if p["dnp"] or not p["lcsc"]:
            continue
        g = groups.setdefault((p["lcsc"], p["footprint"]), {"comment": p["value"], "refs": []})
        g["refs"].append(p["ref"])
    import os, shutil
    if os.path.exists(FINAL_BOM):            # final BOM = the merged board's own (main-board refs: R201, C201 ...)
        shutil.copy(FINAL_BOM, "BOM_JLCPCB.csv")
        with open(FINAL_BOM, newline="", encoding="utf8") as f:
            fin = list(csv.DictReader(f))
        nfin = sum(len(split_refs(r["Designator"])) for r in fin)
        report.append(f"BOM_JLCPCB.csv = copy of team6_main_board/BOM_JLCPCB.csv (final: {len(fin)} lines, {nfin} parts)")
        fitted_n = sum(1 for p in kept if not p["dnp"])
        if nfin != fitted_n or {r["LCSC Part #"] for r in fin} != {k[0] for k in groups}:
            report.append(f"CHECK: final BOM ({nfin} parts) and the member BOMs ({fitted_n} fitted) differ - look at both")
    else:
        with open("BOM_JLCPCB.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
            for (lcsc, fp), g in groups.items():
                w.writerow([g["comment"], ",".join(g["refs"]), fp.split(":")[-1], lcsc])

    # team view: every board's final BOM in one file (Board column), plus a copy of the sensor-board BOM
    if os.path.exists(SENSOR_BOM):
        shutil.copy(SENSOR_BOM, "BOM_JLCPCB_sensor_board.csv")
        with open("BOM_team_all_boards.csv", "w", newline="", encoding="utf8") as f:
            w = csv.writer(f); first = True
            for board, path in (("Main board", FINAL_BOM if os.path.exists(FINAL_BOM) else "BOM_JLCPCB.csv"), ("Sensor board", SENSOR_BOM)):
                with open(path, newline="", encoding="utf8") as g:
                    rd = list(csv.reader(g))
                if first: w.writerow(["Board"] + rd[0]); first = False
                for row in rd[1:]: w.writerow([board] + row)
        with open(SENSOR_BOM, newline="", encoding="utf8") as g:
            sb = list(csv.DictReader(g))
        report.append(f"sensor board (M3, own PCB): BOM_JLCPCB_sensor_board.csv = copy of team6_sensor_board/BOM_JLCPCB.csv "
                      f"({len(sb)} lines, {sum(len(split_refs(r['Designator'])) for r in sb)} parts); BOM_team_all_boards.csv = both boards")
    fitted = [p for p in kept if not p["dnp"]]
    print(f"\nmain board parts kept: {len(kept)} ({len(fitted)} fitted, {len(kept) - len(fitted)} DNP), "
          f"{len(removed)} removed by merge, {len(groups)} JLCPCB BOM lines, {len(by_lcsc)} unique LCSC numbers")
    print("written: BOM_master_full.csv, BOM_JLCPCB.csv\n")
    print("CHECK REPORT")
    for line in report or ["no problems found"]:
        print("  -", line)
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
