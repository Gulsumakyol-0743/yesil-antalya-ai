from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "AI_Destekli_Peyzaj_Bakim_Takvimi_Prototipi_Guncel.pdf"
ASSETS = ROOT / "presentation_assets"
GREEN = "#124D3A"
LEAF = "#2F875B"
MINT = "#EDF7EF"
GOLD = "#EFB244"
INK = "#22372C"
MUTED = "#5B6F62"
PALE = "#FFF9EB"
WHITE = "#FFFFFF"
RED = "#C93B4C"
plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["pdf.fonttype"] = 42


def page(title=None, subtitle=None, bg="#F8FAF7", n=None):
    fig, ax = plt.subplots(figsize=(13.333, 7.5), dpi=160)
    fig.subplots_adjust(0, 0, 1, 1)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.add_patch(Rectangle((0, 0), 1, 1, color=bg, zorder=-5))
    if title:
        ax.text(.055, .925, title, fontsize=24, weight="bold", color=GREEN, va="top")
    if subtitle:
        ax.text(.057, .855, subtitle, fontsize=11.5, color=MUTED, va="top")
    if n is not None:
        ax.text(.95, .035, f"{n:02d}", fontsize=9, color=MUTED, ha="right")
    return fig, ax


def card(ax, x, y, w, h, title, body, color=MINT, accent=LEAF, body_size=11.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=.012,rounding_size=.018", facecolor=color, edgecolor="#D7E7DB", linewidth=1))
    ax.add_patch(FancyBboxPatch((x + .014, y + h - .06), .045, .045, boxstyle="round,pad=.004,rounding_size=.01", facecolor=accent, edgecolor="none"))
    ax.text(x + .073, y + h - .022, title, fontsize=12.2, weight="bold", color=GREEN, va="top")
    ax.text(x + .025, y + h - .09, body, fontsize=body_size, color=INK, va="top", linespacing=1.5, wrap=True)


def footer(ax):
    ax.text(.055, .035, "AI DESTEKLİ PEYZAJ BAKIM TAKVİMİ · MVP", fontsize=8, color=MUTED)


with PdfPages(OUT) as pdf:
    # 1 — Cover
    fig, ax = page(bg=GREEN, n=1)
    ax.add_patch(Rectangle((0, .978), 1, .022, color=GOLD, zorder=2))
    ax.add_patch(Circle((.84, .55), .18, color="#1B6648", alpha=.85))
    for dx, dy, r in [(-.08, .08, .055), (.02, .15, .045), (.09, .02, .05), (-.01, -.08, .04)]:
        ax.add_patch(Circle((.84 + dx, .55 + dy), r, color="#7BB88B", alpha=.7))
    ax.text(.07, .79, "YAPAY ZEKÂ DERSİ · MVP PROJESİ", fontsize=12, weight="bold", color="#BDE4C8")
    ax.text(.07, .68, "AI Destekli\nPeyzaj Bakım Takvimi\nPrototipi", fontsize=31, weight="bold", color=WHITE, va="top", linespacing=1.2)
    ax.text(.075, .39, "Antalya için bakım randevusu planlama\nve yaklaşık maliyet hesaplama uygulaması", fontsize=16, color="#DCEFE1", va="top", linespacing=1.5)
    ax.add_patch(FancyBboxPatch((.075, .17), .48, .095, boxstyle="round,pad=.015,rounding_size=.02", facecolor="#1B6648", edgecolor="none"))
    ax.text(.1, .218, "Ders kapsamında geliştirilen çalışan prototip", fontsize=11.5, weight="bold", color=WHITE, va="center")
    ax.text(.075, .07, "Proje sunumu", fontsize=10, color="#C4DECA")
    pdf.savefig(fig); plt.close(fig)

    # 2 — Goal and user journey
    fig, ax = page("Projenin hedefi", "Peyzaj bakım hizmeti arayan kişinin uygun günü ve yaklaşık maliyeti kolayca görmesi.", n=2)
    card(ax, .055, .48, .27, .29, "1 · Bakımı seç", "Budama, çim bakımı,\nilaçlama veya genel bakım\nseçilir; alan m² olarak girilir.", body_size=10.5)
    card(ax, .365, .48, .27, .29, "2 · Takvimden ilerle", "Aylar yatay kaydırılır.\nGün seçilince o günün uygun\nbaşlangıç saatleri görünür.", color=PALE, accent=GOLD, body_size=10.5)
    card(ax, .675, .48, .27, .29, "3 · Talep oluştur", "Yaklaşık ücret, ekip ve süre\ngörülür. Müşteri iletişim\nbilgilerini ve isterse bahçe\nfotoğrafını ekler.", body_size=10.5)
    ax.text(.06, .34, "Randevu saatleri", fontsize=12.5, weight="bold", color=GREEN)
    ax.text(.06, .28, "Hafta içi 08.00–17.00   ·   Cumartesi 10.00–18.00   ·   Pazar 13.00–18.00", fontsize=12, color=INK)
    ax.text(.06, .18, "Farklı saat isteyen müşteri telefonla iletişim kurabilir.", fontsize=11, color=MUTED)
    footer(ax); pdf.savefig(fig); plt.close(fig)

    # 3 — Data and methods
    fig, ax = page("Kullanılan veri ve yöntemler", "Uygulama, kullanıcı girdilerini ve işletmenin belirlediği örnek varsayımları kullanır.", n=3)
    card(ax, .055, .43, .42, .35, "Uygulama verileri", "• Hizmet türü ve bahçe alanı (m²)\n• Seçilen tarih ve randevu saati\n• Müşteri iletişim ve adres bilgileri\n• İsteğe bağlı bakım öncesi fotoğraf\n• İşletmenin düzenleyebildiği ücret değerleri", body_size=10.7)
    card(ax, .525, .43, .42, .35, "Hesaplama ve işleyiş", "• Hizmet türü ve alana göre yaklaşık süre / ekip hesabı\n• İşçilik, malzeme, yol ve yemek giderlerini toplama\n• Takvimde mevcut taleplerle saat çakışmasını önleme\n• Talebi kaydetme ve işletme ekranında durumunu güncelleme", color=PALE, accent=GOLD, body_size=10.7)
    ax.add_patch(FancyBboxPatch((.055, .18), .89, .14, boxstyle="round,pad=.012,rounding_size=.015", facecolor="#E6F0E8", edgecolor="none"))
    ax.text(.075, .265, "Teknik yapı", fontsize=11, weight="bold", color=GREEN)
    ax.text(.075, .215, "Python · Streamlit arayüzü · SQLite yerel veritabanı · Kural tabanlı hesaplama", fontsize=11, color=INK)
    ax.text(.06, .105, "Harici nüfus, hava durumu veya bitki veri seti kullanılmıyor. Ücret ve iş verimi değerleri örnektir; gerçek teklif değildir.", fontsize=9.5, color=MUTED)
    footer(ax); pdf.savefig(fig); plt.close(fig)

    # 4 — Real app screenshot
    fig, ax = page("Uygulamadan ekran görüntüsü", "Yıllık bakım akışı ve ay kartları; yatay kaydırma ile farklı aylara geçiş.", n=4)
    img = plt.imread(ASSETS / "uygulama_takvim.png")
    ax.imshow(img, extent=(.135, .865, .115, .78), aspect="auto")
    ax.add_patch(FancyBboxPatch((.135, .115), .73, .665, boxstyle="round,pad=0", facecolor="none", edgecolor="#CADACE", linewidth=1.2))
    ax.text(.06, .075, "Ekran görüntüsü: yerel Streamlit prototipi · localhost", fontsize=9, color=MUTED)
    footer(ax); pdf.savefig(fig); plt.close(fig)

    # 5 — AI course learning and scope
    fig, ax = page("Yapay zekâ dersindeki öğrenmeler", "AI araçları geliştirme sürecinde kullanıldı; uygulama içindeki görsel AI henüz etkin değil.", n=5)
    card(ax, .055, .47, .42, .31, "Geliştirme sürecinde", "• İhtiyacı adımlara ayırıp net görev tanımları yazma\n• AI ile Python / Streamlit kodu üzerinde çalışma\n• Hata mesajlarını okuyup kodu tekrar düzenleme\n• Kullanıcı geri bildirimiyle takvim ve görünümü iyileştirme", body_size=10.2)
    card(ax, .525, .47, .42, .31, "Planlanan fotoğraf akışı", "1. Müşteri bahçe fotoğrafı yükler\n2. Görsel AI bakım ihtiyacına öneri verir\n3. Bakım sonrası konsept görseli hazırlanır\n\nGörsel AI servisi ücretli olduğundan prototipte etkin değildir.", color=PALE, accent=GOLD, body_size=10.2)
    img = plt.imread(ASSETS / "uygulama_fiyat_ai_durumu.png")
    ax.imshow(img, extent=(.08, .45, .08, .42), aspect="auto")
    ax.add_patch(FancyBboxPatch((.08, .08), .37, .34, boxstyle="round,pad=0", facecolor="none", edgecolor="#CADACE", linewidth=1))
    ax.text(.535, .32, "Şu an çalışan kısım", fontsize=11, weight="bold", color=GREEN)
    ax.text(.535, .265, "Randevu uygunluğu ve maliyet tahmini\nkural tabanlıdır; uygulama içinde\neğitilmiş veya çağrılan AI modeli yoktur.", fontsize=10.5, color=INK, va="top", linespacing=1.45)
    footer(ax); pdf.savefig(fig); plt.close(fig)

    # 6 — Next steps
    fig, ax = page("Geliştirme önerileri ve sonraki adımlar", "Temel prototipin üzerine eklenebilecek, kullanıcıya fayda sağlayacak geliştirmeler.", n=6)
    card(ax, .055, .45, .42, .34, "Kullanım kolaylığı", "• Randevu onay / iptal bildirimi\n• Takvimde dolu ve uygun saatleri daha belirgin gösterme\n• Teklif dökümünü PDF olarak indirme\n• Bahçe bakım geçmişi ve tekrar randevu", body_size=10.7)
    card(ax, .525, .45, .42, .34, "Peyzaj ve AI", "• Bütçe ve izinle fotoğraftan bakım önerisi\n• Antalya iklimine uygun bitki öneri kartları\n• Su tasarrufu ve mevsimlik bakım hatırlatmaları\n• AI ile bakım sonrası konsept görseli", color=PALE, accent=GOLD, body_size=10.7)
    ax.add_patch(FancyBboxPatch((.055, .19), .89, .13, boxstyle="round,pad=.012,rounding_size=.015", facecolor="#FCEDEE", edgecolor="#F2D1D4"))
    ax.text(.075, .265, "Yayınlama öncesi", fontsize=11, weight="bold", color=RED)
    ax.text(.075, .215, "Müşteri verileri yerel SQLite dosyasında tutulur. Herkese açık GitHub’a kişisel veri ve fotoğraf eklenmemelidir.", fontsize=10.5, color=INK)
    footer(ax); pdf.savefig(fig); plt.close(fig)

print(OUT)
