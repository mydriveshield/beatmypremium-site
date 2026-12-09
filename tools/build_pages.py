#!/usr/bin/env python3
"""Generate Beat My Premium product landing pages.

Run from the repo root:  python3 tools/build_pages.py
Reads content/products.json and templates/, writes /<slug>/index.html for every product,
/insurance/index.html (hub) and sitemap.xml, then runs tools/build.py to stamp the shared
disclosure partials (site.json + partials/) into every page.

Pages never contain the licensee name: disclosures come only from the include regions.
It refuses to write a page containing an absolute or saving claim (see BANNED).
Output is committed, so Netlify needs no build step.
"""
import datetime, html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://beatmypremium.com.au"
BANNED = [r"\bcheapest\b", r"\bguarantee(d)?\b", r"beat any", r"\bbest price\b", r"\bwe will beat\b", r"\bsave \$", r"—"]

def read(p): return (ROOT / p).read_text(encoding="utf-8")
def esc(s): return html.escape(s, quote=True)
def fill(tpl, ctx):
    out = re.sub(r"\{\{(\w+)\}\}", lambda m: ctx[m.group(1)] if m.group(1) in ctx else m.group(0), tpl)
    left = re.findall(r"\{\{(\w+)\}\}", out)
    if left: sys.exit(f"Unfilled placeholders: {sorted(set(left))}")
    return out

def main():
    products = json.loads(read("content/products.json"))
    by_slug = {p["slug"]: p for p in products}
    version = datetime.date.today().strftime("%Y%m%d")
    gaw = ('<aside class="gaw" role="note"><b>General advice only.</b> <!-- include:general-advice-warning --><!-- /include:general-advice-warning -->'
           " Cover and pricing depend on the insurer's assessment and the policy wording, and we cannot promise a lower premium.</aside>")
    page_tpl, form_tpl = read("templates/product-page.html"), read("templates/enquiry-form.html")
    link = lambda p: f'<a href="/{p["slug"]}/">{esc(p["nav"])}</a>'
    nav_links = "".join(link(p) for p in products)
    foot_b = "".join(link(p) for p in products if p["group"] == "business")
    foot_p = "".join(link(p) for p in products if p["group"] == "property")
    shell = dict(version=version, nav_links=nav_links, footer_business=foot_b, footer_property=foot_p)

    def write(slug, title, meta, body, jsonld, cta):
        doc = fill(page_tpl, dict(shell, seo_title=esc(title), meta_description=esc(meta), slug=slug,
                                  body=body, jsonld=json.dumps(jsonld, ensure_ascii=False), nav_cta=cta))
        for pat in BANNED:
            m = re.search(pat, doc, re.I)
            if m: sys.exit(f"{slug}: banned phrase '{m.group(0)}' found")
        out = ROOT / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(doc, encoding="utf-8")
        print("wrote", out.relative_to(ROOT))

    for p in products:
        company = '<label>Business or company name<input name="company" autocomplete="organization"></label>' if p["company"] else '<input type="hidden" name="company" value="">'
        form = fill(form_tpl, dict(form_heading=esc(p["form_heading"]), product_type=esc(p["product_type"]),
                                   company_field=company, message_label=esc(p["msg"]), message_placeholder=esc(p["ph"])))
        ul = lambda xs: "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in xs) + "</ul>"
        cards = "".join(f'<div class="card"><h3>{esc(a)}</h3><p>{esc(b)}</p></div>' for a, b in p["covers"])
        faqs = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in p["faqs"])
        related = "".join(f'<li><a href="/{s}/">{esc(by_slug[s]["nav"])}</a></li>' for s in p["related"])
        name = p["nav"].lower()
        body = f'''<section class="hero"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/insurance/">Insurance</a> / <span aria-current="page">{esc(p["nav"])}</span></nav>
<span class="eyebrow">{esc(p["nav"])}</span>
<h1>{esc(p["h1"])}</h1>
<p class="lead">{esc(p["lead"])}</p>
<div class="hero-actions"><a href="#enquire" class="btn btn-amber">Try to beat my premium</a><a href="#how" class="btn btn-ghost">How it works</a></div>
<ul class="ticks">{"".join(f"<li>{esc(t)}</li>" for t in p["ticks"])}</ul>
</div></section>
<div class="wrap grid">
<div class="content">
<h2>Who it is for</h2>{ul(p["who"])}
<h2>What {esc(name)} can cover</h2><div class="cards">{cards}</div><p class="note">{esc(p["cover_note"])}</p>
<h2>What to check in your current policy</h2><p>These are common areas where policies differ. An authorised representative will go through them with you.</p>{ul(p["check"])}
<h2 id="how">{"How it works"}</h2>
<ol class="steps"><li><b>Send us your current cover.</b> Use the form on this page, and reply to our email with your schedule or renewal notice if you have it.</li><li><b>An authorised representative reviews it.</b> They contact you by the method you choose, ask what they need to know about your situation, and approach insurers.</li><li><b>You decide.</b> If they can offer an alternative, you get the details and the policy documents to read. If they cannot beat your current premium, they will tell you. No obligation either way.</li></ol>
<h2>What to have ready</h2>{ul(p["need"])}
<h2>Common questions</h2><div class="faq">{faqs}</div>
<h2>Other insurance we arrange</h2><ul class="related">{related}<li><a href="/insurance/">All insurance</a></li></ul>
{gaw}
</div>
{form}
</div>'''
        jsonld = [
            {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Insurance", "item": SITE + "/insurance/"},
                {"@type": "ListItem", "position": 3, "name": p["nav"], "item": f"{SITE}/{p['slug']}/"}]},
            {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faqs"]]},
        ]
        write(p["slug"], p["seo_title"], p["meta"], body, jsonld, "Enquire")

    # hub
    tiles = "".join(f'<a href="/{p["slug"]}/"><h2>{esc(p["nav"])}</h2><p>{esc(p["meta"].split(". ")[0])}.</p></a>' for p in products)
    hub_body = f'''<section class="hero"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <span aria-current="page">Insurance</span></nav>
<span class="eyebrow">Insurance we arrange</span>
<h1>Business, property and home insurance, reviewed by an authorised representative</h1>
<p class="lead">Choose your cover. Send us your current policy or renewal notice and an authorised representative will try to beat your premium. No obligation.</p>
</div></section>
<div class="wrap"><div class="hub">{tiles}</div>{gaw}<p style="height:56px"></p></div>'''
    hub_ld = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Insurance", "item": SITE + "/insurance/"}]}
    write("insurance", "Business, Property and Home Insurance | Beat My Premium",
          "Business packs, public liability, professional indemnity, truck, commercial property, landlord, home, strata and trade insurance, reviewed by an authorised representative.",
          hub_body.replace('href="#enquire"', 'href="/#quote"'), hub_ld, "Get a quote")
    # the hub has no form: point its header button at the homepage form
    hub = ROOT / "insurance" / "index.html"
    hub.write_text(hub.read_text(encoding="utf-8").replace('href="#enquire" class="btn btn-amber btn-sm"', 'href="/#quote" class="btn btn-amber btn-sm"'), encoding="utf-8")

    urls = [""] + ["insurance"] + [p["slug"] for p in products]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{SITE}/{u + '/' if u else ''}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    (ROOT / "sitemap.xml").write_text(sm, encoding="utf-8")
    print("wrote sitemap.xml")
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "tools" / "build.py")], check=True)

if __name__ == "__main__":
    main()
