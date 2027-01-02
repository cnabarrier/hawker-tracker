"""Makes the share page and its preview picture for a photo album.

Link previews (Discord, WhatsApp, X) ignore everything after the # in a link, so #photos/<video id> can only ever
show the site's general picture. Each album listed here gets a tiny page of its own, <slug>/index.html, with its own
title, words and 1200x630 picture, that sends people straight on to the album.

To add one: put it in ALBUMS, then run  python scripts/build_share.py --fonts <folder>
The folder holds Big Shoulders Display 900 (bs900.ttf) and Instrument Sans 600 and 700 (is600.ttf, is700.ttf).
Needs Pillow for the picture; the sheet sync never runs this. Look at the picture before it goes live.
"""
import argparse
import html
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://cnabarrier.github.io/hawker-tracker/"

# crop = left, top, width of the part of the photo used (the height follows), picked so Zumi is whole and clear of the words
ALBUMS = {
    "newton": {
        "video": "H3UiFuMTrpA",
        "title": "Newton Food Centre: Zumi's photo album",
        "text": "Photos from Zumi's Newton visit: the stalls, the plates and the moments in between.",
        "photo": "assets/stills/newton-zumi.webp",
        "crop": (0, 60, 1500),
        "big": ["NEWTON", "FOOD CENTRE"],
        "small": "Zumi's photo album",
        "alt": "Zumi smiling with her arms out at Newton Food Centre, beside the words Newton Food Centre, Zumi's photo album",
    },
}

PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex, nofollow, noarchive">
<meta name="googlebot" content="noindex, nofollow, noarchive">
<title>{title} | Makan or Meh?</title>
<meta name="description" content="{text}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Makan or Meh?">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{text}">
<meta property="og:url" content="{site}{slug}/">
<meta property="og:image" content="{site}assets/share/{slug}.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{alt}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{text}">
<meta name="twitter:image" content="{site}assets/share/{slug}.jpg">
<meta name="theme-color" content="#C8232C">
<script>location.replace('../#photos/{video}');</script>
<style>body{{margin:0;min-height:100vh;display:grid;place-items:center;background:#10231D;font:600 18px/1.5 system-ui,sans-serif}}a{{color:#F2B01E}}</style>
</head>
<body><a href="../#photos/{video}">Open {title}</a></body>
</html>
"""


def page(slug):
    a = {k: html.escape(v) if isinstance(v, str) else v for k, v in ALBUMS[slug].items()}
    return PAGE.format(slug=slug, site=SITE, **a)


def picture(slug, fonts):
    from PIL import Image, ImageDraw, ImageFont
    a, (W, H) = ALBUMS[slug], (1200, 630)
    x, y, w = a["crop"]
    im = Image.open(os.path.join(ROOT, a["photo"])).convert("RGB")
    im = im.crop((x, y, x + w, y + round(w * H / W))).resize((W, H), Image.LANCZOS)
    # the site's dark green sits in the top left corner, under the words, and fades out before it reaches her
    ease = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (b - v) / (b - a))))
    shade = Image.new("L", (W, H))
    shade.putdata([round(236 * ease(i, 250, 600) * ease(j, 370, 560)) for j in range(H) for i in range(W)])
    im.paste(Image.new("RGB", (W, H), "#10231D"), (0, 0), shade)
    d = ImageDraw.Draw(im)
    font = lambda f, s: ImageFont.truetype(os.path.join(fonts, f), s)
    d.rectangle((0, 0, W, 14), fill="#C8232C")
    # the Makan or Meh? name, small, as on the general picture
    f, fo, X, Y = font("bs900.ttf", 56), font("bs900.ttf", 25), 56, 108
    d.text((X, Y), "MAKAN", font=f, fill="#F2B01E", anchor="ls")
    X += d.textlength("MAKAN", font=f) + 12
    ow = d.textlength("OR", font=fo) + 18
    d.rounded_rectangle((X, Y - 34, X + ow, Y - 4), 15, fill="#FFFFFF")
    d.text((X + ow / 2, Y - 19), "OR", font=fo, fill="#C8232C", anchor="mm")
    d.text((X + ow + 12, Y), "MEH?", font=f, fill="#FFFFFF", anchor="ls")
    Y = 244
    for line in a["big"]:
        s = 140
        while d.textlength(line, font=font("bs900.ttf", s)) > 415:
            s -= 2
        d.text((56, Y), line, font=font("bs900.ttf", s), fill="#FFFFFF", anchor="ls")
        Y += 92
    d.text((58, Y - 42), a["small"], font=font("is600.ttf", 34), fill="#D5E3DC", anchor="ls")
    out = os.path.join(ROOT, "assets", "share", slug + ".jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im.save(out, quality=88, optimize=True, progressive=False)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--fonts", help="folder with the fonts; without it only the pages are written")
    o = p.parse_args()
    for s in ALBUMS:
        os.makedirs(os.path.join(ROOT, s), exist_ok=True)
        with open(os.path.join(ROOT, s, "index.html"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(page(s))
        if o.fonts:
            picture(s, o.fonts)
        print(s)
