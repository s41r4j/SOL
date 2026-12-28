# SOL, Salt of Life

A digital atlas of the cultures, arts, places and experiences that make life worth living.

The site is static: no build step, no server, no accounts. Visitors can read and explore; nothing can be uploaded or edited from the site itself. You never need to touch `index.html` to add or change content: everything lives in the `json`, `images` and `music` folders.

See [the research notes](RESEARCH.md) for the latest additions, editorial choices and media credits.

## What is in this folder

```
index.html              the whole site (design and code); you do not need to edit it
json/
  sol.json              the main file: it lists every other json file the site reads
  settings.json         name, wording, home-page picks, My lifetime intro, About page, background music
  beliefs.json          What SOL believes, on the home page
  types.json            the kinds of entry (Cultures, Art, Music…) and their colours
  periods.json          periods of origin used by the filters
  regions.json          world regions used by the filters
  collections.json      the collections and the rules that fill them
  entries/
    cultures.json       one file per kind of entry
    art.json
    music.json
    food.json
    architecture.json
    nature.json
    festivals.json
    philosophy.json
    experiences.json
  lived.json            what you have lived: date, place, your photo and a note (starts empty)
  demo.json             three demo "lived" records to show how My lifetime looks
images/                 photographs: <id>-1.jpg is the tradition (up to 3840 px)
images/thumbs/          900 px copies used in grids, so pages stay fast
images/demo/            the demo "my experience" photographs
music/                  sol-ambient.mp3 (background music) and recordings, as <id>.mp3
tools/                  check.py (checks everything before you push), upgrade_media.py (4K photos)
assets/                 map library (Leaflet), map boundaries (world and India)
.pages.yml              optional admin forms for Pages CMS
```

## How the json files fit together

`json/sol.json` is the only file the site looks for. It names the others, like Lego bricks:

```json
{
  "settings": "json/settings.json",
  "beliefs": "json/beliefs.json",
  "types": "json/types.json",
  "periods": "json/periods.json",
  "regions": "json/regions.json",
  "collections": ["json/collections.json"],
  "entries": ["json/entries/cultures.json", "json/entries/art.json", "..."],
  "lived": ["json/lived.json", "json/demo.json"]
}
```

- Where a value is a list, every file in it is read and joined together, in order.
- **To add a brick,** create a new file and add its path to the right list. For example, put next year's additions in `json/entries/2027.json` (a list of entries, any kinds mixed) and add `"json/entries/2027.json"` to `"entries"`.
- **To remove the demos,** delete the line `"json/demo.json"` from `"lived"` (and, if you like, the file and the `images/demo` folder).
- If a listed file is missing or has a typing mistake, the site still opens without it, and `python3 tools/check.py` tells you which file and which line.

## Work on it on your computer

From inside this folder, run:

```
python3 -m http.server
```

then open http://localhost:8000. Edit any json file in a text editor (VS Code shows JSON mistakes as you type), save, and reload the page. Opening `index.html` directly (a `file://` address) will not work, because browsers block a page opened that way from reading the json files.

Before you push, run the checker:

```
python3 tools/check.py        # add -v to also list entries without photos and similar notes, --links to find source pages that are gone
```

It confirms that every file listed in `sol.json` exists and is valid JSON, that ids are unique, that links between entries point somewhere, and that every photograph and recording is in its folder.

## Publish on GitHub Pages

1. Create a repository and upload everything in this folder (keep the folder structure).
2. In the repository, open Settings, then Pages. Under "Build and deployment", choose "Deploy from a branch", branch `main`, folder `/ (root)`.
3. After a minute the site is live at `https://<your-username>.github.io/<repository>/`.

## Add or change an entry

Entries live in `json/entries/`. Each file is a list; each entry looks like this (only `id`, `type`, `title` and `summary` are required):

```json
{
  "id": "kanchipuram-silk",
  "type": "art",
  "title": "Kanchipuram silk",
  "local": "காஞ்சிப் பட்டு",
  "culture": "tamil",
  "tags": ["craft"],
  "regions": ["South Asia"],
  "places": ["India"],
  "lat": 12.8342, "lng": 79.7036,
  "period": "medieval",
  "summary": "Heavy mulberry-silk saris whose contrasting borders are interlocked into the body by hand.",
  "image": "images/kanchipuram-silk-1.jpg",
  "imageCredit": "Photographer name",
  "imageLicense": "CC BY 2.0",
  "imageLink": "https://commons.wikimedia.org/wiki/File:...",
  "facts": [
    {"label": "Began", "value": "Centuries old"},
    {"label": "Recognition", "value": "GI tag, 2005"}
  ],
  "story": "First paragraph of the story.\n\nSecond paragraph.",
  "sources": [{"label": "Wikipedia", "url": "https://en.wikipedia.org/wiki/Kanchipuram_silk_sari"}]
}
```

- `id` is lowercase words joined by hyphens. It appears in the page address, so do not change it once published.
- `type` is one of: `culture`, `art`, `music`, `food`, `arch`, `nature`, `festival`, `philosophy`, `experience`. It decides the colour, label and filters, not which file the entry sits in.
- `period` is one of: `ancient`, `medieval`, `early-modern`, `modern`, `timeless`.
- `lat` and `lng`: right-click a place in Google Maps and click the numbers to copy them. They also make the Google Maps link appear.
- `tags` place an entry in collections: `painting`, `craft`, `instrument`, `classical`, `singing`, `dance`, `food`, `growing`, `nature`.
- To hide an entry without deleting it, add `"hidden": true`.
- To add a recording, put an mp3 in `music/` and add `"audio": {"src": "music/kora.mp3", "title": "Kora solo", "credit": "Performer", "license": "CC BY-SA 4.0", "link": "https://..."}`. A Listen player then appears on the entry page, and a Listen button on its photograph in every collection.
- `"audioToFetch"` has the same shape as `"audio"` and marks a recording that is not downloaded yet, so no button shows. `python3 tools/upgrade_media.py` fetches it and renames it to `"audio"`.

Use an optional numeric `imageFocus` between 0 (top) and 100 (bottom) to adjust the vertical crop of a thumbnail. The full image remains unchanged.

## Home page photographs

Set `home.featured` in `json/settings.json` to an ordered list of entry IDs. The first photograph opens the site. Visitors can use the arrows or swipe to browse the others. If none of those entries have photographs, SOL uses the first five photographed entries in the atlas.

## When you have lived something

Add a record to `json/lived.json` and your photo to `images/`:

```json
[
  {
    "entry": "kanchipuram-silk",
    "date": "2026-01-14",
    "place": "Kanchipuram",
    "note": "A few words about the day.",
    "image": "images/kanchipuram-silk-2.jpg"
  }
]
```

It then shows as the second photograph on the entry page and in My lifetime. Your photos can be any size; a 900-pixel copy with the same name in `images/thumbs/` makes grids faster (`python3 tools/upgrade_media.py --thumbs` makes them for you).

To include a memory on the journal map, add numeric `lat` and `lng` fields to that record. These coordinates describe where you experienced it. Use a general area for privacy or omit the fields to leave the memory off the map. The demo pins are illustrative.

## Collections

`json/collections.json` is a list. Each collection gathers every entry that matches any of its rules:

```json
{
  "id": "instruments",
  "title": "Musical instruments",
  "intro": "One or two sentences shown at the top.",
  "types": ["music"],
  "tags": ["instrument"],
  "cost": "Free",
  "items": ["kora", "oud"],
  "exclude": ["qawwali"]
}
```

Use only the rules you need: `types` (every entry of these kinds), `tags` (every entry with any of these tags), `cost`, `items` (these exact entries) and `exclude` (leave these out).

## Listening room

The listening room at `#/listen` lists every visible entry with an `audio.src`. A link such as `#/listen?track=koto` opens a particular recording. Use `audio.listenFor` for a short listening prompt. Set `home.recordings` in `json/settings.json` to choose which entry IDs appear first. The homepage features the first three.

Search by title, performer, instrument or place. Tap, click or drag on a waveform to play from that point. With the slider focused, use the arrow keys or Home and End. The player loads one selected file into memory to support seeking on hosts without HTTP byte ranges. Larger files may take a moment to start. Set `audio.transcoded` to true when converting source audio to MP3.

Run `python3 tools/waveforms.py` after changing the recordings to rebuild the small waveform and duration index in `assets/waveforms.json`. This optional step uses FFmpeg. Playback still works without the index.

## Background music

`music/sol-ambient.mp3` is an ambient piano piece made for SOL. It loops without a gap. The settings are in `json/settings.json`:

```json
"music": {
  "src": "music/sol-ambient.mp3",
  "title": "Salt of Life, an ambient piano piece",
  "loopSeconds": 185.806463,
  "volume": 0.32,
  "on": true
}
```

- With `"on": true` the music fades in on the first click, tap or key press. Visitors can switch it off with Ambience in the header, and the site remembers their choice.
- It steps aside automatically while a recording on an entry page is playing.
- To use another track, put it in `music/` and change `src`. Set `loopSeconds` to the track's exact length in seconds for a gapless loop, or remove that line to loop the whole file.
- To have no music, remove the whole `"music"` block.

The piece was composed and rendered for this site with the GeneralUser GS piano sound (free for use in music).

## Three ways to update it

1. **On your computer.** Edit the json files, check with `python3 tools/check.py`, look at it with `python3 -m http.server`, then commit and push with Git or GitHub Desktop.
2. **On GitHub.** Open a file in `json/` on github.com, click the pencil, edit, commit. Upload photos into `images/` with "Add file".
3. **Pages CMS (an admin with forms).** Go to https://app.pagescms.org, sign in with GitHub and open this repository. `.pages.yml` already describes every file, so you get a form for each one and a library for `images/` and `music/`. Each save is a commit. If you add a new entries file, add a matching block to `.pages.yml` too (copy one of the `entries-…` blocks and change its name and path).

## 4K photographs and recordings

`tools/upgrade_media.py` upgrades every Wikimedia Commons photo in the atlas to its 3840-pixel (4K) version, rebuilds the thumbnails, and downloads any recordings that are listed but missing from `music/`. Run it from this folder:

```
python3 tools/upgrade_media.py
python3 tools/upgrade_media.py --thumbs     # only rebuild the 900-pixel copies
```

It needs only Python 3 (Pillow or macOS `sips` for resizing, and `ffmpeg` for recordings). It is polite to Wikimedia: it pauses between downloads and waits whenever asked to slow down.

## Map

The map draws its own boundaries (no outside map service). World boundaries come from Natural Earth via the `world-atlas` package. India is drawn with its official outline, states and districts from the India Maps Data project; districts appear as you zoom in. That India dataset states no licence (its author says it was gathered from public sources), so check you are comfortable with it, or swap in another file at `assets/india.json` with the same `states` and `districts` layers. Leaflet is BSD-2-Clause; world-atlas is ISC; Natural Earth is public domain.
