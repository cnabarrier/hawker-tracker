"""Build closures.json: NEA's published cleaning and works closures for the centres on Zumi's list.

Source: NEA's "Dates of Hawker Centres Closure" on data.gov.sg (d_bda4baa634dd1cc7a6c7cad5f19e2d68), read through
the open poll-download endpoint (the main data.gov.sg site sits behind a bot check). Each row is one centre with its
four quarterly cleaning closures (q1..q4) and one "other works" closure (repairs and redecoration and the like).

Rules, so the site never shows a guessed date or a date on the wrong centre:
  * A centre is matched to NEA's row by postal code: the code(s) in her address (after build_data's POSTAL_FIXES)
    against the code(s) in NEA's address. A centre with no matching row, or more than one, is left out and reported.
    Special cases go in SKIP or MATCH below, by hand.
  * A date NEA hasn't fixed yet ("TBC") can't be shown, so that closure is left out (and logged).
  * The whole download is refused (ClosureError) if it looks broken: too few rows, a column missing, a date that
    can't be read, or a closure that ends before it starts. The sync then keeps the last good closures.json.

closures.json keeps only closures ending yesterday (Singapore time) or later:
  {"fetched": "<UTC time>", "src": "<dataset page>", "upto": "<last cleaning date NEA has published>",
   "c": {"<her S/N>": [{"s": "2026-12-14", "e": "2026-12-18", "k": "clean" | "works", "note": "<NEA's remark>"}]}}
"note" is there only when NEA's remark is real text.

Run by hand (network, read-only apart from writing closures.json):  python scripts/build_closures.py
The sync (scripts/sync.py) runs it by itself at most every 6 hours.
"""
import csv
import datetime as dt
import io
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_data import fix_postal  # noqa: E402

DATASET = "d_bda4baa634dd1cc7a6c7cad5f19e2d68"
POLL = "https://api-open.data.gov.sg/v1/public/api/datasets/{}/poll-download"
SRC = f"https://data.gov.sg/datasets/{DATASET}/view"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "closures.json")
SGT = dt.timezone(dt.timedelta(hours=8))

MIN_ROWS = 100
QUARTERS = ["q1", "q2", "q3", "q4"]
REQUIRED = ["name", "address_myenv", "other_works_startdate", "other_works_enddate", "remarks_other_works"] + [
    f"{q}_{f}" for q in QUARTERS for f in ("cleaningstartdate", "cleaningenddate")] + [f"remarks_{q}" for q in QUARTERS]
EMPTY = {"", "na", "nil", "n/a"}
DATE_RE = re.compile(r"(\d{1,2})/(\d{1,2})/(\d{4})")
NEA_POSTAL_RE = re.compile(r"(?<!\d)\d{6}(?!\d)")
HER_POSTAL_RE = re.compile(r"S\(([\d/ ]+)\)")   # "S(560160)" or "S(560160/560162)"

# Her centres that are left out on purpose: her S/N -> why. Nothing is shown for them.
SKIP = {
    # Bukit Timah Market is closed for redevelopment (NEA: till 2029, tentative). Her address for it is that note,
    # with no postal code, and the site already shows it as closed, so there is nothing to add.
    6: "closed for redevelopment; her address has no postal code and the site already says it is closed",
}

# Her centres whose address can't be matched by its own postal code, but which a person has checked against NEA's
# list: her S/N -> the postal code in NEA's address to use instead. Empty for now: every open centre matches by its
# own postal code. (Old Airport Road Food Centre needs no entry here: build_data's POSTAL_FIXES already corrects
# her sheet's code for it to 390051, which is NEA's "Old Airport Road Blk 51" row.)
MATCH = {}


class ClosureError(Exception):
    pass


def today_sgt():
    return dt.datetime.now(SGT).date()


def parse_date(value, where):
    """A date, None for an empty cell (NA/nil), or "TBC". Anything else raises ClosureError."""
    v = (value or "").strip()
    if v.lower() in EMPTY:
        return None
    if v.upper() == "TBC":
        return "TBC"
    m = DATE_RE.fullmatch(v)
    if m:
        try:
            return dt.date(int(m[3]), int(m[2]), int(m[1]))
        except ValueError:
            pass
    raise ClosureError(f"{where}: can't read the date {v!r}")


def remark(value):
    v = " ".join((value or "").split())
    return None if v.lower() in EMPTY else v


def read_rows(text):
    """NEA's CSV as a list of dicts, after checking it has the columns and the rows we need."""
    reader = csv.DictReader(io.StringIO(text.lstrip("﻿")))
    missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
    if missing:
        raise ClosureError(f"NEA's dataset is missing the column(s) {', '.join(missing)}")
    rows = list(reader)
    if len(rows) < MIN_ROWS:
        raise ClosureError(f"NEA's dataset has only {len(rows)} rows (expected at least {MIN_ROWS})")
    return rows


def row_closures(row):
    """(closures, notes) for one NEA row. Each closure is {"s", "e", "k", "note"?} with dates as datetime.date.
    A closure with a TBC date, or with only one of its two dates, is left out and named in notes."""
    name = " ".join((row.get("name") or "").split())
    out, notes = [], []
    slots = [(f"{q}_cleaningstartdate", f"{q}_cleaningenddate", f"remarks_{q}", "clean", q.upper()) for q in QUARTERS]
    slots.append(("other_works_startdate", "other_works_enddate", "remarks_other_works", "works", "other works"))
    for s_col, e_col, r_col, kind, label in slots:
        where = f"{name} ({label})"
        s, e = parse_date(row.get(s_col), where), parse_date(row.get(e_col), where)
        if s is None and e is None:
            continue
        if "TBC" in (s, e):
            notes.append(f"{where}: date to be confirmed (TBC), left out")
            continue
        if s is None or e is None:
            notes.append(f"{where}: only one of its two dates is given, left out")
            continue
        if e < s:
            raise ClosureError(f"{where}: ends ({e:%d/%m/%Y}) before it starts ({s:%d/%m/%Y})")
        item = {"s": s, "e": e, "k": kind}
        note = remark(row.get(r_col))
        if note:
            item["note"] = note
        out.append(item)
    return out, notes


def nea_codes(row):
    return set(NEA_POSTAL_RE.findall(row.get("address_myenv") or ""))


def her_codes(c):
    """The postal code(s) in her address, after build_data's POSTAL_FIXES."""
    m = HER_POSTAL_RE.search(fix_postal(c["name"], c["addr"]))
    return set(re.findall(r"\d{6}", m[1])) if m else set()


def match(centres, rows):
    """({her S/N: index of her NEA row}, problems, notes). One-to-one only: a centre with no row or several rows, or a row that
    two of her centres point at, is left out and listed in problems. SKIP centres are only noted."""
    claims, problems, notes = {}, [], []
    for c in centres:
        n = c["n"]
        if n in SKIP:
            notes.append(f"S/N {n} {c['name']}: skipped on purpose ({SKIP[n]})")
            continue
        codes = {MATCH[n]} if n in MATCH else her_codes(c)
        hits = [i for i, r in enumerate(rows) if codes & nea_codes(r)] if codes else []
        if len(hits) == 1:
            claims[n] = hits[0]
        elif not codes:
            problems.append(f"S/N {n} {c['name']}: no postal code in her address to match NEA's list by")
        elif not hits:
            problems.append(f"S/N {n} {c['name']}: postal code {'/'.join(sorted(codes))} is not in NEA's list")
        else:
            names = "; ".join(rows[i]["name"] for i in hits)
            problems.append(f"S/N {n} {c['name']}: postal code matches {len(hits)} of NEA's centres ({names})")
    by_row = {}
    for n, i in claims.items():
        by_row.setdefault(i, []).append(n)
    out = {}
    for i, ns in by_row.items():
        if len(ns) == 1:
            out[ns[0]] = i
        else:
            problems.append(f"NEA's {rows[i]['name']} matches more than one of her centres (S/N "
                            f"{', '.join(map(str, sorted(ns)))}), so none of them is shown")
    return out, problems, notes


def build(text, centres, today=None):
    """(doc, problems, notes) from NEA's CSV text and her centres. doc has "src", "upto" and "c" (no "fetched").
    Raises ClosureError if the dataset looks broken, so the caller keeps the last good file."""
    today = today or today_sgt()
    rows = read_rows(text)
    per_row, notes, upto = [], [], None
    for r in rows:   # every row is checked, matched or not, so a broken dataset is always refused
        items, n = row_closures(r)
        per_row.append(items)
        notes += n
        for it in items:
            if it["k"] == "clean" and (upto is None or it["e"] > upto):
                upto = it["e"]
    if upto is None:
        raise ClosureError("NEA's dataset has no cleaning dates at all")
    matched, problems, match_notes = match(centres, rows)
    notes = match_notes + notes
    keep_from = today - dt.timedelta(days=1)
    out = {}
    for n in sorted(matched):
        items = sorted((it for it in per_row[matched[n]] if it["e"] >= keep_from),
                       key=lambda it: (it["s"], it["e"], it["k"]))
        seen, rows_out = set(), []
        for it in items:
            o = {"s": it["s"].isoformat(), "e": it["e"].isoformat(), "k": it["k"], **({"note": it["note"]} if "note" in it else {})}
            key = json.dumps(o, sort_keys=True)
            if key not in seen:
                seen.add(key)
                rows_out.append(o)
        if rows_out:
            out[str(n)] = rows_out
    return {"src": SRC, "upto": upto.isoformat(), "c": out}, problems, notes


def pruned(c, today=None):
    """A closures "c" map with what ended before yesterday taken out, as build() would write it today."""
    keep_from = ((today or today_sgt()) - dt.timedelta(days=1)).isoformat()
    out = {}
    for n, items in (c or {}).items():
        kept = [it for it in items if it.get("e", "") >= keep_from]
        if kept:
            out[n] = kept
    return out


def same(old, new, today=None):
    """True when new says nothing old doesn't: same "upto" and the same closures, once closures that have simply
    ended since old was written are set aside. The fetch time doesn't count."""
    if not old:
        return False
    return old.get("upto") == new.get("upto") and pruned(old.get("c"), today) == pruned(new.get("c"), today)


def dumps(doc):
    """closures.json text: small, one line per centre so a change reads clearly in git."""
    head = {k: doc[k] for k in ("fetched", "src", "upto") if k in doc}
    lines = ",\n".join(f"{json.dumps(n)}:{json.dumps(v, ensure_ascii=False, separators=(',', ':'))}"
                       for n, v in sorted(doc["c"].items(), key=lambda kv: int(kv[0])))
    return json.dumps(head, ensure_ascii=False, separators=(",", ":"))[:-1] + ',"c":{\n' + lines + "\n}}\n"


def load(path=OUT):
    try:
        with open(path, encoding="utf-8") as f:
            doc = json.load(f)
        return doc if isinstance(doc, dict) and isinstance(doc.get("c"), dict) else None
    except (OSError, ValueError):
        return None


def fetched_at(doc):
    """closures.json's "fetched" time as a Unix timestamp, or 0 if there's none."""
    try:
        return dt.datetime.fromisoformat(doc["fetched"]).timestamp()
    except (TypeError, KeyError, ValueError):
        return 0


def write(doc, path=OUT):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(doc))


def now_iso():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def fetch(url, tries=5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "hawker-tracker-closures"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(3 * (i + 1))


def download():
    """NEA's CSV as text. Raises ConnectionError if data.gov.sg can't be reached or gives no file."""
    try:
        for _ in range(6):   # data.gov.sg rate-limits the poll; it answers without a url until it's ready
            url = (json.loads(fetch(POLL.format(DATASET))).get("data") or {}).get("url")
            if url:
                return fetch(url).decode("utf-8")
            time.sleep(10)
    except Exception as e:
        raise ConnectionError(f"data.gov.sg: {e}")
    raise ConnectionError(f"data.gov.sg gave no download link for {DATASET}")


def load_centres():
    with open(os.path.join(ROOT, "data.json"), encoding="utf-8") as f:
        return json.load(f)["centres"]


def main():
    centres = load_centres()
    doc, problems, notes = build(download(), centres)
    doc = {"fetched": now_iso(), **doc}
    write(doc)
    shown = sum(len(v) for v in doc["c"].values())
    print(f"closures.json: {shown} closures for {len(doc['c'])} centres, NEA's schedule up to {doc['upto']}")
    for p in problems:
        print("  LEFT OUT:", p)
    for n in notes:
        print("  note:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
