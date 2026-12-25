# AI Destekli Peyzaj Bakım Takvimi Prototipi

Antalya için hazırlanmış yerel bir Streamlit MVP'si. Kullanıcı bakım türünü ve alanı seçer, yaklaşık maliyet ve süreyi görür, takvimden uygun gün/saat seçip randevu talebi oluşturur.

## Yerelde çalıştırma

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Mevcut özellikler

- Antalya için aylık bakım önerileri bulunan yatay kaydırmalı takvim
- Budama, çim bakımı, ilaçlama ve genel bakım hizmet seçenekleri
- Alana ve örnek verimlilik değerlerine göre ekip, süre ve yaklaşık maliyet hesabı
- Hafta içi 08.00–17.00, cumartesi 10.00–18.00, pazar 13.00–18.00 randevu başlangıç saatleri
- Müşteri bilgileri, adres, sözleşme onayı ve isteğe bağlı bakım öncesi fotoğraf
- Yerel SQLite veritabanında talep saklama ve işletme tarafında durum güncelleme
- Tamamlanan iş için sonrasındaki fotoğrafı ekleme
- Görsel AI bölümünde planlanan özellik ve mevcut durum açıklaması

## Herkese açık demo

Uygulama, telefon veya tarayıcıdan sunum amacıyla açılabilsin diye varsayılan olarak güvenli tanıtım modunda çalışır. Bu modda takvim ve tahmini fiyat incelenebilir; randevu formu, talep kayıtları ve fiyat düzenleme kapalıdır. Kişisel bilgi alınmaz. Gerçek randevu toplamak için uygulamayı özel erişimli, kalıcı ve korumalı bir sunucuya taşımak gerekir.

## AI kapsamı

AI araçları geliştirme sürecinde fikirleri netleştirmek, Python/Streamlit kodunu üretip düzenlemek ve hataları gidermek için kullanıldı. Uygulamanın çalışan randevu ve fiyat hesapları kural tabanlıdır. Fotoğraftan AI analizi ve bakım sonrası konsept görsel üretimi şu an etkin değildir; ücretli bir görsel AI servisi gerektirir.

## Önemli notlar

- Fiyat ve iş verimliliği değerleri örnektir; gerçek müşteriye teklif vermeden önce düzenlenmelidir.
- Tanıtım modu dışında randevu kayıtları ve yüklenen fotoğraflar yerel dosyalarda saklanır. Gerçek müşteri kullanımı için kalıcı güvenli sunucu, erişim kontrolü ve uygun aydınlatma/onay süreçleri gerekir.
- SMS/e-posta bildirimi gönderilmez; talepler işletme ekranında görünür.
- `bakim_takvimi.sqlite3`, `uploads/` ve `.venv/` Git'e eklenmemelidir.
