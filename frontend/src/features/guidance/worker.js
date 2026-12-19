const cacheName = "resqbridge-guidance-notice-v1";
const notice = "/guidance/offline.html";

self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const response = await fetch(notice, { cache: "reload", credentials: "omit" });
    if (!response.ok || response.redirected) throw new Error("Static notice unavailable");
    await (await caches.open(cacheName)).put(notice, response);
    await self.skipWaiting();
  })());
});
self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (event) => {
  const url = new URL(event.request.url);
  if (event.request.method !== "GET" || event.request.mode !== "navigate" ||
      url.origin !== self.location.origin || url.pathname !== "/guidance/") return;
  event.respondWith(fetch(event.request).catch(async () => {
    const fallback = await caches.match(notice, { cacheName });
    return fallback ?? Response.error();
  }));
});
