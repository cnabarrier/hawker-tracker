"""Tests for NEA's cleaning dates (build_closures.py). Run: python -m unittest discover -s scripts"""
import csv
import datetime as dt
import io
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_closures as bc  # noqa: E402
from build_closures import ClosureError  # noqa: E402

# NEA's columns in NEA's order (the ones the builder doesn't read are here so the rows look like the real file)
COLUMNS = ["serial_no", "name"]
for q in bc.QUARTERS:
    COLUMNS += [f"{q}_cleaningstartdate", f"{q}_cleaningenddate", f"remarks_{q}"]
COLUMNS += ["other_works_startdate", "other_works_enddate", "remarks_other_works", "latitude_hc", "longitude_hc",
            "photourl", "address_myenv", "status"]
TODAY = dt.date(2026, 12, 15)


def nea(name, addr, **cells):
    """One NEA row: every closure empty ("NA"/"nil", as NEA writes it) unless given."""
    row = {c: ("nil" if c.startswith("remarks") else "NA") for c in COLUMNS}
    row.update(serial_no="1", name=name, address_myenv=addr, status="Existing")
    row.update(cells)
    return row


def filler(count=bc.MIN_ROWS):
    """Rows for centres not on her list, so a test dataset is big enough to be accepted."""
    return [nea(f"Filler {i}", f"Blk {i}, Nowhere Road, Singapore {700000 + i}") for i in range(count)]


def csv_text(rows, columns=COLUMNS):
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=columns, extrasaction="ignore")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()


def centre(n, name, addr):
    return {"n": n, "name": name, "addr": addr}


class Dates(unittest.TestCase):
    def test_day_month_year(self):
        self.assertEqual(bc.parse_date("7/12/2026", "x"), dt.date(2026, 12, 7))
        self.assertEqual(bc.parse_date(" 14/9/2026 ", "x"), dt.date(2026, 9, 14))

    def test_empty_cells(self):
        for v in ("NA", "nil", "", "Nil", None):
            self.assertIsNone(bc.parse_date(v, "x"))

    def test_tbc(self):
        self.assertEqual(bc.parse_date("TBC", "x"), "TBC")
        self.assertEqual(bc.parse_date("tbc", "x"), "TBC")

    def test_unreadable_dates_are_refused(self):
        for v in ("31/2/2026", "2026-12-07", "Dec 2026", "12/2026", "7/13/2026"):
            with self.assertRaises(ClosureError, msg=v):
                bc.parse_date(v, "x")


class RowClosures(unittest.TestCase):
    def test_empty_row_has_none(self):
        self.assertEqual(bc.row_closures(nea("A", "Singapore 100001")), ([], []))

    def test_cleaning_closure(self):
        items, notes = bc.row_closures(nea("A", "x", q4_cleaningstartdate="14/12/2026", q4_cleaningenddate="18/12/2026"))
        self.assertEqual(items, [{"s": dt.date(2026, 12, 14), "e": dt.date(2026, 12, 18), "k": "clean"}])
        self.assertEqual(notes, [])

    def test_tbc_is_left_out_and_noted(self):
        items, notes = bc.row_closures(nea("A", "x", q1_cleaningstartdate="TBC", q1_cleaningenddate="TBC",
                                           q2_cleaningstartdate="8/6/2026", q2_cleaningenddate="TBC"))
        self.assertEqual(items, [])
        self.assertEqual(len(notes), 2)
        self.assertIn("TBC", notes[0])

    def test_only_one_date_is_left_out_and_noted(self):
        items, notes = bc.row_closures(nea("A", "x", q3_cleaningstartdate="7/9/2026"))
        self.assertEqual(items, [])
        self.assertIn("only one", notes[0])

    def test_other_works_with_its_note(self):
        items, _ = bc.row_closures(nea("A", "x", other_works_startdate="14/9/2026", other_works_enddate="27/12/2026",
                                       remarks_other_works="Repairs and  Redecoration "))
        self.assertEqual(items, [{"s": dt.date(2026, 9, 14), "e": dt.date(2026, 12, 27), "k": "works",
                                  "note": "Repairs and Redecoration"}])

    def test_no_note_for_nil_or_na(self):
        for r in ("nil", "NA", ""):
            items, _ = bc.row_closures(nea("A", "x", other_works_startdate="14/12/2026", other_works_enddate="16/12/2026",
                                           remarks_other_works=r))
            self.assertNotIn("note", items[0])

    def test_cleaning_remark_is_kept(self):
        items, _ = bc.row_closures(nea("A", "x", q4_cleaningstartdate="28/12/2026", q4_cleaningenddate="29/12/2026",
                                       remarks_q4="Blk 79 closed on 28/12/2026, Blk 79A closed on 29/12/2026."))
        self.assertEqual(items[0]["note"], "Blk 79 closed on 28/12/2026, Blk 79A closed on 29/12/2026.")

    def test_end_before_start_is_refused(self):
        with self.assertRaises(ClosureError):
            bc.row_closures(nea("A", "x", q2_cleaningstartdate="9/6/2026", q2_cleaningenddate="8/6/2026"))

    def test_bad_date_is_refused(self):
        with self.assertRaises(ClosureError):
            bc.row_closures(nea("A", "x", q2_cleaningstartdate="soon", q2_cleaningenddate="8/6/2026"))


class Dataset(unittest.TestCase):
    def test_too_few_rows_is_refused(self):
        with self.assertRaises(ClosureError):
            bc.read_rows(csv_text(filler(bc.MIN_ROWS - 1)))

    def test_enough_rows_is_read(self):
        self.assertEqual(len(bc.read_rows(csv_text(filler()))), bc.MIN_ROWS)

    def test_missing_column_is_refused(self):
        cols = [c for c in COLUMNS if c != "q3_cleaningenddate"]
        with self.assertRaises(ClosureError) as e:
            bc.read_rows(csv_text(filler(), cols))
        self.assertIn("q3_cleaningenddate", str(e.exception))

    def test_byte_order_mark_is_fine(self):
        self.assertEqual(len(bc.read_rows("﻿" + csv_text(filler()))), bc.MIN_ROWS)

    def test_a_bad_date_on_any_row_refuses_the_lot(self):
        rows = filler() + [nea("Not hers", "Singapore 799999", q1_cleaningstartdate="32/1/2026", q1_cleaningenddate="1/2/2026")]
        with self.assertRaises(ClosureError):
            bc.build(csv_text(rows), [], TODAY)

    def test_no_cleaning_dates_at_all_is_refused(self):
        with self.assertRaises(ClosureError):
            bc.build(csv_text(filler()), [], TODAY)


def build(rows, centres, today=TODAY):
    # one cleaning date somewhere so "upto" exists
    base = filler()
    base[0] = nea("Filler 0", "Singapore 700000", q4_cleaningstartdate="29/12/2026", q4_cleaningenddate="30/12/2026")
    return bc.build(csv_text(base + rows), centres, today)


CLEAN = dict(q4_cleaningstartdate="14/12/2026", q4_cleaningenddate="18/12/2026")


class Matching(unittest.TestCase):
    def test_postcode_match(self):
        doc, problems, _ = build([nea("Hougang Ave 1 Blk 105", "Blk 105, Hougang Ave 1, Singapore 530105", **CLEAN)],
                                 [centre(68, "Hougang Hainanese Village Center", "Blk 105, Hougang Ave 1, S(530105)")])
        self.assertEqual(doc["c"], {"68": [{"s": "2026-12-14", "e": "2026-12-18", "k": "clean"}]})
        self.assertEqual(problems, [])

    def test_two_postcodes_on_both_sides(self):
        doc, problems, _ = build([nea("Ang Mo Kio Ave 4 Blk 160/162", "Blk 160/162, Ang Mo Kio Ave 4, Singapore 560160/560162", **CLEAN)],
                                 [centre(34, "Mayflower Market & Food Centre", "Blks 160/162, Ang Mo Kio Ave 4, S(560160/560162)")])
        self.assertIn("34", doc["c"])
        self.assertEqual(problems, [])

    def test_one_of_her_two_postcodes_is_enough(self):
        doc, _, _ = build([nea("Whampoa Drive Blk 91/92", "Blk 91/92, Whampoa Drive, Singapore 320092", **CLEAN)],
                          [centre(107, "Blks 91/92 Whampoa Drive", "Blks 91/92, Whampoa Drive, S(320091/320092)")])
        self.assertIn("107", doc["c"])

    def test_no_match_is_left_out_and_reported(self):
        doc, problems, _ = build([], [centre(5, "Berseh Food Centre", "166, Jalan Besar, S(208877)")])
        self.assertEqual(doc["c"], {})
        self.assertEqual(len(problems), 1)
        self.assertIn("208877", problems[0])

    def test_no_postcode_is_left_out_and_reported(self):
        doc, problems, _ = build([], [centre(9, "Somewhere", "Closed for works")])
        self.assertEqual(doc["c"], {})
        self.assertIn("no postal code", problems[0])

    def test_two_nea_rows_is_left_out_and_reported(self):
        rows = [nea("Row A", "Singapore 530105", **CLEAN), nea("Row B", "Singapore 530105/530106", **CLEAN)]
        doc, problems, _ = build(rows, [centre(68, "Hougang", "Blk 105, S(530105)")])
        self.assertEqual(doc["c"], {})
        self.assertIn("Row A; Row B", problems[0])

    def test_two_of_her_centres_on_one_row_shows_neither(self):
        rows = [nea("Whampoa Drive Blk 90/91", "Singapore 320090/320091", **CLEAN)]
        doc, problems, _ = build(rows, [centre(106, "Whampoa Food Centre", "Blk 90, S(320090)"),
                                        centre(107, "Blks 91/92", "Blks 91/92, S(320091/320092)")])
        self.assertEqual(doc["c"], {})
        self.assertIn("106, 107", problems[0])

    def test_skip_table_is_noted_not_reported(self):
        doc, problems, notes = build([nea("Bukit Timah Market", "Closed for redevelopment till 2029 (tentative)",
                                          other_works_startdate="1/10/2024", other_works_enddate="31/12/2029")],
                                     [centre(6, "Bukit Timah Market", "Closed for redevelopment till 2029 (tentative)")])
        self.assertEqual(doc["c"], {})
        self.assertEqual(problems, [])
        self.assertTrue(any("S/N 6" in n for n in notes))
        self.assertIn(6, bc.SKIP)

    def test_old_airport_road_pair(self):
        """#14's sheet gives it Kallang Estate's postal code; POSTAL_FIXES puts it on Blk 51 (390051). #82, which is
        at Blk 17, keeps 397972 and so gets NEA's Kallang Estate row."""
        rows = [nea("Old Airport Road Blk 51 (51 Old Airport Road Food Centre and Shopping Mall)",
                    "Blk 51, Old Airport Road, Singapore 390051", q4_cleaningstartdate="1/12/2026", q4_cleaningenddate="2/12/2026",
                    other_works_startdate="14/12/2026", other_works_enddate="20/12/2026", remarks_other_works="Repairs and Redecoration"),
                nea("Kallang Estate Fresh Market and Food Centre", "17, Old Airport Road, Singapore 397972", **CLEAN)]
        her = [centre(14, "Old Airport Road Food Centre", "Blk 51, Old Airport Road, S(397972)"),
               centre(82, "Kallang Estate Market and Food Centre", "Blk 17, Old Airport Road S(397972)")]
        doc, problems, _ = build(rows, her)
        self.assertEqual(problems, [])
        self.assertEqual(doc["c"]["14"], [{"s": "2026-12-14", "e": "2026-12-20", "k": "works", "note": "Repairs and Redecoration"}])
        self.assertEqual(doc["c"]["82"], [{"s": "2026-12-14", "e": "2026-12-18", "k": "clean"}])
        # and the same once her address for #14 is already corrected (as data.json has it)
        her[0] = centre(14, "Old Airport Road Food Centre", "Blk 51, Old Airport Road, S(390051)")
        self.assertEqual(build(rows, her)[0]["c"]["14"][0]["k"], "works")

    def test_match_override(self):
        rows = [nea("Somewhere Market", "Singapore 123456", **CLEAN)]
        old = dict(bc.MATCH)
        try:
            bc.MATCH[3] = "123456"
            doc, problems, _ = build(rows, [centre(3, "Somewhere", "No code here")])
        finally:
            bc.MATCH.clear()
            bc.MATCH.update(old)
        self.assertIn("3", doc["c"])
        self.assertEqual(problems, [])


class Output(unittest.TestCase):
    HER = [centre(1, "Adam Food Centre", "2, Adam Road, S(289876)")]

    def test_past_closures_are_dropped_but_yesterday_stays(self):
        row = nea("Adam Road", "2, Adam Road, Singapore 289876",
                  q3_cleaningstartdate="7/9/2026", q3_cleaningenddate="7/9/2026",
                  q4_cleaningstartdate="13/12/2026", q4_cleaningenddate="14/12/2026")
        doc, _, _ = build([row], self.HER)
        self.assertEqual(doc["c"]["1"], [{"s": "2026-12-13", "e": "2026-12-14", "k": "clean"}])
        doc, _, _ = build([row], self.HER, today=dt.date(2026, 12, 16))
        self.assertEqual(doc["c"], {})

    def test_upto_is_the_last_cleaning_date_not_long_works(self):
        row = nea("Adam Road", "Singapore 289876", other_works_startdate="1/10/2024", other_works_enddate="31/12/2029")
        doc, _, _ = build([row], self.HER)
        self.assertEqual(doc["upto"], "2026-12-30")
        self.assertEqual(doc["c"]["1"][0]["e"], "2029-12-31")

    def test_sorted_by_start(self):
        row = nea("Adam Road", "Singapore 289876", q4_cleaningstartdate="28/12/2026", q4_cleaningenddate="29/12/2026",
                  other_works_startdate="1/12/2026", other_works_enddate="20/12/2026")
        doc, _, _ = build([row], self.HER)
        self.assertEqual([x["k"] for x in doc["c"]["1"]], ["works", "clean"])

    def test_file_round_trip(self):
        doc, _, _ = build([nea("Adam Road", "Singapore 289876", **CLEAN)], self.HER)
        doc = {"fetched": "2026-12-15T04:00:00+00:00", **doc}
        text = bc.dumps(doc)
        self.assertEqual(json.loads(text), doc)
        self.assertTrue(text.startswith('{"fetched":"2026-12-15T04:00:00+00:00","src":"https://data.gov.sg/'))
        self.assertIn('\n"1":[{"s":"2026-12-14"', text)
        self.assertEqual(bc.fetched_at(doc), dt.datetime(2026, 12, 15, 4, tzinfo=dt.timezone.utc).timestamp())
        self.assertEqual(bc.fetched_at({}), 0)
        self.assertEqual(bc.fetched_at(None), 0)


class Same(unittest.TestCase):
    A = {"s": "2026-12-14", "e": "2026-12-18", "k": "clean"}
    B = {"s": "2026-12-28", "e": "2026-12-29", "k": "clean"}
    OLD_ONE = {"s": "2026-12-01", "e": "2026-12-02", "k": "clean"}

    def doc(self, c, upto="2026-12-30", fetched="2026-12-15T00:00:00+00:00"):
        return {"fetched": fetched, "src": bc.SRC, "upto": upto, "c": c}

    def test_only_the_fetch_time_differs(self):
        self.assertTrue(bc.same(self.doc({"1": [self.A]}, fetched="2026-12-01T00:00:00+00:00"),
                                self.doc({"1": [self.A]}), TODAY))

    def test_a_new_closure_is_a_change(self):
        self.assertFalse(bc.same(self.doc({"1": [self.A]}), self.doc({"1": [self.A, self.B]}), TODAY))

    def test_a_moved_date_is_a_change(self):
        self.assertFalse(bc.same(self.doc({"1": [self.A]}), self.doc({"1": [dict(self.A, e="2026-12-19")]}), TODAY))

    def test_a_new_upto_is_a_change(self):
        self.assertFalse(bc.same(self.doc({"1": [self.A]}), self.doc({"1": [self.A]}, upto="2027-03-30"), TODAY))

    def test_closures_that_simply_ended_are_not_a_change(self):
        self.assertTrue(bc.same(self.doc({"1": [self.OLD_ONE, self.A], "2": [self.OLD_ONE]}),
                                self.doc({"1": [self.A]}), TODAY))

    def test_no_old_file(self):
        self.assertFalse(bc.same(None, self.doc({}), TODAY))


if __name__ == "__main__":
    unittest.main()
