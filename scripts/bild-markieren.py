#!/usr/bin/env python3
#
# Markiert Fehlerstellen auf einem Emulator-Bild: rote abgerundete Rahmen mit
# nummeriertem roten Kreis, darüber optional eine Titelzeile.
#
#   python3 scripts/bild-markieren.py <ein.png> <aus.png> "x1,y1,x2,y2" [...] \
#       [--titel "Schritt 8: Bestätigung fehlt"] [--geraet-breite 1080]
#
# Die Rahmen werden in Gerätekoordinaten angegeben, also genau so, wie
# `uiautomator dump` sie als bounds liefert ([x1,y1][x2,y2] → "x1,y1,x2,y2").
# Ist das Bild verkleinert, rechnet das Skript sie über --geraet-breite
# (Standard 1080, Pixel 9) auf die Bildgröße um. Rahmen werden in der
# angegebenen Reihenfolge 1, 2, 3 … nummeriert.

import argparse
import sys

from PIL import Image, ImageDraw, ImageFont

ROT = (220, 20, 20)
SCHRIFT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def rahmen(text):
    try:
        werte = [int(float(v)) for v in text.replace("][", ",").strip("[]").split(",")]
    except ValueError:
        raise argparse.ArgumentTypeError(f"Rahmen „{text}“ ist nicht x1,y1,x2,y2")
    if len(werte) != 4 or werte[2] <= werte[0] or werte[3] <= werte[1]:
        raise argparse.ArgumentTypeError(f"Rahmen „{text}“ ist nicht x1,y1,x2,y2")
    return werte


def main():
    p = argparse.ArgumentParser(description="Fehlerstellen auf einem Bild rot markieren")
    p.add_argument("ein")
    p.add_argument("aus")
    p.add_argument("rahmen", nargs="+", type=rahmen)
    p.add_argument("--titel", default="")
    p.add_argument("--geraet-breite", type=int, default=1080)
    a = p.parse_args()

    bild = Image.open(a.ein).convert("RGB")
    f = bild.width / a.geraet_breite
    linie = max(3, round(bild.width / 180))
    radius = max(12, round(bild.width / 40))
    schrift = ImageFont.truetype(SCHRIFT, radius + radius // 2)

    zeichnen = ImageDraw.Draw(bild)
    for nr, (x1, y1, x2, y2) in enumerate(a.rahmen, start=1):
        x1, y1, x2, y2 = (round(v * f) for v in (x1, y1, x2, y2))
        x1, y1 = max(x1 - linie, 0), max(y1 - linie, 0)
        x2, y2 = min(x2 + linie, bild.width - 1), min(y2 + linie, bild.height - 1)
        zeichnen.rounded_rectangle((x1, y1, x2, y2), radius=radius // 2, outline=ROT, width=linie)
        mx = min(max(x1, radius), bild.width - radius)
        my = min(max(y1, radius), bild.height - radius)
        zeichnen.ellipse((mx - radius, my - radius, mx + radius, my + radius), fill=ROT, outline="white", width=2)
        zeichnen.text((mx, my), str(nr), fill="white", font=schrift, anchor="mm")

    if a.titel:
        groesse = max(16, round(bild.width / 28))
        tschrift = ImageFont.truetype(SCHRIFT, groesse)
        hoehe = groesse * 2
        neu = Image.new("RGB", (bild.width, bild.height + hoehe), ROT)
        neu.paste(bild, (0, hoehe))
        ImageDraw.Draw(neu).text((groesse // 2, hoehe // 2), a.titel, fill="white", font=tschrift, anchor="lm")
        bild = neu

    bild.save(a.aus)
    print("Markiert:", a.aus)


if __name__ == "__main__":
    sys.exit(main())
