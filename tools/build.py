# -*- coding: utf-8 -*-
"""Build Agrekal Balkan static site from src/template.html.

Run:  python -X utf8 tools/build.py
Output (repo root): index.html (Albanian), en/index.html (English), privatesia/, en/privacy/,
404.html, a/ (redirect for the old preview link), sitemap.xml, robots.txt, llms.txt.

LAUNCH: when the real domain is live, set BASE to it and INDEXABLE = True, rebuild, push.
"""
import json, os, re

BASE = "https://etgar79.github.io/agrekal-balkan-site"   # no trailing slash
INDEXABLE = False                                          # preview: noindex + robots Disallow

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPL = open(os.path.join(ROOT, "src", "template.html"), encoding="utf-8").read()

PHONE, EMAIL = "+355682078005", "aeishpk2003@yahoo.com"
META = {
    "sq": dict(title="Vermikulit i zgjeruar, prodhuar në Shqipëri | Agrekal Balkan",
               desc="Agrekal Balkan (A.E.I shpk) prodhon vermikulit të zgjeruar Grada 2 (1–2.8 mm) dhe Grada 3 (2–5 mm) në Fier-Shegan, pranë Lushnjës. Për fidanishte, paketim dhe ndërtim të lehtë. Kërkoni ofertë ose mostër.",
               path="/", locale="sq_AL"),
    "en": dict(title="Expanded vermiculite made in Albania | Agrekal Balkan",
               desc="Agrekal Balkan (A.E.I shpk) produces Grade 2 (1–2.8 mm) and Grade 3 (2–5 mm) expanded vermiculite in Fier-Shegan, near Lushnje, Albania. For nurseries, packaging and lightweight building. Request a quote or a sample.",
               path="/en/", locale="en_GB"),
}
FAQ = {  # same facts as the visible FAQ (keep in sync with src/template.html)
    "sq": [("Çfarë është vermikuliti i zgjeruar?", "Një mineral natyror me shtresa. Ngrohja e shpejtë e kthen ujin mes shtresave në avull, që i shtyn ato larg. Granulat janë të lehta dhe mbajnë ujë."),
           ("Cila është diferenca mes Gradës 2 dhe Gradës 3?", "Grada 2: 1–2.8 mm. Grada 3: 2–5 mm. Emrat e gradave nuk janë milimetra, ndaj kërkoni granulometrinë e matur dhe provoni një mostër."),
           ("Ku prodhohet?", "Në fabrikën e Agrekal Balkan (A.E.I shpk) në Rrugën Pushimi i Shoferit, Fier-Shegan, pranë Lushnjës, Shqipëri."),
           ("Si të marr ofertë ose mostër?", "Na shkruani në WhatsApp ose Viber, ose telefononi +355 68 20 78 005. Shënoni vëllimin (m³) dhe vendin e dorëzimit.")],
    "en": [("What is expanded vermiculite?", "A naturally layered mineral. Rapid heating turns the water between its layers into vapour, which forces them apart. The granules are light and hold water."),
           ("What is the difference between Grade 2 and Grade 3?", "Grade 2: 1–2.8 mm. Grade 3: 2–5 mm. Grade names are not millimetre sizes, so ask for the measured grading and test a sample."),
           ("Where is it produced?", "At the Agrekal Balkan (A.E.I shpk) plant on Rruga Pushimi i Shoferit, Fier-Shegan, near Lushnje, Albania."),
           ("How do I get a quote or a sample?", "Message us on WhatsApp or Viber, or call +355 68 20 78 005. Include the volume (m³) and the delivery place.")],
}

def jsonld(lang):
    m = META[lang]
    org = {
        "@context": "https://schema.org", "@type": ["LocalBusiness", "Organization"],
        "@id": BASE + "/#org", "name": "Agrekal Balkan", "legalName": "A.E.I shpk",
        "url": BASE + "/", "telephone": PHONE, "email": EMAIL, "logo": BASE + "/img/logo.png",
        "description": m["desc"],
        "address": {"@type": "PostalAddress", "streetAddress": "Rruga Pushimi i Shoferit",
                    "addressLocality": "Fier-Shegan", "addressRegion": "Fier", "addressCountry": "AL"},
        "areaServed": "AL", "knowsLanguage": ["sq", "en"],
        "hasMap": "https://maps.app.goo.gl/Q7Q9gG6rMYpfQ6FN9",
        "parentOrganization": {"@type": "Organization", "name": "Agrekal", "url": "https://www.agrekal.co.il/"},
        "makesOffer": [{"@type": "Offer", "itemOffered": {"@type": "Product", "name": f"Expanded vermiculite Grade {g}",
                        "description": d, "material": "Vermiculite"}} for g, d in (("2", "Particle size 1–2.8 mm"), ("3", "Particle size 2–5 mm"))],
    }
    faq = {"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": lang,
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ[lang]]}
    return "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (org, faq))

def head(lang):
    m = META[lang]
    return f"""<title>{m['title']}</title>
<meta name="description" content="{m['desc']}">
<link rel="canonical" href="{BASE}{m['path']}">
<link rel="alternate" hreflang="sq" href="{BASE}/">
<link rel="alternate" hreflang="en" href="{BASE}/en/">
<link rel="alternate" hreflang="x-default" href="{BASE}/">
<link rel="icon" href="{{{{ROOT}}}}favicon.png" type="image/png"><link rel="apple-touch-icon" href="{{{{ROOT}}}}apple-touch-icon.png">
<link rel="preload" href="{{{{ROOT}}}}fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<meta property="og:type" content="website"><meta property="og:site_name" content="Agrekal Balkan">
<meta property="og:title" content="{m['title']}"><meta property="og:description" content="{m['desc']}">
<meta property="og:url" content="{BASE}{m['path']}"><meta property="og:locale" content="{m['locale']}">
<meta name="theme-color" content="#F2F4EC">
{jsonld(lang)}"""

SPAN = re.compile(r'<span class="([^"]*)">(.*?)</span>', re.S)
def pick_lang(html, lang):
    other = "sq" if lang == "en" else "en"
    def sub(mo):
        cls = mo.group(1).split()
        if other in cls: return ""
        if lang in cls:
            rest = [c for c in cls if c != lang]
            return f'<span class="{" ".join(rest)}">{mo.group(2)}</span>' if rest else mo.group(2)
        return mo.group(0)
    prev = None
    while prev != html:           # nested spans: repeat until stable
        prev, html = html, SPAN.sub(sub, html)
    return re.sub(r"\{\{T:(.*?)\|(.*?)\}\}", lambda mo: mo.group(1) if lang == "en" else mo.group(2), html, flags=re.S)

def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write(text)

ROBOTS_META = "" if INDEXABLE else '<meta name="robots" content="noindex, nofollow">'
for lang, out, root in (("sq", "index.html", ""), ("en", "en/index.html", "../")):
    h = TPL.replace("{{HEAD}}", head(lang)).replace("{{ROBOTS}}", ROBOTS_META)
    h = pick_lang(h, lang)
    h = (h.replace("{{LANG}}", lang).replace("{{ROOT}}", root)
          .replace("{{SQ_URL}}", root or "./").replace("{{EN_URL}}", (root or "") + "en/")
          .replace("{{CUR_SQ}}", 'aria-current="page"' if lang == "sq" else "")
          .replace("{{CUR_EN}}", 'aria-current="page"' if lang == "en" else "")
          .replace("{{PRIV}}", "privatesia/" if lang == "sq" else "en/privacy/"))
    assert "{{" not in h, re.findall(r"\{\{[^}]*\}\}", h)[:5]
    write(out, h)

# design option "pro" (preview only, always noindex): /b/ and /b/en/
for _src, _dir in (("template-pro.html", "b"), ("template-c.html", "c")):
    PRO = os.path.join(ROOT, "src", _src)
    if not os.path.exists(PRO):
        continue
    TPRO = open(PRO, encoding="utf-8").read()
    for lang, out, root, sq, en in (("sq", _dir + "/index.html", "../", "./", "en/"), ("en", _dir + "/en/index.html", "../../", "../", "./")):
        h = TPRO.replace("{{HEAD}}", head(lang)).replace("{{ROBOTS}}", '<meta name="robots" content="noindex, nofollow">')
        h = pick_lang(h, lang)
        h = (h.replace("{{LANG}}", lang).replace("{{ROOT}}", root).replace("{{SQ_URL}}", sq).replace("{{EN_URL}}", en)
              .replace("{{CUR_SQ}}", 'aria-current="page"' if lang == "sq" else "")
              .replace("{{CUR_EN}}", 'aria-current="page"' if lang == "en" else "")
              .replace("{{PRIV}}", "privatesia/" if lang == "sq" else "en/privacy/"))
        assert "{{" not in h, re.findall(r"\{\{[^}]*\}\}", h)[:5]
        write(out, h)

# privacy pages (short, factual)
PRIV = {
 "sq": ("Privatësia", "Kthehu te faqja", "", [
   "Kjo faqe nuk vendos cookies të veta dhe nuk përdor analitikë ose reklama. Shkronjat ngarkohen nga vetë faqja.",
   "Kur shtypni WhatsApp, Viber, telefon ose email, hapet aplikacioni përkatës dhe mesazhi juaj shkon te ai shërbim.",
   "Faqja shfaq një hartë Google. Kur ajo ngarkohet, Google merr vizitën tuaj.",
   "Formulari nuk dërgon asgjë vetë: ai hap emailin tuaj me tekstin e kërkesës.",
   "Përgjegjës: A.E.I shpk (Agrekal Balkan), Fier-Shegan, Shqipëri · aeishpk2003@yahoo.com · +355 68 20 78 005."]),
 "en": ("Privacy", "Back to the site", "../../", [
   "This site sets no cookies of its own and uses no analytics or ads. Fonts are served by the site itself.",
   "When you tap WhatsApp, Viber, phone or email, that app opens and your message goes to that service.",
   "The page shows a Google map. When it loads, Google receives your visit.",
   "The form sends nothing by itself: it opens your email app with your request.",
   "Controller: A.E.I shpk (Agrekal Balkan), Fier-Shegan, Albania · aeishpk2003@yahoo.com · +355 68 20 78 005."]),
}
for lang, out in (("sq", "privatesia/index.html"), ("en", "en/privacy/index.html")):
    title, back, root, paras = PRIV[lang]
    root = root or "../"
    home = root + ("en/" if lang == "en" else "")
    body = "".join(f"<p>{p}</p>" for p in paras)
    write(out, f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">{ROBOTS_META}
<meta name="color-scheme" content="light"><title>{title} | Agrekal Balkan</title><link rel="icon" href="{root}favicon.png" type="image/png">
<style>@font-face{{font-family:Inter;font-weight:400 600;font-display:swap;src:url({root}fonts/inter-latin.woff2) format("woff2")}}body{{font:17px/1.7 Inter,system-ui,sans-serif;background:#F2F4EC;color:#141B16;margin:0;padding:40px 20px}}main{{max-width:680px;margin:auto}}h1{{font-size:34px;margin:0 0 18px}}a{{color:#067A5C;font-weight:600}}p{{margin:0 0 14px}}.skip{{position:absolute;left:-9999px}}.skip:focus{{left:12px;top:8px}}</style></head>
<body><a class="skip" href="#m">{"Kalo te përmbajtja" if lang=="sq" else "Skip to content"}</a><main id="m"><h1>{title}</h1>{body}<p><a href="{home}">{back}</a></p></main></body></html>""")

write("404.html", f"""<!doctype html><html lang="sq"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex">
<title>404 | Agrekal Balkan</title><style>body{{font:18px/1.6 system-ui,sans-serif;background:#F2F4EC;color:#141B16;display:grid;place-items:center;min-height:90vh;margin:0;padding:20px;text-align:center}}a{{color:#067A5C;font-weight:600}}</style></head>
<body><main><h1>404</h1><p>Faqja nuk u gjet. · Page not found.</p><p><a href="{BASE}/">Agrekal Balkan</a></p></main></body></html>""")
write("a/index.html", f"""<!doctype html><html lang="sq"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=../"><link rel="canonical" href="{BASE}/"><title>Agrekal Balkan</title></head><body><a href="../">Agrekal Balkan</a></body></html>""")
write("sitemap.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
<url><loc>{BASE}/</loc><xhtml:link rel="alternate" hreflang="sq" href="{BASE}/"/><xhtml:link rel="alternate" hreflang="en" href="{BASE}/en/"/></url>
<url><loc>{BASE}/en/</loc><xhtml:link rel="alternate" hreflang="sq" href="{BASE}/"/><xhtml:link rel="alternate" hreflang="en" href="{BASE}/en/"/></url>
</urlset>
""")
write("robots.txt", (f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n") if INDEXABLE else "User-agent: *\nDisallow: /\n")
write("llms.txt", f"""# Agrekal Balkan

> Agrekal Balkan (legal entity A.E.I shpk) produces expanded vermiculite at its plant in Fier-Shegan, near Lushnje, Albania. Part of the Agrekal group.

## Facts
- Product: thermally expanded vermiculite, Grade 2 (particle size 1–2.8 mm) and Grade 3 (2–5 mm).
- Uses: nursery and growing-media mixes, seed covering and rooting blends; protective packaging and industrial carriers; lightweight plasters and screeds (not a replacement for structural concrete).
- Grade names are not millimetre sizes; buyers should ask for the measured grading and test a sample.
- Address: Rruga Pushimi i Shoferit, Fier-Shegan, Fier county, Albania.
- Contact: +355 68 20 78 005 (phone, WhatsApp, Viber), {EMAIL}. Languages: Albanian, English.

## Pages
- [Albanian / Shqip]({BASE}/)
- [English]({BASE}/en/)
- [Customer guide (PDF, English)]({BASE}/guide.pdf)
""")
print("built", "INDEXABLE" if INDEXABLE else "preview/noindex", BASE)
