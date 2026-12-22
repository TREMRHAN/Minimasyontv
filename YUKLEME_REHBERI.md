# Elle Yükleme Rehberi

> Yayınlar Metricool ile otomatik yapılıyor. Bu rehber yalnızca yedektir; elle de yüklersen video iki kez paylaşılır.

Her gün 18:00'de bir bölüm (takvim: `TAKVIM.json`). Bir bölümü yüklemek için:

1. **Video:** `<Film>/Shorts/Bolum-XX.mp4` dosyasını indir (GitHub'da dosyaya tıkla → "Download raw file").
2. **Metinler:** `<Film>/YAYIN.md` dosyasında ilgili bölüm başlığının altında her platform için hazır:
   - **YouTube Shorts:** "YouTube başlık", "YouTube açıklama" ve "YouTube etiketler" (etiketleri virgülle yapıştır).
   - **Instagram Reels:** "Instagram" metnini açıklamaya yapıştır.
   - **TikTok:** "TikTok" metnini açıklamaya yapıştır.
3. **Kapak:** `<Film>/kapaklar/bolum_XX_youtube.jpg` / `_instagram.jpg` / `_tiktok.jpg`.
   (YouTube Shorts'ta kapak yüklenemez; Instagram ve TikTok'ta "Kapak düzenle → Galeriden ekle".)
4. **16. gün uzun video:** yalnızca YouTube'a `Tam-Film/Gizli-CEO-Kurye-Kapisi-TAMAMI.mp4` (24:51, tek parça).
   Başlık ve açıklama: `yayin/tam_film_parca_1.json` (bölüm zaman damgaları `Tam-Film/BOLUMLER.txt`'de),
   kapak: `kapaklar/tam_film_parca_1_youtube.jpg`. Parça 1 ve Parça 2 dosyaları yalnızca 15 dakika sınırı olan
   araçlar içindir; YouTube'a elle yüklerken tam filmi tek video olarak yükle.
