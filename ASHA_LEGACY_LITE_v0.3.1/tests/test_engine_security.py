# -*- coding: utf-8 -*-
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

from asha_core.engine import LocalOpenAIEngine, EngineUnavailable


class _RedirectHandler(BaseHTTPRequestHandler):
    hits = 0

    def do_POST(self):
        type(self).hits += 1
        self.send_response(302)
        self.send_header("Location", "http://127.0.0.1:1/should-not-be-followed")
        self.end_headers()

    def log_message(self, fmt, *args):
        pass


class EngineSecurityTests(unittest.TestCase):
    def test_external_host_is_rejected(self):
        with self.assertRaises(ValueError):
            LocalOpenAIEngine("http://example.com/v1/chat/completions", "model")

    def test_localhost_alias_is_rejected_in_favor_of_literal_ip(self):
        with self.assertRaises(ValueError):
            LocalOpenAIEngine("http://localhost:8080/v1/chat/completions", "model")

    def test_credentials_and_query_are_rejected(self):
        with self.assertRaises(ValueError):
            LocalOpenAIEngine("http://user:pass@127.0.0.1:8080/chat", "model")
        with self.assertRaises(ValueError):
            LocalOpenAIEngine("http://127.0.0.1:8080/chat?redirect=https://bad", "model")

    def test_http_redirect_is_blocked(self):
        server = HTTPServer(("127.0.0.1", 0), _RedirectHandler)
        port = server.server_address[1]
        _RedirectHandler.hits = 0
        thread = threading.Thread(target=server.serve_forever)
        thread.daemon = True
        thread.start()
        try:
            engine = LocalOpenAIEngine(
                "http://127.0.0.1:{}/v1/chat/completions".format(port), "test-model", timeout=5)
            with self.assertRaises(EngineUnavailable):
                engine.respond([{"role": "user", "content": "سلام"}])
            self.assertEqual(_RedirectHandler.hits, 1)
        finally:
            server.shutdown()
            thread.join(timeout=2)
            server.server_close()


if __name__ == "__main__":
    unittest.main()
