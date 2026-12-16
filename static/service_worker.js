const CACHE_NAME = "cineid-v1";
const ASSETS = [
    "/",
    "/scanner",
    "/search",
    "/static/style.css",
    "/static/script.js",
    "/static/icons/icon-192x192.png",
    "/static/icons/icon-512x512.png"
];

// Save the core files and activate the new version straight away
self.addEventListener("install", event => {
    self.skipWaiting();
    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => cache.addAll(ASSETS))
    );
});

// Delete caches left over from older versions
self.addEventListener("activate", event => {
    event.waitUntil(
        caches.keys()
            .then(names => Promise.all(
                names.filter(name => name !== CACHE_NAME)
                     .map(name => caches.delete(name))
            ))
            .then(() => self.clients.claim())
    );
});

self.addEventListener("fetch", event => {
    // Uploads (POST) go directly to the server
    if (event.request.method !== "GET") return;

    // Try the network first, and use the saved copy only if offline
    event.respondWith(
        fetch(event.request).catch(() => caches.match(event.request))
    );
});
