#!/usr/bin/env python3
"""Draw the 6 Dec 2026 world-news summary image (1024x1024) from stories.json.

Newspaper layout, written from scratch in this session:
masthead -> 3 leads -> illustrated Hormuz hero + War x Crash big-number panel
-> 12 small panels -> world map with numbered pins + legend -> UTC timeline
-> DATE CHECK + markets + sources footer. Deterministic: no randomness,
no network, no clock. Output is JPEG bytes written to entry.png.
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
BASE = os.path.dirname(os.path.abspath(__file__))
PAPER = (244, 239, 230)
INK = (26, 26, 26)
MUTED = (90, 86, 78)
RULE = (60, 58, 52)
RED = (192, 57, 43)
FLAME = (217, 68, 30)
TEAL = (31, 58, 70)
TEAL_DARK = (18, 34, 42)
TEAL_SEA = (24, 48, 60)
CARD = (255, 255, 255)
GOLD = (178, 106, 0)
GREEN = (30, 125, 50)
BLUE = (21, 101, 192)

BADGE_FILL = {
    "CONFIRMED": GREEN,
    "OFFICIAL": BLUE,
    "CLAIM": GOLD,
    "TODAY": RED,
}


def font(name, size):
    return ImageFont.truetype(os.path.join(BASE, "fonts", name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 40)
F_SUB = font("DejaVuSans.ttf", 15)
F_LEAD_H = font("DejaVuSans-Bold.ttf", 17)
F_LEAD_B = font("DejaVuSans.ttf", 12)
F_PANEL_H = font("DejaVuSans-Bold.ttf", 13)
F_PANEL_B = font("DejaVuSans.ttf", 11)
F_SMALL = font("DejaVuSans.ttf", 9)
F_SMALL_B = font("DejaVuSans-Bold.ttf", 9)
F_TINY = font("DejaVuSans.ttf", 8)
F_BADGE = font("DejaVuSans-Bold.ttf", 8)
F_NUM = font("DejaVuSans-Bold.ttf", 64)
F_NUM_SM = font("DejaVuSans-Bold.ttf", 15)
F_MAP_N = font("DejaVuSans-Bold.ttf", 8)
F_LEGEND = font("DejaVuSans.ttf", 9)
F_LEGEND_B = font("DejaVuSans-Bold.ttf", 10)
F_TL_T = font("DejaVuSans-Bold.ttf", 10)
F_TL_B = font("DejaVuSans.ttf", 9)


def wrap(draw, text, fnt, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def badge(draw, x, y, label):
    w = draw.textlength(label, font=F_BADGE) + 10
    h = 14
    draw.rounded_rectangle([x, y, x + w, y + h], radius=7,
                           fill=BADGE_FILL.get(label, RED))
    draw.text((x + 5, y + 2), label, font=F_BADGE, fill=(255, 255, 255))
    return w


def badge_right(draw, right, y, label):
    w = draw.textlength(label, font=F_BADGE) + 10
    return badge(draw, right - w, y, label)


def card(draw, x, y, w, h, outline=RULE):
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=outline, width=1)


def rule(draw, x, y, w, weight=2):
    draw.rectangle([x, y, x + w, y + weight], fill=RULE)


def main():
    with open(os.path.join(BASE, "stories.json"), encoding="utf-8") as fh:
        s = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 16
    cw = W - 2 * mx  # 992

    # ---------- MASTHEAD ----------
    rule(d, mx, 10, cw, 3)
    d.text((mx, 16), s["title"], font=F_TITLE, fill=INK)
    tw = d.textlength(s["title"], font=F_TITLE)
    d.text((mx, 60), s["subtitle"], font=F_SUB, fill=MUTED)
    d.text((mx + tw + 14, 22), "THE WORLD\nIN ONE DAY", font=F_SMALL_B,
           fill=RED, align="left")
    rule(d, mx, 78, cw, 2)

    # ---------- 3 LEADS ----------
    ly, lh = 86, 108
    colw = (cw - 16) // 3
    for i, lead in enumerate(s["leads"]):
        x = mx + i * (colw + 8)
        card(d, x, ly, colw, lh)
        d.rectangle([x, ly, x + colw, ly + 4], fill=RED)
        d.text((x + 8, ly + 10), lead["region"], font=F_SMALL_B, fill=RED)
        badge_right(d, x + colw - 8, ly + 9, lead["badge"])
        lines = wrap(d, lead["headline"], F_LEAD_H, colw - 16)
        assert len(lines) <= 2, "lead headline too long: " + lead["headline"]
        yy = ly + 28
        for ln in lines[:2]:
            d.text((x + 8, yy), ln, font=F_LEAD_H, fill=INK)
            yy += 19
        blines = wrap(d, lead["body"], F_LEAD_B, colw - 16)
        assert len(blines) <= 2, "lead body too long: " + lead["body"]
        for ln in blines[:2]:
            d.text((x + 8, yy), ln, font=F_LEAD_B, fill=(40, 40, 40))
            yy += 15
        d.text((x + 8, ly + lh - 13), "Source: " + lead["source"],
               font=F_TINY, fill=MUTED)

    # ---------- HERO (drawn Hormuz night scene) ----------
    hx, hy, hw, hh = mx, 198, 640, 254
    # sky gradient bands
    for i in range(96):
        t = i / 95.0
        c = tuple(int(TEAL_DARK[k] + (TEAL[k] - TEAL_DARK[k]) * t)
                  for k in range(3))
        d.line([(hx, hy + i), (hx + hw, hy + i)], fill=c)
    # moon (top-left, clear of tanker smoke)
    d.ellipse([hx + 28, hy + 14, hx + 64, hy + 50], fill=(238, 232, 210),
              outline=(180, 175, 160))
    # sea
    d.rectangle([hx, hy + 96, hx + hw, hy + hh], fill=TEAL_SEA)
    for wy in range(hy + 110, hy + hh - 8, 14):
        for wx in range(hx + 12, hx + hw - 40, 46):
            d.line([(wx, wy), (wx + 26, wy)], fill=(52, 96, 112), width=2)
    # cliffs left + right (strait narrows)
    d.polygon([(hx, hy + 60), (hx + 52, hy + 120), (hx + 30, hy + 250),
               (hx, hy + 254)], fill=(12, 24, 30))
    d.polygon([(hx + hw, hy + 48), (hx + hw - 58, hy + 118),
               (hx + hw - 34, hy + 250), (hx + hw, hy + 254)],
              fill=(12, 24, 30))
    # 5 burning tankers on a diagonal, sitting IN the sea
    tankers = [
        (hx + 64, hy + 150, 120), (hx + 196, hy + 132, 110),
        (hx + 320, hy + 116, 118), (hx + 440, hy + 100, 104),
        (hx + 540, hy + 88, 88),
    ]
    for (tx, ty, tl) in tankers:
        d.rectangle([tx, ty, tx + tl, ty + 22], fill=(10, 18, 24))
        d.rectangle([tx + tl - 28, ty - 14, tx + tl - 8, ty],
                    fill=(10, 18, 24))
        # waterline: hull sits IN the water, not floating
        d.line([(tx, ty + 22), (tx + tl, ty + 22)],
               fill=(180, 200, 205), width=2)
        # flames
        fx = tx + 10
        fw = tl - 20
        d.polygon([(fx, ty), (fx + fw * 0.15, ty - 30),
                   (fx + fw * 0.30, ty - 10), (fx + fw * 0.45, ty - 36),
                   (fx + fw * 0.60, ty - 12), (fx + fw * 0.75, ty - 28),
                   (fx + fw * 0.90, ty - 6), (fx + fw, ty)],
                  fill=FLAME)
        d.polygon([(fx + fw * 0.2, ty), (fx + fw * 0.35, ty - 18),
                   (fx + fw * 0.5, ty - 5), (fx + fw * 0.65, ty - 20),
                   (fx + fw * 0.8, ty)], fill=(255, 176, 32))
        # smoke: stacked puffs, rising left
        d.ellipse([fx + 2, ty - 56, fx + 30, ty - 32], fill=(110, 110, 106))
        d.ellipse([fx + 16, ty - 70, fx + 46, ty - 44], fill=(88, 88, 84))
        d.ellipse([fx + 30, ty - 82, fx + 56, ty - 58], fill=(70, 70, 66))
        # reflection, attached under the hull
        d.line([(tx + 6, ty + 26), (tx + tl - 6, ty + 26)],
               fill=(217, 68, 30), width=3)
        d.line([(tx + 18, ty + 33), (tx + tl - 18, ty + 33)],
               fill=(160, 60, 30), width=2)
    # seized drone boat (foreground) + patrol boat + tow line
    d.polygon([(hx + 440, hy + 200), (hx + 520, hy + 200),
               (hx + 508, hy + 216), (hx + 452, hy + 216)],
              fill=(150, 158, 160))
    d.ellipse([hx + 474, hy + 191, hx + 484, hy + 201], fill=(0, 229, 255))
    d.polygon([(hx + 540, hy + 194), (hx + 612, hy + 194),
               (hx + 600, hy + 212), (hx + 552, hy + 212)],
              fill=(20, 30, 36))
    d.line([(hx + 520, hy + 204), (hx + 540, hy + 202)],
           fill=(238, 232, 210), width=2)
    # F-16 silhouette in the sky (bigger, pale grey so it reads)
    fx0, fy0 = hx + 108, hy + 30
    d.polygon([(fx0, fy0), (fx0 + 44, fy0 + 5), (fx0 + 10, fy0 + 10),
               (fx0 + 4, fy0 + 5)], fill=(150, 160, 165))
    d.polygon([(fx0 + 12, fy0 + 2), (fx0 + 20, fy0 - 8), (fx0 + 24, fy0 + 2)],
              fill=(150, 160, 165))
    # hero frame + caption bar
    d.rectangle([hx, hy, hx + hw, hy + hh], outline=RULE, width=2)
    d.rectangle([hx, hy + hh - 34, hx + hw, hy + hh], fill=(10, 16, 20))
    d.text((hx + 10, hy + hh - 27),
           "HORMUZ ON FIRE — 5 TANKERS ABLAZE, US DRONE BOAT SEIZED",
           font=F_SMALL_B, fill=(255, 255, 255))
    d.text((hx + 10, hy + hh - 13), "IRGC claims the fires  •  Washington probes the F-16 loss",
           font=F_TINY, fill=(200, 200, 190))

    # ---------- RIGHT COLUMN: WAR x CRASH big number + strait watch ----------
    rx, rw = 664, 344
    # BTC big-number panel
    by, bh = 198, 132
    card(d, rx, by, rw, bh)
    d.rectangle([rx, by, rx + rw, by + 4], fill=RED)
    bn = s["big_number"]
    d.text((rx + 10, by + 10), bn["label"], font=F_SMALL_B, fill=RED)
    d.text((rx + 10, by + 26), bn["value"], font=F_NUM, fill=INK)
    d.text((rx + 196, by + 52), "BTC  $43.7K", font=F_NUM_SM, fill=INK)
    dlines = wrap(d, bn["detail"], F_TINY, rw - 20)
    assert len(dlines) <= 2, "big-number detail too long"
    yy = by + 96
    for ln in dlines[:2]:
        d.text((rx + 10, yy), ln, font=F_TINY, fill=MUTED)
        yy += 11
    # War x Crash chips (agy differentiator) — 2x2 grid
    cy = by + bh + 8
    ch = 254 - bh - 8
    card(d, rx, cy, rw, ch)
    d.text((rx + 10, cy + 8), "WAR × CRASH — THE DAY IN 4 NUMBERS",
           font=F_SMALL_B, fill=INK)
    chips = [("5", "TANKERS BURNING"), ("300%", "TARIFF THREAT"),
             ("65 YRS", "FIRST FIRING SQUAD"), ("1.5M", "ACCOUNTS BANNED")]
    cellw = (rw - 20 - 8) // 2
    for i, (val, lab) in enumerate(chips):
        r2, c2 = divmod(i, 2)
        cx = rx + 10 + c2 * (cellw + 8)
        cyy = cy + 26 + r2 * 40
        d.rectangle([cx, cyy, cx + cellw, cyy + 20], fill=(26, 26, 26))
        d.text((cx + 6, cyy + 3), val, font=F_SMALL_B, fill=(255, 176, 32))
        d.text((cx + 6, cyy + 23), lab, font=F_SMALL, fill=INK)
    d.text((rx + 10, cy + ch - 14), "Two straits, one day: Hormuz burns, Farasan hit.",
           font=F_TINY, fill=MUTED)

    # ---------- 12 SMALL PANELS ----------
    py, ph = 460, 62
    pcolw = (cw - 16) // 3
    for i, p in enumerate(s["panels"]):
        r, c = divmod(i, 3)
        x = mx + c * (pcolw + 8)
        y = py + r * (ph + 8)
        card(d, x, y, pcolw, ph)
        d.text((x + 8, y + 6), p["region"], font=F_SMALL_B, fill=RED)
        badge_right(d, x + pcolw - 8, y + 5, p["badge"])
        hlines = wrap(d, p["headline"], F_PANEL_H, pcolw - 16)
        assert len(hlines) <= 1, "panel headline too long: " + p["headline"]
        yy = y + 22
        for ln in hlines[:1]:
            d.text((x + 8, yy), ln, font=F_PANEL_H, fill=INK)
            yy += 15
        blines = wrap(d, p["body"], F_PANEL_B, pcolw - 16)
        assert len(blines) <= 2, "panel body too long: " + p["body"]
        for ln in blines[:2]:
            d.text((x + 8, yy), ln, font=F_PANEL_B, fill=(40, 40, 40))
            yy += 13

    # ---------- MAP + LEGEND ----------
    my, mh = 740, 168
    mapx, mapw = mx, 560
    card(d, mapx, my, mapw, mh)
    d.text((mapx + 8, my + 6), "20 FLASHPOINTS — WORLD MAP", font=F_SMALL_B,
           fill=INK)
    mx0, my0, mw, mh2 = mapx + 8, my + 24, mapw - 16, mh - 32
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh2], fill=(214, 228, 232))
    continents = [
        [(0.03, 0.18), (0.10, 0.10), (0.20, 0.08), (0.27, 0.16),
         (0.24, 0.28), (0.16, 0.34), (0.08, 0.32), (0.03, 0.26)],
        [(0.24, 0.48), (0.30, 0.44), (0.34, 0.50), (0.31, 0.66),
         (0.27, 0.72), (0.24, 0.60)],
        [(0.47, 0.12), (0.52, 0.08), (0.56, 0.12), (0.55, 0.20),
         (0.50, 0.22), (0.47, 0.18)],
        [(0.47, 0.34), (0.54, 0.32), (0.58, 0.40), (0.56, 0.56),
         (0.52, 0.62), (0.49, 0.52), (0.46, 0.42)],
        [(0.58, 0.10), (0.72, 0.06), (0.88, 0.10), (0.95, 0.18),
         (0.90, 0.30), (0.80, 0.34), (0.70, 0.30), (0.60, 0.24),
         (0.57, 0.16)],
        [(0.82, 0.62), (0.90, 0.60), (0.94, 0.66), (0.90, 0.72),
         (0.84, 0.70)],
    ]
    for poly in continents:
        pts = [(mx0 + fx * mw, my0 + fy * mh2) for fx, fy in poly]
        d.polygon(pts, fill=(196, 196, 178), outline=(120, 118, 108))
    for b in s["map_briefs"]:
        px, py2 = mx0 + b["x"] * mw, my0 + b["y"] * mh2
        d.ellipse([px - 7, py2 - 7, px + 7, py2 + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        t = str(b["n"])
        tw2 = d.textlength(t, font=F_MAP_N)
        d.text((px - tw2 / 2, py2 - 5), t, font=F_MAP_N,
               fill=(255, 255, 255))
    # legend, 2 columns x 10
    lx, lw = 584, 424
    card(d, lx, my, lw, mh)
    d.text((lx + 8, my + 6), "MAP KEY", font=F_SMALL_B, fill=INK)
    lcolw = (lw - 16) // 2
    for i, b in enumerate(s["map_briefs"]):
        c = i // 10
        r = i % 10
        x = lx + 8 + c * lcolw
        y = my + 24 + r * 14
        d.ellipse([x, y + 1, x + 9, y + 10], fill=RED)
        t = str(b["n"])
        tw3 = d.textlength(t, font=F_MAP_N)
        d.text((x + 4.5 - tw3 / 2, y + 1), t, font=F_MAP_N,
               fill=(255, 255, 255))
        lines = wrap(d, b["region"] + " — " + b["text"], F_LEGEND,
                     lcolw - 16)
        assert len(lines) <= 1, "legend too long: " + b["text"]
        d.text((x + 13, y), lines[0], font=F_LEGEND, fill=INK)

    # ---------- UTC TIMELINE ----------
    ty = 916
    rule(d, mx, ty, cw, 2)
    d.text((mx, ty + 5), "24H UTC TIMELINE", font=F_SMALL_B, fill=INK)
    tl = s["timeline"]
    step = cw / len(tl)
    for i, t in enumerate(tl):
        cx = mx + step * i + step / 2
        d.ellipse([cx - 4, ty + 21, cx + 4, ty + 29], fill=RED)
        if i:
            d.line([(mx + step * (i - 1) + step / 2, ty + 25),
                    (cx, ty + 25)], fill=RED, width=2)
        tt = t["utc"]
        tw4 = d.textlength(tt, font=F_TL_T)
        d.text((cx - tw4 / 2, ty + 31), tt, font=F_TL_T, fill=INK)
        lab = t["text"][:24]
        tw5 = d.textlength(lab, font=F_TINY)
        d.text((cx - tw5 / 2, ty + 43), lab, font=F_TINY, fill=MUTED)

    # ---------- FOOTER: DATE CHECK + MARKETS + SOURCES ----------
    fy = 974
    rule(d, mx, fy, cw, 2)
    dc = s["date_check"]
    d.text((mx, fy + 6), "DATE CHECK — ", font=F_SMALL_B, fill=RED)
    dc_text = ("6 discarded (3 Dec or earlier): Kyiv mall attack; "
               "Epstein Act II; Huang hearing; Gaza tent flooding; "
               "Apple $502M ruling; Kim-Xi plan.")
    dcl = wrap(d, dc_text, F_SMALL, cw - 110)
    assert len(dcl) <= 1, "date-check line too long"
    yy = fy + 6
    for ln in dcl[:1]:
        d.text((mx + 108, yy), ln, font=F_SMALL, fill=INK)
        yy += 12
    d.text((mx, fy + 20), "MARKETS: " + s["markets"], font=F_SMALL_B,
           fill=INK)
    d.text((mx, fy + 34), s["sources_note"], font=F_TINY, fill=MUTED)

    out = os.path.join(BASE, "entry.png")
    img.save(out, "JPEG", quality=88, optimize=True)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
