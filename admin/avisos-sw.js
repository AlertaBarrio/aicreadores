/* Avisos de AI Store para Control (aicreadores.com/admin).
 * Solo muestra el aviso y abre Control al tocarlo. No guarda nada. */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
self.addEventListener('push', (e) => {
  let d = {};
  try { const j = e.data ? e.data.json() : {}; d = j.data || j.notification || j; } catch (err) { d = {}; }
  const link = typeof d.link === 'string' && d.link.startsWith('https://aicreadores.com/') ? d.link : '/admin#aistore';
  e.waitUntil(self.registration.showNotification(String(d.title || 'AI Creadores').slice(0, 60), {
    body: String(d.body || '').slice(0, 220), icon: '/img/logo-512.png', badge: '/img/favicon.png',
    tag: String(d.tag || 'aviso').slice(0, 120), data: { link },
    // Que se sienta: vibra fuerte, vuelve a sonar si llega otro y se queda hasta que lo veas.
    vibrate: [300, 120, 300, 120, 500], renotify: true, requireInteraction: true,
  }));
});
self.addEventListener('notificationclick', (e) => {
  e.notification.close();
  const link = (e.notification.data && e.notification.data.link) || '/admin#aistore';
  e.waitUntil((async () => {
    const all = await self.clients.matchAll({ type: 'window', includeUncontrolled: true });
    for (const c of all) { if (c.url.includes('/admin')) { await c.focus(); if ('navigate' in c) await c.navigate(link).catch(() => {}); return; } }
    await self.clients.openWindow(link);
  })());
});
