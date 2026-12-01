
// FoodWise Service Worker

const CACHE_NAME = "foodwise-v1";

// Static files to cache
const STATIC_FILES = [
    "/static/css/style.css",
    "/static/icons/icon-192.png",
    "/static/icons/icon-512.png",
    "/static/manifest.json"
];

// Install the service worker
self.addEventListener("install", event => {

    event.waitUntil(
        caches.open(CACHE_NAME).then(cache => {
            return cache.addAll(STATIC_FILES);
        })
    );

    self.skipWaiting();
});

// Remove old FoodWise caches
self.addEventListener("activate", event => {

    event.waitUntil(
        caches.keys().then(cacheNames => {

            return Promise.all(
                cacheNames
                    .filter(name =>
                        name.startsWith("foodwise-") &&
                        name !== CACHE_NAME
                    )
                    .map(name => caches.delete(name))
            );

        }).then(() => self.clients.claim())
    );
});

// Serve static files
self.addEventListener("fetch", event => {

    const url = new URL(event.request.url);

    if (
        event.request.method === "GET" &&
        url.origin === self.location.origin &&
        STATIC_FILES.includes(url.pathname)
    ) {

        event.respondWith(
            fetch(event.request).catch(() => {
                return caches.open(CACHE_NAME).then(cache => {
                    return cache.match(url.pathname);
                });
            })
        );

    }
});
