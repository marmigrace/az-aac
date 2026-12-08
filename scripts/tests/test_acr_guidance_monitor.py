import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError


SCRIPT = Path(__file__).resolve().parents[1] / "acr_guidance_monitor.py"
spec = importlib.util.spec_from_file_location("acr_guidance_monitor", SCRIPT)
monitor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(monitor)


def article(body="x" * 600, link="next"):
    return (
        '<div class="content"><h1>Title</h1></div>'
        f'<div class="content"><p>{body}</p><a href="{link}">More</a></div>'
    ).encode()


def results(status="unchanged"):
    return {key: {"status": status, "sha256": "a" * 64} for key in monitor.SOURCES}


class ContentTests(unittest.TestCase):
    def test_hash_ignores_chrome_but_tracks_text_and_links(self):
        baseline = monitor.digest_html(article())
        self.assertEqual(baseline, monitor.digest_html(b"<header>new</header>" + article()))
        self.assertNotEqual(baseline, monitor.digest_html(article(body="y" * 600)))
        self.assertNotEqual(baseline, monitor.digest_html(article(link="elsewhere")))

    def test_incomplete_or_unexpected_page_is_indeterminate(self):
        for data in [b"<html>not an article</html>", article(body="short"), article() + b'<div class="content">extra</div>']:
            with self.subTest(data=data[:30]), self.assertRaises(ValueError):
                monitor.digest_html(data)

    def test_redirect_is_not_followed_and_network_failure_is_unavailable(self):
        class FakeOpener:
            def __init__(self, error):
                self.error = error

            def open(self, request, timeout):
                raise self.error

        redirect = HTTPError("https://learn.microsoft.com/", 302, "redirect", {}, None)
        self.assertIsNone(monitor.NoRedirect().redirect_request(None, None, 302, "", {}, "https://example.com"))
        with patch.object(monitor, "build_opener", return_value=FakeOpener(redirect)):
            self.assertEqual(("redirected", None), monitor.fetch(next(iter(monitor.SOURCES.values()))["url"]))
        with patch.object(monitor, "build_opener", return_value=FakeOpener(URLError("offline"))):
            self.assertEqual(("unavailable", None), monitor.fetch(next(iter(monitor.SOURCES.values()))["url"]))


class MonitorTests(unittest.TestCase):
    def test_comparison_keeps_failures_distinct(self):
        baseline = {key: {"sha256": "a" * 64} for key in monitor.SOURCES}
        responses = iter([("ok", "a" * 64), ("ok", "b" * 64), ("indeterminate", None)])
        compared = monitor.check(baseline, lambda _: next(responses))
        self.assertEqual([r["status"] for r in compared.values()], ["unchanged", "changed", "indeterminate"])

    def test_snapshot_fails_without_emitting_partial_data(self):
        responses = iter([("ok", "a" * 64), ("unavailable", None)])
        with self.assertRaises(ValueError):
            monitor.snapshot(lambda _: next(responses))

    def test_baseline_matches_allowlist_and_paths_exist(self):
        baseline = monitor.load_baseline()
        self.assertEqual(set(baseline), set(monitor.SOURCES))
        for source in monitor.SOURCES.values():
            for path in source["paths"]:
                self.assertTrue((monitor.ROOT / path).is_file(), path)
                self.assertIn(source["url"].replace("/en-us/", "/"),
                              (monitor.ROOT / path).read_text(encoding="utf-8").replace("/en-us/", "/"))

    def test_incomplete_check_reports_and_exits_nonzero(self):
        incomplete = results()
        incomplete["private-endpoints"] = {"status": "redirected", "sha256": None}
        with patch.object(sys, "argv", ["monitor", "check", "--report", "report.json"]), \
             patch.object(monitor, "load_baseline", return_value={}), \
             patch.object(monitor, "check", return_value=incomplete), \
             patch.object(Path, "write_text") as write, \
             patch("builtins.print"):
            self.assertEqual(2, monitor.main())
        self.assertEqual("redirected", json.loads(write.call_args.args[0])["private-endpoints"]["status"])

    def test_publish_creates_updates_and_avoids_duplicate(self):
        records = []
        issue = {"number": 42, "user": {"login": "github-actions[bot]"}, "body": monitor.MARKER}

        def fake_api(method, path, token, body=None):
            records.append((method, path, body))
            return [issue] if method == "GET" else {}

        changed = results()
        changed["import-images"]["status"] = "changed"
        monitor.publish(changed, "owner/repo", "token", fake_api)
        self.assertEqual([r[0] for r in records], ["GET", "PATCH"])
        self.assertNotIn("token", json.dumps(records))
        issue["body"] = monitor.render(changed)
        records.clear()
        monitor.publish(changed, "owner/repo", "token", fake_api)
        self.assertEqual([r[0] for r in records], ["GET"])
        records.clear()
        monitor.publish(results(), "owner/repo", "token", fake_api)
        self.assertEqual(records, [])
        records.clear()

        def empty_api(method, path, token, body=None):
            records.append((method, path, body))
            return [] if method == "GET" else {}

        monitor.publish(changed, "owner/repo", "token", empty_api)
        self.assertEqual([r[0] for r in records], ["GET", "POST"])

    def test_duplicate_monitor_issues_fail_closed(self):
        item = {"number": 42, "user": {"login": "github-actions[bot]"}, "body": monitor.MARKER}
        with self.assertRaises(ValueError):
            monitor.publish(results("changed"), "owner/repo", "token", lambda *args: [item, item])

    def test_untrusted_issue_does_not_claim_marker(self):
        calls = []

        def api(method, path, token, body=None):
            calls.append(method)
            return [{"user": {"login": "other"}, "body": monitor.MARKER}] if method == "GET" else {}

        monitor.publish(results("changed"), "owner/repo", "token", api)
        self.assertEqual(calls, ["GET", "POST"])


if __name__ == "__main__":
    unittest.main()
