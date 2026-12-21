#!/usr/bin/env python3
"""
CTStudio relay — Python (no packages needed, Python 3.8 or newer)
------------------------------------------------------------------
Run it on Windows, Mac, Linux or a Raspberry Pi:

    python3 relay_server.py          (Windows: py relay_server.py)

It prints the relay address, e.g.  http://192.168.1.20:8787
Paste that in CTStudio: News -> Connections -> Save.

It also serves the CTStudio app if index.html is in the same folder, so
phones on your Wi-Fi can open http://YOUR-PC-IP:8787 to use CTStudio.
Change the port with:  python3 relay_server.py 9000

Free online hosting: PythonAnywhere (pythonanywhere.com) free accounts can
only reach an approved list of sites, so for hosting online the Google
Apps Script or Node.js versions are a better choice.
"""
import os, re, sys, time, socket, threading, urllib.request, urllib.parse, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else int(os.environ.get("PORT", 8787))
HERE = os.path.dirname(os.path.abspath(__file__))
ALLOWED = [
    "news.google.com",
    "www.bing.com",
    "bing.com",
    "content.guardianapis.com",
    "api.gdeltproject.org",
    "api.rss2json.com",
    "pocketworld.org",
    "r.jina.ai",
    "gutendex.com",
    "www.gutenberg.org",
    "gutenberg.org",
    "gutenberg.pglaf.org",
    "aleph.gutenberg.org",
    "raw.githubusercontent.com",
    "api.open-meteo.com",
    "geocoding-api.open-meteo.com",
    "api.rainviewer.com",
    "api.adsb.lol",
    "api.airplanes.live",
    "opendata.adsb.fi",
    "ipwho.is",
    "api.bigdatacloud.net"
]
ALLOW_IMAGES_ANY_HOST = True   # pictures (image/*) from any site, up to 6 MB
CACHE, LOCK = {}, threading.Lock()
MIME = {".html": "text/html; charset=utf-8", ".js": "text/javascript", ".json": "application/json",
        ".png": "image/png", ".txt": "text/plain; charset=utf-8", ".css": "text/css"}

PRIVATE = re.compile(r"^(localhost|.*\.local|.*\.lan|.*\.internal|127\.|10\.|192\.168\.|169\.254\.|172\.(1[6-9]|2\d|3[01])\.|0\.|::1$|f[cd]|fe80|\d+$)", re.I)

def allowed(h):
    return any(h == a or h.endswith("." + a) for a in ALLOWED)

class Relay(BaseHTTPRequestHandler):
    def _send(self, code, body=b"", ctype="text/plain; charset=utf-8", extra=None):
        if isinstance(body, str): body = body.encode()
        self.send_response(code)
        for k, v in {"Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
                     "Access-Control-Allow-Headers": "*", "Content-Type": ctype, "Content-Length": str(len(body)),
                     **(extra or {})}.items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD": self.wfile.write(body)

    def do_OPTIONS(self): self._send(204)
    def do_HEAD(self): self.do_GET()

    def do_GET(self):
        q = urllib.parse.urlparse(self.path)
        target = urllib.parse.parse_qs(q.query).get("url", [None])[0]
        if not target:
            f = urllib.parse.unquote(q.path)
            f = "/index.html" if f == "/" else f
            full = os.path.normpath(os.path.join(HERE, f.lstrip("/")))
            if full.startswith(HERE) and os.path.isfile(full) and "relay" not in os.path.basename(full):
                with open(full, "rb") as fh:
                    return self._send(200, fh.read(), MIME.get(os.path.splitext(full)[1], "application/octet-stream"))
            return self._send(200, "CTStudio relay is running \u2713")
        t = urllib.parse.urlparse(target)
        if t.scheme not in ("http", "https") or not t.hostname:
            return self._send(400, "Bad url")
        host = t.hostname.lower(); ok = allowed(host)
        if not ok and (not ALLOW_IMAGES_ANY_HOST or PRIVATE.match(host)):
            return self._send(403, "Host not allowed: " + host)
        ttl = 6 * 3600 if ("gutenberg" in host or "githubusercontent" in host) else 300
        with LOCK: hit = CACHE.get(target)
        if hit and time.time() - hit[0] < ttl:
            return self._send(200, hit[2], hit[1], {"X-Cache": "hit"})
        try:
            req = urllib.request.Request(target, headers={"User-Agent": "Mozilla/5.0 (CTStudio relay)", "Accept": "*/*"})
            try:
                r = urllib.request.urlopen(req, timeout=25); code = r.status
            except urllib.error.HTTPError as e:
                r = e; code = e.code
            ctype = r.headers.get("Content-Type", "text/plain; charset=utf-8")
            if not ok and not ctype.startswith("image/"):
                return self._send(403, "Host not allowed: " + host)
            body = r.read(6_000_001 if not ok else 60_000_000)
            if not ok and len(body) > 6_000_000:
                return self._send(413, "Picture too large")
            if code < 400 and len(body) < 3_000_000:
                with LOCK:
                    CACHE[target] = (time.time(), ctype, body)
                    if len(CACHE) > 400: CACHE.pop(next(iter(CACHE)))
            self._send(code, body, ctype, {"Cache-Control": "public, max-age=300"})
        except Exception as e:
            self._send(502, "Relay error: %s" % e)

    def log_message(self, fmt, *a):
        sys.stdout.write("%s %s\n" % (time.strftime("%H:%M:%S"), fmt % a))

def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("10.255.255.255", 1)); ip = s.getsockname()[0]; s.close(); return ip
    except Exception:
        return "127.0.0.1"

if __name__ == "__main__":
    print("CTStudio relay running on port %d" % PORT)
    print("  Relay address for CTStudio:  http://%s:%d" % (lan_ip(), PORT))
    print("  Press Ctrl+C to stop.")
    ThreadingHTTPServer(("0.0.0.0", PORT), Relay).serve_forever()
