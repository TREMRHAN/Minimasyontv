# Minimasyon TV: Otomatik Yayın ve Üretim Talimatları

> **2026-12-22 KARARI:** Yayın **Metricool** ile otomatik yapılır. Buffer kullanılmaz.

Bu depo **Minimasyon TV** kanalının yayın deposudur. Her film (dizi) kendi klasöründe durur.
Kullanıcı (yapımcı) **soru sorulmasını istemiyor**: her şey otomatik yürür. Bu dosyayı okuyan
zamanlanmış oturum aşağıdaki "Günlük görev"i baştan sona uygular ve sonucu commit + push eder.

Animasyon motoru ve senaryo kuralları ayrı depodadır: **TREMRHAN/Diziler** (`motor/`, `CLAUDE.md`,
`kurulum.sh`). Yeni filmler orada üretilir, bitmiş videolar ve yayın paketi buraya kopyalanır.

## 1. Kanallar (Metricool)

Marka `blogId` **9144303**, saat dilimi Europe/Istanbul: YouTube `UCR5FSdRbM9-OyJHGlbAjawA`,
Instagram `minimasyon_tv`, TikTok `minimasyontv`.

**GÜVENLİK KURALI:** Gönderi oluşturmadan önce `getBrandSettings` ile bu üç hesabın bu markaya bağlı olduğunu
doğrula. Uymuyorsa gönderi oluşturma, `DURUM.md`'ye yaz. Anahtarları asla depoya, commit'e veya loga yazma.

## 2. Klasör yapısı

```
<Film-Klasoru>/                 ör. Gizli-CEO-Kurye-Kapisi/
├── Shorts/Bolum-01..15.mp4     dikey 1080x1920, 90-120 sn
├── Tam-Film/
│   ├── <Film>-TAMAMI.mp4       yatay tam film (≤30 dk, <100 MB)
│   ├── Tam-Film-Parca-1.mp4    YouTube için ≤15 dk parçalar
│   ├── Tam-Film-Parca-2.mp4
│   └── BOLUMLER.txt            YouTube bölüm damgaları
├── kapaklar/                   bolum_XX_{youtube,instagram,tiktok}.jpg, tam_film_parca_K_youtube.jpg
├── yayin/                      bolum_XX.json, tam_film_parca_K.json (platform başına başlık/açıklama/etiket)
├── YAYIN.md                    insan okuyabilir yayın paketi
└── SENARYO.md
TAKVIM.json                     yayın takvimi (tüm filmler)
DURUM.md                        son çalıştırmanın özeti
araclar/kapak.py                 kapak üretici (film 2 ve sonrası; yüz hiç kapanmaz)
araclar/metin_paketi.py          yayin/*.json + YAYIN.md + TAKVIM kayıtları (film 2 ve sonrası)
araclar/yayin_paketi.py          film 1'in eski üreticisi
```

## 3. Yayın kuralları

- Her gün **18:00** bir Shorts: YouTube (short), Instagram (REEL), TikTok. Platform başına ayrı gönderi (kapaklar farklı).
- 16. gün uzun video **yalnızca YouTube** (`type: video`): Parça 1 18:00, Parça 2 20:00
  (doğrulanmamış kanalda 15 dk sınırı var). Ertesi gün sıradaki filmin 1. bölümü başlar.
- YouTube: `category` FILM_ANIMATION, `madeForKids` false, `privacy` public. TikTok: PUBLIC_TO_EVERYONE.

## 4. Metricool'da zamanlama

TAKVIM.json'da `durum: "bekliyor"` olan her (yayın, platform) için, videolar GitHub'a **push edildikten sonra**:
1. `media` ve `videoThumbnailUrl`: `https://raw.githubusercontent.com/TREMRHAN/Minimasyontv/main/<yol>`
   (depo herkese açık olmalı; önce `curl -I` ile 200 döndüğünü doğrula). Metricool dosyaları kendine kopyalar.
2. `createScheduledPost`: `autoPublish: true`, `draft: false`, metinler `yayin/*.json`'dan
   (YouTube `text` = açıklama, `youtubeData.title` = başlık).
3. Dönen `uuid`'yi `metricool_uuid`'ye ve `durum: "planlandi"`yı yaz. "planlandi" olanı tekrar oluşturma.
   Önce `getScheduledPosts` ile aynı tarihte aynı gönderi var mı bak (çift paylaşım olmasın).
4. Hata olursa `durum: "hata"` + neden; diğerlerine devam et. Tarihi geçmiş yayını geçmişe zamanlama.
5. **Büyük dosya (tam film, 100 MB üstü):** GitHub kabul etmez, Releases bu oturumlarda kapalı. Ücretsiz ve kayıpsız yol:
   `vidiq_video_upload` (`localFile` yolu, boyutu, `video/mp4`) → dönen imzalı adrese dosyayı PUT et → aynı aracı `uploadId` ile çağır →
   `videoUrl` (7 gün geçerli) Metricool `media` alanına. Metricool dosyayı hemen kendine kopyalar. İmzalı adresi asla depoya yazma.
6. Zamanladıktan sonra `getScheduledPosts` ile geri oku: sayı, tarih, platform tutmalı, aynı gün ve platformda iki kayıt olmamalı.

## 4b. Google Takvim

Kullanıcı her yayını Google Takvim'de (birincil takvim, Europe/Istanbul) görmek istiyor. TAKVIM.json'daki her
yayın için 18:00-18:30 arası, 30 dk önce açılır hatırlatmalı bir etkinlik oluştur; başlık
"🎬 Minimasyon TV · <Dizi> Bölüm N/15" (uzun video: "🎥 ... TAM FİLM (YouTube)"), açıklamada platformlar,
başlık, video/kapak yolları ve depo bağlantısı. Etkinlik kimliğini `google_takvim_etkinlik` alanına yaz;
alanı dolu olan yayın için yeni etkinlik oluşturma (tarih değişirse `update_event` ile güncelle).

## 5. Yeni film üretimi (ayda iki film: her biri 15 Shorts + 1 uzun yatay video)

**2027-01-01 KULLANICI KARARI:** "En kaliteli nasıl çıkarabiliyorsan öyle çıkar, tek seferde 1 aylık yap, sadece yüklemesi kalsın."
Bir ay = 2 film = 30 Shorts + 2 tam film. Tarihler: Beyaz Önlük 7-21 Ocak + film 22 Ocak; Oda 101 23 Ocak-6 Şubat + film 7 Şubat.

**YouTube sınırı:** Metricool ücretsiz planı YouTube'da ayda yaklaşık 4 videoya izin veriyor ("Due to high demand..."), 30 ve 31 Aralık bölümleri
bu yüzden YouTube'a çıkmadı. Ücretli plan alma. Ücretsiz çıkış yolu: kullanıcı Minimasyon TV YouTube kanalını vidIQ'ya bağlarsa vidIQ
üzerinden yüklenebilir; değilse kullanıcı elle yükler. Hata alan gönderiyi aynı platformda kör biçimde tekrar deneme.

**Yeni görsel motor (Beyaz Önlük ile):** karakterler Leonardo'da tek parça listesi olarak çizilir (`gorsel/ISTEKLER.json`), `motor/kukla.py` iskelete bağlar,
`motor/sahne.py` + `<Film>/reji.py` her sahneyi elle yönetir. Leonardo aynı anda tek üretim kabul ediyor (önceki bitmeden yenisini isteme), görsel başına 145 kredi.


Önce `URETIM.json`'a `{"durum":"devam ediyor","baslangic":...,"film":...}` yazıp push et (çift üretimi önler).

**2026-12-27 KULLANICI KARARI:** "Bağlı tüm eklentileri kullanabilirsin, ElevenLabs yenilendi, Leonardo yakında
yenilenecek, **Leonardo'yu bekle, çok kaliteli yap**." Hız değil kalite önceliklidir.

Aşamalar (her çalıştırmada kalınan yerden devam; aşamayı URETIM.json `asama` alanına yaz ve push et):
1. **senaryo**: Leonardo gerekmez, hemen yapılır. Sıradaki film: **Beyaz Önlük** (kadın başhekim, hastane; fikir havuzu #2).
2. **ses**: ElevenLabs `eleven_v4`, duygu etiketleriyle (`[whispers]`, `[angry]`, `[sighs]`...). Piper kullanma.
   ElevenLabs kredisi **yalnızca ses, müzik ve efekt** içindir (kullanıcı kararı); görsel ve video üretme.
   - Ölçülen maliyet: ~0,5 kredi/karakter. 15 bölümün konuşması tek okumada ~10-15 bin kredi; önemli replikleri 2-3 kez okut, iyisini seç.
   - Her üretimde `generations_count: 1` ver (varsayılan 2). Sonuçtaki kelime zamanları dudak uyumu ve altyazı için kullanılır.
   - İndirme: `elevenlabsusercontent.com` kapalı, `fallback_download_url` (storage.googleapis.com) çalışıyor. Bağlantı ~1 günde ölür, hemen indir.
   - Kesinleşen Beyaz Önlük kadrosu ve ses kimlikleri: Diziler `Beyaz-Onluk/ses/zamanlar.json` (`voice_id`); aynı karakter hep aynı ses.
   - Durum sorgusunu tek çağrıda 10+ `session_id` ile yap: sonuç dosyaya yazılır, bağlamı doldurmaz.
   - Müzik `eleven_music_v2_5` (2 dk = 900 kredi), efekt `eleven_text_to_sound_v3` (saniyesi ~1,7 kredi). Üretilen kayıtlar yeni filmlerde de kullanılabilir.
3. **görsel**: Leonardo. 27 Aralık'ta 1 kredilik deneme görseli üretildi ve indirildi (`cdn.leonardo.ai` artık açık).
   Bakiye aracı yok ve **ucuz denemenin geçmesi yenilendiği anlamına gelmez**. Senaryo ve sesler bitince filme gerçekten gereken
   görselleri önem sırasıyla üret; kredi hatası gelirse dur, DURUM.md'ye yaz, yenilenmeyi BEKLE. Düşük kaliteli çizimle doldurma.
   - Fiyatlar (kredi): FLUX Schnell 576x1024 = 1, Nano Banana 2.1 = 43 (2752x1536 = 64, 5504x3072 = 145), Nano Banana Pro = 140, Veo 3.1 Fast ve Seedance 2.0 Mini klip = 1200+.
   - Karakterler ve ana mekânlar için Nano Banana 2.1 (Google modeli, karakter tutarlılığı); tek stil referansı kullan.
   - Beyaz Önlük istek listesi hazır: Diziler `Beyaz-Onluk/gorsel/ISTEKLER.json` (28 görsel, sıralı, ~2.760 kredi). 28 Aralık'ta kredi yetersizdi.
   - Yapay zekâ videosu tek klipte 300 kredi onay sınırını aşıyor, kullanıcı onayı olmadan üretme. Canlandırma motorla: yürüyüş, göz kırpma, dudak uyumu gerçek olacak.
   - **Google AI Flow**: bağlayıcısı yok, doğrudan kullanılamaz. Kullanıcı kendi ürettiği Flow kliplerini Google Drive'a koyarsa Drive bağlayıcısıyla alıp kullan;
     bunu bekleme ve şart koşma. Ideogram hesabı bağlı ama üretim kredisi yok (satın alma), vidIQ 150 kredi (31 Ocak'ta yenilenir).
4. **test**: Bir sahnelik dikey test klibi render et, kareleri gözle incele, ilk filmden belirgin iyi değilse düzelt.
5. **render**: 15 bölüm + tam film, Diziler §7 kalite listesi. Karakterler bölümden bölüme aynı kalmalı.
6. **yayın**: paket, TAKVIM, Metricool, Google Takvim.
- Film 6 Ocak'a yetişmezse yayına ara verilir; kaliteyi düşürüp yetiştirme. İlk bölüm, 15 bölüm de bittikten sonraki gün başlar.
- Senaryo, hikâye ve teknik kurallar: Diziler deposundaki `CLAUDE.md` + `docs/`. Senaryo onayı kapısı bu otomasyonda
  **atlanır** (kullanıcı "bana soru sorma, her şeyi otomatik yap" dedi); senaryoyu yine `<Film>/SENARYO.md`'ye yaz.
- Yeni dizi fikri: Diziler `docs/HIKAYE_FORMULU.md` fikir havuzundan, önceki filmlerle aynı olmayan bir "gizli kimlik + intikam" hikâyesi.
- Diziler deposunda: `bash kurulum.sh`, yeni `<Film>/` klasörü (`Oda-101/` yapısını örnek al; adımlar Diziler
  `CLAUDE.md` §9), 15 dikey bölüm + yatay parçalar + tam film; her bölüm 90-120 sn, −14 LUFS, tepe < −1 dBFS.
- Tam filmi ≤15 dk ve <100 MB parçalara böl: bölüm sınırındaki anahtar karede `ffmpeg -c copy` ile kes (kayıpsız; iki geçişli concat kodlaması çöküyor).
- Buraya kopyala: Shorts, SENARYO.md. Kapak ve metin: Diziler `motor/temiz_kare.py` ile altyazısız kareler →
  `python3 araclar/kapak.py <Film> <Diziler/Film/kapak.json> <kareler>` → `python3 araclar/metin_paketi.py <Film> <kapak.json> <YYYY-AA-GG>`
  (örnek ayar: Diziler `Beyaz-Onluk/kapak.json`). Kapakları ve metinleri gözle kontrol et; metin videoda olanla birebir tutmalı.
- TAKVIM.json'a ekle: son yayın gününden sonraki gün (film geç biterse bittiği günün ertesi) başlayarak 15 gün Shorts, 16. gün uzun video.
- `URETIM.json` → `{"durum":"bitti",...}`. Diziler ve Minimasyontv depolarını commit + push et.
