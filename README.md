# Makan or Meh? — Singapore Hawker Centre Rating Tracker

A website for Zumi's 2026 quest to visit and rate all 123 official hawker centres in Singapore.

**View it here:** https://cnabarrier.github.io/hawker-tracker/

## Goal

Turn Zumi's personal rating spreadsheet into a fun, easy-to-read public website, without asking her to change how she works:

1. **She keeps using her Google Sheet exactly as she does now.** She never has to touch the site or the code.
2. **The site updates itself** within a few minutes of her editing the sheet.
3. **A broken or half-typed sheet never reaches the site.** Every change is checked first, and the site keeps showing the last good data until the sheet is fixed.
4. **Anyone can use it on any device** (iPhone, Android such as Samsung, tablet, computer) with no login or app.
5. **It's easy to show**: a countdown slideshow of her ratings that fits phones (tall) and computers (wide) by itself.

All scores, notes and visit dates come from Zumi's own spreadsheet. The site is waiting on her approval, so for now it asks search engines not to list it (`noindex`).

## What's on the site

- **Welcome page**: what the bare link always opens, before any numbers. It includes:
  - an opener over her newest centre photos, woven with stills of her plates and of Zumi from 4ever's edits, which slowly cross-fade (slim bars show which photo is up; tap one to jump to it). The headline rises in line by line, a progress bar and count climb to her number of rated centres, with "Explore the ratings" and "Watch the visits" buttons and a receipt for her latest visit that opens its scorecard;
  - 01 "What's Makan or Meh?": three cards, The place (hawker centres, UNESCO 2020, all 123 centres and what most of her plates cost, from her dish list), The quest (Zumi, with a still of her eating and her public links) and The verdict (the two words, her grades laid out from Meh to Makan, the full scoring folded away);
  - a slowly drifting line of up to 24 real dishes from her visits, with a pause button;
  - 02 "On her plate": three dishes as paper tickets with what she paid and the centre's grade, a still of her plate where 4ever supplied one (those dishes come first), and "▶ Watch her taste it" when the dish has a moment in a video;
  - 03 "Recent stops": her three newest visits that have a photo, each opening its scorecard;
  - 04 "Watch the visits": the newest video plays in place, 3 more sit beside it, and a link goes to the full YouTube playlist;
  - 05 "Where next?": two doors, one out to Zumi (a still of her, her links, full streams, every visit video) and one into the ratings (Dashboard, Dishes, Countdown);
  - "Made possible by", crediting her sheet, Maskedsound, 4everhugging and her stream community;
  - one small line at the end crediting the photographers and the video stills, which opens the licence list.

  "▶ Relive the quest" in the opener plays her visits back as a movie on a map (full screen, with play, pause, skip and a slider): the trail draws itself to each centre in date order, the map glides in, the photo stands on its spot and the grade is stamped; it pulls back at the end of each month and shows the whole island at the end. It reads `data.json`, `geo.json`, `food.json`, `videos.json`, `stills.json` and `photos.json`, so new visits join by themselves. Same-day visits follow the order her videos went up (then the order inside a video) when every centre that day has one; otherwise the row order of Maskedsound's dish sheet, then her S/N. Past 32 stops only the first, the newest and her best get a full card, so it stays a few minutes. With reduced motion it steps from stop to stop with no gliding. `"quest": true` on a still in `stills.json` picks the photo for that centre; photos are always shown whole, never cropped. The same movie opens from "The journey so far" on the Dashboard. Its music is `assets/quest-song.mp3`. The song keeps a steady 83 beats a minute and the movie is planned on those beats (`RQ_SONG`, `rqBuild`): every stop lands on one of its clap beats, with a clap you see and hear, and the movie ends on the song's last hit, with a big "Makan!" stamp. So that every card stays about 4 seconds or longer, the song always goes from the end of the last chorus (beat 160) back 80 beats to the interlude, sings its second verse and chorus once more, and only then ends (about 3 minutes in all); when her visits outgrow that, it goes round again. A different song means new numbers in `RQ_SONG`. The captions under the map are `RQ_WORDS`: each line's beat, the words, and the English for a Japanese line. They are the lyrics the song was written from, not a transcript, so have someone who knows Japanese compare them with the singing. The CC button turns them off and the choice is remembered. The landing clap is `assets/quest-clap.mp3` (from the Fluid R3 soundfont by Frank Wen, CC BY 3.0, credited on the last panel; keep that credit); the speaker button turns it off and the choice is remembered. The map is a set of pictures in `assets/quest-map/` (see [Map in Relive the quest](#map-in-relive-the-quest) for whose data it is; keep the credit on the map).

  "🎁 2026 Wrapped" beside it opens her year in ten full-screen cards (tap, swipe or arrow keys): centres rated, dishes, most ordered, the most common price, biggest month, biggest meh, her favourite, her highest score and a summary to screenshot, with a link to the series. Everything is worked out from `data.json` and `food.json` each time it opens, for visits dated 2026 only; a card whose fact or photo is missing, or tied, is left out. The photos are hand-picked crops in `assets/wrapped/` (`WR_PIC` in `index.html` says which visit each is from). The same cards open from "The journey so far" on the Dashboard, beside Relive the quest. Both buttons hide themselves after January 2027.

  Sections after the opener rise gently into view as you scroll. With reduced motion, nothing moves and everything shows at once.

  `#welcome`, `#about` (and the older `#pitch`), the logo and the 🏠 Home tab (first in the tab bar on every other tab) open it too. A link to any other tab (`#dashboard`, `#map`, `#food`, …) skips it.
- **About the quest**: a short intro card at the top of the Dashboard (live counts, how scoring works, links to Zumi's public channels) with a link back to the welcome page.
- **Dashboard**: progress bar for all 123 centres, headline numbers, leaderboard with scorecard, "Find your hawker" picker, report card, "Worth a return trip" (every centre she graded A or above, as queue tickets with her own notes), the "Hawker turf war" (which of Singapore's five official regions holds the Golden Ladle: best average among sides with 3+ rated centres; tap a side to see it on the map), food diary, the "Makan or Meh?" game, highlights and tier count. The game has three modes: **Classic** (two centres, tap the one she scored higher), **Whose plate?** (a dish still from 4ever's edits and three centres; the wrong two are other rated centres with dishes, never one from the same visit video) and **Guess the price** (a dish still and a slider in 10¢ steps; right within 20% or 30¢, close within 40%; combos with "+" and dishes without a price are left out). The two photo modes invite people to watch the visit videos first (a link to the Home page's Watch the visits), and after each answer offer **▶ Watch this moment** (4ever's short clip in the photo viewer, so no YouTube ad; the visit video from that second if there is no clip) and **Watch the full visit on YouTube ↗**. Each mode's best score stays in the browser's own storage on that device; nothing is sent anywhere. (A Daily five mode was tried on 15 Dec 2026 and taken out the same night, since it repeated the other modes.)
- **Search**: a box in the header on every tab (press `/` to jump to it; on phones, the magnifying glass). It finds centres by name, short name, area, region, postcode, address, Zumi's notes or best time, and understands tier and status words like "A tier", "Must makan", "unrated" or "closed". Results are grouped Rated / Still to visit / Closed with her score and rank. Picking one opens its scorecard, or flies to it on the map if she hasn't rated it yet. A typo gets a "Did you mean" button, never a guessed result. A short wok-and-queue-ticket animation plays on the first search (Skip, Enter or the down arrow cut it short; it's off with reduced motion). The Full list keeps its own box, which uses the same matching, so the header box steps aside on that tab.
- **Full list**: all 123 centres in a sortable, searchable table, like her sheet.
- **Map & regions**: every centre pinned on a OneMap (Singapore Land Authority) map that you can zoom and drag, with tier-coloured pins for rated centres and region-coloured rings for centres still to visit, a "Find a centre or area" box that flies to the centre picked, filters for status, any mix of regions and any mix of grades (with Clear filters), centres still to visit grouped into numbered clusters while zoomed out (her rated pins are never grouped; Leaflet.markercluster from cdnjs), a Night market map style, and a "Region battle" ranking Singapore's five official regions by her average score. `#map` links straight to it.
- **Dishes she ate** (with a 📸 Photos badge on the tab): a **List | Photos** switch at the top. **Photos** (`#photos`; reached from the Home page's "Inside her visits" section and its "📸 See the photos" button, and from the Dashboard's "Photo albums" card) opens with a slideshow of her visits ("▶ Play the slideshow" runs every photo full screen), quick buttons to each visit, and Subscribe on YouTube / Follow on Twitch. Below it, one album per visit with a 4ever edit, newest first: a cover photo with her grade, then that visit's photos in the order they happen in the video (scenes, Zumi, and every dish and drink she had, with Masked's names and prices; a dish without a photo yet shows a "Photo to come" tile), with ‹ › arrows. Tap a photo to see it full size with a thumbnail strip, step through the album (arrows, arrow keys or swipe), or "▶ Watch from" that moment: the video plays inside the viewer, with Open on YouTube, Share this video (X or Copy link; it shares the YouTube video) and Subscribe, and it stops on Close or the next photo. Search covers the photos too ("redhill" finds Red Hill). `#photos/<video id>` opens a visit's album and `#photos/<video id>/<n>` a photo. The albums are built on every load from `food.json`, `stills.json` and `videos.json`; small 480px copies in `assets/stills/thumb/` keep the strips light. **List**: every dish from her hawker streams, grouped by centre (newest visit first) with the price she paid, searchable, with Food / Drinks filters and a few headline stats. The search reads common spellings of a dish as the same ("bihun", "bee hoon", "beehoon" and "mee hoon"; "kuay teow" and "kway teow"; "ckt"; joined or split words like "fishball"); the list lives in `DISH_VARIANTS` in `index.html` and only affects matching, never how Masked's names are shown (the header search's dish matches use it too). While a search is typed, one line above the list sums it up from the data, e.g. "Laksa: 3 dishes at 3 centres, $4.50–$5.00", following the Food / Drinks / On video chip. A search that finds nothing offers up to three "Did you mean" buttons from the words in her list ("laska" → Laksa), never guessed results. In a visit with stills from 4ever's edits, each dish has a square photo (tap to see it large, credited to him), and the dishes without one get a plain food or drink tile so the rows line up; "▶ On video" shows just those visits. Each centre's scorecard also lists what she ate there. The dish list is compiled by **Maskedsound** from Zumi's stream VODs, in her own Google Sheet (Zumi approved it). `#food` links straight to it.
- **Album share links**: `newton/` is a tiny page that gives the Newton album its own link preview (picture, title and words) and sends people straight on to `#photos/H3UiFuMTrpA`, since link previews ignore everything after the `#`. Made by `scripts/build_share.py`; add an album to its list to give it one too.
- **Cleaning days**: NEA's published cleaning and works closures. A centre that is closed now, or closes within the next 14 days, shows one short line on its scorecard and its Full list row (for example "🧹 Closed for cleaning until 18 Dec (NEA)" or "🧹 Scheduled cleaning: 21–23 Dec (NEA)", with NEA's own remark under it when it has one), and Find your hawker's picks and the roll's ticket show a "Closed today" tag. Dates are worked out in Singapore time. A line under the Full list says how far ahead NEA has published. Nothing shows when there's nothing coming up, for closed centres, or if `closures.json` can't be loaded.
- **Countdown show**: a slideshow styled like a hawker stall's "NOW SERVING" queue board, with a short quick recap and a full last-to-first countdown.

### Map in Relive the quest

`assets/quest-map/` holds one drawing of Singapore, cut into pictures at three sizes: `a` (the whole region), `b` (the island) and `c` (close up). The page loads only the ones the camera needs. It was drawn in this site's own colours from open data in December 2026:

- **Main roads, streets and the shores around Singapore**: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), Open Database License (ODbL), by way of the road files in [CheePheng/Flagdown](https://github.com/CheePheng/Flagdown) and [simplyblurbs/juzcycle](https://github.com/simplyblurbs/juzcycle) and the npm package [@geo-maps/earth-lands-50m](https://www.npmjs.com/package/@geo-maps/earth-lands-50m). Roads outside Singapore are cut down to the main ones and the far shores are rounded off.
- **Coastline and reservoirs, end of 2025**: [Singapore historic coastlines 2003–2025](https://github.com/kush0511/singapore-historic-coastlines) (v1.0.0) by kush0511, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), restyled here. Contains information from National Map Polygon (Singapore Land Authority) accessed on 2 December 2026 from data.gov.sg, and modified Copernicus Sentinel data 2015–2026. Landsat imagery courtesy of the U.S. Geological Survey.
- **Parks and nature reserves**: NParks Parks and Nature Reserves, from data.gov.sg.
- **The pale green areas**: Urban Redevelopment Authority planning areas (Western and Central Water Catchment, Mandai, Lim Chu Kang, North-Eastern Islands), from data.gov.sg. They mark those areas, not the exact edge of the forest.

The data.gov.sg datasets are made available under the terms of the [Singapore Open Data Licence version 1.0](https://data.gov.sg/open-data-licence). This is not an official map.

## How it works

```
Zumi's Google Sheet ──(every 45 s)──> scripts/sync.py ──checks──> data.json ──> index.html (GitHub Pages)
                                         │
                                         └── on a failed check: nothing is published, a GitHub issue explains why
Masked's dish sheet ──(every 45 s)──> scripts/sync.py ──checks──> food.json ──> index.html (Dishes tab, scorecards)
NEA's cleaning dates ──(every 6 h)──> scripts/sync.py ──checks──> closures.json ──> index.html (scorecards, Full list, Find your hawker)
  (data.gov.sg)
```

The two sheets are synced independently: a problem in one never holds up the other, and each has its own GitHub issue. NEA's cleaning dates are downloaded in the background, so they never hold up either sheet; they are committed only when NEA's dates change, and a download that fails a check keeps the last good file and raises a "Cleaning dates paused: NEA's data needs a look" issue.

| File | What it does |
|---|---|
| `index.html` | The whole website in one file (HTML, CSS and JavaScript, no build step; the Map tab loads Leaflet from cdnjs the first time it's opened). Loads `data.json` and falls back to a built-in copy of the data if that fails. While open, it checks for new data every 3 minutes; new ratings are worked into every tab in place, with no reload, and a short "Just in" note shows. New dishes still offer a Refresh button. |
| `data.json` | The published ratings. Only the sync writes it, so don't edit it by hand. |
| `scripts/build_data.py` | Converts the downloaded workbook into `data.json` format and runs every check (totals add up, rank letter matches total, scores 0–10, real dates, no missing or duplicate rows). |
| `scripts/sync.py` | Downloads the sheet, runs the converter, and commits `data.json` only when the same change is seen on two polls in a row. Refuses big drops in rated centres unless forced. |
| `scripts/test_build_data.py` | Unit tests for the converter (run before every sync). |
| `food.json` | The published dish list. Only the sync writes it. |
| `scripts/build_food.py` | Converts Masked's dish sheet (read as CSV, matched by column heading) into `food.json`. Her centre names are linked to Zumi's list through a hand-checked `ALIASES` map, never by guessing; Whampoa Makan Place is split by stall into Blk 90 and Blks 91/92. A centre that isn't in the map yet still shows, without a scorecard link, and the sync logs a note to add it. |
| `scripts/test_build_food.py` | Unit tests for the dish converter. |
| `videos.json` | Videos of Zumi's hawker visits, from the Makan or Meh playlist on Zumi's YouTube channel; `"by"` names a video's editor (**4everhugging** on the earlier ones) once confirmed in `EDITORS` in `scripts/build_videos.py`, and a video without it is credited to Zumi's Makan or Meh series: one video per centre visit, with its length and chapters. Shown as a tap-to-play card on the scorecards and the Dishes tab. Linked, never hosted. Without the file, nothing shows. |
| `scripts/build_videos.py` | Builds `videos.json` from the playlist (`python scripts/build_videos.py`); the sync runs it once per run, so new edits appear by themselves. A video is matched to a centre by name in its title, then its description, never guessed; one that names no centre, or two, raises a "New video needs a centre" issue and is added to `VIDEO_CENTRES` by hand. Chapters come from the timestamps in the description. The playlist feed only shows the newest 15, so each run merges and never drops a known video. |
| `scripts/test_build_videos.py` | Unit tests for the video matcher. |
| `moments.csv` | When Zumi tastes each dish in 4ever's edits: a YouTube link with the time, the dish exactly as Masked names it, an optional stall, and the **evidence** (the caption line at that moment). Times are only added where the video's captions show her trying that dish; anything unclear is left out. |
| `scripts/build_moments.py` | Applies `moments.csv` (or a Google Sheet with the same headings, if `MOMENTS_ID` is set in `scripts/sync.py`) to Masked's dishes on every sync. Each matched dish in `food.json` gets `"w": [video id, seconds]` and shows a ▶ time button that jumps the video there (YouTube IFrame Player API). A row whose video isn't in the playlist, or whose dish doesn't match exactly one of Masked's dishes at that centre, is left out and raises a "Video moments sheet needs a look" issue. |
| `scripts/test_build_moments.py` | Unit tests for the moments sheet and its sync step. |
| `stills.json` | Hand-kept frames from Zumi's visit videos, mostly 4ever's edits (files in `assets/stills/`): the ones he sent for the welcome page, plus dish frames we took from his edits with his OK (31 Oct 2026), each checked to show that dish. Dish stills marked `"home": true` are the ones the welcome page uses; the Dishes tab shows them all. A dish frame is filed under that dish's tasting moment (`"<video id>@<seconds>"`, as in `food.json`), so it can only ever show on the dish it is of. A dish with no tasting moment of its own (most drinks), or one sharing a moment with another dish, has its frame filed under the second it comes from, with `"dish"` naming it exactly as Masked does, and shows only on that dish in a visit from that video; a frame of Zumi is filed under the video and second it comes from, which gives its "Zumi at <centre>" caption. Scene frames (`"kind": "scene"`, from 1 Nov 2026, with 4ever's and Masked's OK for stills from the videos) show the visit itself and carry a short factual `"cap"`; `"cover": true` picks an album's cover on the Photos view. Every still needs a 480px copy at the same name in `assets/stills/thumb/`. The first Zumi frame is the Zumi door, the second is The quest. Without the file, the page shows centre photos and a plain red door. |
| `closures.json` | NEA's cleaning and works closures for her centres, from now on (keyed by her S/N), and `upto`, the last cleaning date NEA has published. Only the sync (or `scripts/build_closures.py`) writes it. Without it, nothing about closures shows. |
| `scripts/build_closures.py` | Builds `closures.json` from NEA's "Dates of Hawker Centres Closure" on data.gov.sg (`python scripts/build_closures.py`). A centre is matched to NEA's row by the postal code(s) in her address (after `POSTAL_FIXES`), never guessed: no match or more than one is left out and raises the issue; hand-checked exceptions go in `SKIP` (Bukit Timah Market, closed for redevelopment) and `MATCH`. A date NEA hasn't fixed ("TBC") is left out. The download is refused if it has too few rows, a missing column, an unreadable date or a closure that ends before it starts. The sync runs it at most every 6 hours. |
| `scripts/test_build_closures.py`, `scripts/test_sync_closures.py` | Unit tests for the closures builder and for the sync's 6-hour check and commit-only-on-change. |
| `geo.json` | Where each centre is and its official region, for the Map tab. Written by `scripts/build_geo.py`, not by hand. |
| `scripts/build_geo.py` | Builds `geo.json`. Keeps a location only when NEA's hawker centre list (data.gov.sg) and OneMap agree within 150 m, and takes the region from URA's Master Plan 2019 boundaries. Anything it can't confirm is left off the map and listed. Run it by hand when her list gains a centre. |
| `scripts/test_build_geo.py` | Unit tests for the locations builder. |
| `.github/workflows/sync-sheet.yml` | Runs the sync on GitHub Actions: polls for 30 minutes, then queues the next run so it keeps going. |

## Running locally

```bash
pip install openpyxl==3.1.5

# Tests
python -m unittest discover -s scripts

# One-off sync into data.json (no git, no publishing)
python scripts/sync.py --once --no-git

# Rebuild the map locations (only needed when her list gains or renames a centre)
python scripts/build_geo.py

# View the site (data.json needs a web server, not file://)
python -m http.server 8000   # then open http://localhost:8000
```
