#!/usr/bin/env python3
"""Builds the Behind the Shield Monday email from the edition content below.

The email is a teaser: the headline, the standfirst, each story's headline with one line, and the
five action titles, each linking to the edition page. The full brief lives on the website only, so the
email keeps the same short length every week however long the edition runs.

Run:   python3 email/build_email.py                      (images load from email/img/, for a local look)
       python3 email/build_email.py --img-base https://example.com/bts/email/img/   (before a send)

Writes email/bts-email.html, and the same file as email/index.html for the web preview. Edit the content here, never the generated .html.

How it is built, and why:
- Tables and inline styles only, 600 px wide. Outlook for Windows draws email with Word, which ignores
  most modern CSS, so every colour sits on the table cell (bgcolor) as well as in the style.
- Dark by design. Every image has the black background baked in, so nothing turns into a white box
  when a mail app changes colours for dark mode.
- Fonts: Plus Jakarta Sans and DM Sans load where the mail app allows web fonts (Apple Mail, iPhone,
  Outlook for Mac). Gmail and Outlook for Windows show Helvetica or Arial instead. The layout holds in both.
- The two story cards sit side by side on a computer and stack on a phone.
"""
import argparse
import json
from html import escape as e
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent
ROOT = HERE.parent
IMG_OUT = HERE / "img"
INFO = json.loads((ROOT / "data" / "editions.json").read_text(encoding="utf-8"))

# ---------------------------------------------------------------- links and placeholders
SITE = "https://shiphoplite.com/"
CONTACT = "https://shiphoplite.com/contact-us/"
WEB_VERSION = "https://champion-digital.github.io/hoplite-bts/edition.html"   # this edition on the website
ALL_EDITIONS = "https://champion-digital.github.io/hoplite-bts/index.html#editions"
UNSUBSCRIBE = "{{unsubscribe_url}}"     # swap for the email provider's own unsubscribe tag
ADDRESS = "Minneapolis, MN"             # the law asks for a full postal address in every marketing email

# ---------------------------------------------------------------- colours and type (from the website)
NIGHT, DEEP, ORANGE, WHITE = "#111111", "#0A0A0A", "#F44313", "#FFFFFF"
SOFT, BODY, MUTE = "#E6E8EB", "#C8CBD0", "#8B9096"
LINE = "#2E2E2E"          # white at 12% over black
TAGLINE = "#414141"       # white at 20% over black
DISPLAY = "'Plus Jakarta Sans','Helvetica Neue',Helvetica,Arial,sans-serif"
TEXT = "'DM Sans','Helvetica Neue',Helvetica,Arial,sans-serif"

# ---------------------------------------------------------------- this edition (Week 47, November 16)
WEEK = "47"
DATE = "November 16, 2026"
READ = "6 min read"            # reading time of the full brief on the website
SUBJECT = "Trucking's sticker price just tied its all-time record"
PREHEADER = "Contract van rates hit $3.28/mi in October, matching the May 2022 record, while freight volume actually fell."
HEADLINE = ("Trucking's sticker price just tied its all-time record, ", "with less freight on the road.")
HERO_SRC, HERO_ALT = "assets/img/wk47.jpg", "A long-nose semi truck on a snowy highway at night"
STANDFIRST = "Contract van rates hit $3.28/mi in October, matching the May 2022 record, while freight volume actually fell. Reefer trucks are turning down one in five loads heading into Thanksgiving, and the national fleet is the smallest it's been since early 2022. This isn't a demand story. It's a scarcity story. And it just became your 2027 budget."
# One line per story for the email: one or two sentences, 30 words at most. Headlines as on the website.
TOP_HEAD = "$3.28 and nobody ordered more freight: why the record matters more than the number."
TOP_TEASE = "Contract van rates tied the May 2022 record on falling freight volume, and every carrier quoting your 2027 rates now has that number to point at."
STORIES = [
    dict(src="assets/img/story-silos.jpg", out="story-2.jpg", anchor="story-2",
         alt="A truck on a heartland highway at night, grain silos lit beside the road",
         head="Turkey season is here, and reefer carriers are saying no to one load in five.",
         tease="Reefer spot rates jumped 10¢ to $3.70 a mile, and carriers are handing back one contracted load in five. Tender holiday food freight this week."),
    dict(src="assets/img/story-terminal.jpg", out="story-3.jpg", anchor="story-3",
         alt="A cross-dock terminal at night seen from above, trailers at every door",
         head="The fleet keeps shrinking, just as the import wave that fed it rolls out.",
         tease="The active truck count is the lowest since early 2022, and two more carriers failed in two days. Check carrier health before you award 2027 lanes."),
]
TODO_LEDE = "Three to do now, two to watch."
ACTIONS = [("Do now", "Negotiate the deal structure, not the sticker price"),
           ("Do now", "Tender Thanksgiving food freight this week"),
           ("Do now", "Credit-check every carrier in your 2027 bid"),
           ("Watch", "Watch December's DAT print for a break above $3.28"),
           ("Watch", "Don't let falling imports fool your truckload budget")]
# The closing band is the same on every edition page, so it is the same in every email.
CLOSING_HEAD = ("Move freight with the team ", "behind the shield.")
CLOSING_TEXT = "Van, reefer, flatbed and cross-border, with a senior operator on every account."
CLOSING_SRC, CLOSING_ALT = "assets/img/closing.jpg", "A truck on a winding road at night, city lights on the horizon"


# ---------------------------------------------------------------- images
def hex_rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def fade(im, colour, top=(0, 0), bottom=(1, 1)):
    """Blend the photo into the page colour: fully coloured at the edge, clear past the given fraction."""
    w, h = im.size
    mask = Image.new("L", (1, h))
    for y in range(h):
        t = y / (h - 1)
        a = 0.0
        if top[1] > 0 and t < top[1]:
            a = max(a, 1 - t / top[1])
        if bottom[0] < 1 and t > bottom[0]:
            a = max(a, (t - bottom[0]) / (1 - bottom[0]))
        a = a * a * (3 - 2 * a)                        # smooth start and finish
        mask.putpixel((0, y), round(a * 255))
    return Image.composite(Image.new("RGB", im.size, hex_rgb(colour)), im, mask.resize((w, h)))


def cover(src, w, h):
    im = Image.open(ROOT / src).convert("RGB")
    sw, sh = im.size
    scale = max(w / sw, h / sh)
    im = im.resize((round(sw * scale), round(sh * scale)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def save(im, name):
    im.save(IMG_OUT / name, "JPEG", quality=80, optimize=True, progressive=True)


def make_images():
    """Every image is twice its shown size so it stays sharp on phones and Retina screens."""
    IMG_OUT.mkdir(exist_ok=True)
    save(fade(cover(HERO_SRC, 1200, 600), NIGHT, top=(0, .16), bottom=(.62, 1)), "hero.jpg")
    for s in STORIES:
        save(cover(s["src"], 528, 352), s["out"])
    save(fade(cover(CLOSING_SRC, 1200, 676), NIGHT, top=(0, .3), bottom=(.72, 1)), "closing.jpg")
    # lockup.png and wordmark.png are drawn from the website logos with a browser; they do not change weekly.


# ---------------------------------------------------------------- building blocks
def font(family, size, lh, colour, weight=400, extra=""):
    return f"font-family:{family};font-size:{size}px;line-height:{lh};color:{colour};font-weight:{weight};{extra}"


def em(a, b):
    """Headline with its closing phrase in orange italic, as on the website."""
    return f'{e(a)}<em style="font-style:italic;color:{ORANGE};">{e(b)}</em>'


def row(inner, pad="0 24px", bg=NIGHT, cls="px"):
    return f'<tr><td class="{cls}" bgcolor="{bg}" style="padding:{pad};background-color:{bg};">{inner}</td></tr>\n'


def spacer(h, bg=NIGHT):
    return f'<tr><td bgcolor="{bg}" style="height:{h}px;line-height:{h}px;font-size:1px;background-color:{bg};">&nbsp;</td></tr>\n'


def hairline(colour=LINE):
    return f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td style="border-top:1px solid {colour};height:1px;line-height:1px;font-size:1px;">&nbsp;</td></tr></table>'


def img(name, w, h, alt, cls="full", href=None):
    tag = (f'<img class="{cls}" src="{IMG}{name}" width="{w}" height="{h}" alt="{e(alt)}" '
           f'style="display:block;width:100%;max-width:{w}px;height:auto;border:0;outline:none;text-decoration:none;background-color:{NIGHT};color:{MUTE};font-family:{TEXT};font-size:14px;">')
    return f'<a href="{href}" target="_blank" style="text-decoration:none;">{tag}</a>' if href else tag


def two_cols(left, right, width=552, gap=24):
    """Side by side on a computer, stacked on a phone. Outlook for Windows gets a plain table."""
    col = (width - gap) // 2
    div = f'<div class="col" style="display:inline-block;width:100%;max-width:{col}px;vertical-align:top;">'
    return (f'<!--[if mso]><table role="presentation" width="{width}" cellpadding="0" cellspacing="0" border="0"><tr><td width="{col}" valign="top"><![endif]-->'
            f'{div}{left}</div>'
            f'<!--[if mso]></td><td width="{gap}"></td><td width="{col}" valign="top"><![endif]-->'
            f'<div class="col gap" style="display:inline-block;width:{gap}px;font-size:1px;line-height:1px;">&nbsp;</div>'
            f'{div}{right}</div>'
            f'<!--[if mso]></td></tr></table><![endif]-->')


def button(label, href):
    # The border carries the orange, so the whole button is clickable in every mail app, Outlook included.
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td bgcolor="{ORANGE}" style="background-color:{ORANGE};border-radius:2px;">'
            f'<a href="{href}" target="_blank" style="display:inline-block;border:solid {ORANGE};border-width:15px 26px;border-radius:2px;background-color:{ORANGE};'
            f'{font(TEXT, 17, "22px", WHITE, 500, "text-decoration:none;")}">{e(label)} &rarr;</a></td></tr></table>')


def tags(wk):
    # Each tag is its own small table floated left, so they wrap onto a second line on a narrow phone.
    return "".join(f'<table role="presentation" align="left" cellpadding="0" cellspacing="0" border="0" style="margin:0 8px 8px 0;"><tr>'
                   f'<td style="padding:5px 10px;border:1px solid {TAGLINE};border-radius:2px;{font(TEXT, 14, "18px", BODY)}">{e(t)}</td></tr></table>'
                   for t in INFO[wk]["tags"])


# ---------------------------------------------------------------- the email
def build():
    p = lambda text, size=17, colour=BODY, m="0": f'<p style="margin:{m};{font(TEXT, size, 1.6, colour)}">{e(text)}</p>'
    more = lambda label, anchor: (f'<p style="margin:14px 0 0;"><a href="{WEB_VERSION}#{anchor}" target="_blank" '
                                  f'style="text-decoration:none;{font(TEXT, 16, 1.4, ORANGE, 500)}">{label} &rarr;</a></p>')

    def card(s):
        return (img(s["out"], 264, 176, s["alt"], href=f'{WEB_VERSION}#{s["anchor"]}')
                + '<div style="height:18px;line-height:18px;font-size:1px;">&nbsp;</div>'
                + f'<h3 class="h3" style="margin:0;{font(DISPLAY, 21, 1.2, WHITE, 300, "letter-spacing:-0.4px;")}">'
                  f'<a href="{WEB_VERSION}#{s["anchor"]}" target="_blank" style="text-decoration:none;color:{WHITE};">{e(s["head"])}</a></h3>'
                + p(s["tease"], size=16, m="10px 0 0")
                + more("Read more", s["anchor"])
                + '<div class="stack" style="height:0;line-height:0;font-size:1px;">&nbsp;</div>')

    actions = "".join(
        f'<tr><td valign="top" style="width:40px;padding:{"0" if i == 1 else "20px"} 0 0;{font(DISPLAY, 28, 1, ORANGE if st == "Do now" else MUTE, 300)}">{i}</td>'
        f'<td valign="top" style="padding:{"0" if i == 1 else "20px"} 0 0;">'
        f'<p style="margin:0;{font(TEXT, 14, 1.3, ORANGE if st == "Do now" else MUTE, 500)}">{st}</p>'
        f'<p style="margin:4px 0 0;{font(DISPLAY, 19, 1.3, WHITE, 400, "letter-spacing:-0.2px;")}">{e(t)}</p></td></tr>'
        for i, (st, t) in enumerate(ACTIONS, 1))

    links = f' <span style="color:{LINE};">&nbsp;|&nbsp;</span> '.join(
        f'<a href="{h}" target="_blank" style="text-decoration:none;color:{SOFT};">{t}</a>'
        for t, h in (("All editions", ALL_EDITIONS), ("shiphoplite.com", SITE), ("Talk to Hoplite", CONTACT)))

    body = (
        # top line: the web version, for anyone whose mail app shows this badly
        row(f'<p style="margin:0;text-align:right;{font(TEXT, 13, 1.4, MUTE)}"><a href="{WEB_VERSION}" target="_blank" style="color:{MUTE};text-decoration:underline;">Read it on the web</a></p>', pad="18px 24px 0")
        + spacer(11)   # the badge's white outline reaches 3 px above and 4 px below the 64 px shield
        + row(img("lockup.png", 268, 71, "Hoplite. Behind the Shield", cls="lockup"))
        + spacer(20)
        + f'<tr><td bgcolor="{NIGHT}" style="background-color:{NIGHT};">{img("hero.jpg", 600, 300, HERO_ALT, href=WEB_VERSION)}</td></tr>\n'
        + row(f'<h1 class="h1" style="margin:0;{font(DISPLAY, 42, 1.04, WHITE, 300, "letter-spacing:-1.3px;")}">{em(*HEADLINE)}</h1>', pad="4px 24px 0")
        + spacer(20)
        + row(f'<p style="margin:0;{font(TEXT, 16, 1.4, BODY)}">{e(DATE)}<span style="color:{MUTE};">&nbsp;&nbsp;&middot;&nbsp;&nbsp;</span>{e(READ)}</p>')
        + spacer(18)
        + row(tags(WEEK) + '<div style="clear:both;font-size:1px;line-height:1px;">&nbsp;</div>')
        + spacer(28)
        + row(p(STANDFIRST, size=19, colour=SOFT))
        + spacer(30)
        + row(button("Read the brief", WEB_VERSION))
        + spacer(56)
        # the three stories, one line each
        + row(hairline())
        + spacer(22)
        + row(f'<p style="margin:0;{font(TEXT, 16, 1.3, WHITE, 500)}">In this edition</p>')
        + spacer(24)
        + row(f'<h2 class="h2" style="margin:0;{font(DISPLAY, 28, 1.14, WHITE, 300, "letter-spacing:-0.8px;")}">'
              f'<a href="{WEB_VERSION}#top-story" target="_blank" style="text-decoration:none;color:{WHITE};">{e(TOP_HEAD)}</a></h2>'
              + p(TOP_TEASE, m="14px 0 0") + more("Read the top story", "top-story"))
        + spacer(40)
        + row(two_cols(*(card(s) for s in STORIES)))
        + spacer(56)
        # what to do this week: the five titles
        + spacer(48, DEEP)
        + row(f'<h2 class="h2" style="margin:0;{font(DISPLAY, 28, 1.14, WHITE, 300, "letter-spacing:-0.8px;")}">What to do this week.</h2>', bg=DEEP)
        + spacer(10, DEEP)
        + row(p(TODO_LEDE, size=17), bg=DEEP)
        + spacer(28, DEEP)
        + row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{actions}</table>', bg=DEEP)
        + spacer(8, DEEP)
        + row(more("See what to do and why", "what-to-do"), bg=DEEP)
        + spacer(48, DEEP)
        + spacer(56)
        # closing band, the same on every edition
        + f'<tr><td bgcolor="{NIGHT}" style="background-color:{NIGHT};">{img("closing.jpg", 600, 338, CLOSING_ALT)}</td></tr>\n'
        + row(f'<h2 class="h2" style="margin:0;{font(DISPLAY, 36, 1.04, WHITE, 300, "letter-spacing:-1.1px;")}">{em(*CLOSING_HEAD)}</h2>', pad="0 24px")
        + spacer(18)
        + row(p(CLOSING_TEXT, size=18, colour=SOFT))
        + spacer(26)
        + row(button("Talk to Hoplite", CONTACT))
        + spacer(64)
        # footer
        + spacer(44, DEEP)
        + row(img("wordmark.png", 149, 34, "Hoplite", cls="wordmark"), bg=DEEP)
        + spacer(18, DEEP)
        + row(f'<p style="margin:0;{font(DISPLAY, 21, 1.3, WHITE, 300, "letter-spacing:-0.3px;")}">Shield to shield, every mile.</p>', bg=DEEP)
        + spacer(24, DEEP)
        + row(f'<p style="margin:0;{font(TEXT, 15, 1.6, SOFT)}">{links}</p>', bg=DEEP)
        + spacer(28, DEEP)
        + row(hairline("#2E353F"), bg=DEEP)
        + spacer(22, DEEP)
        + row(f'<p style="margin:0;{font(TEXT, 13, 1.6, MUTE)}">Behind the Shield is published every Monday.<br>You are getting it because you signed up. '
              f'<a href="{UNSUBSCRIBE}" target="_blank" style="color:{MUTE};text-decoration:underline;">Unsubscribe</a></p>'
              f'<p style="margin:12px 0 0;{font(TEXT, 13, 1.6, MUTE)}">&copy; 2026 Hoplite Logistics &middot; {e(ADDRESS)}</p>', bg=DEEP)
        + spacer(44, DEEP)
    )

    filler = "&#847;&zwnj;&nbsp;" * 90   # keeps the mail app from pulling body text into the preview line
    return f"""<!doctype html>
<html lang="en" xmlns="http://www.w3.org/1999/xhtml" xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="X-UA-Compatible" content="IE=edge">
<meta name="x-apple-disable-message-reformatting">
<meta name="format-detection" content="telephone=no, date=no, address=no, email=no, url=no">
<meta name="color-scheme" content="light dark">
<meta name="supported-color-schemes" content="light dark">
<title>{e(SUBJECT)}</title>
<!--[if mso]><noscript><xml><o:OfficeDocumentSettings><o:PixelsPerInch>96</o:PixelsPerInch></o:OfficeDocumentSettings></xml></noscript>
<style>table, td, p, h1, h2, h3, a, span {{font-family: Arial, Helvetica, sans-serif !important;}}</style><![endif]-->
<!--[if !mso]><!--><link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500&family=Plus+Jakarta+Sans:ital,wght@0,300;0,400;1,300&display=swap" rel="stylesheet"><!--<![endif]-->
<style>
:root {{ color-scheme: light dark; supported-color-schemes: light dark; }}
body {{ margin: 0 !important; padding: 0 !important; width: 100% !important; background-color: {NIGHT}; }}
table, td {{ border-collapse: collapse; mso-table-lspace: 0; mso-table-rspace: 0; }}
img {{ -ms-interpolation-mode: bicubic; }}
a[x-apple-data-detectors], u + #body a, #MessageViewBody a {{ color: inherit !important; text-decoration: none !important; font-size: inherit !important; font-family: inherit !important; font-weight: inherit !important; line-height: inherit !important; }}
@media (max-width: 620px) {{
  .px {{ padding-left: 20px !important; padding-right: 20px !important; }}
  .h1 {{ font-size: 34px !important; line-height: 1.06 !important; letter-spacing: -1px !important; }}
  .h2 {{ font-size: 28px !important; }}
  .h3 {{ font-size: 24px !important; }}
  .col {{ display: block !important; max-width: 100% !important; }}
  .gap {{ display: none !important; }}
  .stack {{ height: 24px !important; line-height: 24px !important; }}
  .col .full {{ max-width: 100% !important; }}
}}
</style>
</head>
<body id="body" style="margin:0;padding:0;background-color:{NIGHT};">
<div style="display:none;max-height:0;overflow:hidden;mso-hide:all;font-size:1px;line-height:1px;color:{NIGHT};">{e(PREHEADER)}{filler}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{NIGHT}" style="background-color:{NIGHT};">
<tr><td align="center" style="padding:0;">
<!--[if mso]><table role="presentation" width="600" cellpadding="0" cellspacing="0" border="0"><tr><td><![endif]-->
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:600px;margin:0 auto;">
{body}</table>
<!--[if mso]></td></tr></table><![endif]-->
</td></tr>
</table>
</body>
</html>
"""


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--img-base", default="img/", help="where the email images are hosted, ending in /")
    IMG = ap.parse_args().img_base
    make_images()
    html = build()
    out = HERE / "bts-email.html"
    out.write_text(html, encoding="utf-8")
    (HERE / "index.html").write_text(html, encoding="utf-8")   # the same email, so the preview opens at /email/
    print(f"wrote {out.relative_to(ROOT)}  ({len(html.encode('utf-8')) / 1024:.0f} KB; Gmail cuts emails off past 102 KB)")
