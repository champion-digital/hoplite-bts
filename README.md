# hoplite-bts

Live prototype of the redesigned **Behind the Shield**, Hoplite's weekly freight brief.

**Live:** https://champion-digital.github.io/hoplite-bts/

This is a design prototype for review, not the production site. It is a plain static site (HTML, CSS, a few lines of JavaScript) served by GitHub Pages from the `main` branch.

## Pages

| Page | File | What it shows |
|---|---|---|
| Front page | `index.html` | The Behind the Shield masthead, this week's edition (headline, three key numbers, our read, what is in it), the sign-up, and every past edition as a photo tile |
| Edition | `edition.html` | A full edition (November 16) as the sample |
| All editions | `editions.html` | Nothing of its own. The archive now lives on the front page, so this address forwards to it and old links keep working |

The layout follows the Figma designs at 1440 (desktop) and 390 (phone) and scales between them. Colours follow shiphoplite.com: black `#111111`, darker panels `#0A0A0A`, orange `#F44313`.

## How the archive works

Every past edition is a tile on the front page: its photo, with the title and date on top and a dark shade behind the words so they stay readable on any photo. Three tiles across on a computer, two on a tablet, one on a phone. The newest edition is not repeated as a tile because it is the lead story above.

Header and footer photos on the edition page scale with the screen up to 1920 px wide. On wider screens they stay centred at that size with soft edges, so the composition is never cropped.

## What is not real yet

- **Every edition link opens the same sample edition** (November 16). Only that edition is built.
- **The sign-up form is not connected.** It shows a note and sends nothing.
- **The front page lead** (headline, key numbers, our read) is written by hand in `build.py` from the November 23 edition.
- Search engines are asked not to index the site (`noindex`, `robots.txt`).

## Editing

The three `.html` files are generated. Change the content or markup in `build.py`, then run:

```bash
python3 build.py
```

Edition tags and photo descriptions are in `data/editions.json`; edition photos in `assets/img/editions/`. Styles are in `assets/css/styles.css`, the menu and form script in `assets/js/site.js`, images and logos in `assets/img/`. Commit and push to `main`; GitHub Pages updates in about a minute.

To look at it locally:

```bash
python3 -m http.server 4173
```

Then open http://localhost:4173.
