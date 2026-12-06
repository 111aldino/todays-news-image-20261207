#!/usr/bin/env python3
"""Today's News in One Image - Monday 7 December 2026.

Draws a newspaper front page (1024x1024 PNG) with PIL only.
All news text is embedded below (researched 6-7 Dec 2026, sources named
on the page). No network at runtime. Output is deterministic:
no timestamps, no randomness.
"""
import os
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
BG = (247, 243, 232)
INK = (18, 18, 18)
GRAY = (70, 66, 60)
RULE = (18, 18, 18)
ACCENT = (150, 30, 25)
NAVY = (25, 45, 85)
SEA = (35, 90, 130)
SAND = (214, 196, 160)

SERIF_BOLD_PATHS = [
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
]
SERIF_PATHS = [
    "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
]
SANS_BOLD_PATHS = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
SANS_PATHS = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
SANS_ITALIC_PATHS = [
    "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
]


def load_font(paths, size):
    for p in paths:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def text_w(draw, s, font):
    return draw.textlength(s, font=font)


def wrap(draw, s, font, max_w):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(draw, trial, font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, font, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


# ---------------- illustrations (simple vector scenes) ----------------

def illo_hormuz(d, x, y, w, h):
    # sky + sea
    d.rectangle([x, y, x + w, y + h], fill=(250, 238, 210), outline=INK, width=2)
    sea_y = y + int(h * 0.62)
    d.rectangle([x + 2, sea_y, x + w - 2, y + h - 2], fill=SEA)
    # sun
    d.ellipse([x + w - 62, y + 14, x + w - 22, y + 54], fill=(235, 160, 40), outline=INK, width=2)
    # jet silhouette (top left): fuselage + wing + tail
    jx, jy = x + 16, y + 30
    d.polygon([(jx, jy + 6), (jx + 44, jy + 2), (jx + 66, jy + 8), (jx + 44, jy + 13),
               (jx + 18, jy + 14)], fill=INK)
    d.polygon([(jx + 30, jy + 12), (jx + 44, jy + 12), (jx + 34, jy + 24)], fill=INK)
    d.polygon([(jx + 2, jy + 6), (jx + 14, jy + 6), (jx + 8, jy - 6)], fill=INK)
    # tanker hull
    tx, ty = x + 30, sea_y + 6
    d.polygon([(tx, ty), (tx + 190, ty), (tx + 168, ty + 34), (tx + 22, ty + 34)], fill=(60, 60, 66), outline=INK)
    d.rectangle([tx + 16, ty - 16, tx + 60, ty], fill=(120, 40, 30), outline=INK)
    d.rectangle([tx + 70, ty - 22, tx + 120, ty], fill=(90, 90, 96), outline=INK)
    d.rectangle([tx + 130, ty - 16, tx + 165, ty], fill=(120, 40, 30), outline=INK)
    # flames + smoke
    fx = tx + 92
    d.polygon([(fx, ty - 22), (fx + 12, ty - 52), (fx + 24, ty - 22)], fill=(230, 90, 20))
    d.polygon([(fx + 6, ty - 22), (fx + 12, ty - 40), (fx + 18, ty - 22)], fill=(250, 190, 40))
    for i, r in enumerate((7, 10, 13)):
        cx = fx + 16 + i * 12
        cy = ty - 60 - i * 13
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(130, 128, 124))
    # waves (kept clear of the caption at bottom-left)
    for i in range(4):
        wx = x + 150 + i * 44
        wy = sea_y + 52
        d.arc([wx, wy, wx + 30, wy + 12], start=0, end=180, fill=(210, 232, 245), width=3)
    d.text((x + 8, y + h - 23), "Strait of Hormuz", font=load_font(SANS_BOLD_PATHS, 14), fill=(255, 255, 255))


def illo_ukraine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 238, 246), outline=INK, width=2)
    # skyline
    base = y + h - 14
    for i, bh in enumerate((38, 56, 44, 62, 40)):
        bx = x + 10 + i * 26
        d.rectangle([bx, base - bh, bx + 20, base], fill=(70, 85, 110), outline=INK)
    # shield dome
    d.arc([x + 8, y + 10, x + w - 8, base + 30], start=180, end=360, fill=NAVY, width=4)
    # incoming arcs stopped at dome
    d.line([(x + w - 16, y + 12), (x + w - 44, y + 34)], fill=ACCENT, width=3)
    d.line([(x + w - 30, y + 8), (x + w - 52, y + 30)], fill=ACCENT, width=3)
    # star burst
    cx, cy = x + w - 48, y + 38
    for dx, dy in ((-10, 0), (10, 0), (0, -10), (0, 10), (-7, -7), (7, 7), (-7, 7), (7, -7)):
        d.line([(cx, cy), (cx + dx, cy + dy)], fill=(230, 140, 20), width=3)


def illo_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(248, 236, 214), outline=INK, width=2)
    d.ellipse([x + 12, y + 10, x + 44, y + 42], fill=(235, 160, 40), outline=INK, width=2)
    base = y + h - 12
    # buildings, one damaged
    d.rectangle([x + 14, base - 52, x + 40, base], fill=(150, 130, 105), outline=INK)
    d.polygon([(x + 48, base), (x + 48, base - 40), (x + 62, base - 28), (x + 74, base - 44), (x + 74, base)],
              fill=(120, 105, 85), outline=INK)
    d.rectangle([x + 82, base - 58, x + 108, base], fill=(150, 130, 105), outline=INK)
    for bx, by in ((20, base - 42), (28, base - 28), (88, base - 48), (96, base - 34)):
        d.rectangle([x + bx, by, x + bx + 6, by + 8], fill=(250, 240, 200), outline=INK)


def illo_mh370(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(220, 236, 246), outline=INK, width=2)
    sea_y = y + int(h * 0.58)
    d.rectangle([x + 2, sea_y, x + w - 2, y + h - 2], fill=SEA)
    # plane silhouette: fuselage + wing + tail
    px, py = x + 22, y + 20
    d.polygon([(px, py + 5), (px + 40, py + 1), (px + 62, py + 7), (px + 40, py + 12),
               (px + 16, py + 13)], fill=INK)
    d.polygon([(px + 27, py + 11), (px + 40, py + 11), (px + 31, py + 22)], fill=INK)
    d.polygon([(px + 2, py + 5), (px + 13, py + 5), (px + 7, py - 5)], fill=INK)
    # sonar rings (right side, clear of the caption)
    cx, cy = x + w - 30, sea_y + 22
    for r in (7, 13, 19):
        d.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], outline=(210, 232, 245), width=2)
    d.text((x + 7, y + h - 21), "Ocean search", font=load_font(SANS_BOLD_PATHS, 13), fill=(255, 255, 255))


def illo_rbi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 244, 238), outline=INK, width=2)
    # bank columns
    base = y + h - 16
    d.polygon([(x + 14, y + 30), (x + w // 2, y + 12), (x + w - 14, y + 30)], fill=NAVY, outline=INK)
    for i in range(4):
        cx = x + 24 + i * 26
        d.rectangle([cx, y + 34, cx + 10, base - 8], fill=(200, 205, 210), outline=INK)
    d.rectangle([x + 14, base - 8, x + w - 14, base], fill=NAVY, outline=INK)
    # rising arrow (kept inside the columns, clear of the roof)
    d.line([(x + 20, base - 16), (x + w - 36, y + 46)], fill=ACCENT, width=4)
    d.polygon([(x + w - 36, y + 46), (x + w - 49, y + 48), (x + w - 38, y + 59)], fill=ACCENT)
    d.text((x + 8, y + 4), "6%", font=load_font(SERIF_BOLD_PATHS, 20), fill=ACCENT)


def illo_elnino(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(252, 240, 214), outline=INK, width=2)
    sea_y = y + int(h * 0.55)
    d.rectangle([x + 2, sea_y, x + w - 2, y + h - 2], fill=(200, 70, 40))
    d.rectangle([x + 2, sea_y, x + w - 2, sea_y + 10], fill=(235, 120, 60))
    # sun
    d.ellipse([x + 18, y + 12, x + 62, y + 56], fill=(235, 140, 30), outline=INK, width=2)
    # thermometer
    tx = x + w - 46
    d.rounded_rectangle([tx, y + 14, tx + 16, y + h - 30], radius=8, fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([tx + 4, y + 34, tx + 12, y + h - 34], fill=(200, 40, 30))
    d.ellipse([tx - 3, y + h - 40, tx + 19, y + h - 18], fill=(200, 40, 30), outline=INK, width=2)
    d.text((x + 10, y + h - 24), "Pacific +3.6 C", font=load_font(SANS_BOLD_PATHS, 14), fill=(255, 255, 255))


# ---------------- page ----------------

def main():
    out = os.environ.get("ENTRY_OUTPUT") or (sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png")
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    f_mast = load_font(SERIF_BOLD_PATHS, 56)
    f_dateline = load_font(SANS_BOLD_PATHS, 16)
    f_kicker = load_font(SANS_BOLD_PATHS, 14)
    f_lead_head = load_font(SERIF_BOLD_PATHS, 38)
    f_lead_body = load_font(SANS_PATHS, 17)
    f_head = load_font(SERIF_BOLD_PATHS, 23)
    f_body = load_font(SANS_PATHS, 16)
    f_source = load_font(SANS_ITALIC_PATHS, 14)
    f_ticker = load_font(SANS_BOLD_PATHS, 14)

    x0, x1 = MARGIN, W - MARGIN
    y = 22
    # masthead
    d.line([(x0, y), (x1, y)], fill=RULE, width=3)
    y += 8
    title = "THE DAILY WORLD"
    tw = text_w(d, title, f_mast)
    d.text(((W - tw) / 2, y), title, font=f_mast, fill=INK)
    y += 66
    d.line([(x0, y), (x1, y)], fill=RULE, width=1)
    y += 6
    d.text((x0, y), "Monday, 7 December 2026", font=f_dateline, fill=INK)
    right = "WORLD EDITION  •  ONE PAGE, ONE DAY"
    d.text((x1 - text_w(d, right, f_dateline), y), right, font=f_dateline, fill=GRAY)
    y += 26
    d.line([(x0, y), (x1, y)], fill=RULE, width=3)
    y += 14

    # ---- lead story ----
    lead_top = y
    illo_w, illo_h = 330, 196
    illo_x = x1 - illo_w
    text_w_lead = illo_x - x0 - 18
    d.text((x0, y), "LEAD STORY  —  STRAIT OF HORMUZ", font=f_kicker, fill=ACCENT)
    y += 22
    for ln in wrap(d, "U.S. Jet Down, Tankers Hit in Hormuz", f_lead_head, text_w_lead):
        d.text((x0, y), ln, font=f_lead_head, fill=INK)
        y += 44
    y += 2
    lead_body = ("A U.S. F-16 crashed near the Strait of Hormuz on Friday; its pilot ejected "
                 "off Oman and was rescued by an unmanned drone boat. Washington is "
                 "investigating whether friendly fire brought the jet down. At least four "
                 "tankers were hit off the UAE coast since Friday, two catching fire, as "
                 "Iran claimed five vessels exploded in the strait.")
    y = draw_lines(d, x0, y, wrap(d, lead_body, f_lead_body, text_w_lead), f_lead_body, INK, 22)
    y += 4
    d.text((x0, y), "Sources: ABC News; UK Maritime Trade Operations — 6 Dec 2026",
           font=f_source, fill=GRAY)
    illo_hormuz(d, illo_x, lead_top + 4, illo_w, illo_h)
    y = max(y + 24, lead_top + illo_h + 14)
    d.line([(x0, y), (x1, y)], fill=RULE, width=2)
    y += 14

    # ---- small stories grid 2x2 ----
    stories = [
        ("EUROPE — UKRAINE WAR", "Zelenskiy Urges U.S. to Change Tactics",
         "President Zelenskiy said Russia has failed to advance and is now targeting "
         "civilian infrastructure, demanding stronger sanctions and more air-defence supplies.",
         "Source: Reuters — 6 Dec 2026", illo_ukraine),
        ("MIDDLE EAST — GAZA", "Israel Kills Hamas Military Chief",
         "An overnight strike on Gaza City killed Nafez Sbeih, head of Hamas's armed wing, "
         "and three commanders. Gaza's Health Ministry said six people died, including two children.",
         "Source: Reuters — 6 Dec 2026", illo_gaza),
        ("ASIA — MALAYSIA", "MH370 Search Resumes After 12 Years",
         "The search for Malaysia Airlines flight MH370, missing for over 12 years, resumed "
         "on Sunday. Families said they will be told of any significant findings.",
         "Source: Reuters — 6 Dec 2026", illo_mh370),
        ("ECONOMY — INDIA", "India Raises Key Rate to 6%",
         "The Reserve Bank of India raised its repo rate by 50 basis points to 6% as "
         "inflation hit 6.09% in October, above its tolerance ceiling.",
         "Source: Reserve Bank of India — 5 Dec 2026", illo_rbi),
    ]
    col_w = (x1 - x0 - 20) // 2
    card_h = 196
    for i, (kicker, head, body, source, illo) in enumerate(stories):
        cx = x0 + (i % 2) * (col_w + 20)
        cy = y + (i // 2) * (card_h + 14)
        iw, ih = 128, 92
        d.text((cx, cy), kicker, font=f_kicker, fill=ACCENT)
        hy = cy + 20
        for ln in wrap(d, head, f_head, col_w):
            d.text((cx, hy), ln, font=f_head, fill=INK)
            hy += 27
        illo(d, cx + col_w - iw, hy + 2, iw, ih)
        by = hy + 2
        by = draw_lines(d, cx, by, wrap(d, body, f_body, col_w - iw - 12), f_body, INK, 20)
        # source under illustration/body block
        sy = max(by + 4, hy + 2 + ih + 6)
        d.text((cx, sy), source, font=f_source, fill=GRAY)
        if i % 2 == 0:
            d.line([(cx + col_w + 10, cy), (cx + col_w + 10, cy + card_h)], fill=(190, 182, 165), width=1)
    y = y + 2 * (card_h + 14)
    d.line([(x0, y), (x1, y)], fill=RULE, width=2)
    y += 12

    # ---- wide science story ----
    iw, ih = 250, 118
    d.text((x0, y), "SCIENCE — CLIMATE", font=f_kicker, fill=ACCENT)
    y += 20
    for ln in wrap(d, "Strongest El Nino Since 1950, UN Warns", f_head, x1 - x0 - iw - 16):
        d.text((x0, y), ln, font=f_head, fill=INK)
        y += 27
    illo_elnino(d, x1 - iw, y - 27, iw, ih)
    body = ("The WMO says Pacific seas will average 3.6 degrees C above normal from December "
            "to February, with a near-100% chance the event lasts through March 2027. UN "
            "agencies warn 49 million more people could face acute food insecurity by late 2027.")
    y = draw_lines(d, x0, y, wrap(d, body, f_body, x1 - x0 - iw - 16), f_body, INK, 20)
    y += 4
    d.text((x0, y), "Source: WMO via AFP — 3 Dec 2026", font=f_source, fill=GRAY)
    y += 28
    d.line([(x0, y), (x1, y)], fill=RULE, width=2)
    y += 10
    ticker = ("WEEK AHEAD: U.S. Federal Reserve meets 8-9 Dec  •  U.S. funding deadline 11 Dec  •  "
              "SPORT: Klaebo wins record 115th World Cup race (Reuters)")
    for ln in wrap(d, ticker, f_ticker, x1 - x0):
        d.text((x0, y), ln, font=f_ticker, fill=NAVY)
        y += 18
    d.text((x0, H - 26), "THE DAILY WORLD — Monday, 7 December 2026. All stories dated 3-6 Dec 2026; sources named on page.",
           font=f_source, fill=GRAY)

    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    img.save(out, format="PNG", optimize=False)
    print(f"wrote {out} {img.size[0]}x{img.size[1]}")


if __name__ == "__main__":
    main()
