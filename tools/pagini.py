#!/usr/bin/env python3
"""Site-ul Ratres, în engleză (rădăcina) și română (lang/ro/): antetul și subsolul comune, plus textul fiecărei
pagini, din tools/continut/. Folosire: python3 tools/pagini.py"""
import glob
import hashlib
import html
import json
import os
import re
from datetime import date

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(SITE, "tools", "continut")

SITE_URL = "https://ratres.thinkopen.ro"
EMAIL = "contact@thinkopen.ro"
# Versiunea publicată (de schimbat la fiecare versiune nouă) și adresele pachetelor.
VERSION = "0.5.0"
REPO = "https://github.com/ThinkRoot99/Ratres"
RELEASES = f"{REPO}/releases/latest"
APPIMAGE = f"{REPO}/releases/download/v{VERSION}/Ratres-{VERSION}-x86_64.AppImage"
FLATPAKREF = "https://flatpak.thinkopen.ro/io.github.ThinkRoot99.Ratres.flatpakref"

PAGES = {
    "home": ("index.html", "lang/ro/index.html"),
    "docs": ("docs.html", "lang/ro/documentatie.html"),
    "news": ("news.html", "lang/ro/stiri.html"),
    "privacy": ("privacy.html", "lang/ro/confidentialitate.html"),
}
FEEDS = {"en": "news.xml", "ro": "lang/ro/stiri.xml"}
NAV = {"en": [("docs", "Docs"), ("news", "News")], "ro": [("docs", "Documentație"), ("news", "Știri")]}
TEXTE = {
    "home": {"en": ("Ratres: everything you own, exactly where you left it", "The personal catalogue for people who care about their things: every part, cable and tool, with its picture, its state and its exact place. Free, for Linux, no account."),
             "ro": ("Ratres: tot ce ai, exact unde l-ai lăsat", "Catalogul personal pentru cei care țin la lucrurile lor: fiecare piesă, cablu și sculă, cu poza, starea și locul exact. Liber, pentru Linux, fără cont.")},
    "docs": {"en": ("Documentation · Ratres", "Everything you need to put your things in order with Ratres and find them any time."),
             "ro": ("Documentație · Ratres", "Tot ce-ți trebuie ca să-ți pui lucrurile în ordine cu Ratres și să le găsești oricând.")},
    "news": {"en": ("News · Ratres", "New versions of Ratres, the personal catalogue of your things for Linux, and what changed in each of them."),
             "ro": ("Știri · Ratres", "Versiunile noi ale lui Ratres, catalogul personal al lucrurilor tale pentru Linux, și ce s-a schimbat în fiecare.")},
    "privacy": {"en": ("Privacy · Ratres", "Ratres does not collect anything about you, and this website does not track you."),
                "ro": ("Confidențialitate · Ratres", "Ratres nu adună nimic despre tine, iar site-ul acesta nu te urmărește.")},
}
LUNI = ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie"]


def stiri():
    """Știrile, cele mai noi primele: (data, slug, {limba: (titlu, rezumat, corp)})."""
    out = {}
    for f in sorted(glob.glob(os.path.join(C, "stiri", "*.html"))):
        m = re.match(r"(\d{4}-\d{2}-\d{2})-(.+)\.(en|ro)\.html$", os.path.basename(f))
        text = open(f, encoding="utf-8").read()
        titlu = re.search(r"<!-- titlu: (.*?) -->", text).group(1)
        rezumat = re.search(r"<!-- rezumat: (.*?) -->", text).group(1)
        corp = re.sub(r"<!-- (titlu|rezumat): .*? -->\n?", "", text)
        out.setdefault((m.group(1), m.group(2)), {})[m.group(3)] = (titlu, rezumat, corp)
    return [(d, s, v) for (d, s), v in sorted(out.items(), reverse=True)]


STIRI = stiri()
for d, s, _ in STIRI:
    PAGES["stire:" + s] = (f"news/{s}.html", f"lang/ro/stiri/{s}.html")


def rel(frm, to):
    r = os.path.relpath(os.path.join(SITE, to), os.path.dirname(os.path.join(SITE, frm)))
    return r[: -len("index.html")] or "./" if r.endswith("index.html") else r


def root(frm):
    """Calea relativă de la pagină la rădăcina site-ului („”, „../”, „../../”)."""
    n = frm.count("/")
    return "../" * n


def url_of(path):
    return f"{SITE_URL}/{path[: -len('index.html')] if path.endswith('index.html') else path}"


def amprenta(path):
    with open(os.path.join(SITE, path), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:10]


def data_frumoasa(d, lang):
    y, m, z = map(int, d.split("-"))
    return f"{z} {LUNI[m - 1]} {y}" if lang == "ro" else date(y, m, z).strftime("%-d %B %Y")


def completeaza(text, lang, me):
    A = root(me)
    n = 0 if lang == "en" else 1
    text = re.sub(r"\{L:([a-z:0-9-]+)\}", lambda m: rel(me, PAGES[m.group(1)][n]), text)
    for k, v in {"{A}": A, "{VER}": VERSION, "{APPIMAGE}": APPIMAGE, "{FLATPAKREF}": FLATPAKREF,
                 "{RELEASES}": RELEASES, "{REPO}": REPO, "{EMAIL}": EMAIL}.items():
        text = text.replace(k, v)
    return text


def head(lang, key, title, description, articol=None):
    n, m = (0, 1) if lang == "en" else (1, 0)
    me, other = PAGES[key][n], PAGES[key][m]
    A = root(me)
    ld = ""
    if articol:
        # o știre: articol de blog, cu data, prima imagine din text și cine îl publică
        d, titlu, corp = articol
        poza = re.search(r'<img src="\{A\}([^"]+)"', corp)
        ld = '\n<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "BlogPosting", "headline": titlu, "description": description,
            "datePublished": d, "url": url_of(me), "mainEntityOfPage": url_of(me),
            "image": f"{SITE_URL}/{poza.group(1)}" if poza else f"{SITE_URL}/assets/img/og-{lang}.jpg", "inLanguage": lang,
            "author": {"@type": "Organization", "name": "ThinkOpen", "url": "https://thinkopen.ro/"},
            "publisher": {"@type": "Organization", "name": "ThinkOpen", "url": "https://thinkopen.ro/"},
            "about": {"@type": "SoftwareApplication", "name": "Ratres", "url": SITE_URL + "/"},
        }, ensure_ascii=False) + "</script>"
    if key == "home":
        ld = '\n<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Ratres",
            "operatingSystem": "Linux", "applicationCategory": "UtilitiesApplication", "description": description,
            "url": url_of(me), "image": f"{SITE_URL}/assets/img/og-{lang}.jpg", "softwareVersion": VERSION,
            "license": "https://www.gnu.org/licenses/gpl-3.0.html", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
        }, ensure_ascii=False) + "</script>"
    en, ro = (me, other) if lang == "en" else (other, me)
    acasa = ' data-acasa-en' if key == "home" and lang == "en" else ""
    return f'''<!DOCTYPE html>
<html lang="{lang}"{acasa}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{url_of(me)}">
<link rel="alternate" hreflang="en" href="{url_of(en)}">
<link rel="alternate" hreflang="ro" href="{url_of(ro)}">
<link rel="alternate" hreflang="x-default" href="{url_of(en)}">
<link rel="alternate" type="application/rss+xml" title="{"Ratres news" if lang == "en" else "Știri Ratres"}" href="{rel(me, FEEDS[lang])}">
<link rel="icon" href="{A}assets/img/ratres.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{A}assets/img/apple-touch-icon.png">
<meta name="theme-color" content="#0d1a19">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ratres">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{url_of(me)}">
<meta property="og:image" content="{SITE_URL}/assets/img/og-{lang}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{"en_GB" if lang == "en" else "ro_RO"}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{A}assets/fonts/rs-800.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{A}assets/fonts/fs-400.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{A}assets/css/style.css?v={amprenta("assets/css/style.css")}">
<script src="{A}assets/js/main.js?v={amprenta("assets/js/main.js")}" defer></script>{ld}
</head>'''


def header(lang, key):
    n, m = (0, 1) if lang == "en" else (1, 0)
    me = PAGES[key][n]
    sectiune = "news" if key.startswith("stire:") else key
    links = "".join(f'<a href="{rel(me, PAGES[k][n])}"{" aria-current=\"page\"" if k == sectiune else ""}>{name}</a>' for k, name in NAV[lang])
    alta = rel(me, PAGES[key][m]) + ("?lang=en" if lang == "ro" else "")
    limba = ("ro", "Română") if lang == "en" else ("en", "English")
    sari = "Skip to content" if lang == "en" else "Sari la conținut"
    instal = ("#install", "Install") if lang == "en" else ("#instalare", "Instalează")
    return f'''<a class="sari" href="#continut">{sari}</a>
<header class="sus">
  <div class="w">
    <a class="logo" href="{rel(me, PAGES["home"][n])}"><img src="{root(me)}assets/img/ratres.svg" alt="" width="32" height="32">Ratres</a>
    <nav aria-label="{"Main" if lang == "en" else "Principal"}">{links}</nav>
    <a class="limba" href="{alta}" hreflang="{limba[0]}" lang="{limba[0]}">{limba[1]}</a>
    <a class="pastila" href="{"" if key == "home" else rel(me, PAGES["home"][n])}{instal[0]}">{instal[1]}</a>
  </div>
</header>'''


def footer(lang, key):
    n = 0 if lang == "en" else 1
    me = PAGES[key][n]
    if lang == "en":
        links = [(rel(me, PAGES["docs"][0]), "Docs"), (rel(me, PAGES["news"][0]), "News"), (f"mailto:{EMAIL}", "Contact"),
                 (rel(me, PAGES["privacy"][0]), "Privacy"), (REPO, "Source code"), (rel(me, FEEDS["en"]), "RSS")]
        proiect, legal = "A <a href=\"https://thinkopen.ro/\">ThinkOpen</a> project.", "Ratres is free software, released under the GPL-3.0-or-later licence."
    else:
        links = [(rel(me, PAGES["docs"][1]), "Documentație"), (rel(me, PAGES["news"][1]), "Știri"), (f"mailto:{EMAIL}", "Contact"),
                 (rel(me, PAGES["privacy"][1]), "Confidențialitate"), (REPO, "Codul sursă"), (rel(me, FEEDS["ro"]), "RSS")]
        proiect, legal = "Un proiect <a href=\"https://thinkopen.ro/\">ThinkOpen</a>.", "Ratres este un program liber, sub licența GPL-3.0-or-later."
    nav = "".join(f'<a href="{h}">{t}</a>' for h, t in links)
    return f'''<footer>
  <div class="w">
    <nav aria-label="{"Footer" if lang == "en" else "Subsol"}">{nav}</nav>
    <p>Copyleft <span class="copyleft" aria-hidden="true">©</span> 2026 · Ratres · {proiect}</p>
    <p>{legal}</p>
  </div>
</footer>
</body>
</html>
'''


def ultima_schimbare(path):
    """Ziua în care s-a schimbat ultima dată pagina: din git; azi, dacă are schimbări încă nesalvate."""
    import subprocess
    git = lambda *a: subprocess.run(["git", "-C", SITE, *a], capture_output=True, text=True).stdout.strip()
    if git("status", "--porcelain", "--", path):
        return date.today().isoformat()
    return git("log", "-1", "--format=%cs", "--", path) or date.today().isoformat()


def scrie(path, text):
    full = os.path.join(SITE, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def pagina(lang, key, corp, title, description, lata=False, articol=None):
    me = PAGES[key][0 if lang == "en" else 1]
    corp = completeaza(corp, lang, me)
    main = f'<main id="continut">\n{corp}\n</main>' if lata else f'<main id="continut" class="pagina">\n{corp}\n</main>'
    scrie(me, "\n".join([head(lang, key, title, description, articol), "<body>", header(lang, key), main, footer(lang, key)]))


def citeste(nume):
    return open(os.path.join(C, nume), encoding="utf-8").read()


def sertare(lang):
    """Ultimele trei știri, ca sertare pe prima pagină: versiunea pe plăcuță, titlul, data, rezumatul și prima poză."""
    n = 0 if lang == "en" else 1
    out = []
    for i, (d, s, v) in enumerate([x for x in STIRI if lang in x[2]][:3]):
        titlu, rezumat, corp = v[lang]
        m = re.match(r"Ratres ([\d.]+): (.*)", titlu)
        ver, tit = (m.group(1), m.group(2)[:1].upper() + m.group(2)[1:]) if m else ("", titlu)
        cand = data_frumoasa(d, lang) + (" · " + ("latest", "cea mai nouă")[n] if i == 0 else "")
        poza = re.search(r'<img src="([^"]+)"[^>]*?width="(\d+)" height="(\d+)" alt="([^"]*)"', corp)
        img = f'<img src="{poza.group(1)}" width="{poza.group(2)}" height="{poza.group(3)}" alt="{poza.group(4)}" loading="lazy">' if poza else ""
        citeste_tot = ("Read more →", "Citește știrea →")[n]
        out.append(f'''      <details class="sertar"{" open" if i == 0 else ""}>
        <summary><span class="rama"><b>{ver}</b></span><span><span class="tit">{tit}</span><span class="cand">{cand}</span></span><span class="maner" aria-hidden="true"></span></summary>
        <div class="tava{"" if img else " fara-poza"}"><div><p>{rezumat}</p><p><a href="{{L:stire:{s}}}">{citeste_tot}</a></p></div>{img}</div>
      </details>''')
    return "\n".join(out)


def main():
    for lang in ("en", "ro"):
        pagina(lang, "home", citeste(f"home.{lang}.html").replace("{SERTARE}", sertare(lang)), *TEXTE["home"][lang], lata=True)
        pagina(lang, "docs", citeste(f"docs.{lang}.html"), *TEXTE["docs"][lang])
        pagina(lang, "privacy", citeste(f"privacy.{lang}.html"), *TEXTE["privacy"][lang])
        # știrile: lista și câte o pagină
        n = 0 if lang == "en" else 1
        items = []
        for d, s, v in STIRI:
            if lang not in v:
                continue
            titlu, rezumat, corp = v[lang]
            key = "stire:" + s
            inapoi = ("← All news", "← Toate știrile")[n]
            sus = f'<p><a class="inapoi" href="{{L:news}}">{inapoi}</a></p>\n<p class="data"><time datetime="{d}">{data_frumoasa(d, lang)}</time></p>\n<h1>{titlu}</h1>\n'
            pagina(lang, key, sus + corp, f"{titlu} · Ratres", rezumat, articol=(d, titlu, corp))
            items.append((d, s, titlu, rezumat))
        lista = "\n".join(f'<li><a href="{{L:stire:{s}}}">{t}</a><p><time datetime="{d}">{data_frumoasa(d, lang)}</time>. {r}</p></li>' for d, s, t, r in items)
        h = ("News", "Știri")[n]
        lead = ("New versions of Ratres and what changed in them.", "Versiunile noi ale lui Ratres și ce s-a schimbat în ele.")[n]
        pagina(lang, "news", f'<h1>{h}</h1>\n<p class="lead">{lead}</p>\n<ul class="stiri">\n{lista}\n</ul>', *TEXTE["news"][lang])
        # RSS
        rss = "".join(f"""
  <item><title>{html.escape(t)}</title><link>{url_of(PAGES["stire:" + s][n])}</link><guid>{url_of(PAGES["stire:" + s][n])}</guid>
    <pubDate>{date.fromisoformat(d).strftime("%a, %d %b %Y")} 08:00:00 +0200</pubDate><description>{html.escape(r)}</description></item>""" for d, s, t, r in items)
        scrie(FEEDS[lang], f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel>
  <title>{("Ratres news", "Știri Ratres")[n]}</title><link>{url_of(PAGES["news"][n])}</link>
  <description>{lead}</description><language>{("en", "ro")[n]}</language>{rss}
</channel></rss>
''')
    # 404, robots, sitemap, .htaccess
    scrie("404.html", head("en", "home", "Page not found · Ratres", "This page does not exist.").replace(" data-acasa-en", "").replace('href="assets', 'href="/assets').replace('src="assets', 'src="/assets')
          + '\n<body>\n<main id="continut" class="pagina"><h1>Page not found</h1><p class="lead">This page does not exist, or it has moved. <a href="/">Go to the home page</a>.</p>'
          + '<p class="lead" lang="ro">Pagina nu există sau s-a mutat. <a href="/lang/ro/">Mergi la prima pagină</a>.</p></main>\n</body>\n</html>\n')
    scrie("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n")
    # harta site-ului: fiecare pagină cu ziua ultimei schimbări și perechea ei în cealaltă limbă
    urls = "".join(f"\n  <url><loc>{url_of(p)}</loc><lastmod>{ultima_schimbare(p)}</lastmod>"
                   + "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{url_of(q)}"/>' for l, q in zip(("en", "ro"), PAGES[k]))
                   + "</url>" for k in PAGES for p in PAGES[k])
    scrie("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">{urls}\n</urlset>\n')
    scrie(".htaccess", """# Site-ul Ratres: fișiere statice.
ErrorDocument 404 /404.html
Options -Indexes
AddType image/webp .webp
AddType font/woff2 .woff2
AddType application/rss+xml .xml
# HTTPS și fără „www.”
<IfModule mod_rewrite.c>
  RewriteEngine On
  RewriteCond %{HTTPS} off [OR]
  RewriteCond %{HTTP_HOST} ^www\\. [NC]
  RewriteRule ^ https://ratres.thinkopen.ro%{REQUEST_URI} [L,R=301]
</IfModule>
<IfModule mod_headers.c>
  Header set X-Content-Type-Options "nosniff"
  Header set Referrer-Policy "strict-origin-when-cross-origin"
  Header set Content-Security-Policy "default-src 'self'; img-src 'self' data:; script-src 'self'; style-src 'self'; font-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'none'"
  # foaia de stil și scriptul au amprenta în adresă (?v=…), deci pot sta mult în browser; imaginile, o săptămână
  <FilesMatch "\\.(css|js|woff2)$">
    Header set Cache-Control "public, max-age=31536000, immutable"
  </FilesMatch>
  <FilesMatch "\\.(webp|png|jpg|svg)$">
    Header set Cache-Control "public, max-age=604800"
  </FilesMatch>
</IfModule>
""")
    print("Gata:", sum(len(v) for v in PAGES.values()), "pagini, versiunea", VERSION)


main()
