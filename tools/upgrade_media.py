#!/usr/bin/env python3
"""
SOL media helper. Run it from the SOL folder:

    python3 tools/upgrade_media.py            # 4K photos + thumbnails + missing recordings
    python3 tools/upgrade_media.py --thumbs   # only (re)build images/thumbs from images/

What it does, for every entry in the files json/sol.json lists:
  * If the reference photo comes from Wikimedia Commons (imageLink) and the file in images/ is
    smaller than 3840 px, it downloads the 3840 px version (or the original, if smaller).
  * It writes a 900 px copy of every photo into images/thumbs/ (used by the grids).
  * If an entry has an "audio" block with a Commons "link" but no file in music/, it downloads
    the recording and converts it to mp3 (needs ffmpeg).

It uses only the Python standard library. Resizing uses Pillow if installed, otherwise macOS 'sips'.
Wikimedia asks for gentle use, so it pauses between downloads and waits when asked to slow down.
"""
import hashlib, json, os, shutil, subprocess, sys, time, urllib.parse, urllib.request, urllib.error

UA = "SOL-media-helper/1.0 (personal static site; https://github.com)"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG, THUMB, MUSIC = os.path.join(ROOT, "images"), os.path.join(ROOT, "images", "thumbs"), os.path.join(ROOT, "music")

try:
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
except ImportError:
    Image = None

def size_of(path):
    if Image:
        with Image.open(path) as im: return im.size
    if shutil.which("sips"):
        out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", path], capture_output=True, text=True).stdout
        nums = [int(l.split(":")[1]) for l in out.splitlines() if "pixel" in l]
        return tuple(nums) if len(nums) == 2 else (0, 0)
    return (0, 0)

def resize(src, dst, longest, quality):
    if Image:
        with Image.open(src) as im:
            im = im.convert("RGB"); im.thumbnail((longest, longest), Image.LANCZOS)
            im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True)
    elif shutil.which("sips"):
        shutil.copy(src, dst)
        subprocess.run(["sips", "-Z", str(longest), "-s", "format", "jpeg", "-s", "formatOptions", str(quality), dst], capture_output=True)
    else:
        sys.exit("Install Pillow (pip3 install Pillow) or run on macOS to resize images.")

def fetch(url, dst):
    for attempt in range(8):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as r, open(dst, "wb") as f:
                shutil.copyfileobj(r, f)
            return True
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = int(e.headers.get("Retry-After", "60") or 60)
                print(f"   Wikimedia asks to slow down; waiting {wait}s"); time.sleep(wait + 2); continue
            if e.code in (400, 404): return False
            time.sleep(10)
        except Exception as e:
            print("   ", e); time.sleep(10)
    return False

def commons_file(link):
    return urllib.parse.unquote(link.split("File:", 1)[1]).replace(" ", "_") if link and "File:" in link else None

def thumb_url(fname, width=3840):
    h = hashlib.md5(fname.encode()).hexdigest(); q = urllib.parse.quote(fname)
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{q}"

def main():
    only_thumbs = "--thumbs" in sys.argv
    os.makedirs(THUMB, exist_ok=True); os.makedirs(MUSIC, exist_ok=True)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from sol_json import read, entry_files, lived_files
    entries = [e for f in entry_files() for e in read(f)]
    lived = {r.get("entry"): r for f in lived_files() for r in read(f)}
    for e in entries:
        for p in [e.get("image"), (lived.get(e["id"]) or {}).get("image")]:
            if not p: continue
            path = os.path.join(ROOT, p.lstrip("/"))
            if not only_thumbs and p == e.get("image"):
                f = commons_file(e.get("imageLink"))
                if f and (not os.path.exists(path) or max(size_of(path)) < 3800):
                    print("4K photo:", e["id"])
                    tmp = path + ".part"
                    if fetch(thumb_url(f), tmp) or fetch("https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(f), tmp):
                        resize(tmp, path, 3840, 84); os.remove(tmp)
                    elif os.path.exists(tmp): os.remove(tmp)
                    time.sleep(2)
            if os.path.exists(path):
                tp = os.path.join(ROOT, p.lstrip("/").replace("images/", "images/thumbs/", 1)); os.makedirs(os.path.dirname(tp), exist_ok=True)
                resize(path, tp, 900, 80)
        a = e.get("audio") or e.get("audioToFetch")
        if not only_thumbs and a and a.get("link") and a.get("src"):
            dst = os.path.join(ROOT, a["src"].lstrip("/"))
            f = commons_file(a["link"])
            if f and not os.path.exists(dst):
                if not shutil.which("ffmpeg"):
                    print("   skip recording (install ffmpeg to convert):", e["id"]); continue
                print("recording:", e["id"])
                tmp = dst + ".src"
                if fetch("https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(f), tmp):
                    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-t", "240", "-ac", "2", "-b:a", "160k", dst])
                    os.remove(tmp)
                time.sleep(2)
    # recordings that arrived move from "audioToFetch" to "audio", so their Listen buttons appear
    from sol_json import write
    for f in entry_files():
        items = read(f); changed = False
        for e in items:
            a = e.get("audioToFetch")
            if a and a.get("src") and os.path.exists(os.path.join(ROOT, a["src"].lstrip("/"))):
                e["audio"] = e.pop("audioToFetch"); changed = True; print("recording ready:", e["id"])
        if changed: write(f, items)
    print("Done.")

if __name__ == "__main__":
    main()
