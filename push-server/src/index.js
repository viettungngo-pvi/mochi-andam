// Máy chủ thông báo cho app Mochi ăn dặm (Cloudflare Worker, gói miễn phí).
// - POST /subscribe  {fam, sub, who}           lưu thiết bị nhận thông báo
// - POST /unsubscribe {fam, endpoint}
// - POST /notify     {fam, title, body, url, except}   gửi ngay cho cả nhà
// - POST /schedule   {fam, id, at, title, body, url}   hẹn giờ (mỗi id chỉ 1 lần)
// - Cron mỗi 5 phút: gửi các nhắc đã đến giờ.
// "fam" là mã băm 20 ký tự tạo từ mã gia đình (không phải mã gia đình gốc).
import { sendPush } from "./webpush.js";

const ORIGINS = ["https://viettungngo-pvi.github.io"];
const FAM_RE = /^mochi-[0-9a-f]{20}$/;

function cors(req) {
  const o = req.headers.get("Origin") || "";
  return {
    "Access-Control-Allow-Origin": ORIGINS.includes(o) ? o : ORIGINS[0],
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin",
  };
}
const json = (req, data, status = 200) =>
  new Response(JSON.stringify(data), { status, headers: { "Content-Type": "application/json", ...cors(req) } });

async function getSubs(env, fam) {
  return (await env.KV.get("subs:" + fam, "json")) || [];
}
async function putSubs(env, fam, subs) {
  await env.KV.put("subs:" + fam, JSON.stringify(subs));
}

async function pushOne(env, sub, payload) {
  return sendPush(sub, payload, JSON.parse(env.VAPID_PRIVATE_JWK), env.VAPID_CONTACT || "mailto:mochi.andam@example.com");
}

async function pushFamily(env, fam, payload, except) {
  const subs = await getSubs(env, fam);
  let ok = 0, gone = false;
  const keep = [];
  for (const s of subs) {
    if (except && s.endpoint === except) { keep.push(s); continue; }
    let st = 0;
    try { st = await pushOne(env, s, payload); } catch (e) { st = 0; }
    if (st === 404 || st === 410) { gone = true; continue; } // thiết bị đã gỡ quyền
    keep.push(s);
    if (st >= 200 && st < 300) ok++;
  }
  if (gone) await putSubs(env, fam, keep);
  return ok;
}

async function runDue(env) {
  const now = Date.now();
  let cursor;
  do {
    const page = await env.KV.list({ prefix: "sched:", cursor });
    for (const k of page.keys) {
      const at = k.metadata && k.metadata.at;
      if (!at || at > now) continue;
      const item = await env.KV.get(k.name, "json");
      await env.KV.delete(k.name);
      if (!item) continue;
      if (now - at > 3 * 3600e3) continue; // quá hạn lâu thì bỏ, không gửi muộn
      await pushFamily(env, item.fam, { title: item.title, body: item.body, url: item.url || "./", tag: item.id });
    }
    cursor = page.list_complete ? null : page.cursor;
  } while (cursor);
}

export default {
  async fetch(req, env) {
    if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors(req) });
    const url = new URL(req.url);
    if (req.method === "GET" && url.pathname === "/") return json(req, { ok: true, app: "mochi-push" });
    if (req.method !== "POST") return json(req, { error: "method" }, 405);
    const o = req.headers.get("Origin") || "";
    if (!ORIGINS.includes(o)) return json(req, { error: "origin" }, 403);
    let d;
    try { d = await req.json(); } catch (e) { return json(req, { error: "json" }, 400); }
    if (!FAM_RE.test(d.fam || "")) return json(req, { error: "fam" }, 400);
    const fam = d.fam;

    if (url.pathname === "/subscribe") {
      const s = d.sub;
      if (!s || typeof s.endpoint !== "string" || !(s.endpoint.startsWith("https://")||(env.DEV&&s.endpoint.startsWith("http://127.0.0.1"))) || !s.keys || !s.keys.p256dh || !s.keys.auth) return json(req, { error: "sub" }, 400);
      const subs = (await getSubs(env, fam)).filter(x => x.endpoint !== s.endpoint);
      subs.push({ endpoint: s.endpoint, keys: { p256dh: s.keys.p256dh, auth: s.keys.auth }, who: String(d.who || "").slice(0, 20), ts: Date.now() });
      await putSubs(env, fam, subs.slice(-10));
      return json(req, { ok: true, devices: Math.min(subs.length, 10) });
    }
    if (url.pathname === "/unsubscribe") {
      const subs = (await getSubs(env, fam)).filter(x => x.endpoint !== d.endpoint);
      await putSubs(env, fam, subs);
      return json(req, { ok: true });
    }
    if (url.pathname === "/notify") {
      const p = { title: String(d.title || "Mochi").slice(0, 80), body: String(d.body || "").slice(0, 300), url: String(d.url || "./").slice(0, 120), tag: d.tag ? String(d.tag).slice(0, 60) : undefined };
      const sent = await pushFamily(env, fam, p, d.except || null);
      return json(req, { ok: true, sent });
    }
    if (url.pathname === "/schedule") {
      const at = +d.at, id = String(d.id || "").slice(0, 60);
      if (!id || !(at > Date.now()) || at > Date.now() + 3 * 86400e3) return json(req, { error: "at" }, 400);
      const key = `sched:${fam}:${id}`;
      if (await env.KV.get(key)) return json(req, { ok: true, dup: true });
      await env.KV.put(key, JSON.stringify({ fam, id, at, title: String(d.title || "").slice(0, 80), body: String(d.body || "").slice(0, 300), url: String(d.url || "./").slice(0, 120) }), { metadata: { at }, expiration: Math.floor(at / 1000) + 6 * 3600 });
      return json(req, { ok: true });
    }
    if (url.pathname === "/test") {
      const sent = await pushFamily(env, fam, { title: "Mochi ăn dặm", body: "Thông báo đã bật. Chạm vào đây để mở app.", url: "./?tab=kid" }, null);
      return json(req, { ok: true, sent });
    }
    return json(req, { error: "path" }, 404);
  },
  async scheduled(event, env, ctx) {
    ctx.waitUntil(runDue(env));
  },
};
