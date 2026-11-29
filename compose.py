#!/usr/bin/env python3
"""Compose the 29 November 2026 world-news front page (1024x1024 PNG).

Reads the generated vignette photos from ./assets, lays out a newspaper
front page with PIL, and writes ./entry.png. All text is drawn by this
script, so no generated image carries text of its own.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (178, 34, 34)
GREY = (90, 86, 78)
RULE = (60, 58, 52)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap into lines that fit max_w pixels."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def paste_cover(page, path, box):
    """Paste image cropped to cover box (x, y, w, h) exactly."""
    x, y, w, h = box
    im = Image.open(path).convert("RGB")
    iw, ih = im.size
    scale = max(w / iw, h / ih)
    im = im.resize((round(iw * scale), round(ih * scale)), Image.LANCZOS)
    left = (im.width - w) // 2
    top = (im.height - h) // 2
    page.paste(im.crop((left, top, left + w, top + h)), (x, y))
    draw = ImageDraw.Draw(page)
    draw.rectangle([x, y, x + w - 1, y + h - 1], outline=INK, width=2)


def main():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)

    # ---- Masthead ----
    d.text((512, 18), "THE WORLD TODAY", font=font(SERIF, 66),
           fill=INK, anchor="ma")
    d.rectangle([28, 96, 996, 100], fill=INK)
    d.text((512, 106), "SUNDAY, 29 NOVEMBER 2026",
           font=font(SANS, 34), fill=RED, anchor="ma")
    d.rectangle([28, 152, 996, 156], fill=INK)

    # ---- Hero: Spain (left, large) ----
    paste_cover(page, os.path.join(ASSETS,
              "media-generation-spain-vote-hero-0-c3fdb389-c379-4961-a240-8d37f90c15ac.webp"),
              (28, 172, 620, 330))
    d.text((28, 512), "SPAIN DECIDES", font=font(SERIF, 44), fill=INK)
    d.text((28, 562),
           "Snap election: 38.6m vote for 350 seats.",
           font=font(SANS, 22), fill=INK)
    d.text((28, 590),
           "Polls put the conservative PP ahead;",
           font=font(SANS, 22), fill=INK)
    d.text((28, 618),
           "far-right Vox may hold the balance.",
           font=font(SANS, 22), fill=INK)

    # ---- Right column: Taiwan ----
    paste_cover(page, os.path.join(ASSETS,
              "media-generation-taiwan-vote-0-61fcd224-ea46-486c-9f04-47b0d03b7f72.webp"),
              (668, 172, 328, 210))
    d.text((668, 392), "TAIWAN VOTES", font=font(SERIF, 30), fill=INK)
    d.text((668, 428), "FOR NUCLEAR", font=font(SERIF, 30), fill=INK)
    d.text((668, 464), "RETURN", font=font(SERIF, 30), fill=INK)
    y = draw_lines(d, wrap(d, "KMT wins 11 of 22 local posts; "
                              "voters back nuclear power, 62% yes.",
                           font(SANS_REG, 20), 328),
                   668, 506, font(SANS_REG, 20), INK, 26)
    y += 6
    y = draw_lines(d, ["DPP takes Taichung in its best",
                       "local showing since 2014."],
                   668, y, font(SANS_REG, 20), GREY, 26)

    # ---- Divider ----
    d.rectangle([28, 668, 996, 671], fill=RULE)

    # ---- Myanmar text strip (no photo available) ----
    d.text((28, 686), "MYANMAR", font=font(SANS, 24), fill=RED)
    d.text((28, 716), "AIRSTRIKES KILL DOZENS IN THREE DAYS",
           font=font(SERIF, 30), fill=INK)
    d.text((28, 756),
           "About 60 reported killed in three days of strikes, witnesses say;",
           font=font(SANS_REG, 20), fill=INK)
    d.text((28, 782),
           "21 dead at a wedding in Moe Bye, including five children.",
           font=font(SANS_REG, 20), fill=INK)

    d.rectangle([28, 818, 996, 821], fill=RULE)

    # ---- Bottom row: three vignettes ----
    cols = [
        ("media-generation-afghanistan-school-0-74aaa81e-340b-4729-968c-225bf973efcf.webp",
         "AFGHANISTAN",
         "Blast at a school kills 10,",
         "wounds 110, mostly children."),
        ("media-generation-california-quake-0-7c610080-2cfb-4183-be50-34f2cc1b96ba.webp",
         "CALIFORNIA",
         "Magnitude 5.0 quake shakes",
         "Los Angeles; no major damage."),
        ("media-generation-davis-cup-0-40edd013-43f9-4562-9e9d-d0b9d52b1851.webp",
         "DAVIS CUP",
         "Spain beats Britain 2-0",
         "to reach the final."),
    ]
    x0, cw, gap = 28, 308, 16
    for i, (fname, kick, l1, l2) in enumerate(cols):
        x = x0 + i * (cw + gap)
        paste_cover(page, os.path.join(ASSETS, fname), (x, 836, cw, 104))
        d.text((x, 946), kick, font=font(SANS, 19), fill=RED)
        d.text((x, 968), l1, font=font(SANS_REG, 17), fill=INK)
        d.text((x, 988), l2, font=font(SANS_REG, 17), fill=INK)

    page.save(os.path.join(HERE, "entry.png"), "PNG", optimize=True)
    print("saved entry.png", page.size)


if __name__ == "__main__":
    main()
