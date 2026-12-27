# Sürüm notları

## [4.0.0] - 2026-12-27

**Bu sürüm aynı hastayı 3.5.0'dan farklı yorumlayabilir.** Eşikler, başlıklar ve yorum notları değişti.
İki sürümün sonuçları karşılaştırılırken sürüm numarası belirtilmelidir.

Bu aracın klinik doğrulaması henüz yapılmamıştır.

### Hesap ve eşikler
- CO₂ çözünürlük katsayısı 0.03 yerine 0.0307 (hesaplanan HCO₃ ve BE'yi değiştirir).
- HCO₃ normal aralığı 22–26 yerine 22–28 mEq/L.
- Anyon açığında tek eşik: 15 mmol/L ve üstü yüksek. Ara kademe kaldırıldı.
- Kompanzasyonda "sınırda" kademesi; metabolik alkalozda beklenen pCO₂ formülü.
- SIG yalnızca metabolik asidozda ve gereken bütün değerler girildiğinde yorumlanır.

### Başlıklar
- Birlikte görülen bozukluklar başlıkta yazılır (örneğin respiratuvar ve metabolik asidoz birlikte).
- Klinikte kullanılan adlar: "Hiperkloremik metabolik asidoz", "Yüksek anyon açıklı metabolik asidoz".
- pH ve BE normalken yüksek anyon açığı ya da laktat ayrıca belirtilir.
- "Ölçülmemiş katyon" ifadesi kaldırıldı.

### Yorum notları
- Sekiz konu yeniden yazıldı: ölçülmemiş anyon, laktat, hiperkloremi, metabolik alkaloz, solunumsal asidoz,
  solunumsal alkaloz, karma bozukluklar, düşük albümin ve gizli asidoz.
- Notlar kademelidir: laktat 2, 4 ve 10 mmol/L; laktat düşülmüş anyon açığı 15 ve 20 mmol/L. İkincisinin
  yayımlanmış bir dayanağı yoktur.
- Laktat 10 mmol/L'nin üstündeyken etilen glikolün laktatı yalancı yükseltebileceği uyarısı.

### Giriş güvenliği
- Uyarılar: yer değiştirmiş olabilecek Na ve Cl, negatif anyon açığı, pH ve pCO₂ ile uyuşmayan BE ya da HCO₃,
  ciddi hipokalemi ve hiperkalemi.
- Yorumların arteriyel kan için olduğu giriş ekranında yazar.
- Toplu CSV: noktalı virgüllü dosyalar okunur; bozuk hücre ve kayan sütun sessizce kabul edilmez.

### Arayüz
- Yeni web arayüzü (Next.js) ve hesap API'si (FastAPI); ev sunucusu için Docker Compose kurulumu.
- Streamlit arayüzü aynı hesap çekirdeğini kullanır.

### Yayın
- CITATION.cff eklendi; kaynak künyeleri PubMed kayıtlarıyla karşılaştırılıp düzeltildi.
