# Behind the Shield: Monday email

The edition as a short teaser email. It carries the headline, the standfirst, each story's headline with one line, and the five action titles. Every story links to its place on the edition page, where the full brief lives. The email stays the same length every week, however long the edition runs.

`bts-email.html` is a finished sample, built from the November 16 edition. `build_email.py` makes it; the content for each edition is at the top of that file.

## Order

1. "Read it on the web" link
2. Hoplite and Behind the Shield logos
3. Edition photo, headline (closing phrase in orange italic), date, read time, tags
4. Standfirst and "Read the brief" button
5. In this edition: top story headline, one line, "Read the top story"
6. Stories 2 and 3 as two cards: photo, headline, one line, "Read more" (side by side on a computer, stacked on a phone)
7. What to do this week: the five titles, then "See what to do and why"
8. Closing band and "Talk to Hoplite" button, the same as on every edition page
9. Footer: unsubscribe link and company address

Each story's line is one or two sentences, 30 words at most.

## How it is built

- **Outlook for Windows.** Tables and inline styles only, 600 px wide. Every colour sits on the table cell as well as in the style, because Outlook for Windows ignores most modern CSS.
- **Dark design in dark mode.** Every image has the black background baked in, so no image becomes a white box when a mail app recolours for dark mode.
- **Fonts.** Plus Jakarta Sans and DM Sans, the same as the website, load in Apple Mail, the iPhone and Outlook for Mac. Gmail and Outlook for Windows do not allow web fonts and show Helvetica or Arial; the layout holds either way.
- **Phones.** The two story cards sit side by side on a computer and stack on a phone.
- **Size.** About 26 KB of HTML, well under the 102 KB point where Gmail cuts emails off.
- **Images.** About 200 KB in total, each made at twice its shown size so it stays sharp on phones.

## Before the first send

- **Unsubscribe link.** Replace `{{unsubscribe_url}}` (the `UNSUBSCRIBE` line in `build_email.py`) with the email provider's own unsubscribe tag.
- **Postal address.** US law (CAN-SPAM) asks for a full postal address in every marketing email. The footer shows "Minneapolis, MN" for now; put the full address in the `ADDRESS` line.
- **Links.** "Read it on the web", the story links and "All editions" point at the design prototype. Point them at the live edition pages.
- **Images.** They load from `img/` next to the file. For a real send, put them on the website or the email provider and build with that address:

  ```bash
  python3 email/build_email.py --img-base https://YOUR-HOST/bts/email/img/
  ```

- **Test in real mail apps.** It has been checked in a browser at computer and phone widths only. Send test emails to Gmail (web and phone), Outlook for Windows, Outlook for Mac and the iPhone, or run it through a testing service (Litmus or Email on Acid), before the first Monday send.

## Each week

1. Put the new edition's headlines, one line per story, action titles and photo paths in the content section of `build_email.py`.
2. Run `python3 email/build_email.py`. It crops and fades the photos and writes `bts-email.html`.
3. Paste the HTML into the email provider as a custom code email. The subject line is in `SUBJECT`; the preview line in the inbox is `PREHEADER`.
