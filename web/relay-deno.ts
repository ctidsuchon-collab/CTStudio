/*
  CTStudio relay — Deno Deploy (free hosting, no credit card)
  -----------------------------------------------------------
   1. Go to https://dash.deno.com and sign in with GitHub.
   2. New Playground (or New Project → Playground).
   3. Delete the sample code, paste this whole file, click "Save & Deploy".
   4. Copy the address, e.g. https://ctstudio-relay.deno.dev
   5. In CTStudio: News → ⚙ Connections → paste the address → Save.
*/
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
const ALLOW_IMAGES_ANY_HOST = true; // pictures (image/*) from any site, up to 6 MB
const CORS = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS", "Access-Control-Allow-Headers": "*", "Access-Control-Max-Age": "86400" };
const allowed = (h: string) => ALLOWED.some(a => h === a || h.endsWith("." + a));
const privateHost = (h: string) => /^(localhost|.*\.local|.*\.internal|127\.|10\.|192\.168\.|169\.254\.|172\.(1[6-9]|2\d|3[01])\.|0\.|\[?::1\]?$|\[?f[cd]|\[?fe80)/i.test(h) || /^\d+$/.test(h);
const reply = (body: BodyInit | null, status = 200, type = "text/plain; charset=utf-8") => new Response(body, { status, headers: { ...CORS, "content-type": type } });

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return reply(null, 204);
  const target = new URL(req.url).searchParams.get("url");
  if (!target) return reply("CTStudio relay is running ✓");
  let t: URL; try { t = new URL(target); } catch { return reply("Bad url", 400); }
  if (!/^https?:$/.test(t.protocol)) return reply("Bad protocol", 400);
  const host = t.hostname.toLowerCase(), ok = allowed(host);
  if (!ok && (!ALLOW_IMAGES_ANY_HOST || privateHost(host))) return reply("Host not allowed: " + host, 403);
  try {
    const up = await fetch(t, { redirect: "follow", headers: { "User-Agent": "Mozilla/5.0 (CTStudio relay)", "Accept": "*/*" }, signal: AbortSignal.timeout(25000) });
    const type = up.headers.get("content-type") || "text/plain; charset=utf-8";
    if (!ok && !type.startsWith("image/")) return reply("Host not allowed: " + host, 403);
    const body = new Uint8Array(await up.arrayBuffer());
    if (!ok && body.length > 6e6) return reply("Picture too large", 413);
    const r = reply(body, up.status, type); r.headers.set("cache-control", "public, max-age=300"); return r;
  } catch (e) { return reply("Relay error: " + (e as Error).message, 502); }
});
