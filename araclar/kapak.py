"""Yeni kapaklar (Beyaz Önlük ve sonrası): altyazısız kare + aydınlık düzen, yüz hiç kapanmaz.

Kullanım: python3 araclar/kapak.py <Film-Klasoru> <kapak.json> <temiz kare klasörü>
Temiz kareler Diziler deposundaki `motor/temiz_kare.py` ile alınır (dosya adı bNN_TTT.T.png, yatay olanlar yNN_TTT.T.png).

kapak.json:
  {"dizi": "BEYAZ ÖNLÜK", "toplam": 15,
   "bolum": {"1": {"t": 62, "kirp": [x0, y0, genişlik], "yazi": "isteğe bağlı kısa kanca"}},
   "film":  {"1": {"bolum": 1, "t": 62, "satir": ["..."], "yer": "sol-ust" | "alt", "kirp": [...]}}}
kirp oranları karenin genişlik ve yüksekliğine göredir.
"""
import json
import os
import re
import subprocess
import sys

import cairo

from yayin_paketi import metin_sar, rozet, yayin_oku, yazi

SARI, BEYAZ, KIRMIZI = (1, 0.85, 0.30), (1, 1, 1), (0.92, 0.25, 0.30)


def kanca(baslik):
    """Kapak yazısı: başlığın bölüm numarasından öncesi, emojisiz; tırnaklar korunur."""
    t = re.sub(r'"([^"]*)"', r"“\1”", baslik.split(" | ")[0])
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s.,!?:'’“”…-]", "", t)).strip()


def zemin(kare, W, H, kirp):
    """Kareyi kırpıp tuvali doldurur."""
    src = cairo.ImageSurface.create_from_png(kare)
    w, h = src.get_width(), src.get_height()
    x0, y0, g = kirp or (0, 0, 1)
    yuz = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    cr = cairo.Context(yuz)
    o = W / (w * g)
    y0 = min(y0, 1 - H / (h * o))
    cr.scale(o, o)
    cr.set_source_surface(src, -x0 * w, -y0 * h)
    cr.get_source().set_filter(cairo.FILTER_BEST)
    cr.paint()
    return yuz, cairo.Context(yuz)


def karart(cr, W, H, y0, y1, a):
    g = cairo.LinearGradient(0, y0, 0, y1)
    g.add_color_stop_rgba(0, 0.03, 0.03, 0.07, 0)
    g.add_color_stop_rgba(1, 0.03, 0.03, 0.07, a)
    cr.set_source(g)
    cr.rectangle(0, min(y0, y1), W, abs(y1 - y0))
    cr.fill()
    if y1 < H and y1 > y0:
        cr.set_source_rgba(0.03, 0.03, 0.07, a)
        cr.rectangle(0, y1, W, H - y1)
        cr.fill()


def kaydet(yuz, cikti, azami=None):
    png = cikti + ".png"
    yuz.write_to_png(png)
    for q in (2, 4, 6):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", png, "-q:v", str(q), cikti], check=True)
        if not azami or os.path.getsize(cikti) < azami:
            break
    os.remove(png)


def dikey(kare, cikti, metin, ust, kirp, alt):
    W, H = 1080, 1920
    yuz, cr = zemin(kare, W, H, kirp)
    karart(cr, W, H, H * (alt - 0.16), H * (alt + 0.05), 0.80)
    boyut = W * 0.088
    sat = metin_sar(cr, metin, boyut, W * 0.86)
    while len(sat) > 4:
        boyut *= 0.94
        sat = metin_sar(cr, metin, boyut, W * 0.86)
    y = H * alt
    for i, s in enumerate(sat):
        yazi(cr, s, W / 2, y + i * boyut * 1.17, boyut, SARI if i == 0 else BEYAZ, kontur=boyut * 0.17)
    karart(cr, W, H, H * 0.17, 0, 0.72)
    rozet(cr, ust, W / 2, H * 0.085, W * 0.050, SARI)
    rozet(cr, "MİNİMASYON TV", W / 2, y + len(sat) * boyut * 1.17 + boyut * 0.10, W * 0.032, KIRMIZI, renk=BEYAZ)
    kaydet(yuz, cikti)


def yatay(kare, cikti, satir, ust, kirp, yer):
    W, H = 1920, 1080
    yuz, cr = zemin(kare, W, H, kirp)
    if yer == "alt":
        karart(cr, W, H, H * 0.50, H * 0.80, 0.82)
        boyut = H * 0.135
        cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        while True:
            cr.set_font_size(boyut)
            if max(cr.text_extents(s).x_advance for s in satir) < W * 0.92:
                break
            boyut *= 0.96
        y = H * 0.93 - (len(satir) - 1) * boyut * 1.12
        for i, s in enumerate(satir):
            yazi(cr, s, W / 2, y + i * boyut * 1.12, boyut, SARI if i == 0 else BEYAZ, kontur=boyut * 0.17)
        cr.set_font_size(H * 0.050)
        rozet(cr, ust, W * 0.025 + (cr.text_extents(ust).x_advance + H * 0.05) / 2, H * 0.075, H * 0.050, KIRMIZI, renk=BEYAZ)
    else:
        g = cairo.LinearGradient(0, 0, W * 0.62, 0)
        g.add_color_stop_rgba(0, 0.03, 0.03, 0.07, 0.78)
        g.add_color_stop_rgba(0.55, 0.03, 0.03, 0.07, 0.55)
        g.add_color_stop_rgba(1, 0.03, 0.03, 0.07, 0)
        cr.set_source(g)
        cr.rectangle(0, 0, W * 0.62, H)
        cr.fill()
        boyut = H * 0.145
        cr.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        while True:
            cr.set_font_size(boyut)
            if max(cr.text_extents(s).x_advance for s in satir) < W * 0.44:
                break
            boyut *= 0.96
        y = H * 0.5 - (len(satir) - 2) * boyut * 0.56
        for i, s in enumerate(satir):
            yazi(cr, s, W * 0.04, y + i * boyut * 1.12, boyut, SARI if i == 0 else BEYAZ, kontur=boyut * 0.17, hiza=0)
        cr.set_font_size(H * 0.050)
        rozet(cr, ust, W * 0.04 + (cr.text_extents(ust).x_advance + H * 0.05) / 2, H * 0.10, H * 0.050, KIRMIZI, renk=BEYAZ)
    kucuk = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1280, 720)
    c2 = cairo.Context(kucuk)
    c2.scale(1280 / W, 720 / H)
    c2.set_source_surface(yuz, 0, 0)
    c2.get_source().set_filter(cairo.FILTER_BEST)
    c2.paint()
    kaydet(kucuk, cikti, azami=2_000_000)


def main(klasor, ayar_yolu, kareler):
    A = json.load(open(ayar_yolu, encoding="utf-8"))
    K = os.path.join(klasor, "kapaklar")
    os.makedirs(K, exist_ok=True)
    bol = yayin_oku(A["yayin_md"]) if "yayin_md" in A else {}
    for n, a in A.get("bolum", {}).items():
        n = int(n)
        kare = os.path.join(kareler, f"b{n:02d}_{float(a['t']):05.1f}.png")
        metin = a.get("yazi") or kanca(bol[n]["baslik"])
        for plat, alt in (("youtube", 0.68), ("instagram", 0.635), ("tiktok", 0.62)):
            dikey(kare, os.path.join(K, f"bolum_{n:02d}_{plat}.jpg"), metin, f"{A['dizi']} · {n}/{A['toplam']}",
                  a.get("kirp"), a.get("alt", alt) if plat == "youtube" else alt)
    for p, a in A.get("film", {}).items():
        kare = os.path.join(kareler, f"y{int(a['bolum']):02d}_{float(a['t']):05.1f}.png")
        yatay(kare, os.path.join(K, f"tam_film_parca_{p}_youtube.jpg"), a["satir"], a.get("rozet", f"TAM FİLM · {p}. KISIM"),
              a.get("kirp"), a.get("yer", "alt"))


if __name__ == "__main__":
    main(*sys.argv[1:4])
