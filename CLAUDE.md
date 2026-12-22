# Minimasyon TV: Otomatik Yayın ve Üretim Talimatları

> **2026-12-21 KARARI:** Kullanıcı videoları **kendisi elle yükleyecek**. Buffer'a gönderi oluşturma
> (§1, §3, §4'ün 2-4. adımları devre dışı). Günlük görev yalnızca §5'i (yeni film üretimi) yürütür ve
> takvimi/yayın paketini hazırlar.

Bu depo **Minimasyon TV** kanalının yayın deposudur. Her film (dizi) kendi klasöründe durur.
Kullanıcı (yapımcı) **soru sorulmasını istemiyor**: her şey otomatik yürür. Bu dosyayı okuyan
zamanlanmış oturum aşağıdaki "Günlük görev"i baştan sona uygular ve sonucu commit + push eder.

Animasyon motoru ve senaryo kuralları ayrı depodadır: **TREMRHAN/Diziler** (`motor/`, `CLAUDE.md`,
`kurulum.sh`). Yeni filmler orada üretilir, bitmiş videolar ve yayın paketi buraya kopyalanır.

## 1. Kanallar (Buffer, Minimasyon TV hesabı)

| Platform | Buffer kanal adı | Buffer kanal kimliği |
|---|---|---|
| YouTube | MİNİMASYON TV | `6b299cc601be4a856ca3e54d` |
| Instagram | minimasyon_tv | `6b299cb701be4a856ca3e4b6` |
| TikTok | minimasyontv | `6b299cd701be4a856ca3e5ef` |

Buffer organizasyonu: `6b299bfbb427d99812cf1c47` · hesap saat dilimi: Europe/Istanbul.

**GÜVENLİK KURALI:** Buffer bağlayıcısında (MCP) `list_channels` bu üç kimliği göstermiyorsa
(ör. bağlayıcı başka bir hesaba, "BEYOND THE WHY"a bağlıysa) **hiçbir gönderi oluşturma**:
`DURUM.md`'ye "Buffer bağlayıcısı Minimasyon TV hesabına bağlı değil" yaz, commit et ve dur.
Başka hesaba yanlışlıkla yayın yapmak geri alınamaz.

API anahtarı ortamın ağ sırrıdır (api.buffer.com). **Asla depoya, commit'e veya loga yazma.**
Buffer'ın açık GraphQL API'sinde (api.buffer.com) dosya yükleme yoktur; video yüklemek için Buffer
MCP bağlayıcısının `upload_asset` aracı (`file` + `curl -X PUT` ile uploads.buffer.com) kullanılır.

## 2. Klasör yapısı

```
<Film-Klasoru>/                 ör. Gizli-CEO-Kurye-Kapisi/
├── Shorts/Bolum-01..15.mp4     dikey 1080x1920, 90-120 sn
├── Tam-Film/
│   ├── <Film>-TAMAMI.mp4       yatay tam film (≤30 dk, <100 MB)
│   ├── Tam-Film-Parca-1.mp4    YouTube için ≤15 dk parçalar (Buffer YouTube sınırı 15 dk)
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

- Her gün **18:00 (Europe/Istanbul, +03:00)** bir Shorts: YouTube (Short), Instagram (Reel), TikTok.
- 15 Shorts bittikten sonraki gün (16. gün) uzun video: **yalnızca YouTube**, `regularVideo`,
  Parça 1 saat 18:00, Parça 2 saat 20:00. (Instagram/TikTok uzun videoyu Buffer üzerinden almaz.)
- Ertesi gün sıradaki filmin 1. bölümü başlar.
- YouTube `categoryId` "1" (Film & Animation), `madeForKids` false, `privacy` public.
- Instagram `type: reel`, `shouldShareToFeed: true`. Kapak: video `thumbnailOffset` = json'daki `kapak_ofset_ms`.
- Buffer ücretsiz planı kanal başına **en fazla 10 zamanlanmış gönderi** tutar: her çalıştırmada
  yalnızca önümüzdeki **7 günün** gönderilerini oluştur.

## 4. Günlük görev (zamanlanmış oturum her çalıştığında)

1. Depoları hazırla: `/home/user/minimasyontv` ve `/home/user/diziler` yoksa `add_repo` ile ekleyip
   `git clone --depth 1` yap. Varsa `git pull`.
2. Buffer güvenlik kontrolü (§1). Geçmezse dur.
3. `TAKVIM.json`'u oku. Bugünden itibaren 7 gün içindeki, `durum: "bekliyor"` olan her (gönderi, platform) için:
   - Saati geçmişse: o gönderiyi ve sonraki tüm "bekliyor" gönderileri bir gün ileri kaydır (aynı saat), sonra devam et.
   - Videoyu `upload_asset` (`file`: ad + bayt) → dönen URL'ye `curl --fail-with-body -X PUT --data-binary @dosya`
     ile yükle; `list_assets` ile `ready` olana dek bekle. Aynı video üç platformda aynı asset'i kullanır.
   - `create_post`: `mode: customScheduled`, `schedulingType: automatic`, `dueAt: <tarih>T<saat>:00+03:00`,
     metin/metadata `yayin/*.json`'dan. YouTube'da `text` = açıklama, `metadata.youtube.title` = başlık.
   - Dönen post kimliğini ve `durum: "planlandi"`'yı TAKVIM.json'a yaz.
   - Hata olursa `durum: "hata"` + kısa neden; diğerlerine devam et.
4. Gönderilmiş olanları `list_posts` ile kontrol et; `sent` olanları `durum: "yayinlandi"` yap, `error` olanları
   bir kez yeniden zamanla (ertesi gün 18:00).
5. **Yeni film üretimi** (§5): Bugün ≥ 2026-12-29 ise ve TAKVIM'deki son yayın tarihine 7 günden az kaldıysa ve
   `URETIM.json` "devam ediyor" değilse yeni filmi üret.
6. `DURUM.md`'yi güncelle (planlanan/yayınlanan/hata sayıları, sıradaki film), commit + `git push origin HEAD:main`.

## 4b. Google Takvim

Kullanıcı her yayını Google Takvim'de (birincil takvim, Europe/Istanbul) görmek istiyor. TAKVIM.json'daki her
yayın için 18:00-18:30 arası, 30 dk önce açılır hatırlatmalı bir etkinlik oluştur; başlık
"🎬 Minimasyon TV · <Dizi> Bölüm N/15" (uzun video: "🎥 ... TAM FİLM (YouTube)"), açıklamada platformlar,
başlık, video/kapak yolları ve depo bağlantısı. Etkinlik kimliğini `google_takvim_etkinlik` alanına yaz;
alanı dolu olan yayın için yeni etkinlik oluşturma (tarih değişirse `update_event` ile güncelle).

## 5. Yeni film üretimi (ayda bir film: 15 Shorts + 1 uzun yatay video)

Önce `URETIM.json`'a `{"durum":"devam ediyor","baslangic":...,"film":...}` yazıp push et (çift üretimi önler).

Kalite önceliği (kullanıcının isteği): **ElevenLabs** (seslendirme), **Leonardo AI** (görsel: arka plan,
karakter kartı, kapak), Google AI Flow (bu ortamda aracı yok; kullanılamaz, atla).
- Para harcamadan önce bakiye kontrolü: ElevenLabs `account_get_usage`, Leonardo `get_generation_cost`.
  Bir filmin tüm repliklerini (≈15×160 kelime ≈ 15.000 karakter) karşılamıyorsa Piper (ücretsiz, `motor/ses.py`) kullan.
  Leonardo'da tek işlem 300 krediyi geçmesin.
- Senaryo, hikâye ve teknik kurallar: Diziler deposundaki `CLAUDE.md` + `docs/`. Senaryo onayı kapısı bu otomasyonda
  **atlanır** (kullanıcı "bana soru sorma, her şeyi otomatik yap" dedi); senaryoyu yine `<Film>/SENARYO.md`'ye yaz.
- Yeni dizi fikri: Diziler `docs/HIKAYE_FORMULU.md` fikir havuzundan, önceki filmlerle aynı olmayan bir "gizli kimlik + intikam" hikâyesi.
- Diziler deposunda: `bash kurulum.sh`, yeni `<Film>/` klasörü (Gizli-CEO-Kurye-Kapisi'deki `uret.py`, `karakterler.py`
  yapısını örnek al), 15 dikey bölüm + yatay parçalar + tam film; her bölüm 90-120 sn, −14 LUFS, tepe < −1 dBFS.
- Tam filmi Buffer için ≤15 dk ve <100 MB parçalara böl: bölüm sınırındaki anahtar karede `ffmpeg -c copy` ile kes (kayıpsız; iki geçişli concat kodlaması çöküyor).
- Buraya kopyala: Shorts, Tam-Film, SENARYO.md; `python3 araclar/yayin_paketi.py ...` ile kapak + metinler
  (temiz kareler: motorda `altyazi_ciz` ve `ust_bant` boş fonksiyonla, `son_kart - 2.5` sn).
- TAKVIM.json'a ekle: son yayın gününden sonraki gün başlayarak 15 gün Shorts, 16. gün uzun video.
- `URETIM.json` → `{"durum":"bitti",...}`. Diziler ve Minimasyontv depolarını commit + push et.
