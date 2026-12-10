# beatmypremium-site

Source for https://beatmypremium.com.au. Static HTML, served by Netlify project `layden-ins-brokers`, deployed on every push to `main`.

## Licensing disclosures live in one place

Every AR/AFSL disclosure, the FSG link and the general advice warning come from `site.json` plus `partials/`:

| Partial | What it renders |
|---|---|
| `partials/licence-line.html` | trading name, AR and licensee sentence |
| `partials/general-advice-warning.html` | general advice warning with FSG link |
| `partials/fsg-link.html` | the single FSG link |
| `partials/footer-disclosure.html` | full "Important Information" block |
| `partials/footer-bottom.html` | copyright line, privacy and FSG links |

Mark a region in any page:

```html
<!-- include:footer-disclosure --><!-- /include:footer-disclosure -->
```

then run `python3 tools/build.py` and commit the result. `python3 tools/build.py --check` fails if any page is stale.

A licensee or entity change is one edit to `site.json` and a rebuild. Never type the licensee name into body copy.

## Rules

Nothing on the site may give personal advice, recommend a product or insurer, state a premium or promise a saving. No "cheapest", "guaranteed" or "beat any premium". Every public page is subject to licensee approval.

## Product landing pages

`content/products.json` holds the copy for each product page. `templates/` holds the page and enquiry form layout.

```
python3 tools/build_pages.py
```

writes `/<product>/index.html`, `/insurance/index.html` and `sitemap.xml`, then runs `tools/build.py` to stamp the disclosure partials. It stops if a page contains "cheapest", "guarantee", "beat any", "best price", "we will beat", "save $" or an em dash. Tracking for every page is in `partials/tracking.html`.

Product page enquiry forms post to the n8n webhook `bmp-quote-lead-v3` (n8n workflow "BMP website lead v3"). The homepage form still posts to `bmp-quote-lead` (v2, handles document uploads) with the contact method the person chose and their consent (wording, time and page).
