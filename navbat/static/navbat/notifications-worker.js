self.addEventListener("notificationclick", (event) => {
  event.notification.close();
  const url = new URL(event.notification.data?.url || "/", self.location.origin);
  if (url.origin !== self.location.origin) return;
  event.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((pages) => {
    const ticket = pages.find((page) => new URL(page.url).pathname === url.pathname);
    return ticket ? ticket.focus() : self.clients.openWindow(url.href);
  }));
});
