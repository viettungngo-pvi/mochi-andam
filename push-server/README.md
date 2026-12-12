# mochi-push

Máy chủ thông báo của app Mochi ăn dặm, chạy trên Cloudflare Workers (gói miễn phí) với Workers KV.

- `POST /subscribe`, `/unsubscribe`, `/notify`, `/schedule`, `/test` (chỉ nhận từ `https://viettungngo-pvi.github.io`)
- Cron 5 phút một lần gửi các nhắc đã đến giờ.
- Mã hoá Web Push theo RFC 8291 (aes128gcm) + VAPID (RFC 8292), chỉ dùng Web Crypto.
- Bí mật: `VAPID_PRIVATE_JWK` (đặt bằng `wrangler secret put`), không nằm trong repo.
