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
