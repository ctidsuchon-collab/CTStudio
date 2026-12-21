#!/usr/bin/env node
/*
  CTStudio relay — Node.js (no packages needed, Node 18 or newer)
  ----------------------------------------------------------------
  Run it on your own computer, a Raspberry Pi, any VPS, or a free host
  such as Render.com. It also serves the CTStudio app itself if
  index.html is in the same folder, so phones on your Wi-Fi can open
  http://YOUR-PC-IP:8787 to use CTStudio.

  RUN ON YOUR PC / RASPBERRY PI
     node relay-server.js
     → the relay address is  http://YOUR-PC-IP:8787
       (find your PC's IP with "ipconfig" on Windows or "ip a" on Linux)
     Change the port:  PORT=9000 node relay-server.js

  FREE HOSTING ON RENDER.COM (relay works from anywhere)
     1. Put this file in a new GitHub repository (name it relay-server.js).
     2. render.com → New → Web Service → connect the repository.
     3. Runtime: Node · Build command: (leave empty) · Start command:
        node relay-server.js · Instance type: Free → Create.
     4. Copy the address, e.g. https://ctstudio-relay.onrender.com
     (Free Render services sleep when idle; the first request can take
      about 30 seconds to wake it up.)

  Then in CTStudio: News → ⚙ Connections → paste the address → Save.
*/
const http = require("http"), fs = require("fs"), path = require("path");
const PORT = +process.env.PORT || 8787;
const ALLOWED = [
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
];
// News pictures live on many different websites, so any host is allowed
// for pictures only (image/* responses, up to 6 MB). Set to false to turn off.
const ALLOW_IMAGES_ANY_HOST = true;
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS", "Access-Control-Allow-Headers": "*", "Access-Control-Max-Age": "86400" };
const cache = new Map(); // url -> { t, type, body }
const MIME = { ".html": "text/html; charset=utf-8", ".js": "text/javascript", ".json": "application/json", ".png": "image/png", ".txt": "text/plain; charset=utf-8", ".css": "text/css" };

const allowed = h => ALLOWED.some(a => h === a || h.endsWith("." + a));
// never relay to this computer or your home network (protects your router etc.)
const privateHost = h => /^(localhost|.*\.local|.*\.lan|.*\.internal|127\.|10\.|192\.168\.|169\.254\.|172\.(1[6-9]|2\d|3[01])\.|0\.|\[?::1\]?$|\[?f[cd]|\[?fe80)/i.test(h) || /^\d+$/.test(h);
const send = (res, code, body, type = "text/plain; charset=utf-8", extra = {}) => { res.writeHead(code, { ...CORS, "Content-Type": type, ...extra }); res.end(body); };

http.createServer(async (req, res) => {
  try {
    if (req.method === "OPTIONS") return send(res, 204, "");
    const u = new URL(req.url, "http://x");
    const target = u.searchParams.get("url");
    if (!target) {
      // serve the CTStudio app if it sits next to this file
      let f = decodeURIComponent(u.pathname); if (f === "/") f = "/index.html";
      const file = path.join(__dirname, path.normalize(f).replace(/^(\.\.[\/\\])+/, ""));
      if (file.startsWith(__dirname) && fs.existsSync(file) && fs.statSync(file).isFile() && !/relay|\.py$/.test(path.basename(file)))
        return send(res, 200, fs.readFileSync(file), MIME[path.extname(file)] || "application/octet-stream");
      return send(res, 200, "CTStudio relay is running ✓");
    }
    let t; try { t = new URL(target); } catch { return send(res, 400, "Bad url"); }
    if (!/^https?:$/.test(t.protocol)) return send(res, 400, "Bad protocol");
    const host = t.hostname.toLowerCase(), ok = allowed(host);
    if (!ok && (!ALLOW_IMAGES_ANY_HOST || privateHost(host))) return send(res, 403, "Host not allowed: " + host);

    const c = cache.get(target);
    if (c && Date.now() - c.t < (/gutenberg|githubusercontent/.test(host) ? 6 * 3600e3 : 5 * 60e3)) return send(res, 200, c.body, c.type, { "X-Cache": "hit" });

    const up = await fetch(t, { redirect: "follow", headers: { "User-Agent": "Mozilla/5.0 (CTStudio relay)", "Accept": "*/*" }, signal: AbortSignal.timeout(25000) });
    const type = up.headers.get("content-type") || "text/plain; charset=utf-8";
    if (!ok && !type.startsWith("image/")) return send(res, 403, "Host not allowed: " + host);
    const body = Buffer.from(await up.arrayBuffer());
    if (!ok && body.length > 6e6) return send(res, 413, "Picture too large");
    if (up.ok && body.length < 3e6) { cache.set(target, { t: Date.now(), type, body }); if (cache.size > 400) cache.delete(cache.keys().next().value); }
    send(res, up.status, body, type, { "Cache-Control": "public, max-age=300" });
    console.log(new Date().toISOString().slice(11, 19), up.status, host, (body.length / 1024).toFixed(0) + " KB");
  } catch (e) { send(res, 502, "Relay error: " + e.message); }
}).listen(PORT, "0.0.0.0", () => {
  const ips = Object.values(require("os").networkInterfaces()).flat().filter(i => i && i.family === "IPv4" && !i.internal).map(i => i.address);
  console.log("CTStudio relay running on port " + PORT);
  ips.forEach(ip => console.log("  Relay address for CTStudio:  http://" + ip + ":" + PORT));
});
