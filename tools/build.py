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
           ("Si të marr ofertë ose mostër?", "Telefononi +355 68 20 78 005 ose shkruani te aeishpk2003@yahoo.com. Shënoni vëllimin (m³) dhe vendin e dorëzimit.")],
    "en": [("What is expanded vermiculite?", "A naturally layered mineral. Rapid heating turns the water between its layers into vapour, which forces them apart. The granules are light and hold water."),
           ("What is the difference between Grade 2 and Grade 3?", "Grade 2: 1–2.8 mm. Grade 3: 2–5 mm. Grade names are not millimetre sizes, so ask for the measured grading and test a sample."),
           ("Where is it produced?", "At the Agrekal Balkan (A.E.I shpk) plant on Rruga Pushimi i Shoferit, Fier-Shegan, near Lushnje, Albania."),
           ("How do I get a quote or a sample?", "Call +355 68 20 78 005 or email aeishpk2003@yahoo.com. Include the volume (m³) and the delivery place.")],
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

def head(lang, m=None, alt=("/", "/en/"), ld=None):
    m = m or META[lang]
    return f"""<title>{m['title']}</title>
<meta name="description" content="{m['desc']}">
<link rel="canonical" href="{BASE}{m['path']}">
<link rel="alternate" hreflang="sq" href="{BASE}{alt[0]}">
<link rel="alternate" hreflang="en" href="{BASE}{alt[1]}">
<link rel="alternate" hreflang="x-default" href="{BASE}{alt[0]}">
<link rel="icon" href="{{{{ROOT}}}}favicon.png" type="image/png"><link rel="apple-touch-icon" href="{{{{ROOT}}}}apple-touch-icon.png">
<link rel="preload" href="{{{{ROOT}}}}fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
<meta property="og:type" content="website"><meta property="og:site_name" content="Agrekal Balkan">
<meta property="og:title" content="{m['title']}"><meta property="og:description" content="{m['desc']}">
<meta property="og:url" content="{BASE}{m['path']}"><meta property="og:locale" content="{m['locale']}">
<meta name="theme-color" content="#F2F4EC">
{ld if ld is not None else jsonld(lang)}"""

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

PRODPATH = {"sq": {2: "produkte/grada-2/", 3: "produkte/grada-3/"}, "en": {2: "products/grade-2/", 3: "products/grade-3/"}}
ROBOTS_META = "" if INDEXABLE else '<meta name="robots" content="noindex, nofollow">'
for lang, out, root in (("sq", "index.html", ""), ("en", "en/index.html", "../")):
    h = TPL.replace("{{HEAD}}", head(lang)).replace("{{ROBOTS}}", ROBOTS_META)
    h = pick_lang(h, lang)
    h = (h.replace("{{LANG}}", lang).replace("{{ROOT}}", root)
          .replace("{{SQ_URL}}", root or "./").replace("{{EN_URL}}", (root or "") + "en/")
          .replace("{{CUR_SQ}}", 'aria-current="page"' if lang == "sq" else "")
          .replace("{{CUR_EN}}", 'aria-current="page"' if lang == "en" else "")
          .replace("{{PRIV}}", "privatesia/" if lang == "sq" else "en/privacy/")
          .replace("{{HOME}}", "").replace("{{P2}}", PRODPATH[lang][2]).replace("{{P3}}", PRODPATH[lang][3]))
    assert "{{" not in h, re.findall(r"\{\{[^}]*\}\}", h)[:5]
    write(out, h)


# product pages: /produkte/grada-N/ (sq) and /en/products/grade-N/ (en)
PROD = {2: ("1 – 2.8 mm", "1–2.8 mm"), 3: ("2 – 5 mm", "2–5 mm")}
DESC = {
 "sq": ["Vermikuliti ka përdorim të gjerë, kryesisht si substrat bazë në përzierje me torfë, perlit dhe fibër kokosi.",
        "Lënda e parë zgjerohet me temperaturë të lartë në fabrikën tonë në Fier-Shegan.",
        "Vermikuliti është material izolues i njohur, nuk digjet dhe nuk lëshon gazra toksikë."],
 "en": ["Vermiculite has a wide range of uses, mainly as a base substrate in blends with peat, perlite and coconut fibre.",
        "The raw vermiculite is expanded at high temperature in our plant in Fier-Shegan.",
        "Vermiculite is a well-known insulating material. It is non-flammable and does not release toxic gases."],
}
L = {
 "sq": dict(name="Vermikulit i zgjeruar Grada {g}", short="Vermikulit Grada {g}", home="Kryefaqja", prods="Produktet", size="Madhësia e granulës",
            mat="Materiali", matv="Vermikulit i zgjeruar", made="Prodhuar në", madev="Fier-Shegan, Shqipëri", other="Shiko edhe Gradën {o}",
            quote="Kërko ofertë", sample="Kërko mostër", call="Telefononi", guide="Udhëzuesi (PDF)", back="Kthehu te produktet",
            title="Vermikulit Grada {g} ({mm}) | Agrekal Balkan", desc="Vermikulit i zgjeruar Grada {g}, granula {mm}, prodhuar nga Agrekal Balkan në Fier-Shegan, Shqipëri. Për substrate me torfë, perlit dhe kokos. Kërkoni ofertë ose mostër.", locale="sq_AL"),
 "en": dict(name="Expanded vermiculite Grade {g}", short="Vermiculite Grade {g}", home="Home", prods="Products", size="Granule size",
            mat="Material", matv="Expanded vermiculite", made="Made in", madev="Fier-Shegan, Albania", other="See also Grade {o}",
            quote="Request a quote", sample="Request a sample", call="Call", guide="Customer guide (PDF)", back="Back to products",
            title="Vermiculite Grade {g} ({mm}) | Agrekal Balkan", desc="Expanded vermiculite Grade {g}, granule size {mm}, made by Agrekal Balkan in Fier-Shegan, Albania. For substrates with peat, perlite and coconut fibre. Request a quote or a sample.", locale="en_GB"),
}
s_main, e_main = TPL.index('<main id="main">'), TPL.index("</main>") + len("</main>")
for lang in ("sq", "en"):
    for g, (mm_disp, mm) in PROD.items():
        o = 3 if g == 2 else 2
        t = L[lang]
        path = "/" + ("en/" if lang == "en" else "") + PRODPATH[lang][g]
        alt = ("/" + PRODPATH["sq"][g], "/en/" + PRODPATH["en"][g])
        root = "../../" if lang == "sq" else "../../../"
        homerel = root + ("en/" if lang == "en" else "")
        name = t["name"].format(g=g)
        m = dict(title=t["title"].format(g=g, mm=mm), desc=t["desc"].format(g=g, mm=mm), path=path, locale=t["locale"])
        ld = json.dumps({"@context": "https://schema.org", "@type": "Product", "name": name, "image": BASE + f"/img/grade-{g}.webp",
                         "description": " ".join(DESC[lang]), "material": "Vermiculite", "url": BASE + path,
                         "brand": {"@type": "Brand", "name": "Agrekal Balkan"},
                         "manufacturer": {"@type": "Organization", "@id": BASE + "/#org", "name": "Agrekal Balkan"},
                         "additionalProperty": {"@type": "PropertyValue", "name": t["size"], "value": mm}}, ensure_ascii=False)
        ld = f'<script type="application/ld+json">{ld}</script>'
        subj = f"Agrekal Balkan · {t['short'].format(g=g)}"
        main = f"""<main id="main"><div class="wrap">
<nav class="crumbs" aria-label="Breadcrumb"><a href="{homerel}">{t['home']}</a> › <a href="{homerel}#grades">{t['prods']}</a> › <span aria-current="page">{t['short'].format(g=g)}</span></nav>
<article class="pp">
  <div class="pic"><img src="{root}img/grade-{g}.webp" width="800" height="600" decoding="async" fetchpriority="high" alt="{name}"></div>
  <div>
    <h1>{name}</h1>
    <p class="size">{mm_disp}</p>
    {"".join(f"<p>{x}</p>" for x in DESC[lang])}
    <dl><dt>{t['size']}</dt><dd>{mm_disp}</dd><dt>{t['mat']}</dt><dd>{t['matv']}</dd><dt>{t['made']}</dt><dd>{t['madev']}</dd></dl>
    <div class="acts"><a class="btn go" href="{homerel}#contact">{t['quote']}</a><a class="btn line2" href="{homerel}#contact">{t['sample']}</a></div>
    <div class="acts2"><a class="btn line2" href="tel:+355682078005">{t['call']}: +355 68 20 78 005</a><a class="btn line2" href="mailto:{EMAIL}?subject={subj.replace(' ', '%20')}">Email</a><a class="btn line2" href="{root}guide.pdf" type="application/pdf">{t['guide']}</a></div>
    <p class="links2"><a class="back" href="{homerel}#grades">‹ {t['back']}</a><a class="back" href="../{PRODPATH[lang][o].split('/')[1]}/">{t['other'].format(o=o)}</a></p>
  </div>
</article></div></main>"""
        h = TPL[:s_main] + main + TPL[e_main:]
        h = h.replace("{{HEAD}}", head(lang, m, alt, ld)).replace("{{ROBOTS}}", ROBOTS_META)
        h = pick_lang(h, lang)
        sq_url = root + PRODPATH["sq"][g]; en_url = root + "en/" + PRODPATH["en"][g]
        h = (h.replace("{{LANG}}", lang).replace("{{ROOT}}", root).replace("{{SQ_URL}}", sq_url).replace("{{EN_URL}}", en_url)
              .replace("{{CUR_SQ}}", 'aria-current="page"' if lang == "sq" else "").replace("{{CUR_EN}}", 'aria-current="page"' if lang == "en" else "")
              .replace("{{PRIV}}", "privatesia/" if lang == "sq" else "en/privacy/").replace("{{HOME}}", homerel)
              .replace("{{P2}}", homerel + PRODPATH[lang][2]).replace("{{P3}}", homerel + PRODPATH[lang][3]))
        assert "{{" not in h, re.findall(r"\{\{[^}]*\}\}", h)[:5]
        write(("en/" if lang == "en" else "") + PRODPATH[lang][g] + "index.html", h)

# privacy pages (short, factual)
PRIV = {
 "sq": ("Privatësia", "Kthehu te faqja", "", [
   "Kjo faqe nuk vendos cookies të veta dhe nuk përdor analitikë ose reklama. Shkronjat ngarkohen nga vetë faqja.",
   "Kur shtypni telefon ose email, hapet aplikacioni përkatës dhe mesazhi juaj shkon te ai shërbim.",
   "Faqja shfaq një hartë Google. Kur ajo ngarkohet, Google merr vizitën tuaj.",
   "Formulari nuk dërgon asgjë vetë: ai hap emailin tuaj me tekstin e kërkesës.",
   "Përgjegjës: A.E.I shpk (Agrekal Balkan), Fier-Shegan, Shqipëri · aeishpk2003@yahoo.com · +355 68 20 78 005."]),
 "en": ("Privacy", "Back to the site", "../../", [
   "This site sets no cookies of its own and uses no analytics or ads. Fonts are served by the site itself.",
   "When you tap phone or email, that app opens and your message goes to that service.",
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
for _old, _up in (("a/index.html", "../"), ("b/index.html", "../"), ("b/en/index.html", "../../en/"), ("c/index.html", "../"), ("c/en/index.html", "../../en/")):
    write(_old, f"""<!doctype html><html lang="sq"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url={_up}"><link rel="canonical" href="{BASE}/"><title>Agrekal Balkan</title></head><body><a href="{_up}">Agrekal Balkan</a></body></html>""")
PROD_URLS = "".join(f'<url><loc>{BASE}{p}</loc><xhtml:link rel="alternate" hreflang="sq" href="{BASE}/{PRODPATH["sq"][g]}"/><xhtml:link rel="alternate" hreflang="en" href="{BASE}/en/{PRODPATH["en"][g]}"/></url>' + chr(10) for g in (2, 3) for p in ("/" + PRODPATH["sq"][g], "/en/" + PRODPATH["en"][g]))
write("sitemap.xml", f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">
<url><loc>{BASE}/</loc><xhtml:link rel="alternate" hreflang="sq" href="{BASE}/"/><xhtml:link rel="alternate" hreflang="en" href="{BASE}/en/"/></url>
<url><loc>{BASE}/en/</loc><xhtml:link rel="alternate" hreflang="sq" href="{BASE}/"/><xhtml:link rel="alternate" hreflang="en" href="{BASE}/en/"/></url>
{PROD_URLS}
""")
write("robots.txt", (f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n") if INDEXABLE else "User-agent: *\nDisallow: /\n")
write("llms.txt", f"""# Agrekal Balkan

> Agrekal Balkan (legal entity A.E.I shpk) produces expanded vermiculite at its plant in Fier-Shegan, near Lushnje, Albania. Part of the Agrekal group.

## Facts
- Product: thermally expanded vermiculite, Grade 2 (particle size 1–2.8 mm) and Grade 3 (2–5 mm).
- Uses: nursery and growing-media mixes, seed covering and rooting blends; protective packaging and industrial carriers; lightweight plasters and screeds (not a replacement for structural concrete).
- Grade names are not millimetre sizes; buyers should ask for the measured grading and test a sample.
- Address: Rruga Pushimi i Shoferit, Fier-Shegan, Fier county, Albania.
- Contact: +355 68 20 78 005 (phone), {EMAIL}. Languages: Albanian, English.

## Pages
- [Albanian / Shqip]({BASE}/)
- [English]({BASE}/en/)
- [Customer guide (PDF, English)]({BASE}/guide.pdf)
""")
print("built", "INDEXABLE" if INDEXABLE else "preview/noindex", BASE)
