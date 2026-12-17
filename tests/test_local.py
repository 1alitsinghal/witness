import json
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from witness.local import decide


class Fixture(BaseHTTPRequestHandler):
    def do_POST(self):
        request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.model = request["model"]
        message = {"content": json.dumps({"action": "read", "tokens": 9000})}
        self.send_response(200)
        self.end_headers()
        self.wfile.write(
            json.dumps(
                {"choices": [{"message": message}], "usage": {"total_tokens": 7}}
            ).encode()
        )

    def log_message(self, *args):
        pass


class LocalTest(unittest.TestCase):
    def test_usage_from_server(self):
        with HTTPServer(("127.0.0.1", 0), Fixture) as server:
            thread = Thread(target=server.handle_request, daemon=True)
            thread.start()
            result = decide({}, "fixture", server.server_port)
            thread.join(2)
            self.assertEqual(server.model, "fixture")
            self.assertEqual(result, {"action": "read", "key": "", "tokens": 7})
