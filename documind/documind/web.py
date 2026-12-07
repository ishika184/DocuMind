"""Shows results/results.csv at http://localhost:8000"""
import csv
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

def page():
    path = Path("results/results.csv")
    if not path.exists():
        return "<p>No results yet. Run documind first.</p>"
    with path.open(newline="") as f:
        rows = list(csv.reader(f))
    def tr(cells, tag):
        return "<tr>" + "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in cells) + "</tr>"
    return "<table>" + tr(rows[0], "th") + "".join(tr(r, "td") for r in rows[1:]) + "</table>"

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = ("<!doctype html><meta charset='utf-8'><title>DocuMind</title>"
                "<style>body{font-family:sans-serif;margin:2rem}table{border-collapse:collapse}"
                "td,th{border:1px solid #999;padding:6px 12px;text-align:left}</style>"
                "<h1>DocuMind results</h1>" + page()).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    print("Open http://localhost:8000  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
