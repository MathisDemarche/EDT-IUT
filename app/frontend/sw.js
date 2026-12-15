const CACHE_NAME = 'satellys-shell-v35';
const SHELL = [
  './index.html',
  './app.css',
  './app.js',
  './styles.css',
  './modules/catalog.js',
  './modules/calendar.js',
  './modules/theme.js',
  './modules/notes.js',
  './modules/homework.js',
  './modules/absences.js',
  './vendor/alpine.min.js',
  './manifest.json',
  './icons/icon-192.svg',
  './icons/icon-512.svg'
];

self.addEventListener('install', event => {
  event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(SHELL)));
  self.skipWaiting();
});

self.addEventListener('activate', event => {
  event.waitUntil(
    caches.keys().then(keys => Promise.all(
      keys.filter(key => key !== CACHE_NAME).map(key => caches.delete(key))
    ))
  );
  self.clients.claim();
});

self.addEventListener('fetch', event => {
  const requestUrl = new URL(event.request.url);
  if (requestUrl.pathname.includes('/api/')) return;

  if (event.request.mode === 'navigate') {
    event.respondWith(
      caches.match('./index.html').then(cached => {
        const refresh = fetch(event.request).then(response => {
          if (response.ok) caches.open(CACHE_NAME).then(cache => cache.put('./index.html', response.clone()));
          return response;
        }).catch(() => null);
        return cached || refresh;
      })
    );
    return;
  }

  event.respondWith(caches.match(event.request).then(cached => {
    const refresh = fetch(event.request).then(response => {
      if (event.request.method === 'GET' && response.ok) caches.open(CACHE_NAME).then(cache => cache.put(event.request, response.clone()));
      return response;
    }).catch(() => null);
    return cached || refresh;
  }));
});

self.addEventListener('notificationclick', event => {
  event.notification.close();
  const destination = event.action === 'add-homework'
    ? './index.html?action=add-devoir'
    : './index.html';
  event.waitUntil(clients.openWindow(destination));
});
