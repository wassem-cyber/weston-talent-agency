# Weston Talent Agency — site, hosting, and email

Static marketing site for the talent agency. Lives at the repo root and is completely
independent of the Firebase project in the rest of this repo.

```
  
  index.html            Homepage — positioning, six departments, brand pitch, signing path
  representation.html   Departments in depth + how to submit for representation
  brands.html           Brand Partnerships desk + the brand inquiry form
  agency.html           About the agency, the four standing rules, the office
  contact.html          Department emails, address, general inquiry form
  thanks.html           Form success page (both forms post here)
  404.html              Not found
  assets/               gallery.css, site.js, favicon.svg
  robots.txt, sitemap.xml
netlify.toml            Netlify config (repo root) — publishes the `agency/` directory only
```

No build step, no dependencies, no framework. Open `agency/index.html` in a browser
or run `python3 -m http.server` inside `agency/` to preview locally.

---

## Hosting: use Netlify, not Firebase

Firebase *could* host this, but it should not. The `sensible-commerce` Firebase project is
the live ordering and payment system, and `.github/workflows/deploy.yml` redeploys Cloud
Functions on every merge to `main`. Putting an unrelated marketing site in that pipeline
means a typo fix on agency copy redeploys the code that takes money. Netlify keeps the two
businesses in separate blast radii.

Netlify also gives three things this site needs for free:

- **Netlify Forms** — the two inquiry forms work with no backend at all. On Firebase the
  same forms need a Cloud Function plus SMTP credentials.
- **Automatic TLS** and a global CDN on a custom domain.
- **Deploy previews** — every branch gets a URL to review before it goes live.

### Deploying

1. In Netlify: **Add new site → Import an existing project → GitHub →** this repository.
2. Netlify reads `netlify.toml` at the repo root, so leave build settings alone:
   build command empty, publish directory `agency`.
3. Set the production branch to `main` (or to this feature branch to soft-launch first).
4. Deploy. The site is live on a `*.netlify.app` URL immediately.
5. **Domain →** add `westontalent.com` as the custom domain, then point the registrar at
   Netlify DNS (or add the `A` / `CNAME` records Netlify shows). TLS provisions itself
   within a few minutes. Set `www` to redirect to the apex, or the reverse — pick one and
   stay with it, so links and email signatures never disagree.

   Weston is misheard as *Western* constantly. If `westerntalent.com` is free, it is worth
   holding as a redirect.

### Form notifications

Both forms (`brand-inquiry` on `/brands.html`, `general-inquiry` on `/contact.html`) are
already wired with `data-netlify="true"`, a `form-name` hidden field, a honeypot, and a
redirect to `/thanks.html`. After the first deploy:

**Site configuration → Forms → Form notifications → Add notification → Email notification**,
one for each form. Point `brand-inquiry` at `brands@` and `general-inquiry` at `info@`.
Submissions are also stored in the Netlify dashboard, so nothing is lost if email breaks.

Free tier covers 100 submissions/month. Spam is filtered by the honeypot; enable reCAPTCHA
in the same panel if bots ever get through.

---

## Email: Zoho or Google

Nothing about the site depends on this choice — Netlify Forms will deliver to any address.
This is only about where the human mailboxes live.

| | Zoho Mail | Google Workspace |
|---|---|---|
| Cost | Mail Lite ~$1/user/mo (annual); free tier for 5 users, webmail only | ~$7–8/user/mo |
| Setup | Add domain, verify, swap MX records | Add domain, verify, swap MX records |
| Fit | Clean separation — the agency is its own company with its own inbox | Everything lands in the Gmail you already live in |

**Recommendation: Zoho Mail Lite.** The agency is a separate company from the bakery and
should have its own mail, its own billing and its own password. At roughly a dollar a month
per address that separation is nearly free, and it avoids entangling the new company with
the Google account that currently holds the `info@sensibleedibles.com` SMTP login the
ordering system authenticates through (see `REBRAND-CUTOVER.md`).

**Choose Google Workspace instead if** you want the agency mail in the same inbox you check
all day. If you already pay for Workspace, you can add `westontalent.com` as a *secondary
domain* and run the addresses as free aliases on your existing user rather than paying for
a second seat.

Either way, set up SPF, DKIM and DMARC from the provider's console before sending mail —
cold outreach from a brand-new domain with no auth records goes straight to spam.

### Addresses the site already references

| Address | Used for |
|---|---|
| `info@` | General — footer, homepage, 404 |
| `brands@` | Brand Partnerships desk — the important one |
| `submissions@` | Talent seeking representation |
| `press@` | Press inquiries |
| `careers@` | Hiring |
| `accounts@` | Invoicing and commission statements |

**The site publishes none of these addresses.** Every route to the agency is the contact
form, so the mailboxes cannot be harvested by scrapers and the inbox stays clean. The
addresses only need to exist as destinations for the Netlify form notifications you set up
above — and `info@` alone, with the rest as aliases, is enough to start.

---

## Before launch — two things to replace

1. **Phone number.** `+1 212 555 0137` is a placeholder and appears in the footer,
   `brands.html`, `contact.html` and `thanks.html`. It is a 555 number, so it does not
   ring anywhere. Replace it, or delete the phone lines if you would rather be email-only:
   `grep -rn "2125550137\|212 555 0137" .`
2. **Roster and agents.** The site deliberately names no clients and no agents yet, which
   reads as "new and selective" rather than empty. Once there are names, the natural
   additions are a roster page and a short agents list on `agency.html`.

---

## The logo

The marks are **outlined vector paths** drawn from Instrument Serif — not live text — so
they render identically on any machine and depend on no webfont.

| File | Use |
|---|---|
| `assets/logo-wordmark.svg` | WESTON TALENT AGENCY on one line — site header, letterhead, email signature |
| `assets/logo-stacked.svg` | WESTON over TALENT / AGENCY plaque — footer, social, anything square-ish |
| `assets/logo-monogram.svg` | Boxed W — avatars, favicons, small placements |
| `assets/favicon.svg` | Browser tab: paper W on an ink plaque |
| `assets/og.png` | 1200×630 social card, shown when the site is linked |
| `assets/logo/*-ink.svg`, `*-paper.svg` | Fixed-colour copies for anywhere the SVG cannot inherit colour — decks, print, email |

The three main SVGs are filled `currentColor`, so inlined in the page they take the colour
of whatever sits around them — black on the paper header, white on the ink footer, no
second file needed. The `assets/logo/` copies exist because an SVG loaded through
`<img src>` cannot inherit colour and would come out black on black.

**Clear space:** keep at least the height of the "W" free on every side. **Minimum size:**
the wordmark stops being legible below about 120px wide — use the monogram instead.

`tools/make-logo.py` regenerates the whole set. It is parametric, so a name change is a
few minutes of work, not a redraw.

---

## Renaming the agency

The wordmark is generated, not drawn, so a rename is two steps:

```bash
# 1. the text
grep -rl "Weston\|weston" agency/ netlify.toml \
  | xargs sed -i 's/Weston Talent Agency/The New Name/g; s/westontalent/newname/g; s/\bWeston\b/NewName/g'

# 2. the marks — edit the strings at the top of the script, then rerun it
python3 tools/make-logo.py
```

Re-inline the fragments it writes into the page headers and footers, regenerate the
`assets/logo/` colour variants, and re-shoot `assets/og.png`.
