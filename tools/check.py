#!/usr/bin/env python3
"""
Checks the whole site before you push: every file named in json/sol.json exists and is valid JSON,
ids are unique, links between entries point somewhere, and every photograph and recording is in its folder.

    python3 tools/check.py

Problems are listed with the file they are in. Nothing is changed.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sol_json import ROOT, path, read, main_file, listed

problems, notes = [], []
def bad(where, msg): problems.append(f"{where}: {msg}")
def note(where, msg): notes.append(f"{where}: {msg}")

try:
    main = main_file()
except Exception as e:
    print("json/sol.json cannot be read:", e); sys.exit(1)

loaded = {}
for key, val in main.items():
    if key.startswith("_"): continue
    for p in listed(val):
        if not os.path.exists(path(p)):
            bad("json/sol.json", f'"{key}" names {p}, which does not exist'); continue
        try: loaded[p] = read(p)
        except json.JSONDecodeError as e: bad(p, f"not valid JSON, line {e.lineno} column {e.colno}: {e.msg}")

def get(key, default):
    vals = [loaded[p] for p in listed(main.get(key)) if p in loaded]
    if not vals: return default
    return vals[0] if isinstance(main.get(key), str) else [x for v in vals for x in v]

settings = get("settings", {})
types = {t["id"] for t in get("types", [])}
periods = {p["id"] for p in get("periods", [])}
entries, seen, where_of = [], {}, {}
for p in listed(main.get("entries")):
    for i, e in enumerate(loaded.get(p, []) or []):
        w = f"{p} item {i+1}"
        if not isinstance(e, dict) or not e.get("id"): bad(w, "has no id"); continue
        if e["id"] in seen: bad(w, f'id "{e["id"]}" is already used in {seen[e["id"]]}'); continue
        seen[e["id"]] = p; where_of[e["id"]] = p; entries.append(e)
ids = set(seen)

for e in entries:
    w = f'{where_of[e["id"]]} "{e["id"]}"'
    if not e.get("title"): bad(w, "has no title")
    if e.get("type") not in types: bad(w, f'type "{e.get("type")}" is not in types.json')
    if e.get("period") and e["period"] not in periods: bad(w, f'period "{e["period"]}" is not in periods.json')
    if e.get("culture") and e["culture"] not in ids: bad(w, f'culture "{e["culture"]}" is not an entry id')
    if "imageFocus" in e and not (type(e["imageFocus"]) in (int, float) and 0 <= e["imageFocus"] <= 100):
        bad(w, "imageFocus must be a percentage between 0 and 100")
    for r in e.get("related") or []:
        if r not in ids: bad(w, f'related "{r}" is not an entry id')
    if (e.get("lat") is None) != (e.get("lng") is None): bad(w, "has only one of lat and lng")
    img = e.get("image")
    if img:
        if not os.path.exists(path(img)): bad(w, f"photograph {img} is missing")
        elif not os.path.exists(path(img.replace("images/", "images/thumbs/", 1))):
            note(w, "no small copy in images/thumbs yet (run: python3 tools/upgrade_media.py --thumbs)")
    else: note(w, "has no photograph")
    a = e.get("audio")
    if a and a.get("src") and not os.path.exists(path(a["src"])):
        bad(w, f'recording {a["src"]} is missing from the music folder')
    if e.get("audioToFetch"): note(w, "has a recording waiting to be fetched (python3 tools/upgrade_media.py)")

for p in listed(main.get("lived")):
    for i, r in enumerate(loaded.get(p, []) or []):
        w = f"{p} item {i+1}"
        if r.get("entry") not in ids: bad(w, f'entry "{r.get("entry")}" is not an entry id')
        if r.get("image") and not os.path.exists(path(r["image"])): bad(w, f'photograph {r["image"]} is missing')

for c in get("collections", []):
    if not c.get("id") or not c.get("title"): bad("collections", f"a collection without id or title: {c}")
    for key in ("items", "exclude"):
        for entry in listed(c.get(key) or []):
            if entry not in ids: bad(c.get("id"), f'{key} references unknown entry "{entry}"')
for b in get("beliefs", []):
    if isinstance(b, dict) and b.get("example") and b["example"] not in ids: bad("beliefs", f'example "{b["example"]}" is not an entry id')
home = settings.get("home", {})
for i in [home.get("leadExperience")] + list(home.get("experiences") or []) + list(home.get("featured") or []):
    if i and i not in ids: bad("settings home", f'"{i}" is not an entry id')
recorded = {e["id"] for e in entries if (e.get("audio") or {}).get("src")}
if os.path.isfile(path("assets/waveforms.json")):
    try:
        waves = read("assets/waveforms.json")
        for e in entries:
            if e["id"] not in recorded: continue
            src = e["audio"]["src"]
            wave = waves.get(src)
            if not wave:
                note(src, "run python3 tools/waveforms.py to generate a waveform")
            elif not wave.get("peaks") or not wave.get("seconds"):
                bad(src, "empty waveform or duration")
    except json.JSONDecodeError as exc:
        bad("assets/waveforms.json", str(exc))
for i in home.get("recordings") or []:
    if i not in recorded: bad("settings home", f'"{i}" has no recording')
for i in (settings.get("lifetime") or {}).get("ahead") or []:
    if i not in ids: bad("settings lifetime", f'"{i}" is not an entry id')
m = settings.get("music") or {}
if m.get("src") and not os.path.exists(path(m["src"])): bad("settings music", f'{m["src"]} is missing')

print(f"{len(entries)} entries in {len(listed(main.get('entries')))} files, "
      f"{sum(1 for e in entries if e.get('image'))} with an image, {len(recorded)} with audio.")
if notes and "-v" in sys.argv:
    print("\nWorth knowing:"); [print("  ", n) for n in notes]
elif notes:
    print(f"{len(notes)} small notes (add -v to list them).")
if problems:
    print("\nProblems to fix:"); [print("  ", p) for p in problems]; sys.exit(1)
print("Everything is in place.")
