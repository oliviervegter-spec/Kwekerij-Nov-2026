#!/usr/bin/env python3
"""Bouwt de blog 'Verhalen' van historischfruitnieuwleven.nl.

Gebruik (vanuit de hoofdmap van de repo):  python3 _tools/blog_build.py

- Leest alle verhalen uit blog/posts/*.md (kopje tussen --- met titel, slug, datum,
  samenvatting en bronnen; daaronder de tekst in Markdown).
- Schrijft blog/<slug>/index.html per verhaal en blog/index.html als overzicht.
- Zet de drie nieuwste verhalen op de hoofdpagina tussen <!--BLOG-LATEST--> en <!--/BLOG-LATEST-->.
- Werkt sitemap.xml bij.
- Neemt de opmaak over van een raspagina, zodat de stijl gelijk blijft met de rest van de site.
- Verhalen met een datum in de toekomst worden overgeslagen (zo kun je vooruit inplannen).
"""
import datetime, glob, html, json, os, re, sys
import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://historischfruitnieuwleven.nl"
IMG = SITE + "/images/og-boomgaard.jpg"
MAANDEN = ["januari","februari","maart","april","mei","juni","juli","augustus","september","oktober","november","december"]
esc = html.escape

def nl_datum(d): return f"{d.day} {MAANDEN[d.month-1]} {d.year}"

def lees(f):
    s = open(f, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", s, re.S)
    if not m: sys.exit(f"Geen kopje gevonden in {f}")
    kop, tekst = m.groups()
    meta, bronnen, in_bronnen = {}, [], False
    for line in kop.splitlines():
        if line.startswith("- ") and in_bronnen:
            t, _, u = line[2:].partition(" | ")
            bronnen.append((t.strip(), u.strip())); continue
        k, _, v = line.partition(":")
        k = k.strip(); v = v.strip()
        in_bronnen = (k == "bronnen")
        if k and not in_bronnen: meta[k] = v
    for k in ("titel", "slug", "datum", "samenvatting"):
        if not meta.get(k): sys.exit(f"'{k}' ontbreekt in {f}")
    meta["datum"] = datetime.date.fromisoformat(meta["datum"])
    meta["bronnen"] = bronnen
    meta["html"] = markdown.markdown(tekst.strip())
    meta["woorden"] = len(re.findall(r"\w+", tekst))
    return meta

def opmaak():
    t = open(os.path.join(ROOT, "rassen/judine/index.html"), encoding="utf-8").read()
    fonts = re.search(r'<link rel="preconnect".*?display=swap">', t, re.S).group(0)
    styles = "\n".join(re.findall(r"<style[^>]*>.*?</style>", t, re.S))
    return fonts, styles

EXTRA = """<style id="blog-css">
.artikel{max-width:68ch}
.artikel h2{font-size:clamp(1.5rem,3vw,1.9rem);margin:1.6em 0 .2em}
.artikel p{margin:.85em 0;font-size:1.06rem;line-height:1.65}
.artikel a{color:var(--accent);text-underline-offset:3px}
.meta{color:var(--muted);font-size:.95rem;margin-top:12px}
.bronnen{margin-top:48px;padding:22px 24px;background:var(--paper);border-radius:24px;font-size:.92rem}
.bronnen h2{font-size:1.15rem;margin:0 0 8px}
.bronnen ul{margin:0;padding-left:1.1em;display:grid;gap:6px}
.bronnen a{color:var(--ink)}
.cta{margin-top:40px;display:flex;flex-wrap:wrap;gap:10px}
.lijst{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,320px),1fr));gap:20px;margin-top:clamp(32px,5vw,48px)}
.kaart{background:var(--paper);border-radius:24px;padding:24px;display:grid;gap:8px;align-content:start;text-decoration:none;color:var(--ink)}
.kaart h2{font-size:1.4rem;line-height:1.15}
.kaart p{color:var(--muted);margin:0}
.kaart .lees{color:var(--accent);font-weight:700}
.kaart:hover h2{text-decoration:underline;text-underline-offset:3px}
.others a.kaart{display:grid;border-radius:24px;padding:24px}
</style>"""

def head(fonts, styles, titel, desc, url, depth, og_type, ld):
    up = "../" * depth
    lds = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in ld)
    return f"""<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titel)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="{og_type}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(titel)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{IMG}">
{fonts}
{styles}
{EXTRA}
{lds}
</head>
<body>
<header class="site"><div class="wrap">
  <a class="mark" href="{up}">Historisch Fruit, <i>Nieuw Leven</i></a>
  <a class="back" href="{up}blog/">Alle verhalen</a>
</div></header>
"""

FOOT = """<footer><div class="wrap">© {jaar} Historisch Fruit, Nieuw Leven · Peize</div></footer>
</body>
</html>
"""

def kaart(p, prefix):
    return (f'<a class="kaart" href="{prefix}{p["slug"]}/"><span class="meta">{nl_datum(p["datum"])}</span>'
            f'<h2>{esc(p["titel"])}</h2><p>{esc(p["samenvatting"])}</p><span class="lees">Lees het verhaal</span></a>')

def main():
    vandaag = datetime.date.today()
    posts = [lees(f) for f in sorted(glob.glob(os.path.join(ROOT, "blog/posts/*.md")))]
    slugs = [p["slug"] for p in posts]
    if len(slugs) != len(set(slugs)): sys.exit("Twee verhalen hebben dezelfde slug")
    live = sorted([p for p in posts if p["datum"] <= vandaag], key=lambda p: (p["datum"], p["slug"]), reverse=True)
    fonts, styles = opmaak()
    org = {"@type": "Organization", "name": "Historisch Fruit, Nieuw Leven", "url": SITE + "/"}

    for p in live:
        url = f"{SITE}/blog/{p['slug']}/"
        ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["titel"][:110],
               "description": p["samenvatting"], "datePublished": p["datum"].isoformat(), "image": [IMG],
               "author": org, "publisher": org, "mainEntityOfPage": url, "inLanguage": "nl-NL", "wordCount": p["woorden"]},
              {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                  {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                  {"@type": "ListItem", "position": 2, "name": "Verhalen", "item": SITE + "/blog/"},
                  {"@type": "ListItem", "position": 3, "name": p["titel"], "item": url}]}]
        bron = ""
        if p["bronnen"]:
            items = "".join(f'<li><a href="{esc(u)}" rel="noopener">{markdown.markdown(t)[3:-4]}</a></li>' if u
                            else f"<li>{markdown.markdown(t)[3:-4]}</li>" for t, u in p["bronnen"])
            bron = f'<aside class="bronnen"><h2>Bronnen</h2><ul>{items}</ul></aside>'
        andere = [q for q in live if q["slug"] != p["slug"]][:3]
        meer = (f'<nav class="others" aria-label="Meer verhalen"><h2>Meer verhalen</h2><div class="lijst">'
                + "".join(kaart(q, "../") for q in andere) + "</div></nav>") if andere else ""
        page = head(fonts, styles, f"{p['titel']} | Historisch Fruit, Nieuw Leven", p["samenvatting"], url, 2, "article", ld) + f"""<main class="ras"><div class="wrap">
  <div class="intro">
  <span class="eyebrow">Verhalen uit de boomgaard</span>
  <h1>{esc(p['titel'])}</h1>
  <p class="meta">{nl_datum(p['datum'])} · {max(1, round(p['woorden']/200))} minuten lezen</p>
  </div>
  <article class="artikel">
{p['html']}
  {bron}
  <div class="cta"><a class="btn primary" href="../../#rassen">Bekijk de rassen</a><a class="btn" href="../../#contact">Vraag een boom aan</a></div>
  </article>
  {meer}
</div></main>
""" + FOOT.format(jaar=vandaag.year)
        d = os.path.join(ROOT, "blog", p["slug"]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page)

    # overzicht
    url = SITE + "/blog/"
    ld = [{"@context": "https://schema.org", "@type": "Blog", "name": "Verhalen uit de boomgaard", "url": url, "publisher": org,
           "blogPost": [{"@type": "BlogPosting", "headline": p["titel"][:110], "url": f"{SITE}/blog/{p['slug']}/",
                         "datePublished": p["datum"].isoformat()} for p in live]}]
    desc = "Verhalen over oude appel- en perenrassen, de geschiedenis van de fruitteelt in Nederland en het werk in een kleine fruitboomkwekerij in Peize."
    idx = head(fonts, styles, "Verhalen over oude fruitbomen en fruitteelt | Historisch Fruit, Nieuw Leven", desc, url, 1, "website", ld)
    idx = idx.replace('<a class="back" href="../blog/">Alle verhalen</a>', '<a class="back" href="../#rassen">Alle rassen</a>')
    idx += f"""<main class="ras"><div class="wrap">
  <div class="intro">
  <span class="eyebrow">Verhalen uit de boomgaard</span>
  <h1>Verhalen over oude fruitbomen</h1>
  <p class="lead">Over de rassen die ik kweek, de mensen die ze vonden en de lange geschiedenis van de fruitteelt in Nederland. Elke week een nieuw verhaal.</p>
  </div>
  <div class="lijst">{''.join(kaart(p, '') for p in live)}</div>
</div></main>
""" + FOOT.format(jaar=vandaag.year)
    open(os.path.join(ROOT, "blog/index.html"), "w", encoding="utf-8").write(idx)

    # hoofdpagina
    ip = os.path.join(ROOT, "index.html"); s = open(ip, encoding="utf-8").read()
    blok = "".join(kaart(p, "blog/") for p in live[:3])
    s2, n = re.subn(r"(<!--BLOG-LATEST-->).*?(<!--/BLOG-LATEST-->)", lambda m: m.group(1) + blok + m.group(2), s, flags=re.S)
    if n != 1: sys.exit("Markering <!--BLOG-LATEST--> niet gevonden in index.html")
    if live:
        h = live[0]
        hero = (f'<a class="blogteaser" href="blog/{h["slug"]}/"><span class="bt-ico" aria-hidden="true">&#8220;</span>'
                f'<span><span class="bt-k">Nieuw verhaal</span><span class="bt-t">{esc(h["titel"])}</span></span>'
                f'<span class="bt-a" aria-hidden="true">Lees &rarr;</span></a>')
        s2, n = re.subn(r"(<!--BLOG-HERO-->).*?(<!--/BLOG-HERO-->)", lambda m: m.group(1) + hero + m.group(2), s2, flags=re.S)
        if n != 1: sys.exit("Markering <!--BLOG-HERO--> niet gevonden in index.html")
    open(ip, "w", encoding="utf-8").write(s2)

    # raspagina's: verwijzen naar verhalen die naar dat ras linken
    for rp in glob.glob(os.path.join(ROOT, "rassen/*/index.html")):
        rid = os.path.basename(os.path.dirname(rp))
        rel = [p for p in live if f"rassen/{rid}/" in p["html"]]
        r = open(rp, encoding="utf-8").read()
        r = re.sub(r"<!--BLOG-RAS-->.*?<!--/BLOG-RAS-->\n?", "", r, flags=re.S)
        if rel:
            items = "".join(f'<li><a href="../../blog/{p["slug"]}/">{esc(p["titel"])}</a></li>' for p in rel)
            blok = (f'<!--BLOG-RAS--><section class="rasverhalen"><h2>Verhalen over dit ras</h2><ul>{items}</ul></section>'
                    '<style>.rasverhalen{margin-top:48px}.rasverhalen h2{font-size:1.6rem}.rasverhalen ul{margin:12px 0 0;padding-left:1.1em;display:grid;gap:6px}.rasverhalen a{color:var(--accent);font-weight:700;text-underline-offset:3px}</style><!--/BLOG-RAS-->\n')
            r = r.replace('<nav class="others"', blok + '  <nav class="others"', 1)
        open(rp, "w", encoding="utf-8").write(r)

    # sitemap
    sp = os.path.join(ROOT, "sitemap.xml"); sm = open(sp, encoding="utf-8").read()
    sm = re.sub(r"\s*<url>\s*<loc>https://historischfruitnieuwleven\.nl/blog/[^<]*</loc>.*?</url>", "", sm, flags=re.S)
    urls = [(url, live[0]["datum"] if live else vandaag)] + [(f"{SITE}/blog/{p['slug']}/", p["datum"]) for p in live]
    add = "".join(f"\n  <url>\n    <loc>{u}</loc>\n    <lastmod>{d.isoformat()}</lastmod>\n  </url>" for u, d in urls)
    sm = sm.replace("\n</urlset>", add + "\n</urlset>")
    open(sp, "w", encoding="utf-8").write(sm)

    wacht = [p for p in posts if p["datum"] > vandaag]
    print(f"{len(live)} verhalen gebouwd" + (f", {len(wacht)} ingepland voor later" if wacht else ""))

if __name__ == "__main__":
    main()
