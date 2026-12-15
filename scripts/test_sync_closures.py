"""Tests for the cleaning dates in the sync: the 6-hour gate, the background download and "commit only on a real
change". Run: python -m unittest discover -s scripts"""
import datetime as dt
import os
import shutil
import sys
import tempfile
import threading
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_closures as bc  # noqa: E402
import sync  # noqa: E402
from test_build_closures import CLEAN, centre, csv_text, filler, nea  # noqa: E402

TODAY = dt.date(2026, 12, 15)
NOW = dt.datetime(2026, 12, 15, 4, 0, tzinfo=dt.timezone.utc).timestamp()
HOUR = 3600
HER = [centre(68, "Hougang Hainanese Village Center", "Blk 105, Hougang Ave 1, S(530105)")]


def nea_csv(**hougang):
    rows = filler()
    rows[0] = nea("Filler 0", "Singapore 700000", q4_cleaningstartdate="29/12/2026", q4_cleaningenddate="30/12/2026")
    return csv_text(rows + [nea("Hougang Ave 1 Blk 105", "Blk 105, Hougang Ave 1, Singapore 530105", **(hougang or CLEAN))])


class Alerts:
    def __init__(self):
        self.log = []

    def problem(self, text):
        self.log.append(("problem", text))

    def healthy(self):
        self.log.append(("healthy",))


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="sync-closures-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.path = os.path.join(self.tmp, "closures.json")
        self.clock = NOW
        self.downloads = 0
        self.commits = []
        self.alerts = Alerts()
        self.csv = nea_csv()
        p = mock.patch.object(sync, "log", lambda m: None)
        p.start()
        self.addCleanup(p.stop)

    def download(self):
        self.downloads += 1
        if isinstance(self.csv, Exception):
            raise self.csv
        return self.csv

    def commit(self, path, message):
        self.commits.append((path, message))
        return True

    def published(self, fetched_hours_ago, c=None, upto="2026-12-30"):
        """A closures.json as the last commit left it."""
        when = dt.datetime.fromtimestamp(NOW - fetched_hours_ago * HOUR, dt.timezone.utc).replace(microsecond=0)
        doc = {"fetched": when.isoformat(), "src": bc.SRC, "upto": upto,
               "c": c if c is not None else {"68": [{"s": "2026-12-14", "e": "2026-12-18", "k": "clean"}]}}
        bc.write(doc, self.path)
        return doc

    def sync(self, no_git=False):
        return sync.ClosureSync(self.alerts, no_git, path=self.path, download=self.download, now=lambda: self.clock,
                                today=lambda: TODAY, commit_fn=self.commit)

    def read(self):
        with open(self.path, encoding="utf-8") as f:
            return f.read()


class Gate(Base):
    def test_not_due_within_six_hours_of_the_file(self):
        self.published(fetched_hours_ago=5)
        self.sync().step(HER, wait=True)
        self.assertEqual(self.downloads, 0)

    def test_due_six_hours_after_the_file(self):
        self.published(fetched_hours_ago=6.1)
        self.sync().step(HER, wait=True)
        self.assertEqual(self.downloads, 1)

    def test_due_when_there_is_no_file(self):
        self.sync().step(HER, wait=True)
        self.assertEqual(self.downloads, 1)

    def test_a_check_with_no_change_waits_six_hours_before_the_next(self):
        self.published(fetched_hours_ago=7)
        s = self.sync()
        s.step(HER, wait=True)
        for hours in (0.1, 1, 5.9):
            self.clock = NOW + hours * HOUR
            s.step(HER, wait=True)
        self.assertEqual(self.downloads, 1)
        self.clock = NOW + 6.01 * HOUR
        s.step(HER, wait=True)
        self.assertEqual(self.downloads, 2)

    def test_nothing_without_her_centres(self):
        self.sync().step(None, wait=True)
        self.assertEqual(self.downloads, 0)


class Background(Base):
    def test_the_poll_never_waits_for_the_download(self):
        gate, started = threading.Event(), threading.Event()

        def slow():
            started.set()
            gate.wait(10)
            return self.csv
        s = sync.ClosureSync(self.alerts, False, path=self.path, download=slow, now=lambda: self.clock,
                             today=lambda: TODAY, commit_fn=self.commit)
        s.step(HER)                          # starts the download and returns at once
        self.assertTrue(started.wait(5))
        s.step(HER)                          # next poll: still downloading, nothing happens
        self.assertEqual(self.commits, [])
        self.assertIsNotNone(s.job)
        gate.set()
        s.job[0].join(5)
        s.step(HER)                          # the poll after: picks the result up
        self.assertIsNone(s.job)
        self.assertEqual(len(self.commits), 1)

    def test_an_unexpected_fault_never_stops_the_sync(self):
        s = self.sync()
        with mock.patch.object(bc, "build", side_effect=KeyError("boom")):
            s.step(HER, wait=True)            # must not raise
        self.assertEqual(s.due, NOW + sync.CLOSURES_RETRY)


class CommitOnChange(Base):
    def test_first_copy_is_committed(self):
        self.sync().step(HER, wait=True)
        self.assertEqual([p for p, _ in self.commits], ["closures.json"])
        self.assertIn("first copy", self.commits[0][1])
        doc = bc.load(self.path)
        self.assertEqual(doc["c"], {"68": [{"s": "2026-12-14", "e": "2026-12-18", "k": "clean"}]})
        self.assertEqual(doc["upto"], "2026-12-30")

    def test_same_dates_newer_fetch_time_is_not_committed_or_written(self):
        self.published(fetched_hours_ago=7)
        before = self.read()
        self.sync().step(HER, wait=True)
        self.assertEqual(self.downloads, 1)
        self.assertEqual(self.commits, [])
        self.assertEqual(self.read(), before)

    def test_closures_that_simply_ended_are_not_committed(self):
        self.published(fetched_hours_ago=7, c={"68": [{"s": "2026-12-01", "e": "2026-12-02", "k": "clean"},
                                                      {"s": "2026-12-14", "e": "2026-12-18", "k": "clean"}]})
        self.sync().step(HER, wait=True)
        self.assertEqual(self.commits, [])

    def test_a_moved_date_is_committed(self):
        self.published(fetched_hours_ago=7)
        self.csv = nea_csv(q4_cleaningstartdate="14/12/2026", q4_cleaningenddate="19/12/2026")
        self.sync().step(HER, wait=True)
        self.assertEqual(len(self.commits), 1)
        self.assertIn("updated", self.commits[0][1])
        self.assertEqual(bc.load(self.path)["c"]["68"][0]["e"], "2026-12-19")

    def test_a_new_upto_is_committed(self):
        self.published(fetched_hours_ago=7, upto="2026-09-30")
        self.sync().step(HER, wait=True)
        self.assertEqual(len(self.commits), 1)

    def test_no_git_writes_without_committing(self):
        self.sync(no_git=True).step(HER, wait=True)
        self.assertEqual(self.commits, [])
        self.assertIsNotNone(bc.load(self.path))

    def test_a_refused_push_checks_again_next_poll(self):
        self.commit = lambda path, message: False
        s = self.sync()
        s.step(HER, wait=True)
        self.assertEqual(s.due, NOW)


class Failures(Base):
    def test_a_broken_download_keeps_the_last_good_file_and_raises_the_issue(self):
        self.published(fetched_hours_ago=7)
        before = self.read()
        self.csv = csv_text(filler(5))   # far too few rows
        self.sync().step(HER, wait=True)
        self.assertEqual(self.read(), before)
        self.assertEqual(self.commits, [])
        self.assertEqual(self.alerts.log[0][0], "problem")
        self.assertIn("only 5 rows", self.alerts.log[0][1])

    def test_a_good_download_closes_the_issue(self):
        self.sync().step(HER, wait=True)
        self.assertEqual(self.alerts.log, [("healthy",)])

    def test_an_unmatched_centre_is_reported_but_the_rest_published(self):
        self.sync().step(HER + [centre(5, "Berseh Food Centre", "166, Jalan Besar, S(208877)")], wait=True)
        self.assertEqual(self.alerts.log[0][0], "problem")
        self.assertIn("Berseh", self.alerts.log[0][1])
        self.assertEqual(list(bc.load(self.path)["c"]), ["68"])

    def test_no_connection_is_retried_later_and_only_the_whole_run_failing_raises_the_issue(self):
        self.published(fetched_hours_ago=7)
        before = self.read()
        self.csv = ConnectionError("data.gov.sg: timed out")
        s = self.sync()
        s.step(HER, wait=True)
        self.assertEqual(self.read(), before)
        self.assertEqual(self.alerts.log, [])
        self.assertEqual(s.due, NOW + sync.CLOSURES_RETRY)
        s.finish()
        self.assertEqual(self.alerts.log[0][0], "problem")

    def test_a_run_that_got_through_once_raises_nothing_at_the_end(self):
        self.csv = ConnectionError("blip")
        s = self.sync()
        s.step(HER, wait=True)
        self.csv = nea_csv()
        self.clock += sync.CLOSURES_RETRY
        s.step(HER, wait=True)
        s.finish()
        self.assertEqual(self.alerts.log, [("healthy",)])

    def test_issue_title(self):
        self.assertEqual(sync.CLOSURES_ISSUE, "Cleaning dates paused: NEA's data needs a look")


if __name__ == "__main__":
    unittest.main()
