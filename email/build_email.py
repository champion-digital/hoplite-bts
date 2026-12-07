#!/usr/bin/env python3
"""Builds the Behind the Shield Monday email from the edition content below.

Run:   python3 email/build_email.py                      (images load from email/img/, for a local look)
       python3 email/build_email.py --img-base https://example.com/bts/email/img/   (before a send)

Writes email/bts-email.html. Edit the content here, never the generated .html.

How it is built, and why:
- Tables and inline styles only, 600 px wide. Outlook for Windows draws email with Word, which ignores
  most modern CSS, so every colour sits on the table cell (bgcolor) as well as in the style.
- Dark by design. Every image has the black background baked in, so nothing turns into a white box
  when a mail app changes colours for dark mode.
- Fonts: Plus Jakarta Sans and DM Sans load where the mail app allows web fonts (Apple Mail, iPhone,
  Outlook for Mac). Gmail and Outlook for Windows show Helvetica or Arial instead. The layout holds in both.
- Two columns sit side by side on a computer and stack on a phone.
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
PREVIOUS = "https://champion-digital.github.io/hoplite-bts/edition.html"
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
READ = "6 min read"
SUBJECT = "Trucking's sticker price just tied its all-time record"
PREHEADER = "Contract van rates hit $3.28/mi in October, matching the May 2022 record, while freight volume actually fell."
HEADLINE = ("Trucking's sticker price just tied its all-time record, ", "with less freight on the road.")
HERO_SRC, HERO_ALT = "assets/img/wk47.jpg", "A long-nose semi truck on a snowy highway at night"
STANDFIRST = "Contract van rates hit $3.28/mi in October, matching the May 2022 record, while freight volume actually fell. Reefer trucks are turning down one in five loads heading into Thanksgiving, and the national fleet is the smallest it's been since early 2022. This isn't a demand story. It's a scarcity story. And it just became your 2027 budget."
TOC = ["Contract rates tie their record",
       "Turkey season is here, and reefer carriers are saying no to one load in five",
       "The fleet keeps shrinking, just as the import wave that fed it rolls out",
       "What to do this week"]
TOP_HEAD = "$3.28 and nobody ordered more freight: why the record matters more than the number."
TOP_BODY = [
    "Quick refresher, because this is the whole story. Trucking has two prices. The spot rate is the cash price: what a truck costs today, this load, this lane. The contract rate is the yearly deal you lock in with your carriers. Spot bounces around weekly. Contract is the slow, heavy line that becomes your budget. And DAT's October print, released November 10, showed the contract line rising 4 cents to $3.28 per mile, tying the all-time record set in May 2022.",
    "Here's the part that should make you put the coffee down. In May 2022, that record made sense: everyone was shipping everything, everywhere, at once. This time? Van freight volume is down 2% year over year. Reefer is down 9. Flatbed is down 7. Prices hit a record while the amount of stuff moving went down. That only happens for one reason: the trucks are disappearing faster than the freight is. The CDL rule from March carved a hole in the driver pool, and the earliest real relief is still Q1 2027. Fewer trucks chasing less freight, and the trucks are winning.",
    "Why the urgency: it's bid season. Right now, carriers across the country are quoting your 2027 rates, and every one of them just got handed a record-tying number to point at. If you're waiting for the soft weekly spot market to drag contract prices down before you sign, understand what you're actually betting on: that demand weakness will break a price floor that demand weakness just proved it can't break. The record printed on falling volume. That was the test. The floor held.",
]
TOP_FIGURES = [("$3.28 a mile", "Van contract. Up 4¢ in October, level with the May 2022 all-time record."),
               ("$3.05 a mile", "Van spot, monthly all-in. Highest since February 2022, up 47% year over year."),
               ("−2% year over year", "Van volume. Reefer is down 9%, flatbed 7%: a record on less freight.")]
OUR_READ_LINE = ("May 2022's record took a demand boom. This one took nothing but a shrinking fleet. ", "That's your entire 2027 budget in one sentence.")
OUR_READ = "When a price record prints on shrinking volume, the floor is built out of missing trucks, and no amount of soft demand can knock it down. Carriers will anchor every 2027 quote to $3.28. Don't haggle over the number; change the deal. Rates that float with the market, shorter terms, room to flex your volumes. In a rising market, the shippers who win aren't the ones who found a cheaper price. They're the ones who refused to lock in an expensive one."
STORIES = [
    dict(src="assets/img/story-silos.jpg", out="story-2.jpg", alt="A truck on a heartland highway at night, grain silos lit beside the road",
         head="Turkey season is here, and reefer carriers are saying no to one load in five.",
         body="Thanksgiving is the Super Bowl of refrigerated trucking, and kickoff just happened. Reefer spot rates jumped 10 cents to $3.70/mi the week of November 9 as holiday food freight hit the road. The number to watch, though, is the rejection rate: how often a carrier looks at a load it already agreed to haul under contract and says \"no thanks, I can get paid more elsewhere.\" Reefer and flatbed rejections are both running 20–21%. One in five. California, where a huge share of holiday food originates, is leading the charge: reefer up 15 cents, dry van up 15 cents, the biggest regional jumps on the board. If you ship anything cold or grocery-adjacent: tender this week, give carriers 48–72 extra hours of notice, and line up a backup before you need one. Pay the premium once, not three times after two loads get handed back.",
         figures=[("$3.70 a mile", "Reefer spot. Up 10¢ week over week, week of November 9."),
                  ("About 21%", "Reefer rejections: 1 in 5 loads handed back (SONAR, November 13).")]),
    dict(src="assets/img/story-terminal.jpg", out="story-3.jpg", alt="A cross-dock terminal at night seen from above, trailers at every door",
         head="The fleet keeps shrinking, just as the import wave that fed it rolls out.",
         body="The supply side isn't stabilizing; it's still bleeding. The active truck count is now the lowest since early 2022. Over 1,000 logistics jobs were cut from late October into November, and two more carriers went down in two days: Bruin filed for liquidation November 9, X-Total filed for bankruptcy protection November 10. Meanwhile, the import surge that kept everyone busy is ending on schedule. November container volumes taper to a forecast 2.05M TEU, closing out a record 26M TEU year. Put the two lines together: freight is stepping down, but trucks are stepping down faster. That's how a record rate prints in a cooling market. One practical order of business before you award a single 2027 lane: check your carriers' financial health. The cheapest bid from a carrier that folds in February is the most expensive rate you'll buy all year.",
         figures=[("Lowest since early 2022", "Active truck count. 1,021 layoffs and 2 bankruptcies, November 9–10."),
                  ("2.05M TEU", "November imports, tapering after a record 26M TEU year.")]),
]
TODO_LEDE = "Three to do now, two to watch."
ACTIONS = [
    ("Do now", "Negotiate the deal structure, not the sticker price", "Carriers will quote 2027 against the fresh $3.28 record. Counter with mechanics: rates tied to a market index, 6-month terms instead of 12, and pricing tiers that flex with your volume. A fixed rate signed against a record print is a ceiling you pay for all year."),
    ("Do now", "Tender Thanksgiving food freight this week", "With reefer carriers rejecting one in five contracted loads, late tenders get cherry-picked. Submit now, add 48–72 hours of lead time, and pre-clear a backup carrier before the holiday squeeze, not during it."),
    ("Do now", "Credit-check every carrier in your 2027 bid", "Two bankruptcies in two days and the smallest fleet since early 2022. Pull financial and authority data on every incumbent before awarding lanes. A dying carrier's cheap bid is a February service failure with your name on it."),
    ("Watch", "Watch December's DAT print for a break above $3.28", "A tie is a baseline; a break is a trend. If November contract rates print above $3.28, re-run your 2027 budget at +5% and +8% before January awards go out."),
    ("Watch", "Don't let falling imports fool your truckload budget", "November's import taper will ease port congestion and may soften weekly spot rates. It will not touch the contract floor: this record printed while volume was already falling. Budget to supply, not demand."),
]
NUMBERS = [("$5.35", "Diesel, a gallon", "EIA on-highway average, last on file."),
           ("$2.89", "Dry van spot, a mile", "All-in, week of November 6. Contract sits at $3.28."),
           ("14.17%", "Tender rejections (OTRI)", "October spike. Reefer and flatbed run about 21%."),
           ("5.83", "Loads per truck", "November print, against 10.93 at the summer peak."),
           ("55.6%", "ISM manufacturing (PMI)", "Last print on file. Above 50 means expansion."),
           ("+28.1%", "Freight spend, year over year", "U.S. Bank Freight Payment Index.")]
SOURCES = "Sources: DAT, FreightWaves SONAR, NRF Port Tracker, U.S. Bank, EIA. Compiled by Hoplite Logistics, Minneapolis, MN."
PREV_DATE, PREV_TITLE = "November 9, 2026", "The inversion is over: spot crosses back under contract."
PREV_SRC, PREV_ALT = "assets/img/wk46.jpg", INFO["46"]["alt"]
COUNT = 30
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
        save(cover(s["src"], 1104, 736), s["out"])
    save(cover(PREV_SRC, 360, 240), "previous.jpg")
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


def figure(num, cap, size=30):
    return (f'<p class="fig" style="margin:0;{font(DISPLAY, size, 1.1, WHITE, 300, "letter-spacing:-0.6px;")}">{e(num)}</p>'
            f'<p style="margin:6px 0 0;{font(TEXT, 15, 1.45, BODY)}">{e(cap)}</p>')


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
    p = lambda text, size=17, colour=BODY, m="0 0 20px": f'<p style="margin:{m};{font(TEXT, size, 1.65, colour)}">{e(text)}</p>'
    h2 = lambda text: f'<h2 class="h2" style="margin:0;{font(DISPLAY, 30, 1.12, WHITE, 300, "letter-spacing:-0.9px;")}">{text}</h2>'

    toc = "".join(f'<tr><td valign="top" style="width:26px;padding:0 0 12px;{font(TEXT, 16, 1.45, ORANGE, 500)}">{i}</td>'
                  f'<td valign="top" style="padding:0 0 12px;{font(TEXT, 16, 1.45, BODY)}">{e(t)}</td></tr>' for i, t in enumerate(TOC, 1))
    figures = "".join(f'<tr><td style="padding:{"0" if i == 0 else "22px"} 0 0;">{hairline()}<div style="height:18px;line-height:18px;font-size:1px;">&nbsp;</div>{figure(n, c)}</td></tr>'
                      for i, (n, c) in enumerate(TOP_FIGURES))

    our_read = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>'
                f'<td width="3" bgcolor="{ORANGE}" style="width:3px;background-color:{ORANGE};font-size:1px;line-height:1px;">&nbsp;</td>'
                f'<td style="padding:0 0 0 20px;">'
                f'<p class="read-line" style="margin:0;{font(DISPLAY, 24, 1.25, WHITE, 300, "letter-spacing:-0.5px;")}">{em(*OUR_READ_LINE)}</p>'
                f'<p style="margin:20px 0 0;{font(TEXT, 17, 1.65, BODY)}"><b style="font-weight:500;color:{WHITE};">Our read.</b> {e(OUR_READ)}</p>'
                f'</td></tr></table>')

    stories = ""
    for s in STORIES:
        stories += (spacer(56)
                    + row(img(s["out"], 552, 368, s["alt"]))
                    + spacer(28)
                    + row(f'<h3 class="h3" style="margin:0;{font(DISPLAY, 26, 1.15, WHITE, 300, "letter-spacing:-0.6px;")}">{e(s["head"])}</h3>')
                    + spacer(20)
                    + row(p(s["body"], m="0"))
                    + spacer(28)
                    + row(two_cols(*(hairline() + '<div style="height:16px;line-height:16px;font-size:1px;">&nbsp;</div>' + figure(n, c, 26) + '<div class="stack" style="height:0;line-height:0;font-size:1px;">&nbsp;</div>' for n, c in s["figures"]))))

    actions = ""
    for i, (status, title, body) in enumerate(ACTIONS, 1):
        colour = ORANGE if status == "Do now" else MUTE
        actions += row(
            f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td style="padding:{"0" if i == 1 else "36px"} 0 0;">'
            f'<p style="margin:0;"><span style="{font(DISPLAY, 40, 1, colour, 300)}">{i}</span>'
            f'<span style="{font(TEXT, 15, 1, colour, 500)}">&nbsp;&nbsp;&nbsp;{status}</span></p>'
            f'<h3 style="margin:12px 0 0;{font(DISPLAY, 20, 1.3, WHITE, 400, "letter-spacing:-0.3px;")}">{e(title)}</h3>'
            f'<p style="margin:10px 0 0;{font(TEXT, 16, 1.6, BODY)}">{e(body)}</p>'
            f'</td></tr></table>', bg=DEEP)

    def number(n, label, cap):
        return (f'{hairline()}<div style="height:18px;line-height:18px;font-size:1px;">&nbsp;</div>'
                f'<p style="margin:0;{font(DISPLAY, 36, 1, WHITE, 300, "letter-spacing:-0.9px;")}">{e(n)}</p>'
                f'<p style="margin:8px 0 0;{font(TEXT, 16, 1.3, WHITE, 500)}">{e(label)}</p>'
                f'<p style="margin:6px 0 0;{font(TEXT, 14, 1.45, MUTE)}">{e(cap)}</p>'
                f'<div style="height:32px;line-height:32px;font-size:1px;">&nbsp;</div>')
    numbers = "".join(row(two_cols(number(*NUMBERS[i]), number(*NUMBERS[i + 1]))) for i in range(0, 6, 2))

    previous = two_cols(
        img("previous.jpg", 180, 120, PREV_ALT, cls="thumb", href=PREVIOUS),
        f'<p class="prev-meta" style="margin:0;{font(TEXT, 14, 1.4, MUTE)}">Previous edition &middot; {e(PREV_DATE)}</p>'
        f'<p style="margin:8px 0 0;"><a href="{PREVIOUS}" target="_blank" style="text-decoration:none;{font(DISPLAY, 21, 1.2, WHITE, 300, "letter-spacing:-0.4px;")}">{e(PREV_TITLE)}</a></p>'
        f'<p style="margin:14px 0 0;"><a href="{ALL_EDITIONS}" target="_blank" style="text-decoration:none;{font(TEXT, 16, 1.4, ORANGE, 500)}">All {COUNT} editions &rarr;</a></p>',
        gap=24)
    # the thumbnail column is narrow, the text column wide
    previous = previous.replace('max-width:264px', 'max-width:180px', 1).replace('<td width="264" valign="top">', '<td width="180" valign="top">', 1)
    previous = previous.replace('max-width:264px', 'max-width:348px', 1).replace('<td width="264" valign="top">', '<td width="348" valign="top">', 1)

    links = f' <span style="color:{LINE};">&nbsp;|&nbsp;</span> '.join(
        f'<a href="{h}" target="_blank" style="text-decoration:none;color:{SOFT};">{t}</a>'
        for t, h in (("All editions", ALL_EDITIONS), ("shiphoplite.com", SITE), ("Talk to Hoplite", CONTACT)))

    body = (
        # top line: the web version, for anyone whose mail app shows this badly
        row(f'<p style="margin:0;text-align:right;{font(TEXT, 13, 1.4, MUTE)}"><a href="{WEB_VERSION}" target="_blank" style="color:{MUTE};text-decoration:underline;">Read it on the web</a></p>', pad="18px 24px 0")
        + spacer(14)
        + row(img("lockup.png", 266, 64, "Hoplite. Behind the Shield", cls="lockup"))
        + spacer(24)
        + f'<tr><td bgcolor="{NIGHT}" style="background-color:{NIGHT};">{img("hero.jpg", 600, 300, HERO_ALT)}</td></tr>\n'
        + row(f'<h1 class="h1" style="margin:0;{font(DISPLAY, 42, 1.04, WHITE, 300, "letter-spacing:-1.3px;")}">{em(*HEADLINE)}</h1>', pad="4px 24px 0")
        + spacer(20)
        + row(f'<p style="margin:0;{font(TEXT, 16, 1.4, BODY)}">{e(DATE)}<span style="color:{MUTE};">&nbsp;&nbsp;&middot;&nbsp;&nbsp;</span>{e(READ)}</p>')
        + spacer(18)
        + row(tags(WEEK) + '<div style="clear:both;font-size:1px;line-height:1px;">&nbsp;</div>')
        + spacer(28)
        + row(p(STANDFIRST, size=19, colour=SOFT, m="0"))
        + spacer(36)
        + row(hairline())
        + spacer(22)
        + row(f'<p style="margin:0 0 16px;{font(TEXT, 16, 1.3, WHITE, 500)}">In this edition</p>'
              f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{toc}</table>')
        + spacer(48)
        # top story
        + row(h2(e(TOP_HEAD)))
        + spacer(28)
        + row("".join(p(t) for t in TOP_BODY))
        + spacer(12)
        + row(f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">{figures}</table>')
        + spacer(44)
        + row(our_read)
        # stories 2 and 3
        + stories
        + spacer(64)
        # what to do this week
        + spacer(56, DEEP)
        + row(h2("What to do this week."), bg=DEEP)
        + spacer(12, DEEP)
        + row(f'<p style="margin:0;{font(TEXT, 18, 1.5, BODY)}">{e(TODO_LEDE)}</p>', bg=DEEP)
        + spacer(36, DEEP)
        + actions
        + spacer(56, DEEP)
        # the market in six numbers
        + spacer(56)
        + row(h2("The market in six numbers."))
        + spacer(32)
        + numbers
        + row(f'<p style="margin:0;{font(TEXT, 13, 1.5, MUTE)}">{e(SOURCES)}</p>')
        + spacer(48)
        + row(hairline())
        + spacer(32)
        + row(previous)
        + spacer(48)
        # closing band, the same on every edition
        + f'<tr><td bgcolor="{NIGHT}" style="background-color:{NIGHT};">{img("closing.jpg", 600, 338, CLOSING_ALT)}</td></tr>\n'
        + row(f'<h2 class="h2" style="margin:0;{font(DISPLAY, 36, 1.04, WHITE, 300, "letter-spacing:-1.1px;")}">{em(*CLOSING_HEAD)}</h2>', pad="0 24px")
        + spacer(18)
        + row(p(CLOSING_TEXT, size=18, colour=SOFT, m="0"))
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
  .thumb {{ max-width: 100% !important; margin-bottom: 20px; }}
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
    print(f"wrote {out.relative_to(ROOT)}  ({len(html.encode('utf-8')) / 1024:.0f} KB; Gmail cuts emails off past 102 KB)")
