"""
CUI+ Pipe Flow Viewer - build script
Author : Choong Ming Hang (public demo version - tags, document numbers and names anonymised)
Reads  : ../data/CUI_Pipe_Flow_Data.xlsx
Checks : every photo in photo/ and isometric in isometric/ listed in Excel exists
Writes : ../viewer/data.js   (read by viewer/index.html)
Run    : python build_viewer.py      (needs: pip install openpyxl)
Drawing sheet elements: view, start, main, branch, stub (stub = untagged connection, drawn grey dashed, no arrows)
Isometric images: isometric/<Pipe ID>.png  or multi-sheet isometric/<Pipe ID>a.png, <Pipe ID>b.png ...
"""
import os, sys, json, datetime, string
from openpyxl import load_workbook
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
XLSX = os.path.join(ROOT, "data", "CUI_Pipe_Flow_Data.xlsx")
OUT  = os.path.join(ROOT, "viewer", "data.js")
def rows(ws):
    it = ws.iter_rows(values_only=True)
    head = [str(h).strip() if h is not None else "" for h in next(it)]
    out = []
    for r in it:
        if r[0] in (None, ""): continue
        out.append({h: ("" if v is None else v) for h, v in zip(head, r)})
    return out
def txt(v):
    if isinstance(v, float) and v.is_integer(): return str(int(v))
    return str(v)
def ids(v): return [s.strip() for s in txt(v).split(",") if s.strip()]
wb = load_workbook(XLSX, data_only=False)
reg   = rows(wb["Report Register"]); info = rows(wb["Pipe Info"]); secb = rows(wb["Section B"])
route = rows(wb["Pipe Route"]);      thk  = rows(wb["Thickness"]); net  = rows(wb["Pipe Network"])
drw   = rows(wb["Drawing"])
errors = []
boxes = {}
for b in secb:
    pid = b["Pipe ID"]
    photo = txt(b["Photo file (photo/)"]).strip()
    if photo and not os.path.exists(os.path.join(ROOT, "photo", photo)):
        errors.append(f"Missing photo: photo/{photo}  (box {b['Box ID']})")
    boxes.setdefault(pid, {})[b["Box ID"]] = {
        "id": b["Box ID"], "page": txt(b["Report page"]), "pos": txt(b["Box position"]), "hdr": txt(b["Component/Item (page header)"]),
        "locs": txt(b.get("Locations in photo", "")),
        "findings": txt(b["Findings"]), "desc": txt(b["Findings Description"]), "rec": txt(b["Recommendations"]),
        "scaf": txt(b["Scaffolding"]), "ins": txt(b["Insulation"]), "dm": txt(b["Damage Mech."]), "fc": txt(b["Finding Category"]),
        "leak": txt(b["Leak"]), "ne": txt(b["Nearest Equipment"]), "rl": txt(b["Remaining Life"]), "ac": txt(b["Action Category"]),
        "crit": txt(b["Criticality"]), "photo": ("../photo/" + photo) if photo else ""}
def worst(src, pid):
    for i in src:
        if i not in boxes.get(pid, {}): errors.append(f"Pipe Route refers to unknown box {i}")
    fcs = [boxes[pid][i]["fc"] for i in src if i in boxes.get(pid, {})]
    return "NFFS" if "NFFS" in fcs else "PT" if "PT" in fcs else "N/A"
def iso_files(pid):
    if os.path.exists(os.path.join(ROOT, "isometric", pid + ".png")): return ["isometric/" + pid + ".png"]
    out = []
    for c in string.ascii_lowercase:
        f = "isometric/" + pid + c + ".png"
        if os.path.exists(os.path.join(ROOT, f)): out.append(f)
        else: break
    return out
pipes = []
for p in info:
    pid = p["Pipe ID"]
    r = next((x for x in reg if x["Pipe ID"] == pid), {})
    isos = iso_files(pid)
    if not isos: errors.append(f"Missing isometric: isometric/{pid}.png (or {pid}a.png, {pid}b.png ...)")
    draw = {"view": None, "start": None, "main": [], "branches": [], "stubs": []}
    for x in drw:
        if x["Pipe ID"] != pid: continue
        nums = [[float(a) for a in q.split(",")] for q in txt(x["Points (x,y)"]).split(";")]
        el = x["Element"]
        if el == "view": draw["view"] = nums[0]
        elif el == "start": draw["start"] = nums[0]
        elif el == "main": draw["main"] = nums
        elif el == "branch": draw["branches"].append(nums)
        elif el == "stub": draw["stubs"].append(nums)
    if not draw["view"] or not draw["main"]: errors.append(f"{pid}: Drawing sheet needs 'view' and 'main' rows")
    locs = []
    for l in sorted([x for x in route if x["Pipe ID"] == pid], key=lambda x: float(x["Flow seq"])):
        shown = ids(l["Section B box(es) shown"]); src = ids(l["Finding Category source box(es)"])
        for s in shown:
            if s not in boxes.get(pid, {}): errors.append(f"{pid} {l['Location (Section A)']}: box {s} not in Section B")
        t = [{"method": txt(x["Method"]), "line": txt(x["Line Number (as recorded)"]), "ndt": txt(x["NDT Report No"]), "loc": txt(x["NDT Location"]),
              "tnom": txt(x["T_Nom (mm)"]), "tmin": txt(x["T_Min (mm)"]), "val": txt(x["Reading (mm)"]), "date": txt(x["Reading date"]),
              "wl": txt(x["% wall loss (as stated in report)"]), "rl": txt(x["Remaining Life (report)"]), "src": txt(x["Source in report"]), "note": txt(x["Note"])}
             for x in thk if x["Pipe ID"] == pid and x["Location (Section A)"] == l["Location (Section A)"]]
        locs.append({"seq": txt(l["Flow seq"]), "tag": txt(l["Location (Section A)"]),
                     "boxes": shown, "fc": worst(src, pid), "legend": ids(l["Section A legend"]),
                     "thk": t, "x": float(l["Drawing X"]), "y": float(l["Drawing Y"])})
    tags = {l["tag"] for l in locs}
    for x in thk:
        if x["Pipe ID"] == pid and x["Location (Section A)"] not in tags:
            errors.append(f"{pid}: Thickness location '{x['Location (Section A)']}' not found in Pipe Route")
    pipes.append({"id": pid, "status": txt(r.get("Status", "")), "pdf": "", "pid_pdf": "",  # source PDFs not included (confidential)
                  "iso": "../" + isos[0] if isos else "",
                  "isos": ["../" + f for f in isos],
                  "info": {k: txt(v) for k, v in p.items()}, "boxes": boxes.get(pid, {}), "locs": locs, "draw": draw})
network = [{k: txt(v) for k, v in n.items()} for n in net]
if errors:
    print("BUILD STOPPED - fix these first:"); [print("  -", e) for e in errors]; sys.exit(1)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("// generated by build_viewer.py " + datetime.datetime.now().strftime("%Y-%m-%d %H:%M") + " - do not edit\n")
    f.write("window.CUI_DATA = " + json.dumps({"pipes": pipes, "network": network}, ensure_ascii=False) + ";\n")
print(f"OK - {len(pipes)} pipe(s), {sum(len(p['locs']) for p in pipes)} locations, {len(network)} connections -> {OUT}")
