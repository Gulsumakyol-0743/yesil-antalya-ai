from __future__ import annotations

import math
import calendar
import html
import sqlite3
import uuid
from datetime import date, datetime, time, timedelta
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "bakim_takvimi.sqlite3"
UPLOAD_DIR = APP_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

SERVICES = {
    "Budama": {"productivity": 24, "material": 0, "unit": "budama atık/ekipman"},
    "Çim bakımı ve gübreleme": {"productivity": 75, "material": 8, "unit": "gübre"},
    "İlaçlama": {"productivity": 150, "material": 6, "unit": "bitki koruma ürünü"},
    "Çim tohumu ekimi": {"productivity": 45, "material": 16, "unit": "çim tohumu"},
    "Genel peyzaj bakımı": {"productivity": 38, "material": 2, "unit": "sarf malzeme"},
}
WEEKDAY_SLOTS = [time(hour, 0) for hour in range(8, 18)]
SATURDAY_SLOTS = [time(hour, 0) for hour in range(10, 19)]
SUNDAY_SLOTS = [time(hour, 0) for hour in range(13, 19)]
DEFAULT_SETTINGS = {
    "hourly_rate": 450.0,
    "travel_fee": 350.0,
    "meal_per_worker": 250.0,
    "max_crew": 6.0,
}


def connect():
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY, value REAL NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS bookings (
            id TEXT PRIMARY KEY, created_at TEXT NOT NULL, customer_name TEXT NOT NULL,
            phone TEXT NOT NULL, neighborhood TEXT NOT NULL, address TEXT NOT NULL,
            area_m2 REAL NOT NULL, service TEXT NOT NULL, booking_date TEXT NOT NULL,
            start_time TEXT NOT NULL, duration_hours REAL NOT NULL, crew INTEGER NOT NULL,
            labor_cost REAL NOT NULL, material_cost REAL NOT NULL, travel_cost REAL NOT NULL,
            meal_cost REAL NOT NULL, total_cost REAL NOT NULL, contract_ok INTEGER NOT NULL,
            privacy_ok INTEGER NOT NULL, photo_path TEXT, after_photo_path TEXT, status TEXT NOT NULL DEFAULT 'Yeni talep')""")
        columns = {row["name"] for row in con.execute("PRAGMA table_info(bookings)")}
        if "after_photo_path" not in columns:
            con.execute("ALTER TABLE bookings ADD COLUMN after_photo_path TEXT")
        for key, value in DEFAULT_SETTINGS.items():
            con.execute("INSERT OR IGNORE INTO settings(key,value) VALUES (?,?)", (key, value))


def get_settings():
    with connect() as con:
        return {row["key"]: row["value"] for row in con.execute("SELECT key,value FROM settings")}


def save_settings(values):
    with connect() as con:
        con.executemany("UPDATE settings SET value=? WHERE key=?", [(v, k) for k, v in values.items()])


def estimate(area, service, settings):
    spec = SERVICES[service]
    total_worker_hours = max(1.0, area / spec["productivity"])
    crew = max(1, min(int(settings["max_crew"]), math.ceil(total_worker_hours / 6)))
    duration = max(1.0, math.ceil((total_worker_hours / crew) * 2) / 2)
    labor = total_worker_hours * settings["hourly_rate"]
    materials = area * spec["material"]
    travel = settings["travel_fee"]
    meals = crew * settings["meal_per_worker"]
    return {
        "crew": crew,
        "duration": duration,
        "labor": labor,
        "materials": materials,
        "travel": travel,
        "meals": meals,
        "total": labor + materials + travel + meals,
    }


def active_bookings(day):
    with connect() as con:
        return con.execute(
            "SELECT * FROM bookings WHERE booking_date=? AND status NOT IN ('İptal edildi','Reddedildi')",
            (day.isoformat(),),
        ).fetchall()


def overlaps(start_a, duration_a, start_b, duration_b):
    end_a = start_a + timedelta(hours=duration_a)
    end_b = start_b + timedelta(hours=duration_b)
    return start_a < end_b and start_b < end_a


def available_slots(day, duration):
    booked = active_bookings(day)
    is_sunday = day.weekday() == 6
    is_saturday = day.weekday() == 5
    candidates = SUNDAY_SLOTS if is_sunday else SATURDAY_SLOTS if is_saturday else WEEKDAY_SLOTS
    available = []
    for slot in candidates:
        start = datetime.combine(day, slot)
        if start <= datetime.now():
            continue
        occupied = False
        for row in booked:
            booked_start = datetime.combine(day, time.fromisoformat(row["start_time"]))
            if overlaps(start, duration, booked_start, row["duration_hours"]):
                occupied = True
                break
        if not occupied:
            available.append(slot)
    return available


def money(value):
    return f"{value:,.0f} TL".replace(",", ".")


init_db()
settings = get_settings()
st.set_page_config(page_title="PEYZAJ BAKIM TAKVİMİ", page_icon="🌿", layout="wide")
try:
    PUBLIC_DEMO = str(st.secrets.get("public_demo", "true")).strip().lower() not in {"false", "0", "no"}
except Exception:
    # Keep an online deployment safe even when no Streamlit secret is configured.
    PUBLIC_DEMO = True
st.markdown("""
<style>
.stApp {background:linear-gradient(135deg,#f4faf5,#f5f8f4 56%,#fff8ed);}
h1,h2,h3 {color:#155b43 !important;}
div[data-testid="stMetric"] {background:#fff;border:1px solid #dceadf;border-radius:14px;padding:10px;}
div[data-testid="stMetricValue"] {font-size:1.75rem !important;}
div[data-testid="stMetricLabel"] {font-size:.88rem !important;}
.hero {background:linear-gradient(115deg,#124d3b,#278b61);color:white;padding:22px 25px;border-radius:18px;margin:4px 0 18px;}
.hero h1 {color:white !important;margin:0;font-size:2.8rem !important; font-weight:800;}
.hero p {color:#e6f5e9;margin:.35rem 0 0;}
.note {padding:12px 16px;border-left:5px solid #e4a83a;background:#fff9e9;border-radius:8px;color:#5b4a22;}
</style>
""", unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🌿 PEYZAJ BAKIM TAKVİMİ</h1><p>Peyzaj bakımını planla, tahmini maliyeti gör, uygun zamanı seç.</p></div>', unsafe_allow_html=True)
if PUBLIC_DEMO:
    st.info("Herkese açık tanıtım demosu: takvim ve tahmini fiyatları inceleyebilirsiniz. Gerçek randevu gönderimi kapalıdır; kişisel bilgi girmeyin.")

# Antalya icin ornek yillik bakim takvimi. Yatay kartlar fareyle gezilince
# aylik gorevleri acar; kis ve yaz kartlarinda mevsim animasyonu bulunur.
MONTHS = [
    ("Ocak", "Kış", "Kuru ve kırık dalları al. Don riski varsa budamayı ertele; sulamayı yağışa göre azalt.", "❄️", "photo-1416879595882-3373a0480b5b"),
    ("Şubat", "Kış", "Yaprak döken türlerde şekil budaması yap. Toprağı ve sulama hatlarını kontrol et.", "❄️", "photo-1585320806297-9794b3e4eeae"),
    ("Mart", "İlkbahar", "Yabani otları temizle, toprağı havalandır. Çimi kademeli biç ve gübrele.", "🌱", "photo-1416879595882-3373a0480b5b"),
    ("Nisan", "İlkbahar", "Yeni dikimleri tamamla. Damla sulamayı çalıştır; bitkileri zararlı belirtileri için izle.", "🌱", "photo-1585320806297-9794b3e4eeae"),
    ("Mayıs", "İlkbahar", "Çimleri düzenli biç. Malç ser, solan çiçekleri temizle ve sulama sıklığını artır.", "🌱", "photo-1416879595882-3373a0480b5b"),
    ("Haziran", "Yaz", "Sabah erken veya akşam sulama yap. Çimi fazla kısa biçme; gölge isteyen bitkileri kontrol et.", "☀️", "photo-1585320806297-9794b3e4eeae"),
    ("Temmuz", "Yaz", "Sıcak saatlerde budama ve dikim yapma. Sulamayı derin ve seyrek uygula.", "☀️", "photo-1416879595882-3373a0480b5b"),
    ("Ağustos", "Yaz", "Malçı yenile, zararlı kontrolü yap. Yeni dikimleri serin saatlere bırak.", "☀️", "photo-1585320806297-9794b3e4eeae"),
    ("Eylül", "Sonbahar", "Sonbahar dikimleri için hazırlan. Çimleri onar, sulamayı hava durumuna göre ayarla.", "🍂", "photo-1416879595882-3373a0480b5b"),
    ("Ekim", "Sonbahar", "Ağaç ve çalı dikimi yap. Çim tohumu ek; dökülen yaprakları düzenli topla.", "🍂", "photo-1585320806297-9794b3e4eeae"),
    ("Kasım", "Sonbahar", "Yaprakları temizle. Yağmur öncesi drenajı ve sulama sistemini kontrol et.", "🍂", "photo-1416879595882-3373a0480b5b"),
    ("Aralık", "Kış", "Hassas bitkileri soğuktan koru. Kuru dalları temizle ve sulamayı azalt.", "❄️", "photo-1585320806297-9794b3e4eeae"),
]
cards = "".join(
    f'<article class="month-card {season}"><div class="month-photo" style="background-image:url(https://images.unsplash.com/{photo}?auto=format&fit=crop&w=500&q=75)"></div>'
    f'<div class="month-top"><span>{icon}</span><div><small>{index:02d} / 12 · {season}</small><h3>{month}</h3></div></div>'
    f'<div class="month-work">' + "".join(f'<div class="task"><i></i><span>{item.strip()}</span></div>' for item in task.split(". ") if item.strip()) + '</div></article>'
    for index, (month, season, task, icon, photo) in enumerate(MONTHS, start=1)
)
components.html(f"""
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:Arial,sans-serif;color:#193b2d}}
.frame{{padding:15px 16px 13px;border-radius:18px;background:#f2f8f2;border:1px solid #d8e8db}}
.heading{{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:12px}}
.heading h2{{font-size:22px;margin:0;color:#16563c}}.heading small{{display:block;font-size:12px;color:#60766a;margin-top:4px}}
.controls{{display:flex;gap:7px;align-items:center}}.controls button{{border:0;border-radius:10px;background:#176644;color:white;font-size:18px;width:38px;height:36px;cursor:pointer}}.controls button:hover{{background:#0f4c32}}
.rail{{display:flex;gap:12px;overflow-x:auto;overscroll-behavior-x:contain;scroll-snap-type:x mandatory;scrollbar-width:thin;scrollbar-color:#75a88a #dfece1;padding:1px 1px 11px;cursor:grab;user-select:none}}
.rail.dragging{{cursor:grabbing;scroll-snap-type:none}}
.month-card{{flex:0 0 250px;height:292px;overflow:hidden;scroll-snap-align:start;background:white;border:1px solid #dce8dc;border-radius:15px;box-shadow:0 4px 12px #173f2810;transition:transform .18s,border-color .18s}}
.month-card:hover{{transform:translateY(-3px);border-color:#70a887}}
.month-photo{{height:68px;background-size:cover;background-position:center}}
.month-top{{display:flex;align-items:center;gap:10px;padding:10px 13px 7px;border-bottom:1px solid #edf1ec}}
.month-top>span{{font-size:24px}}.month-top small{{font-size:10px;text-transform:uppercase;letter-spacing:.6px;color:#648071}}.month-top h3{{margin:2px 0 0;font-size:20px;color:#174c36}}
.month-work{{padding:9px 13px;display:grid;gap:8px}}.task{{display:flex;align-items:flex-start;gap:8px;font-size:12px;line-height:1.35;color:#334b3c}}
.task i{{flex:0 0 7px;height:7px;border-radius:50%;background:#57a775;margin-top:4px}}.Yaz .task i{{background:#e4a128}}.Kış .task i{{background:#68a9c4}}
.Yaz:hover .month-top{{background:#fff8e8}}.Kış:hover .month-top{{background:#edf8fb}}
@keyframes drift{{0%{{transform:translateY(-3px);opacity:.4}}50%{{opacity:1}}100%{{transform:translateY(12px);opacity:.2}}}}
.Kış:hover .month-top>span{{animation:drift 1.4s infinite alternate}}.Yaz:hover .month-top>span{{animation:spin 5s linear infinite}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
@media(max-width:600px){{.month-card{{flex-basis:82vw}}.heading h2{{font-size:19px}}}}
@media(prefers-reduced-motion:reduce){{*,*:before,*:after{{animation:none!important;transition:none!important}}}}
</style>
<div class="frame">
 <div class="heading"><div><h2>Antalya · Yıllık bakım takvimi {datetime.now().year}</h2><small>12 ayı yan yana kaydırın; bakım işlerini her ayın kartında görün.</small></div><div class="controls"><button id="prev" aria-label="Önceki aylar">‹</button><button id="next" aria-label="Sonraki aylar">›</button></div></div>
 <div class="rail" id="rail">{cards}</div>
</div>
<script>
const rail=document.getElementById('rail');
document.getElementById('prev').onclick=()=>rail.scrollBy({{left:-520,behavior:'smooth'}});
document.getElementById('next').onclick=()=>rail.scrollBy({{left:520,behavior:'smooth'}});
let down=false,startX=0,left=0;
rail.addEventListener('pointerdown',e=>{{down=true;startX=e.clientX;left=rail.scrollLeft;rail.classList.add('dragging');rail.setPointerCapture(e.pointerId)}});
rail.addEventListener('pointermove',e=>{{if(down)rail.scrollLeft=left-(e.clientX-startX)}});
rail.addEventListener('pointerup',()=>{{down=false;rail.classList.remove('dragging')}});
rail.addEventListener('pointercancel',()=>{{down=false;rail.classList.remove('dragging')}});
</script>
""", height=380, scrolling=False)

customer_tab, business_tab, settings_tab = st.tabs(["📅 Randevu oluştur", "🔔 Taleplerim", "⚙️ Fiyat ayarları"])

with customer_tab:
    st.subheader("1 · Bakım ihtiyacını seç")
    left, right = st.columns([1.15, 1])
    with left:
        service = st.selectbox("Yapılacak iş", list(SERVICES), help="Her randevuda bir ana iş seçilir.")
        area = st.number_input("Bakım alanı (m²)", min_value=1, max_value=100000, value=100, step=10)
        neighborhood = st.text_input("Mahalle", placeholder="Örn. Kültür Mahallesi")
    estimate_data = estimate(area, service, settings)
    with right:
        st.markdown("##### Tahmini plan")
        st.metric("Tahmini toplam", money(estimate_data["total"]))
        a, b = st.columns(2)
        a.metric("Ekip", f"{estimate_data['crew']} kişi")
        b.metric("Süre", f"{estimate_data['duration']:g} saat")
        with st.expander("Fiyat dökümünü gör", expanded=True):
            st.write(f"İşçilik: **{money(estimate_data['labor'])}**")
            st.write(f"Malzeme: **{money(estimate_data['materials'])}**")
            st.write(f"Yol: **{money(estimate_data['travel'])}**")
            st.write(f"Yemek: **{money(estimate_data['meals'])}**")
        st.caption("Birim fiyatlar örnektir; gerçek teklif için fiyat ayarlarını güncelleyin.")

    st.divider()
    st.subheader("2 · Randevu takvimi")
    st.caption("Önce bakım bilgilerini belirle, ardından takvimden uygun günü ve saati seç.")

    today = date.today()
    month_names = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]
    month_short = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
    month_options = []
    for offset in range(12):
        absolute_month = today.year * 12 + today.month - 1 + offset
        month_options.append((absolute_month // 12, absolute_month % 12 + 1))
    remembered_day = st.session_state.get("calendar_selected_date", today + timedelta(days=1))
    initial_index = month_options.index((remembered_day.year, remembered_day.month)) if (remembered_day.year, remembered_day.month) in month_options else 0
    st.markdown("<style>div[data-testid='stRadio'] div[role='radiogroup']{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:thin;padding-bottom:6px}div[data-testid='stRadio'] label{white-space:nowrap;min-width:max-content}</style>", unsafe_allow_html=True)
    selected_year, selected_month = st.radio(
        "Ay seç", month_options, index=initial_index, key="calendar_month_radio", horizontal=True,
        label_visibility="collapsed", format_func=lambda value: month_short[value[1] - 1]
    )
    st.markdown(f"### {month_names[selected_month - 1]} {selected_year}")
    st.caption("Bir güne basınca o günün uygun saatleri aşağıda açılır. Pazar 13.00–18.00; diğer günler 08.00–17.00.")

    day_headers = ["Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz"]
    header_cols = st.columns(7, gap="small")
    for col, label in zip(header_cols, day_headers):
        col.markdown(f"<div style='text-align:center;font-weight:700;padding:6px 0'>{label}</div>", unsafe_allow_html=True)
    first_day = date(selected_year, selected_month, 1)
    days_in_month = calendar.monthrange(selected_year, selected_month)[1]
    calendar_days = {}
    for day_number in range(1, days_in_month + 1):
        day = date(selected_year, selected_month, day_number)
        calendar_days[day] = available_slots(day, estimate_data["duration"])

    remembered_day = st.session_state.get("calendar_selected_date", today + timedelta(days=1))
    if (remembered_day.year, remembered_day.month) != (selected_year, selected_month) or remembered_day < today:
        remembered_day = next((day for day, open_slots in calendar_days.items() if day >= today and open_slots), first_day)
        st.session_state["calendar_selected_date"] = remembered_day
    day_cells = [None] * first_day.weekday() + list(calendar_days.items())
    for row_start in range(0, len(day_cells), 7):
        week = day_cells[row_start:row_start + 7]
        week_cols = st.columns(7, gap="small")
        for col, cell in zip(week_cols, week):
            if cell is None:
                col.markdown("<div style='height:58px'></div>", unsafe_allow_html=True)
                continue
            day, open_slots = cell
            label = str(day.day)
            if col.button(label, key=f"calendar_day_{day.isoformat()}", disabled=(day < today or not open_slots), type="primary" if day == remembered_day else "secondary", use_container_width=True):
                st.session_state["calendar_selected_date"] = day
                st.rerun()

    work_date = st.session_state.get("calendar_selected_date", today + timedelta(days=1))
    slots = calendar_days.get(work_date, [])
    st.markdown(f"#### {work_date.strftime('%d.%m.%Y')} · Uygun saatler")
    if slots:
        selected_slot = st.radio("Başlangıç saati", slots, key=f"calendar_time_{work_date.isoformat()}", horizontal=True, format_func=lambda value: value.strftime("%H:%M"), label_visibility="collapsed")
    else:
        selected_slot = None
    if not slots:
        st.warning("Bu tarihte uygun saat görünmüyor. Başka bir gün seç.")
    else:
        st.write(" · ".join(slot.strftime("%H:%M") for slot in slots))
        st.divider()
        st.subheader("Kişisel bilgiler")
        with st.form("booking_form", clear_on_submit=True):
            name = st.text_input("Ad soyad", disabled=PUBLIC_DEMO)
            phone = st.text_input("Telefon", placeholder="05XX XXX XX XX", disabled=PUBLIC_DEMO)
            address = st.text_input("Açık adres", disabled=PUBLIC_DEMO)
            photo = st.file_uploader("Alan fotoğrafı ekle (isteğe bağlı)", type=["jpg", "jpeg", "png", "webp"], disabled=PUBLIC_DEMO)
            st.markdown("**Hizmet şartları taslağı:** Nihai kapsam ve bedel saha incelemesiyle netleştirilir.")
            contract_ok = st.checkbox("Hizmet şartlarını okudum ve kabul ediyorum.", disabled=PUBLIC_DEMO)
            privacy_ok = st.checkbox("İletişim bilgilerimin randevu talebim için yerel prototipte saklanmasını kabul ediyorum.", disabled=PUBLIC_DEMO)
            submitted = st.form_submit_button("Randevu talebi gönder", type="primary", use_container_width=True, disabled=PUBLIC_DEMO)
        if PUBLIC_DEMO:
            st.caption("Tanıtım modunda kişisel bilgi alınmaz ve randevu kaydedilmez.")
        if submitted:
            if not name.strip() or not phone.strip() or not address.strip() or not neighborhood.strip():
                st.error("Ad soyad, telefon, mahalle ve adres alanlarını doldur.")
            elif not contract_ok or not privacy_ok:
                st.error("Devam etmek için hizmet şartlarını ve veri saklama bilgilendirmesini kabul et.")
            elif datetime.combine(work_date, selected_slot) <= datetime.now():
                st.error("Seçilen saat geçmiş. Lütfen başka saat seç.")
            else:
                booking_id = uuid.uuid4().hex[:10]
                photo_path = None
                if photo is not None:
                    suffix = Path(photo.name).suffix.lower()
                    destination = UPLOAD_DIR / f"{booking_id}{suffix}"
                    destination.write_bytes(photo.getvalue())
                    photo_path = str(destination)
                with connect() as con:
                    con.execute("""INSERT INTO bookings (
                        id,created_at,customer_name,phone,neighborhood,address,area_m2,service,
                        booking_date,start_time,duration_hours,crew,labor_cost,material_cost,
                        travel_cost,meal_cost,total_cost,contract_ok,privacy_ok,photo_path)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
                        booking_id, datetime.now().isoformat(timespec="seconds"), name.strip(), phone.strip(),
                        neighborhood.strip(), address.strip(), float(area), service, work_date.isoformat(),
                        selected_slot.strftime("%H:%M"), estimate_data["duration"], estimate_data["crew"],
                        estimate_data["labor"], estimate_data["materials"], estimate_data["travel"],
                        estimate_data["meals"], estimate_data["total"], 1, 1, photo_path,
                    ))
                st.success(f"Talebin kaydedildi. Talep numarası: {booking_id}.")
                st.info("Bu yerel MVP SMS/e-posta göndermez; yeni talep Taleplerim sekmesinde görünür.")

with business_tab:
    st.subheader("Randevu talepleri")
    with connect() as con:
        records = [] if PUBLIC_DEMO else con.execute("SELECT * FROM bookings ORDER BY booking_date,start_time").fetchall()
    statuses = ["Yeni talep", "Onaylandı", "Tamamlandı", "Reddedildi", "İptal edildi"]
    if not records:
        st.info("Henüz talep yok. Müşteri formu gönderildiğinde burada görünür.")
    else:
        status_columns = st.columns(len(statuses))
        for col, status in zip(status_columns, statuses):
            col.metric(status, sum(row["status"] == status for row in records))
        for row in records:
            with st.expander(f"{row['booking_date']} · {row['start_time']} · {row['customer_name']} · {row['status']}"):
                x1, x2, x3 = st.columns(3)
                x1.write(f"**Telefon:** {row['phone']}\n\n**Mahalle:** {row['neighborhood']}")
                x2.write(f"**İş:** {row['service']}\n\n**Alan:** {row['area_m2']:,.0f} m²\n\n**Adres:** {row['address']}")
                x3.write(f"**Ekip:** {row['crew']} kişi\n\n**Süre:** {row['duration_hours']:g} saat\n\n**Tahmin:** {money(row['total_cost'])}")

                before_col, after_col = st.columns(2)
                with before_col:
                    st.markdown("**Bakım öncesi**")
                    if row["photo_path"] and Path(row["photo_path"]).exists():
                        st.image(row["photo_path"], use_container_width=True)
                    else:
                        st.caption("Müşteri fotoğraf eklememiş.")
                with after_col:
                    st.markdown("**Bakım sonrası**")
                    if row["after_photo_path"] and Path(row["after_photo_path"]).exists():
                        st.image(row["after_photo_path"], use_container_width=True)
                    else:
                        after_photo = st.file_uploader("Tamamlanan işin fotoğrafını ekle", type=["jpg", "jpeg", "png", "webp"], key=f"after_photo_{row['id']}")
                        if after_photo is not None and st.button("Sonrası fotoğrafını kaydet", key=f"save_after_{row['id']}"):
                            suffix = Path(after_photo.name).suffix.lower()
                            destination = UPLOAD_DIR / f"{row['id']}_after{suffix}"
                            destination.write_bytes(after_photo.getvalue())
                            with connect() as con:
                                con.execute("UPDATE bookings SET after_photo_path=? WHERE id=?", (str(destination), row["id"]))
                            st.rerun()

                new_status = st.selectbox("Talep durumu", statuses, index=statuses.index(row["status"]), key=f"status_{row['id']}")
                if st.button("Durumu kaydet", key=f"save_{row['id']}"):
                    with connect() as con:
                        con.execute("UPDATE bookings SET status=? WHERE id=?", (new_status, row["id"]))
                    st.rerun()
                esc = html.escape
                summary = f"""<!doctype html><html lang='tr'><meta charset='utf-8'><title>Randevu özeti</title><style>body{{font-family:Arial,sans-serif;max-width:760px;margin:40px auto;color:#22372c}}h1{{color:#124d3a}}table{{width:100%;border-collapse:collapse}}td{{padding:11px;border-bottom:1px solid #ddd}}td:first-child{{font-weight:bold;width:35%}}@media print{{button{{display:none}}}}</style><h1>Peyzaj Bakım Takvimi · Randevu Özeti</h1><table><tr><td>Talep numarası</td><td>{esc(row['id'])}</td></tr><tr><td>Müşteri</td><td>{esc(row['customer_name'])}</td></tr><tr><td>Telefon</td><td>{esc(row['phone'])}</td></tr><tr><td>Adres</td><td>{esc(row['neighborhood'])} · {esc(row['address'])}</td></tr><tr><td>Hizmet</td><td>{esc(row['service'])}</td></tr><tr><td>Alan</td><td>{row['area_m2']:,.0f} m²</td></tr><tr><td>Tarih ve saat</td><td>{esc(row['booking_date'])} · {esc(row['start_time'])}</td></tr><tr><td>Ekip ve süre</td><td>{row['crew']} kişi · {row['duration_hours']:g} saat</td></tr><tr><td>Tahmini toplam</td><td>{money(row['total_cost'])}</td></tr><tr><td>Durum</td><td>{esc(row['status'])}</td></tr></table><p>Fiyat prototip ayarlarına göre tahmin edilmiştir; saha incelemesiyle netleştirilir.</p><p>Yazdırmak için tarayıcıda Ctrl+P kullanın.</p></html>"""
                st.download_button("Yazdırılabilir randevu özeti indir", data=summary, file_name=f"randevu_ozeti_{row['id']}.html", mime="text/html", key=f"summary_{row['id']}")

with settings_tab:
    st.subheader("Fiyat ve ekip varsayımları")
    st.markdown('<div class="note">Buradaki başlangıç değerleri örnektir. Kendi güncel ücret ve malzeme fiyatlarınızı girip kaydedin; müşteri tahmini buna göre hesaplanır.</div>', unsafe_allow_html=True)
    with st.form("price_settings"):
        c1, c2 = st.columns(2)
        hourly = c1.number_input("Kişi başı saatlik işçilik (TL)", min_value=0.0, value=float(settings["hourly_rate"]), step=50.0, disabled=PUBLIC_DEMO)
        travel = c1.number_input("Randevu başı yol gideri (TL)", min_value=0.0, value=float(settings["travel_fee"]), step=50.0, disabled=PUBLIC_DEMO)
        meal = c2.number_input("Kişi başı yemek gideri (TL)", min_value=0.0, value=float(settings["meal_per_worker"]), step=25.0, disabled=PUBLIC_DEMO)
        max_crew = c2.number_input("Bir ekipte en fazla çalışan", min_value=1, max_value=20, value=int(settings["max_crew"]), step=1, disabled=PUBLIC_DEMO)
        st.caption("Hizmet başına tahmini çalışma hızı ve m² başı malzeme bedeli şu an kod içindeki örnek değerlerdir; gerçek kullanımdan önce düzenlenmelidir.")
        if st.form_submit_button("💾 Fiyat ayarlarını kaydet", type="primary", disabled=PUBLIC_DEMO):
            save_settings({"hourly_rate": hourly, "travel_fee": travel, "meal_per_worker": meal, "max_crew": float(max_crew)})
            st.success("Ayarlar kaydedildi. Sayfa yeni değerlerle güncellendi.")
            st.rerun()

st.divider()
st.markdown("### Fotoğraftan AI bakım önerisi — planlanan özellik")
st.info(
    "Bu MVP sürümünde fotoğraf yükleme, yapay zekâ ile bahçe analizi ve bakım sonrası görsel üretimi etkin değildir. "
    "Bu özellik için ücretli bir görsel AI API servisi gerekir. Maliyet nedeniyle uygulamaya eklenmemiştir; proje sunumunda planlanan geliştirme olarak belirtilecektir."
)
st.caption("Fotoğraflar bu bölümde herhangi bir dış servise gönderilmez. AI destekli analiz ve bakım sonrası görsel üretimi, ileride bütçe ve API erişimi sağlanırsa eklenebilir.")
st.caption("Randevu bilgileri ve randevu formuna eklenen fotoğraflar bu bilgisayardaki yerel SQLite veritabanında saklanır. Gerçek müşteri kullanımı veya internete açma öncesi sözleşme, veri saklama ve bildirim ayarları tamamlanmalıdır.")
