"""Yeni filmler için platform metinleri (YouTube, Instagram, TikTok), tam film metinleri, YAYIN.md ve TAKVIM kayıtları.

Kullanım: python3 araclar/metin_paketi.py <Film-Klasoru> <kapak.json> <ilk yayın tarihi YYYY-AA-GG>
kapak.json'daki "metin" bölümü: ad, tag, etiketler, hashtag, film{1,2}{baslik, aciklama, son}; bölüm başlıkları
"yayin_md" dosyasından, bölüm süreleri "parcalar" klasöründeki yatay parçalardan okunur.
TAKVIM.json'a yalnızca olmayan kayıtlar eklenir; var olanlara dokunulmaz.
"""
import datetime as dt
import json
import os
import re
import subprocess
import sys

from kapak import kanca
from yayin_paketi import yayin_oku

KANAL = "Minimasyon TV"


def sure(yol):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", yol],
                                capture_output=True, text=True, check=True).stdout)


def damga(s):
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d}"


def main(klasor, ayar, ilk):
    A = json.load(open(ayar, encoding="utf-8"))
    m = A["metin"]
    bol = yayin_oku(A["yayin_md"])
    N = len(bol)
    Y = os.path.join(klasor, "yayin")
    os.makedirs(Y, exist_ok=True)
    hs = m["hashtag"]
    md = [f"# {m['ad']} · Yayın Paketi ({KANAL})\n",
          f"{N} Shorts + iki parça tam film. Kapaklar `kapaklar/`, videolar `Shorts/` ve `Tam-Film/` klasöründe.\n"]
    for n in sorted(bol):
        b = bol[n]
        son = n == N
        yt_devam = "FİNAL! Tam film yarın 18:00'de bu kanalda. 🔔" if son else "Sonraki bölüm yarın 18:00'de! Abone ol, kaçırma. 🔔"
        sm_devam = "FİNAL! Tam film yarın 18:00'de YouTube'da: Minimasyon TV 🎬" if son else "Sonraki bölüm yarın 18:00'de! Takip et, kaçırma. 👀"
        assert len(b["baslik"]) <= 100, b["baslik"]
        k = f"bolum_{n:02d}"
        v = {
            "bolum": n, "video": f"Shorts/Bolum-{n:02d}.mp4",
            "youtube": {"type": "short", "categoryId": "1", "title": b["baslik"],
                        "description": f"{b['aciklama']}\n\n{yt_devam}\n\n{m['ad']} · {KANAL}\n" + " ".join(hs[:5] + ["#shorts"]),
                        "tags": m["etiketler"] + ["shorts"], "kapak": f"kapaklar/{k}_youtube.jpg"},
            "instagram": {"type": "reel",
                          "caption": f"{b['baslik']}\n\n{b['aciklama']}\n\n{sm_devam}\n\n" + " ".join(hs[:5]),
                          "kapak": f"kapaklar/{k}_instagram.jpg"},
            "tiktok": {"title": kanca(b["baslik"])[:90],
                       "caption": f"{b['baslik']}\n\n{sm_devam} " + " ".join(hs[:2] + hs[3:5] + ["#keşfet"]),
                       "kapak": f"kapaklar/{k}_tiktok.jpg"}}
        json.dump(v, open(f"{Y}/{k}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        md += [f"\n## Bölüm {n}\n", f"**Video:** `{v['video']}`\n", f"**YouTube başlık:** {v['youtube']['title']}\n",
               f"**YouTube açıklama:**\n\n{v['youtube']['description']}\n",
               f"**YouTube etiketler:** {', '.join(v['youtube']['tags'])}\n",
               f"**Instagram:**\n\n{v['instagram']['caption']}\n", f"**TikTok:**\n\n{v['tiktok']['caption']}\n",
               f"**Kapaklar:** `{v['youtube']['kapak']}` · `{v['instagram']['kapak']}` · `{v['tiktok']['kapak']}`\n"]
    # tam film parçaları
    P = A["parcalar"]
    L = {n: sure(f"{P}/bolum_{n:02d}_yatay.mp4") for n in bol}
    bas = re.findall(r"^## BÖLÜM (\d+): (.+?)\s+·", open(A["senaryo"], encoding="utf-8").read(), re.M)
    bas = {int(a): t.strip() for a, t in bas}
    kesim = A["kesim"]                                   # ikinci parçanın ilk bölümü
    for p in (1, 2):
        f = m["film"][str(p)]
        t = sure(f"{P}/00_kanca.mp4") + sure(f"{P}/01_once.mp4") if p == 1 else 0.0
        sat = ["0:00 Açılış"] if p == 1 else []
        for n in (range(1, kesim) if p == 1 else range(kesim, N + 1)):
            sat.append(f"{damga(t)} Bölüm {n}: {bas[n]}")
            t += L[n]
        ac = (f"{f['aciklama']}\n\n{m['ad']} · Tam Film {p}. Kısım ({N} bölümlük Shorts dizisinin yatay, birleşik hâli)\n\n"
              "Bölümler:\n" + "\n".join(sat) + f"\n\n{f['son']}\n\n" + " ".join(hs[:5]))
        v = {"video": f"Tam-Film/Tam-Film-Parca-{p}.mp4",
             "youtube": {"type": "regularVideo", "categoryId": "1", "title": f["baslik"], "description": ac,
                         "tags": [x for x in m["etiketler"]] + ["tam film", "türkçe animasyon film"],
                         "kapak": f"kapaklar/tam_film_parca_{p}_youtube.jpg"},
             "not": "Uzun video yalnızca YouTube içindir."}
        assert len(f["baslik"]) <= 100
        json.dump(v, open(f"{Y}/tam_film_parca_{p}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        md += [f"\n## Tam Film {p}. Kısım (yalnızca YouTube)\n", f"**Video:** `{v['video']}`\n", f"**Başlık:** {f['baslik']}\n",
               f"**Açıklama:**\n\n{ac}\n", f"**Etiketler:** {', '.join(v['youtube']['tags'])}\n",
               f"**Kapak:** `{v['youtube']['kapak']}`\n"]
    open(os.path.join(klasor, "YAYIN.md"), "w", encoding="utf-8").write("\n".join(md))
    # takvim
    kok = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    T = json.load(open(f"{kok}/TAKVIM.json", encoding="utf-8"))
    film = os.path.basename(os.path.normpath(klasor))
    var = {(y["film"], y["tur"], y.get("bolum"), y.get("parca")) for y in T["yayin"]}
    g0 = dt.date.fromisoformat(ilk)
    for n in sorted(bol):
        if (film, "short", n, None) not in var:
            T["yayin"].append({"tarih": str(g0 + dt.timedelta(n - 1)), "saat": "18:00", "film": film, "tur": "short", "bolum": n,
                               "meta": f"{film}/yayin/bolum_{n:02d}.json",
                               "platformlar": {x: {"durum": "bekliyor"} for x in ("youtube", "instagram", "tiktok")}})
    for p, saat in ((1, "18:00"), (2, "20:00")):
        if (film, "uzun", None, p) not in var:
            T["yayin"].append({"tarih": str(g0 + dt.timedelta(N)), "saat": saat, "film": film, "tur": "uzun", "parca": p,
                               "meta": f"{film}/yayin/tam_film_parca_{p}.json", "platformlar": {"youtube": {"durum": "bekliyor"}}})
    json.dump(T, open(f"{kok}/TAKVIM.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(film, "yayin kaydi", len([y for y in T["yayin"] if y["film"] == film]))


if __name__ == "__main__":
    main(*sys.argv[1:4])
