"""Tạo reminders.ics: nhắc việc buổi tối và nhắc đi chợ cho lộ trình ăn dặm 5 tuần của Mochi.

Chạy: python3 tools/make_ics.py  (ghi ra reminders.ics ở thư mục gốc repo)
Ngày 1 = thứ Hai 02/11/2026. Giờ Việt Nam (UTC+7).
"""
import datetime as dt
from pathlib import Path

START = dt.date(2026, 11, 2)
EVENING = dt.time(19, 49)
MORNING = dt.time(7, 46)
TZ = dt.timezone(dt.timedelta(hours=7))


def date_of(n):
    return START + dt.timedelta(days=n - 1)


# Món chính theo ngày (để suy ra cần chuẩn bị gì tối hôm trước)
def meals(n):
    """Đồ cần chuẩn bị cho ngày n. Từ ngày 22 ăn 2 bữa cùng món, mỗi phần thịt cá ~15 g cân sống."""
    if n <= 14:
        return {"chao": False, "thaw": [], "egg": n >= 10}
    if n == 15:
        return {"chao": True, "thaw": [], "egg": True}
    if n <= 18:
        return {"chao": True, "thaw": ["1 phần thịt lợn (~15 g)"], "egg": False}
    if n <= 21:
        return {"chao": True, "thaw": ["1 phần thịt bò (~15 g)"], "egg": False}
    if n <= 31:
        meat = {22: "lợn", 23: "lợn", 24: "lợn", 25: "cá", 26: "cá", 27: "cá", 28: "bò", 29: "bò", 30: "lợn", 31: "bò"}[n]
        k = 2 if n >= 31 else 1  # từ 02/12 (ngày 31, tròn 7 tháng) mới ăn 2 bữa, nấu 1 lần cho cả ngày
        thaw = (f"{k} miếng cá hồi (~15 g/miếng)" if meat == "cá" else f"{k} phần thịt {meat} (~15 g/phần)") + (", nấu chung 1 lần cho cả ngày" if k == 2 else "")
        return {"chao": True, "thaw": [thaw], "egg": False}
    # Ngày 32–63: 2 bữa cùng món, nấu 1 lần cho cả ngày
    p = PLAN2[n]
    if p in ("dauphu", "trung", "longdo"):
        return {"chao": True, "thaw": [], "egg": p in ("trung", "longdo")}
    if n == 32:
        return {"chao": True, "thaw": ["cả 3 miếng cá hồi còn lại, nấu 1 lần cho cả ngày"], "egg": False}
    unit, name = {"ca": ("miếng", "cá hồi"), "lon": ("phần", "thịt lợn"), "bo": ("phần", "thịt bò"), "ga": ("phần", "thịt gà")}[p]
    if n == 33:
        return {"chao": True, "thaw": ["1 phần thịt gà (~20 g cả ngày), nấu 1 lần cho cả ngày"], "egg": False}
    if n <= 35:  # đã chia theo bữa từ trước
        return {"chao": True, "thaw": [f"2 {unit} {name} (~20 g/{unit}), nấu chung 1 lần cho cả ngày"], "egg": False}
    # Từ ngày 36: mỗi phần trữ đông đủ cho cả ngày (~40 g)
    return {"chao": True, "thaw": [f"1 {unit} {name} (~40 g), nấu 1 lần cho cả ngày"], "egg": False}


PLAN2 = {32: 'ca', 33: 'ga', 34: 'ga', 35: 'ga', 36: 'bo', 37: 'ca', 38: 'longdo', 39: 'bo', 40: 'lon', 41: 'ca', 42: 'dauphu', 43: 'dauphu', 44: 'dauphu', 45: 'trung', 46: 'trung', 47: 'trung', 48: 'bo', 49: 'ca', 50: 'trung', 51: 'bo', 52: 'ca', 53: 'lon', 54: 'bo', 55: 'ga', 56: 'ca', 57: 'bo', 58: 'ca', 59: 'ga', 60: 'trung', 61: 'bo', 62: 'ca', 63: 'lon'}


NEW_FOOD = {
    1: "Mai Mochi bắt đầu ăn dặm! Bột HiPP gạo pha sữa Kendamil, ngày 1 chỉ 2–3 thìa cà phê.",
    4: "Mai bắt đầu món mới: bí đỏ (hấp sáng mai, 10 g).",
    7: "Mai bắt đầu món mới: khoai lang (hấp sáng mai, 10 g).",
    10: "Mai bắt đầu món mới: lòng đỏ trứng, chỉ ¼ lòng đỏ, luộc chín kỹ 10 phút.",
    13: "Mai bắt đầu món mới: rau ngót.",
    15: "Mai chuyển từ bột sang cháo rây.",
    16: "Mai bắt đầu món mới: thịt lợn, dùng nửa phần.",
    19: "Mai bắt đầu món mới: thịt bò, dùng nửa phần.",
    31: "Mai Mochi tròn 7 tháng: bắt đầu 2 bữa/ngày, 2 bữa cùng món cháo bò khoai lang (nấu 1 nồi chia đôi).",
    33: "Mai bắt đầu món mới: thịt gà, ngày đầu cả ngày chỉ ~20 g.",
    36: "Mai bắt đầu món mới: cải ngọt, ngày đầu cả ngày chỉ 20 g lá.",
    39: "Mai bắt đầu món mới: cà rốt, ngày đầu cả ngày chỉ 20 g.",
    42: "Mai bắt đầu món mới: đậu phụ non, ngày đầu cả ngày chỉ 30 g. Mua đậu phụ tươi.",
    45: "Mai bắt đầu món mới: trứng cả quả (có lòng trắng), ngày đầu cả ngày ½ quả, luộc chín kỹ 10 phút.",
    48: "Mai bắt đầu món mới: mồng tơi, ngày đầu cả ngày chỉ 20 g lá.",
    51: "Mai bắt đầu món mới: súp lơ xanh, ngày đầu cả ngày chỉ 20 g hoa, hấp mềm rồi nghiền.",
    57: "Mai bắt đầu món mới: yến mạch, ngày đầu cả nồi chỉ 1–2 thìa cà phê.",
    60: "Mai bắt đầu món mới: hạt kê, ngày đầu cả nồi chỉ 1–2 thìa cà phê. Tối nay ngâm kê cùng gạo.",
    54: "Mai bắt đầu món mới: bơ đậu phộng (dễ dị ứng): chỉ ¼ tcf vào bữa sáng, theo dõi kỹ 2 giờ sau ăn.",
    25: "Mai bắt đầu món mới: cá hồi, chỉ dùng nửa lượng (~8 g), gỡ kỹ xương.",
}

# Đi chợ: (số ngày của bữa đầu tiên dùng đồ, tiêu đề, danh sách)
SHOP = [
    (0, "Đi chợ tuần 1", "Bột HiPP gạo nhũ nhi 1 hộp; sữa Kendamil Organic số 2 nếu sắp hết; bí đỏ 200 g; khoai lang 250 g; dầu ăn dặm 1 chai"),
    (7, "Đi chợ tuần 2", "Trứng gà 6 quả; bí đỏ 100 g"),
    (11, "Đi chợ lần 2 (tuần 2)", "Rau ngót 1 bó nhỏ (cần ~30 g lá)"),
    (14, "Đi chợ tuần 3", "Gạo tẻ 1 kg; thịt lợn nạc thăn 150 g (chia 9 phần ~15 g, trữ đông); thịt bò thăn 100 g (chia 5 phần ~15 g, trữ đông); bí đỏ 100 g; khoai lang 150 g"),
    (21, "Đi chợ tuần 4", "Cá hồi phi lê 100 g (cắt 6 miếng ~15 g, trữ đông, 3 miếng dư); rau ngót 1 bó nhỏ; bí đỏ 100 g; khoai lang 1 củ ~150 g"),
    (24, "Đi chợ lần 2 (tuần 4)", "Rau ngót 1 bó nhỏ; bí đỏ 100 g"),
    (28, "Đi chợ tuần 5 (đồ cả tuần)", "Thịt bò ~50 g (chia 2 phần ~15 g, ngày 31); thịt gà 100 g (chia 5 phần ~20 g, ngày 33–35); rau ngót 1 bó nhỏ; bí đỏ 200 g; khoai lang 2 củ. Thịt cá trữ đông, dùng hết trong tuần"),
    (32, "Đi chợ lần 2 (tuần 5)", "Rau ngót 1 bó nhỏ"),
    (35, "Đi chợ tuần 6 (đồ cả tuần)", "Thịt bò 100 g (2 phần ~40 g); cá hồi 100 g (2 miếng ~40 g); thịt lợn 50 g (1 phần ~40 g); trứng gà 6 quả; cải ngọt 1 bó; cà rốt 2 củ nhỏ; bí đỏ 100 g. Mỗi phần thịt cá ~40 g cho cả ngày, trữ đông, dùng hết trong tuần"),
    (42, "Đi chợ tuần 7 (đồ cả tuần)", "Thịt bò 50 g (1 phần ~40 g); cá hồi 50 g (1 miếng ~40 g); đậu phụ non 1 bìa; rau ngót 1 bó; khoai lang 1 củ; bí đỏ 100 g; cà rốt 1 củ"),
    (44, "Đi chợ lần 2 (tuần 7)", "Đậu phụ non 1 bìa; cải ngọt 1 bó nhỏ; mồng tơi 1 bó nhỏ"),
    (49, "Đi chợ tuần 8 (đồ cả tuần)", "Thịt bò 100 g (2 phần ~40 g); cá hồi 100 g (2 miếng ~40 g); thịt lợn 50 g (1 phần ~40 g); thịt gà 50 g (1 phần ~40 g); trứng gà 4 quả; mồng tơi 1 bó; súp lơ xanh 1 bông nhỏ; bí đỏ 100 g; cà rốt 1 củ; khoai lang 1 củ; bơ đậu phộng nguyên chất 1 hũ nhỏ"),
    (56, "Đi chợ tuần 9 (đồ cả tuần)", "Thịt bò 100 g (2 phần ~40 g); cá hồi 100 g (2 miếng ~40 g); thịt gà 50 g (1 phần ~40 g); thịt lợn 50 g (1 phần ~40 g); cải ngọt 1 bó; cà rốt 2 củ; khoai lang 1 củ; bí đỏ 100 g; yến mạch cán dẹt không đường 1 gói nhỏ; hạt kê 100 g"),
    (59, "Đi chợ lần 2 (tuần 9)", "Mồng tơi 1 bó nhỏ"),
]


def evenings():
    out = []
    # Hai ngày trước khi bắt đầu
    out.append((date_of(1) - dt.timedelta(days=2), "Mochi: còn 2 ngày nữa ăn dặm",
                "Thứ Hai 02/11 Mochi bắt đầu ăn dặm. Chủ nhật 01/11 đi chợ tuần 1."))
    shop_next = {date_of(d) + dt.timedelta(days=0): (t, items) for d, t, items in SHOP}
    for n in range(1, 64):
        m = meals(n)
        parts = []
        if n in NEW_FOOD:
            parts.append(NEW_FOOD[n])
        if n == 1:
            parts.append("Chuẩn bị thìa silicone, ghế ăn, cốc có vạch ml.")
        if m["thaw"]:
            parts.append("Rã đông " + " + ".join(m["thaw"]) + ", để ngăn mát qua đêm.")
        if m["chao"]:
            parts.append("Vo và ngâm gạo cho cháo sáng mai.")
        if n in (10, 15, 38, 45, 50, 60):
            parts.append("Kiểm tra còn trứng.")
        tomorrow = date_of(n)
        if tomorrow in shop_next and tomorrow.weekday() != 6:
            t, items = shop_next[tomorrow]
            parts.append(f"Mai {t.lower()}: {items}.")
        if not parts:
            continue
        evening = date_of(n) - dt.timedelta(days=1)
        title = "Mochi: chuẩn bị cho mai" if not (n in NEW_FOOD) else "Mochi: mai có món mới"
        out.append((evening, title, " ".join(parts)))
    return out


def esc(s):
    return s.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def fold(line):
    b = line.encode("utf-8")
    if len(b) <= 75:
        return line
    chunks, cur = [], b""
    for ch in line:
        e = ch.encode("utf-8")
        if len(cur) + len(e) > (75 if not chunks else 74):
            chunks.append(cur.decode("utf-8"))
            cur = b""
        cur += e
    chunks.append(cur.decode("utf-8"))
    return "\r\n ".join(chunks)


def utc(d, t):
    return dt.datetime.combine(d, t, TZ).astimezone(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def event(uid, d, t, title, desc, minutes=15):
    start = dt.datetime.combine(d, t, TZ)
    end = start + dt.timedelta(minutes=minutes)
    return [
        "BEGIN:VEVENT",
        f"UID:{uid}@mochi-andam",
        "DTSTAMP:20261015T000000Z",
        f"DTSTART:{utc(d, t)}",
        f"DTEND:{end.astimezone(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')}",
        f"SUMMARY:{esc(title)}",
        f"DESCRIPTION:{esc(desc)}",
        "BEGIN:VALARM",
        "ACTION:DISPLAY",
        f"DESCRIPTION:{esc(title)}",
        "TRIGGER:PT0M",
        "END:VALARM",
        "END:VEVENT",
    ]


def build():
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Mochi an dam//VI", "CALSCALE:GREGORIAN",
             "METHOD:PUBLISH", "X-WR-CALNAME:Mochi ăn dặm", "X-WR-TIMEZONE:Asia/Ho_Chi_Minh"]
    for i, (d, title, desc) in enumerate(evenings()):
        lines += event(f"toi-{d.isoformat()}-{i}", d, EVENING, title, desc)
    for d0, title, items in SHOP:
        d = date_of(d0) if d0 > 0 else date_of(0)
        if d.weekday() != 6:  # đi chợ giữa tuần: nhắc sáng hôm đó
            pass
        lines += event(f"cho-{d.isoformat()}", d, MORNING, f"Mochi: {title.lower()}",
                       items + ". Thịt cá chia phần, trữ đông ngay khi về.", 30)
    lines.append("END:VCALENDAR")
    return "\r\n".join(fold(l) for l in lines) + "\r\n"


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    (root / "reminders.ics").write_text(build(), encoding="utf-8", newline="")
    for d, t, desc in evenings():
        print(d.strftime("%a %d/%m"), "|", desc)
    for d0, t, items in SHOP:
        print(date_of(d0).strftime("%a %d/%m"), "07:46 |", t)
