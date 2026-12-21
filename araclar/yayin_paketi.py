"""Bir film klasörü için yayın paketi üretir: her bölüm ve her platform için başlık, açıklama, etiket ve kapak.

Kullanım: python3 araclar/yayin_paketi.py <Film-Klasoru> <YAYIN.md> <sonkart.json> <dizi adı> <#etiket> [temiz kare klasörü]
Çıktı:  <Film-Klasoru>/yayin/bolum_XX.json, <Film-Klasoru>/kapaklar/*.jpg, <Film-Klasoru>/YAYIN.md
"""
import json
import os
import re
import subprocess
import sys

import cairo

KANAL = "Minimasyon TV"
FONT = "Poppins"


def yayin_oku(yol):
    s = open(yol, encoding="utf-8").read()
    bolumler = {}
    for m in re.finditer(r"## Bölüm (\d+)\n(.*?)(?=\n## |\Z)", s, re.S):
        g = m.group(2)
        bas = re.search(r"\*\*Başlık:\*\* (.+)", g).group(1).strip()
        ac = re.search(r"\*\*Açıklama:\*\* (.+)", g).group(1).strip()
        bolumler[int(m.group(1))] = dict(baslik=bas, aciklama=ac)
    return bolumler


def kanca(baslik):
    """Kapak yazısı: başlığın ' | Bölüm' öncesi, emojisiz, kısa."""
    t = baslik.split(" | ")[0]
    t = re.sub(r"[^\w\s.,!?'’…-]", "", t).strip()
    return t


def metin_sar(cr, metin, boyut, genislik):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(boyut)
    satirlar, sat = [], ""
    for w in metin.split():
        d = (sat + " " + w).strip()
        if cr.text_extents(d).x_advance > genislik and sat:
            satirlar.append(sat)
            sat = w
        else:
            sat = d
    if sat:
        satirlar.append(sat)
    return satirlar


def yazi(cr, s, x, y, boyut, renk, kontur=10, hiza=0.5):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(boyut)
    e = cr.text_extents(s)
    cr.move_to(x - e.x_advance * hiza, y)
    cr.text_path(s)
    cr.set_source_rgb(0.05, 0.05, 0.08)
    cr.set_line_width(kontur)
    cr.set_line_join(cairo.LINE_JOIN_ROUND)
    cr.stroke_preserve()
    cr.set_source_rgb(*renk)
    cr.fill()


def rozet(cr, s, x, y, boyut, zemin, renk=(0.05, 0.05, 0.08)):
    cr.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(boyut)
    e = cr.text_extents(s)
    w, h = e.x_advance + boyut * 1.0, boyut * 1.55
    x0, y0, r = x - w / 2, y - h / 2, h / 2
    cr.new_sub_path()
    cr.arc(x0 + r, y0 + r, r, 1.5708, 4.7124)
    cr.arc(x0 + w - r, y0 + r, r, -1.5708, 1.5708)
    cr.close_path()
    cr.set_source_rgb(*zemin)
    cr.fill()
    cr.set_source_rgb(*renk)
    cr.move_to(x - e.x_advance / 2, y + boyut * 0.36)
    cr.show_text(s)


def kapak(video, t, cikti, W, H, baslik, ust, alt_y=0.70, temiz_kare=None):
    """Kareyi alır (varsa motordan altyazısız temiz kare, yoksa videodan), üstüne kanca yazısı,
    bölüm rozeti ve kanal adı koyar."""
    png = cikti + ".kare.png"
    vf = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"
    if temiz_kare and os.path.exists(temiz_kare):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", temiz_kare, "-vf", vf, png], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", vf,
                        png], check=True)
    yuz = cairo.ImageSurface.create_from_png(png)
    cr = cairo.Context(yuz)
    # alt kararma (yazı okunurluğu)
    g = cairo.LinearGradient(0, H * (alt_y - 0.22), 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(0.45, 0, 0, 0, 0.62)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.88)
    cr.set_source(g)
    cr.rectangle(0, 0, W, H)
    cr.fill()
    boyut = W * 0.085 if H > W else H * 0.10
    satirlar = metin_sar(cr, baslik, boyut, W * 0.86)
    while len(satirlar) > 3:
        boyut *= 0.9
        satirlar = metin_sar(cr, baslik, boyut, W * 0.86)
    y = H * alt_y
    for i, s in enumerate(satirlar):
        yazi(cr, s, W / 2, y + i * boyut * 1.18, boyut, (1, 0.85, 0.30) if i == 0 else (1, 1, 1), kontur=boyut * 0.16)
    # videonun kendi üst bandını (dizi adı · bölüm) örten koyu şerit + büyük bölüm rozeti
    if H > W:
        cr.set_source_rgba(0.05, 0.05, 0.08, 0.92)
        cr.rectangle(0, 0, W, H * 0.115)
        cr.fill()
    rozet(cr, ust, W / 2, H * (0.07 if H > W else 0.11), boyut * 0.62, (1, 0.85, 0.30))
    rozet(cr, KANAL.upper(), W / 2, y + len(satirlar) * boyut * 1.18 + boyut * 0.35, boyut * 0.38,
          (0.92, 0.25, 0.30), renk=(1, 1, 1))
    yuz.write_to_png(png)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-q:v", "2", cikti], check=True)
    os.remove(png)


def etiketler(dizi_tag):
    return {
        "youtube": [dizi_tag.strip("#"), "animasyon", "çizgi film", "türkçe animasyon", "dizi", "gizli kimlik",
                    "intikam", "ceo", "shorts", "minimasyon tv"],
        "hashtag": [dizi_tag, "#animasyon", "#çizgifilm", "#dizi", "#intikam", "#gizlikimlik", "#minimasyontv"],
    }


def paket(klasor, yayin_md, sonkart_json, dizi_adi, dizi_tag, kare_klasor=None):
    bol = yayin_oku(yayin_md)
    sonkart = {int(k): v for k, v in json.load(open(sonkart_json)).items()}
    os.makedirs(os.path.join(klasor, "yayin"), exist_ok=True)
    os.makedirs(os.path.join(klasor, "kapaklar"), exist_ok=True)
    et = etiketler(dizi_tag)
    md = [f"# {dizi_adi} · Yayın Paketi ({KANAL})\n",
          "Her bölüm için YouTube Shorts, Instagram Reels ve TikTok metinleri. Kapaklar `kapaklar/` klasöründe.\n"]
    for n in sorted(bol):
        b = bol[n]
        video = os.path.join(klasor, "Shorts", f"Bolum-{n:02d}.mp4")
        t = max(1.0, sonkart[n] - 2.5)
        ust = f"BÖLÜM {n}/{len(bol)}"
        k = kanca(b["baslik"])
        for plat, alt in (("youtube", 0.66), ("instagram", 0.58), ("tiktok", 0.60)):
            temiz = os.path.join(kare_klasor, f"bolum_{n:02d}.png") if kare_klasor else None
            kapak(video, t, os.path.join(klasor, "kapaklar", f"bolum_{n:02d}_{plat}.jpg"), 1080, 1920, k, ust, alt, temiz)
        devam = "Sonraki bölüm yarın 18:00'de!" if n < len(bol) else "Final! Tam film yarın 18:00'de kanalda."
        yt_bas = b["baslik"] if len(b["baslik"]) <= 100 else b["baslik"][:97] + "…"
        veri = {
            "bolum": n,
            "video": f"Shorts/Bolum-{n:02d}.mp4",
            "kapak_ofset_ms": int(t * 1000),
            "youtube": {
                "type": "short", "categoryId": "1", "title": yt_bas,
                "description": f"{b['aciklama']}\n\n{devam}\n\n{dizi_adi} · {KANAL}\n" + " ".join(et["hashtag"][:5] + ["#shorts"]),
                "tags": et["youtube"],
                "kapak": f"kapaklar/bolum_{n:02d}_youtube.jpg",
            },
            "instagram": {
                "type": "reel",
                "caption": f"{b['baslik']}\n\n{b['aciklama']}\n\n{devam} Takip et, kaçırma! 👀\n\n" + " ".join(et["hashtag"] + ["#reels", "#reelsturkiye"]),
                "kapak": f"kapaklar/bolum_{n:02d}_instagram.jpg",
            },
            "tiktok": {
                "title": k[:90],
                "caption": f"{b['baslik']} {devam} 👀 " + " ".join(et["hashtag"] + ["#fyp", "#keşfet"]),
                "kapak": f"kapaklar/bolum_{n:02d}_tiktok.jpg",
            },
        }
        json.dump(veri, open(os.path.join(klasor, "yayin", f"bolum_{n:02d}.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        md += [f"\n## Bölüm {n}\n", f"**YouTube başlık:** {veri['youtube']['title']}\n",
               f"**YouTube açıklama:**\n\n{veri['youtube']['description']}\n",
               f"**YouTube etiketler:** {', '.join(veri['youtube']['tags'])}\n",
               f"**Instagram:**\n\n{veri['instagram']['caption']}\n", f"**TikTok:**\n\n{veri['tiktok']['caption']}\n",
               f"**Kapaklar:** `{veri['youtube']['kapak']}` · `{veri['instagram']['kapak']}` · `{veri['tiktok']['kapak']}`\n"]
    open(os.path.join(klasor, "YAYIN.md"), "w", encoding="utf-8").write("\n".join(md))


if __name__ == "__main__":
    paket(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6] if len(sys.argv) > 6 else None)
