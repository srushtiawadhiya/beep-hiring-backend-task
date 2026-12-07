"""Small standard-library HTTP API for the job feed.

Run locally with: python app.py
Then visit: http://localhost:5000/jobs?city=Pune&q=analyst
"""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).parent / "data" / "jobs.json"


class JobFeedHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed_url = urlparse(self.path)
        if parsed_url.path != "/jobs":
            self.send_error(404, "Not found")
            return

        params = parse_qs(parsed_url.query)
        city = params.get("city", [None])[0]
        role = params.get("q", [None])[0]
        fresher_value = params.get("fresher_only", ["true"])[0].strip().lower()
        fresher_only = fresher_value not in {"0", "false", "no"}

        try:
            results = search(
                load(DATA_PATH),
                city=city,
                role_contains=role,
                fresher_only=fresher_only,
            )
            body = json.dumps(results, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except (OSError, ValueError, KeyError) as error:
            message = json.dumps({"error": str(error)}).encode("utf-8")
            self.send_response(500)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(message)))
            self.end_headers()
            self.wfile.write(message)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), JobFeedHandler)
    print(f"Job feed API running on port {port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\\nStopping server...")
        server.server_close()
