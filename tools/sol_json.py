"""Reads SOL's json folder the same way the website does. Used by the other tools."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def path(p):
    return os.path.join(ROOT, p.lstrip("/"))

def read(p):
    with open(path(p), encoding="utf-8") as f:
        return json.load(f)

def write(p, obj):
    with open(path(p), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2); f.write("\n")

def main_file():
    return read("json/sol.json")

def listed(value):
    return [value] if isinstance(value, str) else list(value or [])

def entry_files():
    return listed(main_file().get("entries"))

def lived_files():
    return listed(main_file().get("lived"))
