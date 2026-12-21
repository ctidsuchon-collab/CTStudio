// CTStudio service worker — caches the app shell so it opens with no connection.
const CACHE = "ctstudio-v70";
const SHELL = ["./", "./index.html", "./manifest.json", "./icon-192.png", "./icon-512.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL)).then(() => self.skipWaiting())); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const u = new URL(e.request.url);
  if (e.request.method !== "GET") return;
  // App shell + Google Fonts: cache-first. Everything else (news, books APIs): network only — the app stores those in IndexedDB itself.
  // Book files are copied into IndexedDB by the app, so don't keep a second copy in the cache.
  if (u.pathname.includes("/books/")) return;
  if (u.pathname.endsWith("/version.json")) return;   // update check must always hit the network
  const isShell = u.origin === location.origin;
  const isFont = /fonts\.(googleapis|gstatic)\.com$/.test(u.hostname);
  if (!isShell && !isFont) return;
  e.respondWith(caches.match(e.request, { ignoreSearch: isShell }).then(hit => {
    const net = fetch(e.request).then(r => { if (r && (r.ok || r.type === "opaque")) { const cp = r.clone(); caches.open(CACHE).then(c => c.put(e.request, cp)); } return r; }).catch(() => hit || caches.match("./index.html"));
    return hit || net;
  }));
});
