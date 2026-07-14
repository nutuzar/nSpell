# nSpell: Altyazı İmla ve Dilbilgisi Denetleyicisi

[🇬🇧 English](README.md) | **🇹🇷 Türkçe**

![nSpell Arayüzü](arayuz.png)

nSpell, `.srt` altyazı dosyaları için geliştirilmiş klavye odaklı bir imla ve dilbilgisi denetim aracıdır. Arka planda Microsoft Word'ün yazım denetimi motorunu kullanır; ancak Word'ün standart metinler için uyguladığı katı kuralları altyazıların kendine özgü yapısına (senaryo diyalogları, HTML etiketleri, özel isimler ve altyazıya özgü biçimlendirme) uyarlayarak filtreler. Böylece çevirmenlerin gereksiz uyarılarla uğraşmasını önler ve denetim sürecini önemli ölçüde hızlandırır.

## Özellikler ve Yetenekler

### Microsoft Word Yazım Denetimi Motoru (COM Entegrasyonu)

- Bilgisayarda kurulu Microsoft Word'ün yazım denetimi motorunu COM entegrasyonu üzerinden kullanır.
- Word tamamen görünmez şekilde arka planda çalıştırılır.
- Seçilen hedef dile (Türkçe / İngilizce) göre Word'ün denetim dili (LanguageID) otomatik olarak ayarlanır.
- Yanlış Word dil paketi seçilmesi durumunda sistemin kilitlenmesini önlemek amacıyla otomatik devre kesici (circuit breaker) mekanizmasına sahiptir.

### Kullanıcı Arayüzü ve İş Akışı

- **Klavye Odaklı Tasarım:** Fare kullanımını en aza indirecek şekilde geliştirilmiştir. Temel kısayollar:
  - `Enter` → Düzeltmeyi uygula
  - `Space` → Yoksay
  - `F1` → Beyaz listeye ekle
  - `Ctrl + Z` → Son düzeltmeyi geri al
- **Sürükle ve Bırak Desteği:** Menü kullanmadan `.srt` dosyasını doğrudan pencereye bırakarak çalışmaya başlayabilirsiniz.
- **Bağlam (Context) Görünümü:** Hatalı kelimeyi tek başına değil, bulunduğu altyazı cümlesi içinde kırmızı renkle vurgulayarak gösterir.
- **Manuel Düzeltme:** Word'ün önerileriyle sınırlı kalmaz; isterseniz önerilen düzeltmeyi değiştirebilir veya kendi düzeltmenizi yazarak doğrudan uygulayabilirsiniz.
- **Karanlık Tema:** Uzun süreli altyazı çalışmalarında göz yorgunluğunu azaltmak amacıyla kontrastı optimize edilmiş Fusion tabanlı karanlık tema içerir.

### Dinamik ve Statik Sözlükler

- **TMDB Entegrasyonu:** Çevrilen film veya dizinin adını kullanarak TMDB veritabanından karakter isimlerini alır ve geçici bir beyaz liste oluşturur. Böylece karakter isimleri gereksiz yere hata olarak işaretlenmez.
- Web kazıma (scraping) işleminin başarısız olması durumunda TMDB API desteğine otomatik olarak geçebilir. Kullanıcılar isterlerse ücretsiz TMDB API anahtarlarını API sekmesine ekleyebilirler.
- **Coğrafya Sözlüğü:** Çevrimdışı çalışan `geonamescache` kütüphanesi sayesinde dünya üzerindeki ülke ve şehir isimlerini bellekte tutar ve bunların hata olarak işaretlenmesini önler.

### Altyazı Koruması ve Senkron Güvenliği

- **Görünmez Belirteçler (Bulletproof Indexing):** Word'e gönderilen her altyazı satırına Word tarafından dikkate alınmayan sayısal belirteçler (`[000000]`) ekler. Böylece Word satır atlasa veya görünmez karakterler eklese bile hatanın ait olduğu orijinal altyazı satırı %100 doğrulukla tespit edilir.
- **HTML Koruması:** `<i>`, `<b>` gibi HTML etiketlerini denetim öncesinde geçici olarak metinden ayırır; işlem tamamlandıktan sonra etiketleri bozulmadan orijinal konumlarına geri yerleştirir.
- **Biçim Temizliği:** Windows kaynaklı satır sonu (`\r`) birikmelerini ve satır aralarının açılmasına neden olan biçim sorunlarını dosya yüklenirken otomatik olarak temizler ve altyazıyı temiz UTF-8 formatında kaydeder.

### Akıllı Filtreler

- **Apostrof Kancası:** "Paris'e", "Ankara'nın" gibi kesme işaretiyle ayrılan kelimelerde Word'ün yalnızca eki hata olarak değerlendirmesi sorununu çözer. Kesme işaretini algılar, kök kelimeyi beyaz listede doğrular ve gereksiz uyarıları engeller.
- **İkileme Koruması:** Word'ün "yinelenen sözcük" uyarılarını (örneğin *yavaş yavaş*, *sık sık*, *çok çok*) arada noktalama işareti bulunmadığı sürece doğal konuşma akışının bir parçası olarak kabul eder ve kullanıcıya göstermeden otomatik olarak yok sayar.
- **Şapkalı Harf Seçeneği:** Kullanıcının tercihine bağlı olarak, yalnızca şapkalı harf farkı bulunan önerileri (örneğin *hala* / *hâlâ*) otomatik olarak geçebilir.

## ⚠️ Sistem Gereksinimleri ve Ön Koşullar

- **Microsoft Word Gereklidir:** Programın çalışabilmesi için bilgisayarınızda masaüstü sürümü **Microsoft Word** kurulu olmalıdır. Word Online veya web sürümleri desteklenmez.
- **Dil Paketleri:** Denetim yapılacak dil için Microsoft Word'ün ilgili **Proofing Tools (Yazım ve Dilbilgisi Denetimi)** paketleri kurulu olmalıdır. Aksi halde Word tüm kelimeleri hatalı olarak değerlendirecek ve uygulama doğru şekilde çalışmayacaktır.
- **Kaynak Kod Bağımlılıkları:**
  - PyQt6
  - pywin32
  - pysrt
  - geonamescache
  - beautifulsoup4
  - curl_cffi (veya requests)