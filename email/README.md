# Behind the Shield: Monday email

The edition as an email. It carries the whole brief, in the same order as the edition page, so a reader can finish it in the inbox. "Read it on the web" at the top opens the same edition on the website.

`bts-email.html` is a finished sample, built from the November 16 edition. `build_email.py` makes it; the content for each edition is at the top of that file.

## Order

1. "Read it on the web" link
2. Hoplite and Behind the Shield logos
3. Edition photo, headline (closing phrase in orange italic), date, read time, tags
4. Standfirst and "In this edition"
5. Top story: text, three key numbers, "Our read"
6. Stories 2 and 3, each with its photo and two numbers
7. What to do this week
8. The market in six numbers, with sources
9. Previous edition and "All editions"
10. Closing band and "Talk to Hoplite" button, the same as on every edition page
11. Footer: unsubscribe link and company address

## How it is built

- **Outlook for Windows.** Tables and inline styles only, 600 px wide. Every colour sits on the table cell as well as in the style, because Outlook for Windows ignores most modern CSS.
- **Dark design in dark mode.** Every image has the black background baked in, so no image becomes a white box when a mail app recolours for dark mode.
- **Fonts.** Plus Jakarta Sans and DM Sans, the same as the website, load in Apple Mail, the iPhone and Outlook for Mac. Gmail and Outlook for Windows do not allow web fonts and show Helvetica or Arial; the layout holds either way.
- **Phones.** Paired columns (numbers, previous edition) sit side by side on a computer and stack on a phone.
- **Size.** About 50 KB of HTML. Gmail cuts emails off at 102 KB, so there is room, but very long editions should be checked.
- **Images.** About 380 KB in total, each made at twice its shown size so it stays sharp on phones.

## Before the first send

- **Unsubscribe link.** Replace `{{unsubscribe_url}}` (the `UNSUBSCRIBE` line in `build_email.py`) with the email provider's own unsubscribe tag.
- **Postal address.** US law (CAN-SPAM) asks for a full postal address in every marketing email. The footer shows "Minneapolis, MN" for now; put the full address in the `ADDRESS` line.
- **Links.** "Read it on the web", the previous edition and "All editions" point at the design prototype. Point them at the live edition pages.
- **Images.** They load from `img/` next to the file. For a real send, put them on the website or the email provider and build with that address:

  ```bash
  python3 email/build_email.py --img-base https://YOUR-HOST/bts/email/img/
  ```

- **Test in real mail apps.** It has been checked in a browser at computer and phone widths only. Send test emails to Gmail (web and phone), Outlook for Windows, Outlook for Mac and the iPhone, or run it through a testing service (Litmus or Email on Acid), before the first Monday send.

## Each week

1. Put the new edition's text, numbers and photo paths in the content section of `build_email.py`.
2. Run `python3 email/build_email.py`. It crops and fades the photos and writes `bts-email.html`.
3. Paste the HTML into the email provider as a custom code email. The subject line is in `SUBJECT`; the preview line in the inbox is `PREHEADER`.
