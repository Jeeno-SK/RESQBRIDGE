const prefix = "resqbridge-public-shell-";
let shell;

self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const response = await fetch("/", { cache: "reload", credentials: "omit" });
    if (!response.ok || response.redirected) throw new Error("Public shell unavailable");
    const html = await response.clone().text();
    const assets = [...new Set(html.match(/\/assets\/[\w.-]+\.(?:js|css)/g))];
    if (!assets.some((asset) => asset.endsWith(".js"))) throw new Error("Public assets unavailable");
    const key = prefix + assets.join("|");
    const cache = await caches.open(key);
    await Promise.all(assets.map(async (asset) => {
      const file = await fetch(asset, { cache: "reload", credentials: "omit" });
      if (!file.ok || file.redirected) throw new Error("Public asset unavailable");
      await cache.put(asset, file);
    }));
    await cache.put("/", response);
    shell = key;
    await self.skipWaiting();
  })());
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    const names = (await caches.keys()).filter((name) => name.startsWith(prefix));
    const active = shell ?? names.at(-1);
    await Promise.all(names.filter((name) => name !== active).map((name) => caches.delete(name)));
    await self.clients.claim();
  })());
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  const address = new URL(request.url);
  if (request.method !== "GET" || address.origin !== self.location.origin || address.search) return;
  const navigation = request.mode === "navigate" && address.pathname === "/";
  const asset = /^\/assets\/[\w.-]+\.(?:js|css)$/.test(address.pathname);
  if (!navigation && !asset) return;
  event.respondWith(fetch(request).catch(async () => {
    const names = (await caches.keys()).filter((name) => name.startsWith(prefix));
    const key = shell ?? names.at(-1);
    const cached = key && await (await caches.open(key)).match(address.pathname);
    if (!cached) throw new Error("Public shell unavailable offline");
    return cached;
  }));
});
