"""Exercise the real urllib handler chain without opening a socket."""

import socket
import ssl
import sys
import unittest
from email.message import Message
from http.client import IncompleteRead
from pathlib import Path
from unittest.mock import Mock, patch
from urllib.request import HTTPSHandler, build_opener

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
        self.requests = []
        self.transport = Mock(return_value=response())
        owner = self

        class FakeHTTPSHandler(HTTPSHandler):
            def https_open(self, request):
                owner.requests.append(request)
                return owner.transport(request)

        def test_opener(*handlers):
            return build_opener(*handlers, FakeHTTPSHandler())

        self.enterContext(patch.dict("os.environ", {}, clear=True))
        self.enterContext(patch("claim_retrieval.build_opener", side_effect=test_opener))
        dns = self.enterContext(patch("socket.getaddrinfo", side_effect=AssertionError("socket opened")))
        self.addCleanup(dns.assert_not_called)

    def test_rejects_untrusted_or_malformed_origins_before_connecting(self):
        for url in (
            "http://learn.microsoft.com/a", "file:///a", "https://localhost/a",
            "https://learn.microsoft.com.example.org/", "https://example.org@learn.microsoft.com/",
            "https://learn.microsoft.com@other.example/", "https://learn.microsoft.com:8080/",
            "https://learn.microsoft.com:443/", "https://[invalid/",
            "https://learn.microsoft.com\\@other.example/", "https://learn.micro\nsoft.com/",
            "https://[::1]/", "https://learn.microsoft.com/é", " https://learn.microsoft.com/",
        ):
            with self.subTest(url=url), self.assertRaises(retrieval.UnsupportedSource):
                retrieval.download(url)
        self.transport.assert_not_called()

    def test_checks_each_redirect_before_connecting(self):
        for location in (
            "//other.example/a", "http://learn.microsoft.com/", "https://[bad",
            "https://learn.micro\tsoft.com/", "https://learn.microsoft.com:443/",
            "https://user@learn.microsoft.com/", "/nonascii-é", "/space here", "/back\\slash",
        ):
            with self.subTest(location=location):
                self.requests.clear()
                redirects = [response(301, location="/moved"), response(307, location=location)]
                self.transport.side_effect = redirects
                with self.assertRaises(retrieval.UnsupportedSource):
                    retrieval.download(PAGE)
                self.assertEqual(len(self.requests), 2)
                self.assertEqual(self.requests[1].full_url, "https://learn.microsoft.com/moved")
                for reply in redirects:
                    reply.close.assert_called_once()

    def test_follows_allowed_redirects_and_caches_the_result(self):
        replies = [response(302, location="../moved?x=1#limits"),
                   response(303, location="https://docs.github.com/en/a?x=1#limits"),
                   response(content_type="text/html; charset=utf-8")]
        self.transport.side_effect = replies
        self.assertEqual(retrieval.download(PAGE), "<p>Text.</p>")
        self.assertEqual(retrieval.download(PAGE), "<p>Text.</p>")
        self.assertEqual(len(self.requests), 3)
        self.assertEqual(self.requests[1].selector, "/moved?x=1")
        self.assertEqual(self.requests[2].host, "docs.github.com")
        self.assertEqual(self.requests[2].selector, "/en/a?x=1")
        for request in self.requests:
            self.assertEqual(request.get_method(), "GET")
            self.assertEqual(request.get_header("User-agent"), "docs-check")
            self.assertEqual(request.timeout, 15)
        for reply in replies:
            reply.close.assert_called_once()
        replies[-1].read.assert_called_once_with(retrieval.MAX_BYTES + 1)

    def test_redirects_have_a_hard_limit(self):
        replies = [response(308, location=PAGE) for _ in range(retrieval.MAX_REDIRECTS + 1)]
        self.transport.side_effect = replies
        self.assertIsNone(retrieval.download(PAGE))
        self.assertEqual(len(self.requests), retrieval.MAX_REDIRECTS + 1)
        for reply in replies:
            reply.close.assert_called_once()

    def test_missing_redirect_location_fails_closed(self):
        reply = response(302)
        self.transport.return_value = reply
        self.assertIsNone(retrieval.download(PAGE))
        self.assertEqual(len(self.requests), 1)
        reply.read.assert_not_called()
        reply.close.assert_called_once()

    def test_non_html_is_unsupported_when_the_server_returns_a_document(self):
        pdf = response(content_type="application/pdf")
        self.transport.return_value = pdf
        with self.assertRaises(retrieval.UnsupportedSource):
            retrieval.download(PAGE)
        pdf.read.assert_not_called()
        pdf.close.assert_called_once()

    def test_partial_or_unreadable_pages_do_not_supply_quotation_evidence(self):
        partial = response()
        partial.headers["Content-Length"] = "200"
        unreadable = response()
        unreadable.read.side_effect = IncompleteRead(b"x")
        for item in (
            TimeoutError(), IncompleteRead(b"x"), response(404), partial, unreadable,
            response(body=b"x" * (retrieval.MAX_BYTES + 1)), response(body=b"\xff"),
            response(404, content_type="application/octet-stream"),
            response(body=b""), response(body=b"  "),
        ):
            with self.subTest(item=item):
                retrieval.download.cache_clear()
                self.transport.side_effect = [item]
                self.assertIsNone(retrieval.download(PAGE))
                if not isinstance(item, Exception):
                    item.close.assert_called_once()

    def test_content_length_must_match_exactly(self):
        for length in ("-1", "0", "1", "1.0", "+12", "012", "unknown"):
            with self.subTest(length=length):
                retrieval.download.cache_clear()
                reply = response()
                reply.headers["Content-Length"] = length
                self.transport.return_value = reply
                self.assertIsNone(retrieval.download(PAGE))
                reply.close.assert_called_once()

    def test_matching_content_length_and_utf8_are_supported(self):
        body = "<p>Café.</p>".encode("utf-8")
        reply = response(body=body)
        reply.headers["Content-Length"] = str(len(body))
        self.transport.return_value = reply
        self.assertEqual(retrieval.download(PAGE), body.decode("utf-8"))

    def test_uses_configured_https_proxy_without_direct_source_dns(self):
        with patch.dict("os.environ", {"https_proxy": "http://configured.proxy:8080", "no_proxy": ""},
                        clear=True):
            self.assertEqual(retrieval.download(PAGE), "<p>Text.</p>")
        self.assertEqual(len(self.requests), 1)
        self.assertEqual(self.requests[0].host, "configured.proxy:8080")
        self.assertEqual(self.requests[0]._tunnel_host, "learn.microsoft.com")


class DefaultTransportTests(unittest.TestCase):
    def test_default_https_handler_keeps_certificate_and_hostname_verification(self):
        retrieval.download.cache_clear()
        self.addCleanup(retrieval.download.cache_clear)
        contexts = []

        def inspect_connection(handler, connection_type, request, **kwargs):
            connection = connection_type(request.host, timeout=request.timeout, **kwargs)
            try:
                contexts.append(connection._context)
            finally:
                connection.close()
            return response()

        with patch.dict("os.environ", {}, clear=True), \
                patch.object(HTTPSHandler, "do_open", autospec=True, side_effect=inspect_connection), \
                patch("socket.getaddrinfo", side_effect=socket.gaierror("no network")) as dns:
            self.assertEqual(retrieval.download(PAGE), "<p>Text.</p>")
        dns.assert_not_called()
        self.assertEqual(len(contexts), 1)
        self.assertEqual(contexts[0].verify_mode, ssl.CERT_REQUIRED)
        self.assertTrue(contexts[0].check_hostname)
