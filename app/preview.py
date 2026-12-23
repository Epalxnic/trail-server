import json
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse, parse_qs

from app.core.service import process_route
from app.core.geo import distance_meters
from app.core.validate import coordinates_ok

ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
SAMPLES = ROOT.parent / "samples"
ALLOWED = {"test.gpx", "tunnel.gpx", "noise.gpx"}
API_VERSION = 2


def pick_route(lat1, lon1, lat2, lon2, speed_kmh, gain_m, steps=24):
    a = {"lat": lat1, "lon": lon1, "ele": None, "time": None}
    b = {"lat": lat2, "lon": lon2, "ele": None, "time": None}
    if not coordinates_ok(a) or not coordinates_ok(b):
        return {"status": "error", "reason": "bad_coordinates",
                "points": [], "stats": None, "gaps": [], "assumed": False}
    points = []
    for i in range(steps + 1):
        t = i / steps
        points.append({"lat": lat1 + (lat2 - lat1) * t,
                       "lon": lon1 + (lon2 - lon1) * t,
                       "ele": None, "time": None})
    distance = 0.0
    for i in range(len(points) - 1):
        distance += distance_meters(points[i], points[i + 1])
    hours = (distance / 1000.0) / max(speed_kmh, 0.5) + gain_m / 600.0
    return {"status": "ok", "reason": None, "points": points, "gaps": [],
            "assumed": True,
            "stats": {"distance_m": round(distance, 1),
                      "elevation_gain_m": round(gain_m, 1),
                      "estimated_hours": round(hours, 3)}}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        q = parse_qs(parsed.query)
        if parsed.path == "/api/version":
            self._send(200, {"api": API_VERSION, "name": "trail-preview"})
        elif parsed.path == "/api/route":
            name = q.get("file", ["test.gpx"])[0]
            if name not in ALLOWED:
                self._send(404, {"status": "error", "reason": "file_not_found",
                                 "points": [], "stats": None, "gaps": []})
                return
            self._send(200, process_route(str(SAMPLES / name)))
        elif parsed.path == "/api/pick":
            try:
                lat1 = float(q["lat1"][0]); lon1 = float(q["lon1"][0])
                lat2 = float(q["lat2"][0]); lon2 = float(q["lon2"][0])
                speed = min(max(float(q.get("speed", ["5"])[0]), 1.0), 12.0)
                gain = min(max(float(q.get("gain", ["0"])[0]), 0.0), 3000.0)
            except (KeyError, ValueError, IndexError):
                self._send(400, {"status": "error", "reason": "bad_params",
                                 "points": [], "stats": None, "gaps": []})
                return
            self._send(200, pick_route(lat1, lon1, lat2, lon2, speed, gain))
        elif parsed.path in ("/", "/index.html"):
            self._send(200, (STATIC / "index.html").read_bytes(),
                       content_type="text/html; charset=utf-8")
        else:
            self._send(404, {"status": "error", "reason": "not_found",
                             "points": [], "stats": None, "gaps": []})

    def _send(self, code, payload, content_type="application/json; charset=utf-8"):
        body = payload if isinstance(payload, bytes) else json.dumps(
            payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    print("Превью: http://127.0.0.1:8000  (API v%d)" % API_VERSION)
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
