/* Pyss PWA Service Worker - Statik varliklari hizli sunar */

const CACHE_ADI = "pyss-shell-v4";
const STATIK_DOSYALAR = ["/", "/styles.css", "/syntax.js", "/app.js", "/manifest.json", "/icon.svg"];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_ADI).then((cache) => cache.addAll(STATIK_DOSYALAR)).catch(() => {})
  );
  self.skipWaiting();
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys().then((anahtarlar) =>
      Promise.all(
        anahtarlar.filter((k) => k !== CACHE_ADI).map((k) => caches.delete(k))
      )
    )
  );
  self.clients.claim();
});

self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || url.pathname.startsWith("/api/")) {
    return;
  }
  event.respondWith(
    fetch(event.request)
      .then((yanit) => {
        const kopya = yanit.clone();
        caches.open(CACHE_ADI).then((cache) => cache.put(event.request, kopya)).catch(() => {});
        return yanit;
      })
      .catch(() => caches.match(event.request))
  );
});
