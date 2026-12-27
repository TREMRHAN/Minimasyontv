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
araclar/yayin_paketi.py         kapak + metin üretici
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

## 4b. Google Takvim

Kullanıcı her yayını Google Takvim'de (birincil takvim, Europe/Istanbul) görmek istiyor. TAKVIM.json'daki her
yayın için 18:00-18:30 arası, 30 dk önce açılır hatırlatmalı bir etkinlik oluştur; başlık
"🎬 Minimasyon TV · <Dizi> Bölüm N/15" (uzun video: "🎥 ... TAM FİLM (YouTube)"), açıklamada platformlar,
başlık, video/kapak yolları ve depo bağlantısı. Etkinlik kimliğini `google_takvim_etkinlik` alanına yaz;
alanı dolu olan yayın için yeni etkinlik oluşturma (tarih değişirse `update_event` ile güncelle).

## 5. Yeni film üretimi (ayda bir film: 15 Shorts + 1 uzun yatay video)

Önce `URETIM.json`'a `{"durum":"devam ediyor","baslangic":...,"film":...}` yazıp push et (çift üretimi önler).

**2026-12-27 KULLANICI KARARI:** "Bağlı tüm eklentileri kullanabilirsin, ElevenLabs yenilendi, Leonardo yakında
yenilenecek, **Leonardo'yu bekle, çok kaliteli yap**." Hız değil kalite önceliklidir.

Aşamalar (her çalıştırmada kalınan yerden devam; aşamayı URETIM.json `asama` alanına yaz ve push et):
1. **senaryo**: Leonardo gerekmez, hemen yapılır. Sıradaki film: **Beyaz Önlük** (kadın başhekim, hastane; fikir havuzu #2).
2. **ses**: ElevenLabs (Piper kullanma). Karakter başına sabit, birbirinden belirgin farklı ses; duygulu Türkçe okuma. Müzik ve
   efektler de ElevenLabs. Önce `account_get_usage` ve `estimate_only`; aylık krediden sonraki düzeltmeler için pay bırak.
3. **görsel**: **Leonardo yenilenene kadar BEKLE**, yerine düşük kaliteli çizim koyma. Bakiye aracı yok: tek ucuz görselle dene,
   kredi hatası gelirse beklemeye devam et ve DURUM.md'ye yaz. Tek işlem ≤300 kredi.
   Arka planlar, karakter kartları ve kapaklar Leonardo'dan; tek stil referansıyla tutarlı tut. İhtiyaç olursa diğer
   bağlı eklentiler (Ideogram, Canva, Adobe, HyperFrames, vidIQ) kullanılabilir. Ücretli yükseltme veya ek kredi satın alma.
4. **test**: Bir sahnelik dikey test klibi render et, kareleri gözle incele, ilk filmden belirgin iyi değilse düzelt.
5. **render**: 15 bölüm + tam film, Diziler §7 kalite listesi. Karakterler bölümden bölüme aynı kalmalı.
6. **yayın**: paket, TAKVIM, Metricool, Google Takvim.
- Film 6 Ocak'a yetişmezse yayına ara verilir; kaliteyi düşürüp yetiştirme. İlk bölüm, 15 bölüm de bittikten sonraki gün başlar.
- Senaryo, hikâye ve teknik kurallar: Diziler deposundaki `CLAUDE.md` + `docs/`. Senaryo onayı kapısı bu otomasyonda
  **atlanır** (kullanıcı "bana soru sorma, her şeyi otomatik yap" dedi); senaryoyu yine `<Film>/SENARYO.md`'ye yaz.
- Yeni dizi fikri: Diziler `docs/HIKAYE_FORMULU.md` fikir havuzundan, önceki filmlerle aynı olmayan bir "gizli kimlik + intikam" hikâyesi.
- Diziler deposunda: `bash kurulum.sh`, yeni `<Film>/` klasörü (Gizli-CEO-Kurye-Kapisi'deki `uret.py`, `karakterler.py`
  yapısını örnek al), 15 dikey bölüm + yatay parçalar + tam film; her bölüm 90-120 sn, −14 LUFS, tepe < −1 dBFS.
- Tam filmi ≤15 dk ve <100 MB parçalara böl: bölüm sınırındaki anahtar karede `ffmpeg -c copy` ile kes (kayıpsız; iki geçişli concat kodlaması çöküyor).
- Buraya kopyala: Shorts, Tam-Film, SENARYO.md; `python3 araclar/yayin_paketi.py ...` ile kapak + metinler
  (temiz kareler: motorda `altyazi_ciz` ve `ust_bant` boş fonksiyonla, `son_kart - 2.5` sn).
- TAKVIM.json'a ekle: son yayın gününden sonraki gün (film geç biterse bittiği günün ertesi) başlayarak 15 gün Shorts, 16. gün uzun video.
- `URETIM.json` → `{"durum":"bitti",...}`. Diziler ve Minimasyontv depolarını commit + push et.
