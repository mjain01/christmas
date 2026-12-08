#!/usr/bin/env python3
"""Christmas Game leaderboard server. Python 3.8+, no extra packages.
Run:  python server.py     Open: http://localhost:8000
"""
import json, os, re, sys, zipfile, socket
import xml.etree.ElementTree as ET
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))
ODS = os.path.join(BASE, "scores.ods")
RES = os.path.join(BASE, "resources")
PORT = int(os.environ.get("PORT", 8000))
IMG = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif"}
NS = {"t": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
      "o": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
      "x": "urn:oasis:names:tc:opendocument:xmlns:text:1.0"}
A = lambda p, n: "{%s}%s" % (NS[p], n)

def norm(s): return re.sub(r"[^a-z0-9]", "", str(s).lower())

def read_rows():
    with zipfile.ZipFile(ODS) as z:
        root = ET.fromstring(z.read("content.xml"))
    table = root.find(".//t:table", NS)  # first sheet
    rows = []
    for r in table.iter(A("t", "table-row")):
        cells = []
        for c in r.findall("t:table-cell", NS):
            rep = min(int(c.get(A("t", "number-columns-repeated"), 1)), 50)
            vt = c.get(A("o", "value-type"))
            if vt in ("float", "percentage", "currency"):
                v = float(c.get(A("o", "value")))
            else:
                v = "".join("".join(p.itertext()) for p in c.findall("x:p", NS)).strip()
            cells += [v] * rep
        if any(v != "" for v in cells):
            rows.append(cells)
    return rows

def build():
    rows = read_rows()
    if not rows: return []
    head = [str(h).strip().lower() for h in rows[0]]
    photos = {}
    if os.path.isdir(RES):
        for f in os.listdir(RES):
            s, e = os.path.splitext(f)
            if e.lower() in IMG: photos[norm(s)] = f
    name_i = next((i for i, h in enumerate(head) if h in ("name", "player", "players")), 0)
    score_i = next((i for i, h in enumerate(head)
                    if h in ("total", "score", "points", "total score", "total points")), None)
    out = []
    for r in rows[1:]:
        name = str(r[name_i]).strip() if name_i < len(r) else ""
        if not name: continue
        if score_i is not None and score_i < len(r) and isinstance(r[score_i], float):
            score = r[score_i]
        else:  # no Total column: sum every numeric cell in the row
            score = sum(v for i, v in enumerate(r) if i != name_i and isinstance(v, float))
        p = photos.get(norm(name))
        out.append({"name": name, "score": int(score) if score == int(score) else round(score, 2),
                    "photo": "/resources/" + p if p else None})
    out.sort(key=lambda p: (-p["score"], p["name"].lower()))
    rank = 0
    for i, p in enumerate(out):
        if i == 0 or p["score"] != out[i - 1]["score"]: rank = i + 1
        p["rank"] = rank
    return out

class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=BASE, **k)
    def end_headers(self):
        self.send_header("Cache-Control", "no-store"); super().end_headers()
    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/leaderboard":
            try: body, code = json.dumps({"players": build()}), 200
            except Exception as e: body, code = json.dumps({"error": str(e)}), 500
            b = body.encode()
            self.send_response(code); self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        elif path in ("/", "/index.html") or path.startswith("/resources/"):
            super().do_GET()
        else:
            self.send_error(404)  # keeps scores.ods / server.py private
    def log_message(self, *a): pass

if __name__ == "__main__":
    try: ip = socket.gethostbyname(socket.gethostname())
    except Exception: ip = "your-ip"
    print(f"Leaderboard running:\n  This computer: http://localhost:{PORT}\n  Same network:  http://{ip}:{PORT}")
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
