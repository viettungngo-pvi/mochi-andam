// Service worker: app mở được khi mất mạng.
// Trang chính: lấy bản mới từ mạng trước, mất mạng thì dùng bản đã lưu (bỏ qua ?fam=…).
// Thư viện Firebase, html2canvas, phông chữ: lưu lại sau lần tải đầu.
// Không chặn kết nối Firestore (googleapis), Firebase tự lo phần ngoại tuyến.
const CACHE = "mochi-v47";
// Ảnh minh hoạ ít đổi: để cache riêng, không tải lại mỗi lần cập nhật app. Khi thay ảnh cũ thì tăng số này.
const IMG_CACHE = "mochi-img-2";
const CORE = ["./", "./index.html", "./manifest.webmanifest", "./assets/apple-touch-icon.png", "./assets/logo-512.png", "./assets/icon-192.png", "./reminders.ics"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CACHE).then(c => c.addAll(CORE)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE && k !== IMG_CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const req = e.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.hostname.endsWith("googleapis.com") && !url.hostname.startsWith("fonts.")) return;
  if (req.mode === "navigate") {
    e.respondWith(
      fetch(req).then(res => {
        const copy = res.clone();
        caches.open(CACHE).then(c => c.put("./index.html", copy));
        return res;
      }).catch(() => caches.match("./index.html").then(r => r || caches.match("./")))
    );
    return;
  }
  if (url.origin === self.location.origin && url.pathname.includes("/img/")) {
    e.respondWith(caches.open(IMG_CACHE).then(c => c.match(req).then(hit => hit || fetch(req).then(res => { if (res.ok) c.put(req, res.clone()); return res; }))));
    return;
  }
  const cdn = ["www.gstatic.com", "cdnjs.cloudflare.com", "fonts.googleapis.com", "fonts.gstatic.com"].includes(url.hostname);
  if (cdn || url.origin === self.location.origin) {
    e.respondWith(
      caches.match(req, { ignoreSearch: url.origin === self.location.origin }).then(hit => {
        const net = fetch(req).then(res => {
          if (res && (res.ok || res.type === "opaque")) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(req, copy)); }
          return res;
        }).catch(() => hit);
        return hit || net;
      })
    );
  }
});

// ---------- Thông báo đẩy (Web Push) từ máy chủ mochi-push ----------
self.addEventListener("push", e => {
  let d = {};
  try { d = e.data ? e.data.json() : {}; } catch (err) { d = { body: e.data ? e.data.text() : "" }; }
  const title = d.title || "Mochi ăn dặm";
  e.waitUntil(self.registration.showNotification(title, {
    body: d.body || "",
    icon: "./assets/icon-192.png",
    badge: "./assets/icon-192.png",
    tag: d.tag || undefined,
    data: { url: d.url || "./" },
  }));
});
self.addEventListener("notificationclick", e => {
  e.notification.close();
  const target = new URL((e.notification.data && e.notification.data.url) || "./", self.registration.scope).href;
  e.waitUntil((async () => {
    const all = await clients.matchAll({ type: "window", includeUncontrolled: true });
    for (const c of all) {
      if (c.url.startsWith(self.registration.scope)) { try { await c.focus(); if ("navigate" in c) await c.navigate(target); } catch (err) {} return; }
    }
    await clients.openWindow(target);
  })());
});
