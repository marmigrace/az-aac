"""Exercise actual request and redirect logic without opening a socket."""

import sys
import unittest
from email.message import Message
from http.client import IncompleteRead
from pathlib import Path
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import claim_retrieval as retrieval

PAGE = "https://learn.microsoft.com/azure/guide"


def response(status=200, body=b"<p>Text.</p>", location=None, content_type="text/html"):
    headers = Message()
    headers["Content-Type"] = content_type
    if location is not None:
        headers["Location"] = location
    reply = Mock(status=status, headers=headers)
    reply.read.return_value = body
    return reply


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        retrieval.download.cache_clear()
        self.addCleanup(retrieval.download.cache_clear)
        self.connect = self.enterContext(patch("claim_retrieval.HTTPSConnection"))
        self.connection = self.connect.return_value

    def test_rejects_untrusted_or_malformed_origins_before_connecting(self):
        for url in (
            "http://learn.microsoft.com/a", "file:///a", "https://localhost/a",
            "https://learn.microsoft.com.example.org/", "https://example.org@learn.microsoft.com/",
            "https://learn.microsoft.com@other.example/", "https://learn.microsoft.com:8080/",
            "https://[invalid/", "https://learn.microsoft.com\\@other.example/",
            "https://learn.micro\nsoft.com/", "https://[::1]/",
        ):
            with self.subTest(url=url), self.assertRaises(retrieval.UnsupportedSource):
                retrieval.download(url)
        self.connect.assert_not_called()

    def test_checks_each_redirect_before_connecting(self):
        for location in (
            "//other.example/a", "http://learn.microsoft.com/", "https://[bad",
            "https://learn.micro\tsoft.com/",
        ):
            with self.subTest(location=location):
                self.connect.reset_mock()
                redirects = [
                    response(301, location="/moved"), response(307, location=location)
                ]
                self.connection.getresponse.side_effect = redirects
                with self.assertRaises(retrieval.UnsupportedSource):
                    retrieval.download(PAGE)
                self.assertEqual(self.connect.call_count, 2)
                self.assertEqual(self.connection.close.call_count, 2)
                for reply in redirects:
                    reply.close.assert_called_once()

    def test_follows_allowed_redirects_and_caches_the_result(self):
        final = response(content_type="text/html; charset=utf-8")
        self.connection.getresponse.side_effect = [
            response(302, location="https://docs.github.com/en/a?x=1#limits"), final
        ]
        self.assertEqual(retrieval.download(PAGE), "<p>Text.</p>")
        self.assertEqual(retrieval.download(PAGE), "<p>Text.</p>")
        self.assertEqual(self.connect.call_count, 2)
        self.assertEqual(self.connect.call_args.args[0], "docs.github.com")
        self.assertGreater(self.connect.call_args.kwargs["timeout"], 0)
        self.assertEqual(self.connection.request.call_args.args[:2], ("GET", "/en/a?x=1"))
        final.read.assert_called_once_with(retrieval.MAX_BYTES + 1)

    def test_redirects_have_a_hard_limit(self):
        self.connection.getresponse.return_value = response(308, location=PAGE)
        self.assertIsNone(retrieval.download(PAGE))
        self.assertLessEqual(self.connect.call_count, 6)

    def test_non_html_is_unsupported_when_the_server_returns_a_document(self):
        pdf = response(content_type="application/pdf")
        self.connection.getresponse.return_value = pdf
        with self.assertRaises(retrieval.UnsupportedSource):
            retrieval.download(PAGE)
        pdf.read.assert_not_called()

    def test_partial_or_unreadable_pages_do_not_supply_quotation_evidence(self):
        partial = response()
        partial.headers["Content-Length"] = "200"
        for item in (
            TimeoutError(), IncompleteRead(b"x"), response(404), response(302), partial,
            response(body=b"x" * (retrieval.MAX_BYTES + 1)), response(body=b"\xff"),
            response(404, content_type="application/octet-stream"),
            response(body=b""), response(body=b"  "),
        ):
            with self.subTest(item=item):
                retrieval.download.cache_clear()
                self.connection.getresponse.side_effect = [item]
                self.assertIsNone(retrieval.download(PAGE))
