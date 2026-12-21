/*
  CTStudio relay for Google Apps Script (free, no server, no credit card)
  ---------------------------------------------------------------------
  Lets the CTStudio web app download news feeds and library books that
  normally block browser apps. Runs on Google's servers under your own
  Google account. Free quota: about 20,000 downloads a day.

  SETUP (about 5 minutes)
   1. Open https://script.google.com and sign in with a Google account.
   2. Click "New project". Delete the sample code and paste this whole file.
   3. Click the disk icon to save. Name the project "CTStudio relay".
   4. Click Deploy → New deployment. Click the gear icon → choose "Web app".
        Description:      CTStudio relay
        Execute as:       Me
        Who has access:   Anyone
      Click Deploy.
   5. Google asks you to authorize: Authorize access → choose your account →
      "Advanced" → "Go to CTStudio relay (unsafe)" → Allow.
      (It says "unsafe" only because you wrote the script yourself.)
   6. Copy the Web app URL. It ends in /exec, for example:
        https://script.google.com/macros/s/AKfycb.../exec
   7. In CTStudio: News → ⚙ Connections → paste the URL → Save → Test connections.

  If you edit the script later, use Deploy → Manage deployments → Edit →
  Version: New version → Deploy, so the same URL keeps working.

  The relay only fetches the sites CTStudio uses (list below), so nobody can
  use it as an open proxy. Pictures are fetched directly by the app.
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

function doGet(e) {
  const p = (e && e.parameter) || {};
  const target = p.url;
  if (!target) return text_("CTStudio relay is running ✓");
  const m = String(target).match(/^https?:\/\/([^\/:?#]+)/i);
  if (!m) return text_("Bad url");
  const host = m[1].toLowerCase();
  if (!ALLOWED.some(function (a) { return host === a || host.endsWith("." + a); })) return text_("Host not allowed: " + host);

  // Small responses are cached for 5 minutes (books for 6 hours) to save quota.
  const cache = CacheService.getScriptCache();
  const key = Utilities.base64EncodeWebSafe(Utilities.computeDigest(Utilities.DigestAlgorithm.MD5, target));
  const hit = cache.get(key);
  if (hit) return text_(hit);

  const res = UrlFetchApp.fetch(target, {
    muteHttpExceptions: true,
    followRedirects: true,
    headers: { "User-Agent": "Mozilla/5.0 (CTStudio relay)", "Accept": "*/*" }
  });
  const code = res.getResponseCode();
  if (code >= 400) return text_("Relay error: " + host + " answered HTTP " + code);
  const body = res.getContentText();
  if (body.length < 95000) {
    try { cache.put(key, body, /gutenberg|githubusercontent/.test(host) ? 21600 : 300); } catch (err) {}
  }
  return text_(body);
}

function text_(s) {
  return ContentService.createTextOutput(s).setMimeType(ContentService.MimeType.TEXT);
}
