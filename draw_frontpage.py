#!/usr/bin/env python3
"""Draw the front page for Saturday 5 December 2026's world news.

A one-page newspaper front page, drawn programmatically with Pillow:
a navy masthead with the date big and prominent, eight news cards (one
per verified story first reported on 5 Dec 2026), a footer ticker of
the day's other stories, and a sources line. Deterministic output:
same input, same bytes, every run. No network, no fonts outside the
system DejaVu set.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (247, 243, 234)
NAVY = (18, 30, 58)
NAVY2 = (30, 47, 82)
GOLD = (201, 162, 39)
GOLD_LT = (232, 203, 110)
INK = (22, 22, 22)
GREY = (84, 84, 84)
CARD = (255, 255, 255)
RULE = (198, 190, 174)
ACCENT = (163, 32, 32)

FD = "/usr/share/fonts/truetype/dejavu"


def F(name, size):
    return ImageFont.truetype(os.path.join(FD, name), size)


SERIF = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans-Bold.ttf"
SANS_R = "DejaVuSans.ttf"


def wrap(d, text, font, width):
    """Greedy word wrap to pixel width; returns a list of lines."""
    out, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if d.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def fit(d, text, name, size, width, max_lines):
    """Largest font size (down to 12) whose wrap fits max_lines."""
    s = size
    while s > 12:
        f = F(name, s)
        if len(wrap(d, text, f, width)) <= max_lines:
            return f, wrap(d, text, f, width)
        s -= 1
    f = F(name, 12)
    return f, wrap(d, text, f, width)[:max_lines]


# ------------------------------------------------------------------ motifs
def motif_plane(d, x, y, s):
    d.polygon([(x + s * 0.08, y + s * 0.55), (x + s * 0.92, y + s * 0.32),
               (x + s * 0.72, y + s * 0.62), (x + s * 0.5, y + s * 0.55)],
              fill=GOLD, outline=NAVY, width=2)
    d.polygon([(x + s * 0.55, y + s * 0.5), (x + s * 0.8, y + s * 0.82),
               (x + s * 0.62, y + s * 0.82)], fill=NAVY)
    for i, t in enumerate((0.15, 0.38, 0.61)):
        lx, ly = x + s * t, y + s * 0.74
        d.polygon([(lx, ly), (lx + s * 0.07, ly + s * 0.06),
                   (lx, ly + s * 0.12), (lx - s * 0.07, ly + s * 0.06)],
                  fill=(255, 255, 255), outline=NAVY, width=1)


def motif_bars(d, x, y, s):
    for i in range(4):
        bx = x + s * (0.12 + i * 0.22)
        d.rectangle([bx, y + s * 0.08, bx + s * 0.1, y + s * 0.92],
                    fill=NAVY)
    d.rectangle([x + s * 0.06, y + s * 0.18, x + s * 0.94, y + s * 0.3],
                fill=GOLD)


def motif_note(d, x, y, s):
    d.ellipse([x + s * 0.18, y + s * 0.62, x + s * 0.42, y + s * 0.86],
              fill=NAVY)
    d.rectangle([x + s * 0.36, y + s * 0.12, x + s * 0.44, y + s * 0.72],
                fill=NAVY)
    d.polygon([(x + s * 0.4, y + s * 0.12), (x + s * 0.82, y + s * 0.3),
               (x + s * 0.82, y + s * 0.44), (x + s * 0.4, y + s * 0.28)],
              fill=GOLD, outline=NAVY, width=2)


def motif_target(d, x, y, s):
    cx, cy = x + s / 2, y + s / 2
    for r, c in ((0.44, NAVY), (0.32, (255, 255, 255)), (0.2, GOLD)):
        d.ellipse([cx - s * r, cy - s * r, cx + s * r, cy + s * r],
                  fill=c, outline=NAVY, width=2)
    d.ellipse([cx - s * 0.07, cy - s * 0.07, cx + s * 0.07, cy + s * 0.07],
              fill=ACCENT)


def motif_scales(d, x, y, s):
    d.line([(x + s * 0.5, y + s * 0.1), (x + s * 0.5, y + s * 0.85)],
           fill=NAVY, width=4)
    d.line([(x + s * 0.14, y + s * 0.22), (x + s * 0.86, y + s * 0.22)],
           fill=NAVY, width=4)
    for cx in (0.2, 0.8):
        d.line([(x + s * cx, y + s * 0.22), (x + s * cx, y + s * 0.42)],
               fill=NAVY, width=3)
        d.polygon([(x + s * (cx - 0.14), y + s * 0.42),
                   (x + s * (cx + 0.14), y + s * 0.42),
                   (x + s * cx, y + s * 0.62)], fill=GOLD,
                  outline=NAVY, width=2)
    d.rectangle([x + s * 0.3, y + s * 0.85, x + s * 0.7, y + s * 0.92],
                fill=NAVY)


def motif_coin(d, x, y, s):
    cx, cy = x + s / 2, y + s / 2
    d.ellipse([cx - s * 0.42, cy - s * 0.42, cx + s * 0.42, cy + s * 0.42],
              fill=GOLD, outline=NAVY, width=3)
    d.ellipse([cx - s * 0.3, cy - s * 0.3, cx + s * 0.3, cy + s * 0.3],
              outline=NAVY, width=2)
    d.text((cx, cy), "B", font=F(SANS, int(s * 0.44)), fill=NAVY,
           anchor="mm")


def motif_chess(d, x, y, s):
    cell = s / 4
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([x + c * cell, y + r * cell,
                             x + (c + 1) * cell, y + (r + 1) * cell],
                            fill=NAVY)
    d.rectangle([x, y, x + s, y + s], outline=NAVY, width=3)
    d.text((x + s * 0.5, y + s * 0.5), "K", font=F(SERIF, int(s * 0.5)),
           fill=GOLD, anchor="mm")


def motif_clock(d, x, y, s):
    cx, cy = x + s / 2, y + s / 2
    d.ellipse([cx - s * 0.42, cy - s * 0.42, cx + s * 0.42, cy + s * 0.42],
              fill=(255, 255, 255), outline=NAVY, width=3)
    for k in range(12):
        a = 2 * math.pi * k / 12
        r1, r2 = s * 0.36, s * 0.42
        d.line([(cx + r1 * math.sin(a), cy - r1 * math.cos(a)),
                (cx + r2 * math.sin(a), cy - r2 * math.cos(a))],
               fill=NAVY, width=3)
    d.line([(cx, cy), (cx, cy - s * 0.26)], fill=NAVY, width=4)
    d.line([(cx, cy), (cx + s * 0.2, cy + s * 0.1)], fill=ACCENT, width=4)


MOTIFS = {"plane": motif_plane, "bars": motif_bars, "note": motif_note,
          "target": motif_target, "scales": motif_scales,
          "coin": motif_coin, "chess": motif_chess, "clock": motif_clock}

# ------------------------------------------------------------- the stories
# Every fact verified live on 5 Dec 2026 from the named source.
CARDS = [
    ("CUBA", "plane",
     "Mystery plane drops leaflets over Havana",
     "Cuba calls it a \u201cflagrant violation\u201d as a jet scrambles; "
     "the pilot livestreamed it. (BBC / AP)"),
    ("USA", "bars",
     "Bolton jailed for six months",
     "Ex-Trump adviser sentenced for sharing classified notes; "
     "$2.25m fine and pension lost. (AP / CNN)"),
    ("USA \u00b7 CULTURE", "note",
     "Trump pardons Billie Holiday",
     "Posthumous pardon for the jazz legend\u2019s 1947 drug conviction, "
     "79 years on. (Reuters / AP)"),
    ("USA", "target",
     "Firing squad today for Fort Hood killer",
     "Supreme Court clears the 1pm execution of Nidal Hasan, "
     "who killed 13 soldiers in 2009. (BBC / AP)"),
    ("HONG KONG", "scales",
     "Life for Abby Choi\u2019s killers",
     "Ex-husband and two in-laws guilty of murder; the judge calls "
     "the killing \u201cslaughter\u201d. (BBC / AP)"),
    ("MARKETS", "coin",
     "Bitcoin sinks below $50,000",
     "First time since 2024, and its worst week since the FTX collapse, "
     "on encryption fears. (WSJ)"),
    ("SPORT", "chess",
     "Sindarov holds chess lead",
     "Game 9 ends in a draw in Geneva; the challenger leads champion "
     "Gukesh 5.5\u20133.5. (Chess.com)"),
    ("MARKETS", "clock",
     "Wall Street goes all-night",
     "Five exchanges to trade 23 hours a day, five days a week, "
     "starting Sunday. (BBC / Reuters)"),
]

TICKER = ("Starlink clears India launch rules  \u00b7  Botswana Star diamond "
          "tours before auction  \u00b7  BBC boss warns UK media in "
          "\u201creal jeopardy\u201d  \u00b7  Swift on why no wedding-dress "
          "photos yet")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    MX = 28  # side margin

    # ---- masthead -------------------------------------------------
    d.rectangle([0, 0, W, 158], fill=NAVY)
    d.rectangle([0, 158, W, 164], fill=GOLD)
    title = "THE WORLD IN ONE PICTURE"
    tf = F(SERIF, 44)
    while d.textlength(title, font=tf) > W - 2 * MX and tf.size > 30:
        tf = F(SERIF, tf.size - 1)
    d.text((W / 2, 46), title, font=tf, fill=(255, 255, 255), anchor="mm")
    d.text((W / 2, 96), "ONE DAY \u00b7 ONE PAGE \u00b7 EVERY STORY THAT MATTERED",
           font=F(SANS, 15), fill=GOLD_LT, anchor="mm")
    date = "SATURDAY 5 DECEMBER 2026"
    df = F(SERIF, 52)
    while d.textlength(date, font=df) > W - 2 * MX and df.size > 30:
        df = F(SERIF, df.size - 1)
    d.text((W / 2, 136), date, font=df, fill=GOLD, anchor="mm")

    # ---- grid of 8 cards ------------------------------------------
    gx, gy = MX, 180
    gw = (W - 2 * MX - 12) // 2
    gh = 168
    gap = 12
    for i, (kicker, motif, head, sub) in enumerate(CARDS):
        cx = gx + (i % 2) * (gw + gap)
        cy = gy + (i // 2) * (gh + 10)
        d.rectangle([cx, cy, cx + gw, cy + gh], fill=CARD, outline=RULE,
                    width=2)
        d.rectangle([cx, cy, cx + gw, cy + 26], fill=NAVY2)
        d.text((cx + 12, cy + 13), kicker, font=F(SANS, 14),
               fill=GOLD_LT, anchor="lm")
        # motif square, left
        ms = 92
        mx0, my0 = cx + 12, cy + 38
        d.rectangle([mx0, my0, mx0 + ms, my0 + ms], fill=PAPER,
                    outline=RULE, width=2)
        MOTIFS[motif](d, mx0 + 6, my0 + 6, ms - 12)
        # headline + subhead, right of motif
        tx = mx0 + ms + 12
        tw = cx + gw - tx - 12
        hf, hlines = fit(d, head, SANS, 21, tw, 2)
        y = cy + 40
        for line in hlines:
            d.text((tx, y), line, font=hf, fill=INK)
            y += hf.size + 3
        sf, slines = fit(d, sub, SANS_R, 14, tw, 3)
        y += 4
        for line in slines:
            d.text((tx, y), line, font=sf, fill=GREY)
            y += sf.size + 4

    # ---- footer: ticker + sources ---------------------------------
    fy = gy + 4 * gh + 3 * 10 + 14  # 180 + 702 + 14 = 896
    d.rectangle([MX, fy, W - MX, fy + 62], fill=NAVY)
    d.text((MX + 12, fy + 31), "ALSO TODAY", font=F(SANS, 16),
           fill=GOLD, anchor="lm")
    tf2, tlines = fit(d, TICKER, SANS_R, 14, W - MX - 150, 2)
    y = fy + 10
    for line in tlines:
        d.text((MX + 138, y), line, font=tf2, fill=(255, 255, 255))
        y += tf2.size + 4
    sy = fy + 72
    d.text((W / 2, sy + 8),
           "Sources: BBC \u00b7 AP \u00b7 Reuters \u00b7 WSJ \u00b7 Chess.com "
           "\u2014 Saturday 5 December 2026",
           font=F(SANS_R, 13), fill=GREY, anchor="ma")
    d.line([(MX, sy + 30), (W - MX, sy + 30)], fill=RULE, width=1)

    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
