# SPDX-License-Identifier: MIT
# SPDX-FileCopyrightText: Lufox Digital GmbH
# /// script
# requires-python = ">=3.11"
# dependencies = []
#
# [tool.ty.environment]
# root = ["."]
# ///

"""Tests for `_lib/admin_http.py`: the token stays with the homeserver's origin.

Run directly (stdlib only):

    python3 skills/matrix-administration/scripts/_lib/test_admin_http.py
"""

import json
import os
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import admin_http


class Recorder(BaseHTTPRequestHandler):
    """Answers with a redirect when `redirect_to` is set, else with JSON."""

    redirect_to = None
    seen: list

    def do_GET(self):
        self.seen.append((self.path, self.headers.get("Authorization")))
        if self.redirect_to and not self.path.startswith("/done"):
            self.send_response(302)
            self.send_header("Location", self.redirect_to)
            self.end_headers()
            return
        body = json.dumps({"ok": True}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


def serve(redirect_to=None):
    handler = type("H", (Recorder,), {"redirect_to": redirect_to, "seen": []})
    server = HTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, handler


class RedirectAuthorizationTests(unittest.TestCase):
    def start(self, redirect_to=None):
        server, handler = serve(redirect_to)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_address[1]}", handler

    def test_token_not_sent_to_another_origin_after_redirect(self):
        other_url, other = self.start()
        home_url, home = self.start(redirect_to=f"{other_url}/done")
        result = admin_http.admin_request(
            {"homeserver": home_url, "admin_token": "SECRET"}, "GET", "/v1/rooms"
        )
        self.assertEqual(result, {"ok": True})
        self.assertEqual(home.seen[0][1], "Bearer SECRET")
        self.assertEqual(other.seen, [("/done", None)])

    def test_token_kept_on_same_origin_redirect(self):
        home_url, home = self.start()
        home.redirect_to = f"{home_url}/done"
        admin_http.admin_request(
            {"homeserver": home_url, "admin_token": "SECRET"}, "GET", "/v1/rooms"
        )
        self.assertEqual(
            [auth for _, auth in home.seen], ["Bearer SECRET", "Bearer SECRET"]
        )


class TokenTests(unittest.TestCase):
    def test_an_access_token_alone_is_never_sent(self):
        server, handler = serve()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_address[1]}"
        for call in (admin_http.admin_request, admin_http.client_request):
            with self.subTest(call=call.__name__), self.assertRaises(KeyError):
                call({"homeserver": url, "access_token": "OLD"}, "GET", "/v1/rooms")
        self.assertEqual(handler.seen, [])


class RequestLine(Recorder):
    """Records the raw request line: http.server collapses a leading "//"
    in self.path, so the path alone cannot show a doubled slash."""

    lines: list

    def do_GET(self):
        self.lines.append(self.requestline.split()[1])
        super().do_GET()


class HomeserverUrlTests(unittest.TestCase):
    def test_a_trailing_slash_does_not_double_the_path_slash(self):
        # matrix-e2ee-cli writes the session's homeserver as a serialized
        # URL, "https://matrix.example.org/", and load_config takes it over.
        handler = type("H", (RequestLine,), {"seen": [], "lines": []})
        server = HTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_address[1]}/"
        config = {"homeserver": url, "admin_token": "SECRET"}
        admin_http.admin_request(config, "GET", "/v1/rooms")
        admin_http.client_request(config, "GET", "/joined_rooms")
        self.assertEqual(
            handler.lines,
            ["/_synapse/admin/v1/rooms", "/_matrix/client/v3/joined_rooms"],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
