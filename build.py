#!/usr/bin/env python3
"""Builds every page of the Kaashni site from src/ fragments and data/*.json.

Run:  python3 build.py
Projects and clients are also managed live in the Wix CMS (see README, "Admin").
data/projects.json is the built-in copy that search engines see; the site adds
anything new from the CMS when a visitor opens it.
"""
import json, html, os
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://www.kaashni.co.in/"
PROJECTS = json.load(open(os.path.join(ROOT, "data/projects.json")))
POSTS = json.load(open(os.path.join(ROOT, "data/posts.json")))
PROJECTS.sort(key=lambda p: p["date"], reverse=True)
POSTS.sort(key=lambda p: p["date"], reverse=True)
TODAY = date.today().isoformat()
BUILT = []  # (path, priority) for the sitemap

E = lambda s: html.escape(str(s), quote=True)
MONTHS = "January February March April May June July August September October November December".split()


def month(d):
    y, m = d.split("-")[:2]
    return f"{MONTHS[int(m) - 1]} {y}"


def day(d):
    y, m, dd = d.split("-")
    return f"{int(dd)} {MONTHS[int(m) - 1]} {y}"


def wix(media, w, h=None, mode="fill"):
    """Image from Kaashni's Wix media library, resized by the Wix CDN."""
    h = h or w
    return f"https://static.wixstatic.com/media/{media}/v1/{mode}/w_{w},h_{h},al_c,q_85,usm_0.66_1.00_0.01,enc_avif,quality_auto/{media}"


def img_src(media, w, h=None, mode="fill", r=""):
    return r + media[6:] if media.startswith("LOCAL:") else wix(media, w, h, mode)


LOGO_PATH = open(os.path.join(ROOT, "src/logo-path.txt")).read().strip()
SEKKEI_LOGO = "dc8280_4dd58df9c00d46b59a6a6e6a174e2233~mv2.png"
OG_IMAGE = wix("dc8280_906acee1a2d0491d987effa397a007f5~mv2.jpg", 1200, 630)
MAPS_PEARL = "https://maps.google.com/?cid=14823483691240435346"


def logo(cls, ring=False):
    ring_el = '<circle class="logo__ring" cx="199.7" cy="107.7" r="6.7"/>' if ring else ""
    return (f'<svg class="{cls}" viewBox="62 40 274 320" aria-hidden="true">'
            f'<path class="logo__mark" fill-rule="evenodd" d="{LOGO_PATH}"/>{ring_el}'
            f'<circle class="logo__dot" cx="199.7" cy="107.7" r="6.7"/></svg>')


NAV = [
    ("sekkei.html", "Sekkei"),
    ("laminated-glass.html", "Laminated glass"),
    ("pearl-concept.html", "Pearl Concept"),
    ("portfolio.html", "Work"),
    ("about.html", "About"),
    ("careers.html", "Careers"),
]

SOCIAL = ["https://www.instagram.com/wearekaashni", "https://in.linkedin.com/company/kaashni",
          "https://www.youtube.com/channel/UCFljpuPhJnnk3nN4IyfKq3w/featured", "https://www.pinterest.com/wearekaashni/",
          "https://www.facebook.com/Kaashni-103309201923297", "https://twitter.com/thinkkaashni"]

# ---------------------------------------------------------------- structured data (schema.org)
ORG = {
    "@type": "Organization", "@id": SITE + "#org", "name": "Kaashni", "legalName": "Kaashni Pvt. Ltd.",
    "alternateName": "Kaashni Hardwaress", "url": SITE, "logo": SITE + "assets/img/logo.svg",
    "foundingDate": "2001", "founder": {"@type": "Person", "name": "Prakashchand Bandamutha"},
    "email": "hi@kaashni.co.in", "telephone": "+91-8310259073", "sameAs": SOCIAL,
    "brand": [{"@id": SITE + "sekkei.html#brand"}, {"@id": SITE + "pearl-concept.html#store"}],
}
SEKKEI = {
    "@type": "Brand", "@id": SITE + "sekkei.html#brand", "name": "Sekkei", "url": "https://www.sekkei.in",
    "logo": wix(SEKKEI_LOGO, 600),
    "description": "Sekkei by Kaashni designs, makes and installs glass and aluminium systems across India: telescopic sliding walls, synchro and slide-and-fold doors, arc and profile doors, office cabins, shower cubicles, sliding wardrobes and laminated glass.",
}
PEARL = {
    "@type": "HardwareStore", "@id": SITE + "pearl-concept.html#store", "name": "Pearl Concept",
    "description": "Hardware experience centre for door handles, furniture fittings, wardrobe systems and Sekkei glass and aluminium systems.",
    "url": SITE + "pearl-concept.html", "telephone": "+91-9148441885", "image": OG_IMAGE,
    "address": {"@type": "PostalAddress", "streetAddress": "31, Sankeshwar Nanda, Vanivilas Road, Shankarpuram, Basavanagudi",
                "addressLocality": "Bengaluru", "addressRegion": "Karnataka", "postalCode": "560004", "addressCountry": "IN"},
    "geo": {"@type": "GeoCoordinates", "latitude": 12.9465, "longitude": 77.5703},
    "hasMap": MAPS_PEARL, "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
        "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"], "opens": "10:00", "closes": "19:00"}],
    "parentOrganization": {"@id": SITE + "#org"},
}
WEBSITE = {"@type": "WebSite", "@id": SITE + "#website", "url": SITE, "name": "Kaashni", "publisher": {"@id": SITE + "#org"}}


def crumbs(*items):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i, "name": n, "item": SITE + u} for i, (n, u) in enumerate((("Home", ""),) + items, 1)]}


def page(path, title, desc, body, current=None, theme="white", schema=(), keywords="", og_image=None,
         noindex=False, priority=0.6, canonical=None, extra_head=""):
    depth = path.count("/")
    r = "../" * depth
    url = canonical or (SITE + ("" if path == "index.html" else path))
    links = "\n".join(
        f'      <li><a href="{r}{href}"{" aria-current=page" if href == current else ""}>{label}</a></li>' for href, label in NAV)
    graph = {"@context": "https://schema.org", "@graph": [ORG, WEBSITE, *schema]}
    out = f"""<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
{f'<meta name="keywords" content="{E(keywords)}">' if keywords else ''}
<meta name="robots" content="{'noindex, follow' if noindex else 'index, follow, max-image-preview:large'}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Kaashni">
<meta property="og:locale" content="en_IN">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_image or OG_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@thinkkaashni">
<meta name="theme-color" content="#FFFFFF">
<meta name="geo.region" content="IN-KA">
<meta name="geo.placename" content="Bengaluru">
<meta name="google-site-verification" content="qIx3IcLpuuHxJvHtdZTcFXsMAMYtCYuxBzlLNIRT8Hg">
<link rel="icon" href="{r}assets/img/logo.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://static.wixstatic.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300..800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/css/style.css">
<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>
{extra_head}
</head>
<body data-theme="{theme}" data-base-theme="{theme}" data-root="{r}">

<a class="skip" href="#main">Skip to content</a>

<header class="nav">
  <a class="nav__mark" href="{r}index.html" aria-label="Kaashni home">{logo("nav__logo", ring=True)}<span>Kaashni</span></a>
  <nav aria-label="Main">
    <ul class="nav__links" id="menu">
{links}
      <li><a href="{r}contact.html" class="nav__cta"{" aria-current=page" if current == "contact.html" else ""}>Contact</a></li>
    </ul>
  </nav>
  <button class="nav__toggle" aria-expanded="false" aria-controls="menu"><span class="sr">Menu</span><i></i><i></i></button>
</header>

<main id="main">
{body.replace("{{R}}", r)}
</main>

<footer class="foot" data-scrub="foot">
  <div class="foot__cols">
    <div>
      <h2>Brands</h2>
      <ul>
        <li><a href="{r}sekkei.html">Sekkei</a></li>
        <li><a href="{r}laminated-glass.html">Laminated glass</a></li>
        <li><a href="{r}pearl-concept.html">Pearl Concept</a></li>
        <li><a href="https://www.sekkei.in/ar-zone" rel="noopener">Sekkei AR Zone</a></li>
      </ul>
    </div>
    <div>
      <h2>Company</h2>
      <ul>
        <li><a href="{r}portfolio.html">Work</a></li>
        <li><a href="{r}blog.html">Journal</a></li>
        <li><a href="{r}about.html">About</a></li>
        <li><a href="{r}careers.html">Careers and partners</a></li>
        <li><a href="{r}contact.html">Contact</a></li>
      </ul>
    </div>
    <div>
      <h2>Visit Pearl Concept</h2>
      <p>31, Sankeshwar Nanda, Vanivilas Road<br>Shankarpuram, Basavanagudi<br>Bengaluru 560004</p>
      <p>Monday to Saturday, 10 am to 7 pm</p>
    </div>
    <div>
      <h2>Talk to us</h2>
      <p><a href="tel:+919148441885">+91 91484 41885</a><br><a href="tel:+918310259073">+91 83102 59073</a><br><a href="mailto:hi@kaashni.co.in">hi@kaashni.co.in</a></p>
      <p class="foot__social">
        <a href="https://www.instagram.com/wearekaashni" rel="noopener">Instagram</a>
        <a href="https://in.linkedin.com/company/kaashni" rel="noopener">LinkedIn</a>
        <a href="https://www.youtube.com/channel/UCFljpuPhJnnk3nN4IyfKq3w/featured" rel="noopener">YouTube</a>
        <a href="https://www.pinterest.com/wearekaashni/" rel="noopener">Pinterest</a>
      </p>
    </div>
  </div>
  <div class="foot__brand" aria-hidden="true">{logo("foot__logo")}<p class="foot__word">Kaashni</p></div>
  <div class="foot__row">
    <span>© {date.today().year} Kaashni Pvt. Ltd. Sekkei is a trademark of Kaashni Pvt. Ltd.</span>
    <span><a href="https://www.sekkei.in" rel="noopener">sekkei.in</a></span>
  </div>
</footer>

<script src="{r}assets/js/cms-config.js"></script>
<script src="{r}assets/js/site.js" defer></script>
</body>
</html>
"""
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    open(full, "w").write(out)
    if not noindex:
        BUILT.append((path, priority))
    print("built", path)


def redirect(path, target, title):
    """Old Wix URLs and retired pages forward to their new home, keeping their search value."""
    r = "../" * path.count("/")
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full) or ROOT, exist_ok=True)
    open(full, "w").write(f"""<!DOCTYPE html>
<html lang="en-IN"><head><meta charset="utf-8"><title>{E(title)} — moved</title>
<meta name="robots" content="noindex, follow"><link rel="canonical" href="{SITE}{target}">
<meta http-equiv="refresh" content="0; url={r}{target}"></head>
<body><p>This page has moved to <a href="{r}{target}">{E(title)}</a>.</p></body></html>
""")


# ---------------------------------------------------------------- shared bits
def project_tile(p, r="", big=False):
    meta = ", ".join(x for x in [p["type"], p["city"], p["date"][:4]] if x)
    return f"""<a class="tile{' tile--big' if big else ''}" href="{r}portfolio/{p['slug']}.html" data-type="{p['type']}" data-slug="{p['slug']}">
      <span class="tile__img"><img src="{wix(p['images'][0], 1400 if big else 900, 1000 if big else 1100)}" alt="{E(p['title'])}" loading="lazy" width="900" height="1100"></span>
      <span class="tile__meta">{E(meta)}</span>
      <span class="tile__title">{E(p['title'])}</span>
    </a>"""


def post_card(p, r="", big=False):
    return f"""<a class="post{' post--big' if big else ''}" href="{r}blog/{p['slug']}.html">
      <span class="post__img"><img src="{wix(p['cover'], 1400 if big else 800, 900 if big else 520)}" alt="{E(p['title'])}" loading="lazy"></span>
      <span class="post__meta">{E(p['tag'])}, {day(p['date'])}</span>
      <span class="post__title">{E(p['title'])}</span>
      <span class="post__excerpt">{E(p['excerpt'])}</span>
    </a>"""


def zoom_image(media, alt=""):
    return f"""<figure class="zoom" data-zoom>
    <div class="zoom__frame"><img src="{wix(media, 2000, 1200)}" alt="{E(alt)}" width="2000" height="1200"></div>
  </figure>"""


def page_head(kicker, title, lede, actions="", extra=""):
    return f"""<section class="phead" data-reveal>
    {extra}
    <p class="phead__kicker">{kicker}</p>
    <h1 class="phead__title">{title}</h1>
    <p class="phead__lede">{lede}</p>
    {f'<div class="phead__actions">{actions}</div>' if actions else ''}
  </section>"""


def steps(title, items, zone="mist"):
    lis = "\n".join(f'<li><span class="steps__n">{i}</span><h3>{E(t)}</h3><p>{E(d)}</p></li>' for i, (t, d) in enumerate(items, 1))
    return f"""<section class="steps" data-theme-zone="{zone}" data-reveal>
    <h2 class="sec-title">{title}</h2>
    <ol class="steps__list">{lis}</ol>
  </section>"""


def strip(title, items, zone="mist", note=""):
    cards = "\n".join(
        f'<figure class="strip__card"><img src="{wix(m, 800, 1000)}" alt="{E(t)} {E(d)}" loading="lazy"><figcaption><strong>{E(t)}</strong>{f"<span>{E(d)}</span>" if d else ""}</figcaption></figure>'
        for t, d, m in items)
    return f"""<section class="strip" data-theme-zone="{zone}">
    <div class="strip__head"><h2 class="sec-title">{title}</h2>
      <div class="strip__ctrl"><button class="round" data-strip="-1" aria-label="Previous">‹</button><button class="round" data-strip="1" aria-label="Next">›</button></div></div>
    {f'<p class="strip__note">{note}</p>' if note else ''}
    <div class="strip__track" tabindex="0">{cards}</div>
  </section>"""


def cta(title, text, actions, zone="black"):
    return f"""<section class="cta" data-theme-zone="{zone}" data-reveal>
    <h2 class="cta__title">{title}</h2>
    <p>{text}</p>
    <div class="phead__actions">{actions}</div>
  </section>"""


def work_section(projects, title, r="", zone="white"):
    tiles = "\n".join(project_tile(p, r) for p in projects)
    return f"""<section class="worklist" data-theme-zone="{zone}">
    <div class="sec-row"><h2 class="sec-title">{title}</h2><a class="more" href="{r}portfolio.html">All projects</a></div>
    <div class="tiles tiles--row" data-cms-recent>{tiles}</div>
  </section>"""


# ---------------------------------------------------------------- Sekkei products
ARC_SVG = """<svg viewBox="0 0 240 300" class="arc-svg" aria-hidden="true"><path d="M40 292V122a80 80 0 0 1 160 0v170" /><path d="M58 292V124a62 62 0 0 1 124 0v168"/><path d="M120 62v230M58 150h124M58 210h124"/><path d="M104 196v32M136 196v32"/><path d="M20 292h200"/></svg>"""
PRODUCTS = [
    ("telescopic", "Telescopic sliding walls", "Three or four panels that stack to one side, hung from the top with no track on the floor.", "dc8280_d566e8c5044a45ff8c4a49a1470d90e5~mv2.jpeg"),
    ("synchro", "Synchro doors", "Two leaves that part from the centre together, like a lift door.", "dc8280_d37261c1eea14446b0cf2fa7a56af699~mv2.jpg"),
    ("slide-fold", "Slide and fold doors", "Slim frames that fold away to open a whole wall, from 1+1 to 1+4 panels.", "dc8280_9d84ddbf7af945d2afd916936e6a5881~mv2.jpeg"),
    ("single-sliding", "Single sliding doors", "One panel gliding on a top track past a fixed wall or glass, for cabins and rooms.", "dc8280_76c1057219e5474e8daa9aeebc4bf3f4~mv2.jpg"),
    ("arc-doors", "Arc doors", "Arched aluminium frames for doorways, wardrobes and puja rooms.", None),
    ("profile-doors", "Profile doors and shutters", "Slim aluminium frames around glass for rooms, kitchens and wardrobes.", "dc8280_c12fd3083c704d849317c0881fed9446~mv2.webp"),
    ("office-cabins", "Office cabins and partitions", "Glass and aluminium cabins that can be taken down and rebuilt as the team grows.", "dc8280_906acee1a2d0491d987effa397a007f5~mv2.jpg"),
    ("shower-cubicles", "Shower cubicles", "Toughened glass enclosures made to fit the bathroom.", "dc8280_a6439fca92e3409c8b843dd5bf607b37~mv2.jpg"),
    ("sliding-wardrobes", "Sliding wardrobes", "Top-hung shutters in glass, laminate or leather, all in one finish.", "dc8280_f16310262c974f73b038e790de7f36a7~mv2.png"),
    ("laminated-glass", "Laminated glass", "Fabric and filament sealed between two sheets of glass.", "LOCAL:assets/img/glass/loom-bronze-rail.jpg"),
]


def product_track(r="", title="What Sekkei makes", zone="black"):
    cards = []
    for slug, name, text, media in PRODUCTS:
        href = f"{r}laminated-glass.html" if slug == "laminated-glass" else f"{r}sekkei.html#{slug}"
        pic = ARC_SVG if media is None else f'<img src="{img_src(media, 800, 1000, r=r)}" alt="{E(name)} by Sekkei" loading="lazy" width="800" height="1000">'
        cards.append(f'<a class="pcard" href="{href}"><span class="pcard__img">{pic}</span><strong>{E(name)}</strong><span>{E(text)}</span></a>')
    return f"""<section class="systems systems--products" data-scrub="systems" data-theme-zone="{zone}" aria-labelledby="systems-title">
    <div class="systems__stage">
      <div class="systems__head">
        <h2 id="systems-title" class="systems__title">{title}</h2>
        <p class="systems__sub">Designed, made and installed by Sekkei, anywhere in India.</p>
      </div>
      <div class="systems__track">{''.join(cards)}</div>
      <div class="systems__progress" aria-hidden="true"><span></span></div>
    </div>
  </section>"""


GLASS = [("loom-bronze-rail", "Loom Bronze Rail"), ("loom-chain", "Loom Chain"), ("loom-champagne", "Loom Champagne"),
         ("loom-chevron", "Loom Chevron"), ("loom-cinder", "Loom Cinder"), ("loom-bronze-pin", "Loom Bronze Pin")]


def glass_teaser(r=""):
    sw = "".join(f'<img class="fan__sw" style="--k:{i}" src="{r}assets/img/glass/{s}.jpg" alt="{E(n)} laminated glass" loading="lazy" width="320" height="360">' for i, (s, n) in enumerate(GLASS))
    return f"""<section class="gteaser" data-scrub="fan" data-theme-zone="black" aria-labelledby="gteaser-title">
    <div class="gteaser__stage">
      <div class="gteaser__text" data-reveal>
        <p class="phead__kicker">New from Sekkei</p>
        <h2 id="gteaser-title" class="gteaser__title">Laminated glass,<br>woven with light.</h2>
        <p class="gteaser__lede">Fabric, metal mesh and fine filaments, sealed between two sheets of glass. Private without being dark, and safer, because laminated glass holds together if it breaks.</p>
        <div class="phead__actions"><a class="btn btn--solid" href="{r}laminated-glass.html">Discover laminated glass</a></div>
      </div>
      <div class="fan" aria-hidden="true">{sw}</div>
    </div>
  </section>"""


def ar_ai(r="", zone="mist"):
    return f"""<section class="arai" data-theme-zone="{zone}" aria-labelledby="arai-title">
    <div class="sec-row" data-reveal><h2 id="arai-title" class="sec-title">See it in your room<br>before it is made.</h2></div>
    <div class="arai__grid">
      <article class="arai__card arai__card--ar" data-reveal>
        <div class="ar3d" aria-hidden="true"><div class="ar3d__door"><i></i><i></i><i></i></div><div class="ar3d__floor"></div><span class="ar3d__tag">AR</span></div>
        <h3>AR Zone</h3>
        <p>Turn and zoom 3D models of every Sekkei system, from telescopic sliding walls and synchro doors to office cabins and wardrobes. Then place one in your own room through your phone's camera. The picture stays on your phone; nothing is recorded.</p>
        <a class="btn btn--solid" href="https://www.sekkei.in/ar-zone" rel="noopener">Open the AR Zone</a>
      </article>
      <article class="arai__card arai__card--ai" data-reveal>
        <div class="ava" data-ava aria-label="Example conversation with Ava, Sekkei's AI guide">
          <div class="ava__head"><span class="ava__dot"></span><strong>Ava</strong><span>Sekkei's AI guide</span></div>
          <p class="ava__msg ava__msg--me">Bi-parting door for a 3200 mm opening, fluted glass.</p>
          <p class="ava__msg">A 2 slide + 2 fixed system: four 800 mm panels, with the middle two opening to give you 1600 mm clear.</p>
          <p class="ava__msg ava__msg--tip"><strong>Optimised</strong>Each panel fits inside one 8 × 4 ft sheet with the flutes running vertical, so there are no glass joints and the least waste.</p>
        </div>
        <h3>Sekkei Core and Ava</h3>
        <p>Four AI engines plan every system: Axiom for movement and load, Genesis for layouts that fit your floor plan, Matrix for the lightest frame that stays strong, and Origin for hinges and pivots. Ava, Sekkei's guide, checks a design before it is made and answers in English or Hindi, typed or spoken.</p>
        <a class="btn" href="https://www.sekkei.in" rel="noopener">Ask Ava on sekkei.in</a>
      </article>
    </div>
  </section>"""


# ---------------------------------------------------------------- presence map
def xy(lat, lng):
    return round((lng + 180) / 360 * 1000, 2), round((90 - lat) / 180 * 500, 2)


PLACES = [("Bengaluru", "Hub: workshop, warehouses and the Pearl Concept showroom", 12.9716, 77.5946, "hub"),
          ("Hyderabad", "Showroom", 17.3850, 78.4867, "showroom"),
          ("Mysuru", "Served from Bengaluru", 12.2958, 76.6394, "served")]


WORLD = json.load(open(os.path.join(ROOT, "src/world-paths.json")))


def presence_map(r="", zone="white"):
    dots = []
    for name, note, lat, lng, kind in PLACES:
        x, y = xy(lat, lng)
        label = (f'<text class="pin__label" x="-11" y="16" text-anchor="end">{E(name)}</text>' if kind == "served"
                 else f'<text class="pin__label" x="11" y="-10">{E(name)}</text>')
        dots.append(f'<g class="pin pin--{kind}" data-x="{x}" data-y="{y}" transform="translate({x} {y}) scale(.25)"><circle class="pin__pulse" r="16"/><circle class="pin__dot" r="6.5"/>{label}</g>')
    for p in PROJECTS:
        x, y = xy(p["lat"], p["lng"])
        dots.append(f'<a href="{r}portfolio/{p["slug"]}.html" class="pdot" data-slug="{p["slug"]}"><circle cx="{x}" cy="{y}" r=".8" data-r="4.5"><title>{E(p["title"])}</title></circle></a>')
    return f"""<section class="map" data-scrub="map" data-theme-zone="{zone}" aria-labelledby="map-title">
    <div class="map__stage">
      <div class="map__text">
        <h2 id="map-title" class="sec-title">Sekkei, across India.</h2>
        <p>Designed and made in Bengaluru, installed wherever you build. Our hub workshop serves Karnataka, Hyderabad has its own showroom, and partner workshops are bringing Sekkei to more cities.</p>
        <ul class="map__legend"><li><i class="lg lg--hub"></i>Hub and workshop</li><li><i class="lg lg--show"></i>Showroom</li><li><i class="lg lg--proj"></i>Project</li></ul>
      </div>
      <svg class="map__svg" viewBox="0 40 1000 380" role="img" aria-label="World map showing Sekkei in Bengaluru, Hyderabad and Mysuru, with project locations">
        <defs><mask id="map-no-india" maskUnits="userSpaceOnUse" x="0" y="0" width="1000" height="500"><rect width="1000" height="500" fill="#fff"/><path d="{WORLD["india"]}" fill="#000" stroke="#000" stroke-width=".6"/></mask></defs>
        <path class="map__land" mask="url(#map-no-india)" d="{WORLD["world"]}"/><path class="map__india" d="{WORLD["india"]}"/>
        <g class="map__dots" data-map-dots>{''.join(dots)}</g>
      </svg>
    </div>
  </section>"""


# ---------------------------------------------------------------- clients
CLIENTS = [
    ("HomeLane", "dc8280_4f944318ae5d4e38ac26644a6d8a3ee9~mv2.png"),
    ("Bonito Designs", "dc8280_b58eee88282e4064a07c5660e0573e14~mv2.jpg"),
    ("Würfel", "dc8280_efa7c7b06a7d4231bc4e482d15a5ac3b~mv2.png"),
    ("Bengaluru International Airport", "dc8280_7465f13baa474b26b89cdde4b5f86d48~mv2.png"),
    ("Vijay Gems & Jewellery", "dc8280_e82ffcf2f37e421686a8af2246db18d2~mv2.png"),
    ("Good Earth", "dc8280_6fb5077338cb49b29ca144612d310852~mv2.png"),
    ("Svamitva", "dc8280_e732f5c3f5774dc39fc8c4105ba88f99~mv2.png"),
    ("AL13, Ambica Aluminium Company", "dc8280_897d7e60037f4944947de26d201fd124~mv2.png"),
    ("Amelior", "dc8280_f2027f55acc84b59bfdc3db75b4590f2~mv2.png"),
    ("Tili", "dc8280_3fae87a58b5a43df82b799b541b31a68~mv2.jpeg"),
]


def client_logo(name, media, hidden=False):
    return f'<li{" aria-hidden=true" if hidden else ""}><img src="{wix(media, 360, 200, "fit")}" alt="{"" if hidden else E(name)}" loading="lazy" width="360" height="200"></li>'


def clients_marquee(r=""):
    half = len(CLIENTS) // 2
    rows = []
    for i, part in enumerate([CLIENTS[:half], CLIENTS[half:]]):
        items = "".join(client_logo(n, m) for n, m in part) + "".join(client_logo(n, m, True) for n, m in part)
        rows.append(f'<ul class="marquee__row{" marquee__row--rev" if i else ""}">{items}</ul>')
    return f"""<section class="clientsm" data-theme-zone="mist">
    <div class="sec-row" data-reveal><h2 class="sec-title">Some of the companies we work with</h2><a class="more" href="{r}about.html">Our story</a></div>
    <div class="marquee" data-cms-clients aria-label="Client logos">{''.join(rows)}</div>
  </section>"""


def form(kind, fields, button, note=""):
    """Forms post to the Wix CMS (see README). Without it, they open the visitor's email app."""
    rows = []
    for f in fields:
        name, label, typ = f[0], f[1], f[2]
        req = " required" if len(f) > 3 and f[3] else ""
        ac = {"name": "name", "email": "email", "phone": "tel", "city": "address-level2", "company": "organization"}.get(name, "off")
        if typ == "textarea":
            rows.append(f'<label>{label}<textarea name="{name}" rows="4"{req}></textarea></label>')
        elif typ.startswith("select:"):
            opts = "".join(f"<option>{E(o)}</option>" for o in typ[7:].split("|"))
            rows.append(f'<label>{label}<select name="{name}"{req}>{opts}</select></label>')
        else:
            rows.append(f'<label>{label}<input name="{name}" type="{typ}" autocomplete="{ac}"{req}></label>')
    return f"""<form class="form" data-cms-form="{kind}" data-mailto="hi@kaashni.co.in">
      {''.join(rows)}
      <button class="btn btn--solid" type="submit">{button}</button>
      <p class="form__note" role="status">{note}</p>
    </form>"""


# ================================================================ HOME
HANDLES = open(os.path.join(ROOT, "src/handles.html")).read().rstrip()
home = open(os.path.join(ROOT, "src/home.html")).read()
feature = next(p for p in PROJECTS if p["slug"] == "quest-learning-academy")
since = [("2001", "Founded in Bengaluru"), ("2019", "Our own sliding doors"), ("2022", "Sekkei is launched"),
         ("2023", "Pearl Concept opens"), ("2024", "Hyderabad showroom")]
parts = {
    "{{HANDLES}}": HANDLES,
    "{{BRANDS}}": f"""<section class="brands2" data-theme-zone="white" aria-labelledby="brands-title">
    <h2 id="brands-title" class="sec-title" data-reveal>One company, two ways in.</h2>
    <div class="brands2__grid">
      <a class="bcard bcard--sekkei" href="sekkei.html" data-reveal>
        <img class="bcard__logo" src="{wix(SEKKEI_LOGO, 360)}" alt="Sekkei by Kaashni logo" width="180" height="180">
        <h3>Sekkei</h3>
        <p>Glass and aluminium systems: sliding walls, doors, office cabins, shower cubicles, wardrobes and laminated glass. Designed with you, made in our workshop and installed across India.</p>
        <span class="bcard__more">Explore Sekkei</span>
      </a>
      <a class="bcard bcard--pearl" href="pearl-concept.html" data-reveal>
        <span class="bcard__mark">{logo("bcard__kaashni")}</span>
        <h3>Pearl Concept</h3>
        <p>Our hardware experience centre in Shankarpuram, Basavanagudi. Handles, hinges, drawer systems and wardrobe fittings, mounted on real doors so you can try them.</p>
        <span class="bcard__more">Visit Pearl Concept</span>
      </a>
    </div>
  </section>""",
    "{{PRODUCTS}}": product_track(),
    "{{GLASS_TEASER}}": glass_teaser(),
    "{{AR_AI}}": ar_ai(),
    "{{MAP}}": presence_map(),
    "{{HOME_CLIENTS}}": clients_marquee(),
    "{{HOME_FEATURE}}": f"""<section class="feature" data-theme-zone="black">
    <div class="feature__text" data-reveal>
      <p class="phead__kicker">Featured project</p>
      <h2 class="cta__title">{E(feature['title'])}</h2>
      <p class="hpart__lede">{E(feature['summary'])}</p>
      <div class="phead__actions"><a class="btn btn--solid" href="portfolio/{feature['slug']}.html">See the project</a></div>
    </div>
  </section>
  <div class="feature__img" data-theme-zone="black">{zoom_image(feature['images'][0], feature['title'])}</div>""",
    "{{HOME_WORK}}": work_section(PROJECTS[:6], "Recent work"),
    "{{HOME_SINCE}}": f"""<section class="since" data-theme-zone="white">
    <div class="sec-row" data-reveal><h2 class="sec-title">Since 2001.</h2><a class="more" href="about.html">Our story</a></div>
    <ol class="since__line" data-reveal>{''.join(f'<li><span class="since__y">{y}</span><span>{E(t)}</span></li>' for y, t in since)}</ol>
  </section>""",
    "{{HOME_JOIN}}": """<section class="join" data-theme-zone="mist">
    <h2 class="sec-title" data-reveal>Build Sekkei with us.</h2>
    <div class="join__grid">
      <a class="jcard" href="careers.html#careers" data-reveal><h3>Careers</h3><p>Installers, fabricators, designers, site supervisors and showroom teams in Bengaluru and Hyderabad.</p><span class="bcard__more">See roles</span></a>
      <a class="jcard" href="careers.html#partner" data-reveal><h3>Partner with us</h3><p>Set up a Sekkei workshop or warehouse in your city and install Sekkei systems for your region.</p><span class="bcard__more">Become a partner</span></a>
    </div>
  </section>""",
    "{{HOME_JOURNAL}}": f"""<section class="journal-teaser" data-theme-zone="white">
    <div class="sec-row"><h2 class="sec-title">From the journal</h2><a class="more" href="blog.html">All articles</a></div>
    <div class="posts">{''.join(post_card(p) for p in [x for x in POSTS if x['tag'] != 'Hexa'][:2])}</div>
  </section>""",
}
for k, v in parts.items():
    home = home.replace(k, v)
page("index.html", "Sliding Doors & Glass Partitions Bangalore | Kaashni, Sekkei",
     "Sekkei by Kaashni designs, makes and installs telescopic sliding doors, office cabins, shower cubicles, wardrobes and laminated glass. Bengaluru and across India.",
     home, schema=[SEKKEI, PEARL], priority=1.0,
     keywords="sliding doors Bengaluru, telescopic sliding door, glass partition Bangalore, aluminium doors, office cabin, shower cubicle, sliding wardrobe, laminated glass, fabric glass, door handles Basavanagudi, Sekkei, Kaashni, Pearl Concept")

# ================================================================ SEKKEI
chap_items = [p for p in PRODUCTS if p[0] != "laminated-glass"]
imgs, txt = [], []
for i, (slug, name, text, media) in enumerate(chap_items):
    pic = (f'<div class="chap__svg" data-i="{i}"{" class=on" if i == 0 else ""}>{ARC_SVG}</div>' if media is None else
           f'<img src="{wix(media, 1400, 1100)}" alt="{E(name)} by Sekkei" data-i="{i}"{" class=on" if i == 0 else ""} loading="lazy" width="1400" height="1100">')
    imgs.append(pic)
    txt.append(f'<article class="chap" id="{slug}" data-i="{i}"><h3>{E(name)}</h3><p>{E(text)}</p></article>')
imgs = [s.replace('" class=on>', '" class="on">') for s in imgs]
sk = page_head("Glass and aluminium systems, installed across India",
    "Sekkei",
    "Telescopic sliding walls, synchro and slide-and-fold doors, arc and profile doors, office cabins, shower cubicles, sliding wardrobes and laminated glass. Designed with you, made in our hub workshop and installed by our own team.",
    '<a class="btn btn--solid" href="https://www.sekkei.in" rel="noopener">Design yours on sekkei.in</a><a class="btn" href="https://www.sekkei.in/ar-zone" rel="noopener">Open the AR Zone</a><a class="btn" href="contact.html">Ask for a quote</a>',
    extra=f'<img class="phead__brand" src="{wix(SEKKEI_LOGO, 300)}" alt="Sekkei by Kaashni" width="120" height="120">')
sk += zoom_image("dc8280_772dd81b982741fe91ee8100f5c32b1c~mv2.jpg", "A Sekkei sliding door system")
sk += f"""<section class="chapters" data-chapters data-theme-zone="white">
    <h2 class="sec-title">The systems</h2>
    <div class="chapters__grid">
      <div class="chapters__media"><div class="chapters__stick">{''.join(imgs)}</div></div>
      <div class="chapters__text">{''.join(txt)}</div>
    </div>
  </section>"""
sk += glass_teaser()
sk += ar_ai()
sk += strip("Wardrobe shutter series", [
    ("Gemini", "Mirror", "dc8280_f6b06be1d1ca48928eac4b2eec111e41~mv2.jpg"),
    ("Virgo", "Back-painted glass", "dc8280_61e236c9e5494ce7a8264c16b11ae138~mv2.jpg"),
    ("Cancer", "Laminate", "dc8280_3f1c45074bcf462d8b083774e7306305~mv2.jpg"),
    ("Taurus", "Wallpaper sandwich", "dc8280_236a7cb71bea480cad5487e38b55010e~mv2.jpg"),
    ("Pisces", "Multicolour", "dc8280_95c3b332799544349587c0ef524be9bc~mv2.jpg"),
    ("Leo", "Fabric sandwich", "dc8280_4a383f162fdc447286e6afad0bcaac6f~mv2.jpg"),
    ("Capricorn", "Digital print", "dc8280_1eaa7d7f280c43c9b554c3367fcb4b12~mv2.jpg"),
    ("Libra", "Membrane", "dc8280_14ffad60f332480eb2c718dbd67bff90~mv2.webp"),
], zone="mist")
sk += """
  <section class="parts" data-theme-zone="white" data-reveal>
    <h2 class="sec-title">The parts that make it work</h2>
    <div class="parts__grid">
      <figure><img src="%s" alt="Sekkei H and C profile handles" loading="lazy"><figcaption><strong>H and C handles</strong>Profile handles that run the full height of the shutter.</figcaption></figure>
      <figure><img src="%s" alt="Sekkei C track for sliding doors" loading="lazy"><figcaption><strong>H and C tracks</strong>Including a 30 mm C track for heavier doors.</figcaption></figure>
      <figure><img src="%s" alt="Anti-dust anti-tilt wheel kit" loading="lazy"><figcaption><strong>Wheel kit</strong>Anti-dust and anti-tilt, so doors stay smooth and straight.</figcaption></figure>
      <figure><img src="%s" alt="Aluminium profile finishes" loading="lazy"><figcaption><strong>Any RAL colour</strong>Profiles in anodised finishes or custom RAL shades.</figcaption></figure>
    </div>
  </section>
""" % (wix("dc8280_b690ef54b4d544cd910e0251ff034526~mv2.png", 700, 700, "fit"), wix("dc8280_457bd82520ed429b86e512390b1ac3ab~mv2.jpg", 700, 700),
       wix("dc8280_037017fe2c784add86ab7aaf0dd3f843~mv2.png", 700, 700, "fit"), wix("dc8280_8cf78661b83549878ec1fd1eea233b62~mv2.jpg", 700, 700))
sk += steps("How a Sekkei project runs", [
    ("Design", "We measure, then plan the system, glass and finish with you. Ava checks the design before anything is made."),
    ("Manufacturing", "Profiles and glass are cut to your site measurements in the hub workshop that serves your city."),
    ("Delivery", "Everything arrives together, checked and labelled for each opening."),
    ("Installation", "Our own team installs, aligns and adjusts, and comes back if anything needs attention."),
], zone="white")
sk += presence_map()
sk += cta("Start your Sekkei project", "Send us your opening sizes or a floor plan, or design it yourself on sekkei.in.",
    '<a class="btn btn--solid" href="contact.html">Ask for a quote</a><a class="btn" href="https://www.sekkei.in" rel="noopener">Open sekkei.in</a>')
page("sekkei.html", "Sekkei: Telescopic Doors, Office Cabins & Wardrobes | India",
     "Telescopic sliding walls, synchro and slide-and-fold doors, office cabins, shower cubicles, sliding wardrobes and laminated glass, installed across India by Sekkei.",
     sk, current="sekkei.html", schema=[SEKKEI, crumbs(("Sekkei", "sekkei.html"))], priority=0.9,
     keywords="Sekkei, telescopic sliding door, synchro sliding door, slide and fold door, arc door, aluminium profile door, office cabin partition, glass shower cubicle, sliding wardrobe, aluminium glass systems India")

# ================================================================ LAMINATED GLASS (flagship)
lg_swatches = "".join(
    f'<figure class="swatch" data-reveal><div class="swatch__glass"><img src="assets/img/glass/{s}.jpg" alt="{E(n)} fabric laminated glass by Sekkei" loading="lazy" width="320" height="360"></div><figcaption>{E(n)}<span>5 mm and 9 mm</span></figcaption></figure>'
    for s, n in GLASS)
lg_projects = [p for p in PROJECTS if p["slug"] in ("pranava-one-hyderabad", "applyglobe-hyderabad", "padmavathi-jewellers-hyderabad")]
lg = f"""
  <section class="lghero" data-scrub="lghero" data-theme-zone="black">
    <div class="lghero__stage">
      <div class="lghero__text">
        <p class="phead__kicker">Sekkei laminated glass</p>
        <h1 class="lghero__title">Glass,<br>woven with light.</h1>
        <p class="lghero__lede">Fabric, metal mesh and fine filaments, sealed between two sheets of glass. It lets the light in, keeps the view private, and holds together if it breaks.</p>
      </div>
      <div class="stack" aria-hidden="true">{''.join(f'<img class="stack__pane" style="--k:{i}" src="assets/img/glass/{s}.jpg" alt="" width="320" height="360">' for i, (s, n) in enumerate(GLASS))}</div>
    </div>
  </section>

  <section class="lgfacts" data-theme-zone="black" data-reveal>
    <dl class="specs__grid">
      <div><dt>Ranges</dt><dd>Loom, Filament and Filament Reeded</dd></div>
      <div><dt>Thickness</dt><dd>Loom in 5 mm and 9 mm, Filament in 9 mm</dd></div>
      <div><dt>Patterns</dt><dd>Hundreds in the Sekkei catalogue</dd></div>
      <div><dt>Made to</dt><dd>Your measured size, checked against the sheet</dd></div>
    </dl>
  </section>

  <section class="lgwhy" data-theme-zone="white">
    <h2 class="sec-title" data-reveal>Why laminated glass</h2>
    <div class="cards3__grid cards3__grid--4">
      <div data-reveal><h3>Safer</h3><p>The layer inside holds the glass together if it breaks, instead of letting it fall apart.</p></div>
      <div data-reveal><h3>Private, not dark</h3><p>Fabric and filament soften the view while daylight still comes through.</p></div>
      <div data-reveal><h3>Quieter rooms</h3><p>The extra layer helps take the edge off sound between cabins and rooms.</p></div>
      <div data-reveal><h3>One of a kind</h3><p>Woven textures, bronze mesh and copper filament you will not find in ordinary glass.</p></div>
    </div>
  </section>

  <section class="lgranges" data-theme-zone="mist">
    <h2 class="sec-title" data-reveal>Three ranges</h2>
    <div class="cards3__grid">
      <div data-reveal><h3>Loom</h3><p>Woven fabric and mesh, from soft blush and champagne to bronze, carbon and chain. In 5 mm and 9 mm.</p></div>
      <div data-reveal><h3>Filament</h3><p>Fine metal filaments in copper, gold and silver: Atelier, Aurora, Filigree, Ironlace, Orbit and more. In 9 mm.</p></div>
      <div data-reveal><h3>Filament Reeded</h3><p>The same filaments behind reeded glass, for a softer, linear look. In 9 mm.</p></div>
    </div>
  </section>

  <section class="swatches" data-theme-zone="white">
    <div class="sec-row" data-reveal><h2 class="sec-title">A few from the Loom range</h2><a class="more" href="https://www.sekkei.in" rel="noopener">See every pattern on sekkei.in</a></div>
    <div class="swatches__grid">{lg_swatches}</div>
  </section>

  <section class="lguse" data-theme-zone="white">
    <h2 class="sec-title" data-reveal>Where it goes</h2>
    <ul class="lguse__list" data-reveal>
      <li><a href="sekkei.html#office-cabins">Office cabins and partitions</a></li>
      <li><a href="sekkei.html#synchro">Synchro and sliding doors</a></li>
      <li><a href="sekkei.html#sliding-wardrobes">Wardrobe shutters</a></li>
      <li><a href="sekkei.html#arc-doors">Puja room and arc doors</a></li>
      <li><a href="sekkei.html#profile-doors">Kitchen and profile shutters</a></li>
    </ul>
  </section>
"""
lg += work_section(lg_projects, "Laminated glass in our projects", zone="mist")
lg += '''
  <section class="faq" data-theme-zone="white">
    <h2 class="sec-title" data-reveal>Questions</h2>
    <div class="faq__list"><details class="faq__item" data-reveal><summary>What is fabric laminated glass?</summary><p>A fabric, mesh or filament layer sealed between two sheets of glass with a clear interlayer. The pattern stays protected inside the glass, and the glass holds together if it breaks.</p></details><details class="faq__item" data-reveal><summary>What thicknesses does Sekkei offer?</summary><p>Loom laminated glass comes in 5 mm and 9 mm. Filament and Filament Reeded come in 9 mm. Every piece is cut to your measured size.</p></details><details class="faq__item" data-reveal><summary>Where can I see it in Bangalore?</summary><p>At Pearl Concept, 31 Sankeshwar Nanda, Vanivilas Road, Basavanagudi, Monday to Saturday, 10 am to 7 pm. You can also browse every pattern on sekkei.in.</p></details><details class="faq__item" data-reveal><summary>Do you install it outside Bangalore?</summary><p>Yes. Sekkei designs, makes and installs across India, with a showroom in Hyderabad and partner workshops in more cities.</p></details></div>
  </section>
'''
lg += cta("Choose your glass", "See samples in person at Pearl Concept, or browse every pattern and price your project on sekkei.in.",
    '<a class="btn btn--solid" href="https://www.sekkei.in" rel="noopener">Browse on sekkei.in</a><a class="btn" href="pearl-concept.html">See samples at Pearl Concept</a>')
LG_FAQ = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": 'What is fabric laminated glass?', "acceptedAnswer": {"@type": "Answer", "text": 'A fabric, mesh or filament layer sealed between two sheets of glass with a clear interlayer. The pattern stays protected inside the glass, and the glass holds together if it breaks.'}},{"@type": "Question", "name": 'What thicknesses does Sekkei offer?', "acceptedAnswer": {"@type": "Answer", "text": 'Loom laminated glass comes in 5 mm and 9 mm. Filament and Filament Reeded come in 9 mm. Every piece is cut to your measured size.'}},{"@type": "Question", "name": 'Where can I see it in Bangalore?', "acceptedAnswer": {"@type": "Answer", "text": 'At Pearl Concept, 31 Sankeshwar Nanda, Vanivilas Road, Basavanagudi, Monday to Saturday, 10 am to 7 pm. You can also browse every pattern on sekkei.in.'}},{"@type": "Question", "name": 'Do you install it outside Bangalore?', "acceptedAnswer": {"@type": "Answer", "text": 'Yes. Sekkei designs, makes and installs across India, with a showroom in Hyderabad and partner workshops in more cities.'}}]}
LG_PRODUCT = {"@type": "Product", "name": "Sekkei laminated glass", "brand": {"@id": SITE + "sekkei.html#brand"},
              "description": "Fabric, mesh and filament laminated glass in the Loom, Filament and Filament Reeded ranges, 5 mm and 9 mm, cut to size and installed by Sekkei.",
              "image": [SITE + f"assets/img/glass/{s}.jpg" for s, n in GLASS], "category": "Laminated glass"}
page("laminated-glass.html", "Fabric Laminated Glass Bangalore | Sekkei Laminated Glass",
     "Fabric, mesh and filament laminated glass in 5 mm and 9 mm for partitions, doors and wardrobes. See samples at Pearl Concept, Bangalore, or on sekkei.in.",
     lg, current="laminated-glass.html", theme="black", schema=[LG_PRODUCT, LG_FAQ, crumbs(("Laminated glass", "laminated-glass.html"))], priority=0.9,
     keywords="fabric laminated glass, designer fabric laminated glass, laminated glass Bangalore, fabric glass partition, decorative laminated glass, mesh laminated glass, laminated toughened sandwich glass, reeded glass, filament glass")

# ================================================================ PEARL CONCEPT
pearl = page_head("Hardware experience centre in Shankarpuram, Basavanagudi", "Pearl Concept",
    "Door handles, furniture hardware, wardrobe fittings and Sekkei systems, fitted and working, so you can try them before you choose.",
    f'<a class="btn btn--solid" href="{MAPS_PEARL}" rel="noopener">Get directions</a><a class="btn" href="tel:+919148441885">Call +91 91484 41885</a>')
pearl += f"""
  <section class="venture venture--pearl venture--page" data-scrub="pearl" data-theme-zone="mist">
    <div class="venture__body">
      <div class="venture__copy" data-reveal>
        <p class="venture__lede">Hardware is chosen by hand. A catalogue can't tell you how a hinge closes or how a handle sits in your palm.</p>
        <p>At Pearl Concept every piece is mounted and working, in every finish we stock. Open the drawers, slide the doors and compare the finishes in daylight.</p>
      </div>
      {HANDLES}
    </div>
  </section>

  <section class="cards3" data-theme-zone="white" data-reveal>
    <h2 class="sec-title">What you'll find there</h2>
    <div class="cards3__grid">
      <div><h3>Door handles</h3><p>Lever, pull, knob and mortise handles in every finish, mounted on real doors.</p></div>
      <div><h3>Furniture and wardrobe hardware</h3><p>Hinges, drawer systems, runners, lift-ups and wardrobe organisers.</p></div>
      <div><h3>Sekkei systems and glass</h3><p>Working sliding doors and samples of Sekkei laminated glass, at full size.</p></div>
    </div>
  </section>

  <section class="visit" data-theme-zone="white">
    <div class="visit__grid">
      <div data-reveal>
        <h2 class="sec-title">Visit us</h2>
        <address class="visit__addr">Pearl Concept<br>31, Sankeshwar Nanda, Vanivilas Road<br>Shankarpuram, Basavanagudi<br>Bengaluru, Karnataka 560004</address>
        <p>Monday to Saturday, 10 am to 7 pm</p>
        <p><a href="tel:+919148441885">+91 91484 41885</a></p>
        <div class="phead__actions"><a class="btn btn--solid" href="{MAPS_PEARL}" rel="noopener">Open in Google Maps</a><a class="btn" href="https://www.instagram.com/pearlconceptindia" rel="noopener">Instagram</a></div>
      </div>
      <iframe class="visit__map" title="Map showing Pearl Concept in Basavanagudi, Bengaluru" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
        src="https://maps.google.com/maps?q=Pearl%20Concept%2C%2031%20Sankeshwar%20Nanda%2C%20Vanivilas%20Road%2C%20Basavanagudi%2C%20Bengaluru%20560004&amp;z=16&amp;output=embed"></iframe>
    </div>
  </section>
"""
pearl += steps("Plan your visit", [
    ("Bring your plans", "Floor plans, a door list or photos of the space are enough to start."),
    ("Try the hardware", "We walk you through the options that suit each door and cabinet."),
    ("Leave with a list", "You go home with a hardware list for the whole project."),
])
page("pearl-concept.html", "Pearl Concept: Door Handles & Hardware Store, Basavanagudi",
     "Try door handles, hinges, drawer systems and wardrobe fittings before you buy. Pearl Concept, Vanivilas Road, Basavanagudi, Bengaluru. Mon–Sat, 10 am–7 pm.",
     pearl, current="pearl-concept.html", schema=[PEARL, crumbs(("Pearl Concept", "pearl-concept.html"))], priority=0.9,
     keywords="door handles Bangalore, hardware store Basavanagudi, furniture hardware Bengaluru, wardrobe fittings, hinges and drawer channels, Pearl Concept, luxury door handles")

# ================================================================ WORK
types = sorted({p["type"] for p in PROJECTS})
chips = '<button class="chip on" data-filter="all" aria-pressed="true">All</button>' + "".join(
    f'<button class="chip" data-filter="{t}" aria-pressed="false">{t}</button>' for t in types)
pf = page_head("Work", "Openings we've filled.",
    "Homes, offices, shops and schools fitted with Sekkei glass and aluminium systems.")
pf += f"""
  <section class="portfolio" data-theme-zone="white">
    <div class="chips" role="group" aria-label="Filter projects" data-chips>{chips}</div>
    <div class="tiles tiles--grid" data-tiles>
      {''.join(project_tile(p, big=(i == 0)) for i, p in enumerate(PROJECTS))}
    </div>
  </section>
"""
pf += presence_map()
pf += cta("Have a project in mind?", "Tell us about the space and we'll suggest the systems that suit it.",
    '<a class="btn btn--solid" href="contact.html">Start a project</a>')
page("portfolio.html", "Projects: Glass Partitions & Sliding Doors | Kaashni",
     "Homes, offices, shops and schools fitted by Sekkei in Bengaluru and Hyderabad: fabric glass partitions, telescopic doors, wardrobes and more.",
     pf, current="portfolio.html", schema=[crumbs(("Work", "portfolio.html"))], priority=0.8,
     keywords="glass partition projects, office interiors Hyderabad, office partitions Bengaluru, sliding door projects, fabric glass partition")

for i, p in enumerate(PROJECTS):
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    facts = [("Completed", month(p["date"])), ("Type", p["type"]), ("Location", p["city"]), ("Client", p["client"]),
             ("Architect", p["architect"]), ("Delivered by", p["by"]), ("Systems", ", ".join(p["systems"]))]
    dl = "".join(f"<div><dt>{k}</dt><dd>{E(v)}</dd></div>" for k, v in facts if v)
    gal = "\n".join(
        f'<button class="gallery__item" data-full="{wix(m, 2000, 2000, "fit")}" aria-label="Open photo {j + 1} of {len(p["images"]) - 1}"><img src="{wix(m, 900, 900, "fit")}" alt="{E(p["title"])}, photo {j + 1}" loading="lazy"></button>'
        for j, m in enumerate(p["images"][1:]))
    body = f"""
  <section class="phead phead--project" data-reveal>
    <p class="phead__kicker"><a href="../portfolio.html">Work</a></p>
    <h1 class="phead__title">{E(p['title'])}</h1>
    <p class="phead__lede">{E(p['summary'])}</p>
  </section>
  {zoom_image(p['images'][0], p['title'])}
  <section class="project" data-theme-zone="white">
    <dl class="facts">{dl}</dl>
    <div class="project__text">{''.join(f'<p>{E(t)}</p>' for t in p['body'])}</div>
  </section>
  <section class="gallery" data-theme-zone="mist">
    <h2 class="sec-title">Photographs</h2>
    <div class="gallery__grid">{gal}</div>
  </section>
  <a class="nextp" href="{nxt['slug']}.html" data-theme-zone="black">
    <span class="nextp__label">Next project</span>
    <span class="nextp__title">{E(nxt['title'])}</span>
    <span class="nextp__img"><img src="{wix(nxt['images'][0], 1600, 700)}" alt="{E(nxt['title'])}" loading="lazy"></span>
  </a>
  <dialog class="lightbox" aria-label="Photo viewer">
    <img alt="">
    <button class="lightbox__close round" aria-label="Close">×</button>
    <button class="lightbox__prev round" aria-label="Previous photo">‹</button>
    <button class="lightbox__next round" aria-label="Next photo">›</button>
  </dialog>
"""
    page(f"portfolio/{p['slug']}.html", f"{p['title']} | Sekkei project",
         f"{p['summary']} {p['type']} project{(' in ' + p['city']) if p['city'] else ''} by Sekkei, {month(p['date'])}.", body,
         current="portfolio.html", og_image=wix(p["images"][0], 1200, 630),
         schema=[crumbs(("Work", "portfolio.html"), (p["title"], f"portfolio/{p['slug']}.html"))], priority=0.6)

# a template page for projects added later in the CMS (rendered in the browser)
page("project.html", "Project — Kaashni", "A Sekkei project.", """
  <section class="phead phead--project"><p class="phead__kicker"><a href="portfolio.html">Work</a></p>
    <h1 class="phead__title" data-p="title">Loading project…</h1><p class="phead__lede" data-p="summary"></p></section>
  <figure class="zoom" data-zoom><div class="zoom__frame"><img data-p="cover" alt=""></div></figure>
  <section class="project" data-theme-zone="white"><dl class="facts" data-p="facts"></dl><div class="project__text" data-p="body"></div></section>
  <section class="gallery" data-theme-zone="mist"><h2 class="sec-title">Photographs</h2><div class="gallery__grid" data-p="gallery"></div></section>
  <dialog class="lightbox" aria-label="Photo viewer"><img alt=""><button class="lightbox__close round" aria-label="Close">×</button>
    <button class="lightbox__prev round" aria-label="Previous photo">‹</button><button class="lightbox__next round" aria-label="Next photo">›</button></dialog>
""", current="portfolio.html", noindex=True)

# ================================================================ JOURNAL
bl = page_head("Journal", "Notes on doors, glass and space.", "News from the company, and what we're learning about the places people live and work in.")
bl += f"""
  <section class="blog" data-theme-zone="white">
    {post_card(POSTS[0], big=True)}
    <div class="posts">{''.join(post_card(p) for p in POSTS[1:])}</div>
  </section>
"""
page("blog.html", "Journal — Glass, Doors & Workplace Design | Kaashni", "Articles and news from Kaashni and Sekkei on glass, aluminium systems and workplace design.",
     bl, current="blog.html", schema=[crumbs(("Journal", "blog.html"))], priority=0.6)

for p in POSTS:
    parts_ = []
    for kind, val in p["body"]:
        if kind == "p": parts_.append(f"<p>{E(val)}</p>")
        elif kind == "h2": parts_.append(f"<h2>{E(val)}</h2>")
        elif kind == "img": parts_.append(f'<figure><img src="{wix(val, 1400, 900, "fit")}" alt="" loading="lazy"></figure>')
    others = [o for o in POSTS if o is not p][:2]
    body = f"""
  <div class="readbar" aria-hidden="true"><span></span></div>
  <article class="article" data-theme-zone="white">
    <header class="article__head" data-reveal>
      <p class="phead__kicker"><a href="../blog.html">Journal</a>, {E(p['tag'])}</p>
      <h1 class="article__title">{E(p['title'])}</h1>
      <p class="article__meta">By {E(p['author'])}, <time datetime="{p['date']}">{day(p['date'])}</time></p>
    </header>
    <figure class="article__cover"><img src="{wix(p['cover'], 2000, 1100)}" alt="{E(p['title'])}"></figure>
    <div class="article__body">{''.join(parts_)}</div>
  </article>
  <section class="journal-teaser" data-theme-zone="mist">
    <div class="sec-row"><h2 class="sec-title">Keep reading</h2><a class="more" href="../blog.html">All articles</a></div>
    <div class="posts">{''.join(post_card(o, r="../") for o in others)}</div>
  </section>
"""
    art = {"@type": "Article", "headline": p["title"], "datePublished": p["date"], "author": {"@type": "Person", "name": p["author"]},
           "publisher": {"@id": SITE + "#org"}, "image": wix(p["cover"], 1200, 630), "mainEntityOfPage": SITE + f"blog/{p['slug']}.html"}
    page(f"blog/{p['slug']}.html", f"{p['title']} | Kaashni", p["excerpt"], body, current="blog.html",
         og_image=wix(p["cover"], 1200, 630), schema=[art, crumbs(("Journal", "blog.html"), (p["title"], f"blog/{p['slug']}.html"))], priority=0.5)

# ================================================================ ABOUT
milestones = [
    ("2001", "The beginning", "Prakashchand Bandamutha starts the business, making windows and partitions in Bengaluru."),
    ("2019", "Sliding doors", "We begin manufacturing our own sliding doors."),
    ("2022", "Sekkei", "Top-hung sliding, telescopic and sliding folding doors, with no channel on the floor."),
    ("2023", "Pearl Concept", "A full furniture hardware range, and a centre in Basavanagudi to try it all."),
    ("2024", "Hyderabad", "A Sekkei showroom opens in Hyderabad on 17 July."),
    ("Today", "Across India", "Sekkei designs, makes and installs glass and aluminium systems, with partner workshops in more cities."),
]
tl = "\n".join(f'<li class="tl__item" data-year="{y}"><h3>{E(t)}</h3><p>{E(d)}</p></li>' for y, t, d in milestones)
ab = page_head("About Kaashni", "Since 2001.",
    "A family business from Bengaluru that grew from windows and partitions into Sekkei, a glass and aluminium systems brand, and Pearl Concept, a hardware experience centre.")
ab += f"""
  <section class="tl" data-timeline data-theme-zone="black">
    <div class="tl__stick"><p class="tl__year" aria-hidden="true">2001</p></div>
    <ol class="tl__list">{tl}</ol>
  </section>
  <section class="mission" data-theme-zone="white">
    <div class="mission__text" data-reveal>
      <h2 class="mission__title">Redefining the way we move.</h2>
      <p>Our mission is to change how spaces work with door systems, glass and hardware that are as well made as they look. Craftsmanship, quality and the people we build for guide every decision.</p>
    </div>
    <figure class="mission__img"><img src="{wix('dc8280_cceacbc33a5847d0ab78af4f9e624d1a~mv2.jpg', 1200, 1400)}" alt="Kaashni team at work" loading="lazy"></figure>
  </section>
  <section class="clients" data-theme-zone="mist" data-reveal>
    <h2 class="sec-title">Some of the companies we work with</h2>
    <ul class="clients__grid" data-cms-clients-grid>{''.join(client_logo(n, m) for n, m in CLIENTS)}</ul>
  </section>
"""
ab += cta("Work with us", "Design with Sekkei, visit Pearl Concept, or join the team.",
    '<a class="btn btn--solid" href="contact.html">Contact us</a><a class="btn" href="careers.html">Careers and partners</a>')
page("about.html", "About Kaashni: Since 2001, Sekkei and Pearl Concept",
     "Since 2001, Kaashni has grown from windows and partitions in Bengaluru into Sekkei, a glass and aluminium systems brand, and Pearl Concept.",
     ab, current="about.html", schema=[crumbs(("About", "about.html"))], priority=0.7)

# ================================================================ CAREERS AND PARTNERS
roles = [("Installation technicians", "Install and adjust sliding systems, partitions and shower cubicles on site."),
         ("Fabricators", "Cut, assemble and finish aluminium profiles and glass in the workshop."),
         ("Site supervisors", "Measure openings, plan installations and lead the site team."),
         ("Designers and estimators", "Turn floor plans into Sekkei systems, drawings and quotes."),
         ("Showroom and sales", "Help clients, architects and designers choose at Pearl Concept and Sekkei showrooms.")]
cr = page_head("Careers and partners", "Build Sekkei<br>with us.",
    "We're growing Sekkei across India. Join the team in Bengaluru or Hyderabad, or set up a Sekkei workshop or warehouse in your city.",
    '<a class="btn btn--solid" href="#careers">Careers</a><a class="btn" href="#partner">Partner with us</a>')
cr += f"""
  <section class="careers" id="careers" data-theme-zone="white">
    <div class="careers__grid">
      <div>
        <h2 class="sec-title" data-reveal>Careers</h2>
        <p class="hpart__lede" data-reveal>We hire people who like making things well. Tell us about yourself and the work you want to do.</p>
        <ul class="roles">{''.join(f'<li data-reveal><h3>{E(t)}</h3><p>{E(d)}</p></li>' for t, d in roles)}</ul>
      </div>
      <div class="form-card" data-reveal>
        <h3>Apply</h3>
        {form("Career", [("name", "Full name", "text", True), ("email", "Email", "email", True), ("phone", "Phone", "tel", True),
                         ("city", "City", "select:Bengaluru|Hyderabad|Other"), ("role", "Role", "select:" + "|".join(t for t, d in roles) + "|Other"),
                         ("link", "Link to your CV or portfolio (optional)", "url"), ("message", "About you", "textarea")], "Send application")}
      </div>
    </div>
  </section>

  <section class="partner" id="partner" data-theme-zone="black">
    <div class="careers__grid">
      <div>
        <h2 class="sec-title" data-reveal>Partner with us</h2>
        <p class="hpart__lede" data-reveal>Set up a Sekkei workshop or warehouse in your city. You bring the space and the team; Sekkei brings the systems, training and the orders from your region.</p>
        <ul class="roles">
          <li data-reveal><h3>Workshop partners</h3><p>Cut and assemble Sekkei systems for your city, with our profiles, drawings and quality checks.</p></li>
          <li data-reveal><h3>Warehouse partners</h3><p>Stock profiles, glass and hardware close to where they're installed.</p></li>
          <li data-reveal><h3>Showroom and dealer partners</h3><p>Show Sekkei systems and laminated glass to clients and architects in your area.</p></li>
        </ul>
        <p data-reveal><a class="more" href="https://www.sekkei.in/partner-with-us" rel="noopener">Read more on sekkei.in</a></p>
      </div>
      <div class="form-card form-card--dark" data-reveal>
        <h3>Tell us about your setup</h3>
        {form("Partner", [("name", "Your name", "text", True), ("company", "Company", "text"), ("email", "Email", "email", True), ("phone", "Phone", "tel", True),
                          ("city", "City", "text", True), ("role", "I want to set up", "select:A workshop|A warehouse|A showroom or dealership|Not sure yet"),
                          ("area", "Space available (sq ft)", "number"), ("message", "Anything else", "textarea")], "Send")}
      </div>
    </div>
  </section>
"""
JOBS = {"@type": "ItemList", "name": "Roles at Sekkei", "itemListElement": [
    {"@type": "ListItem", "position": i, "name": t} for i, (t, d) in enumerate(roles, 1)]}
page("careers.html", "Careers & Partners: Jobs and Workshop Partners | Sekkei",
     "Jobs at Sekkei in Bengaluru and Hyderabad for installers, fabricators, supervisors and designers, and partnerships for workshops and warehouses.",
     cr, current="careers.html", schema=[JOBS, crumbs(("Careers", "careers.html"))], priority=0.7,
     keywords="aluminium fabricator jobs Bangalore, glass installer jobs, site supervisor jobs Bengaluru, interior jobs Hyderabad, aluminium dealership, franchise partner, workshop partner")

# ================================================================ CONTACT
ct = page_head("Contact", "Bring us an opening.", "A door, a wall, a whole office. Tell us what you're working on and we'll reply within a working day.")
ct += f"""
  <section class="contactp" data-theme-zone="white">
    {form("Enquiry", [("name", "Name", "text", True), ("email", "Email", "email", True), ("phone", "Phone", "tel"),
                      ("city", "City", "text"), ("role", "What are you working on?", "select:A home|An office|A shop or showroom|Laminated glass|Hardware from Pearl Concept|Something else"),
                      ("message", "Message", "textarea", True)], "Send message")}
    <div class="contactp__info">
      <div><h2>Pearl Concept, Bengaluru</h2><p>31, Sankeshwar Nanda, Vanivilas Road<br>Shankarpuram, Basavanagudi<br>Bengaluru 560004<br><a href="tel:+919148441885">+91 91484 41885</a><br><a href="{MAPS_PEARL}" rel="noopener">Get directions</a></p></div>
      <div><h2>Sekkei showroom, Hyderabad</h2><p>983/6, Surabhi Samta Apts, No. 5-3, Seena Bakery Lane<br>Herza Estate, Malakunta, Feelkhana<br>Hyderabad 500012<br><a href="tel:+919014290007">+91 90142 90007</a></p></div>
      <div><h2>Hours</h2><p>Monday to Saturday, 10 am to 7 pm</p></div>
      <div><h2>Kaashni office</h2><p>31 Ragavanagar, Mysore Road<br>New Timberyard Layout, Bengaluru 560026<br><a href="tel:+918310259073">+91 83102 59073</a><br><a href="mailto:hi@kaashni.co.in">hi@kaashni.co.in</a></p></div>
    </div>
  </section>
"""
page("contact.html", "Contact Kaashni & Sekkei — Bengaluru and Hyderabad",
     "Visit Pearl Concept, Vanivilas Road, Basavanagudi, Bengaluru, call +91 91484 41885 or write to hi@kaashni.co.in. Sekkei showroom in Hyderabad.",
     ct, current="contact.html", schema=[PEARL, crumbs(("Contact", "contact.html"))], priority=0.8)

# ================================================================ retired pages and old Wix addresses
redirect("hexa.html", "sekkei.html", "Sekkei")
redirect("office-partitions.html", "sekkei.html#office-cabins", "Sekkei office cabins")
for old, new, t in [("pearlconcept", "pearl-concept.html", "Pearl Concept"), ("sekkei", "sekkei.html", "Sekkei"),
                    ("officepartitions", "sekkei.html#office-cabins", "Sekkei office cabins"), ("hexa", "sekkei.html", "Sekkei"),
                    ("contact-10", "contact.html", "Contact"),
                    ("post/announcing-hexa-interior-solutions-expanding-horizons-in-hyderabad-telangana", "blog/hexa-opens-in-hyderabad.html", "Journal"),
                    ("post/exploring-the-future-unknown-sustainable-office-design-trends-shaping-the-professional-workspace", "blog/sustainable-office-design-trends.html", "Journal"),
                    ("post/corporate-aluminium-partitions-bridging-the-gap-between-tradition-and-innovation", "blog/corporate-aluminium-partitions.html", "Journal"),
                    ("portfolio-collections/my-portfolio/a-harmonious-blend-of-art-architecture-at-pranava-one-hyderabad", "portfolio/pranava-one-hyderabad.html", "Project"),
                    ("portfolio-collections/my-portfolio/padmavathi-jewelers-project-in-hyderabad", "portfolio/padmavathi-jewellers-hyderabad.html", "Project"),
                    ("portfolio-collections/my-portfolio/one-travel-park-jubilee-hills", "portfolio/one-travel-park-jubilee-hills.html", "Project"),
                    ("portfolio-collections/my-portfolio/samrat-fincap-private-limited-cadence-architects", "portfolio/samrat-fincap-bengaluru.html", "Project"),
                    ("portfolio-collections/my-portfolio/quest-learning-academy-good-earth", "portfolio/quest-learning-academy.html", "Project")]:
    redirect(f"{old}/index.html", new, t)

# ================================================================ sitemap, robots, Search Console file
urls = "\n".join(
    f"  <url><loc>{SITE}{'' if p == 'index.html' else p}</loc><lastmod>{TODAY}</lastmod><priority>{pr:.1f}</priority></url>" for p, pr in BUILT)
open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
open(os.path.join(ROOT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nDisallow: /project.html\n\nSitemap: {SITE}sitemap.xml\n")
open(os.path.join(ROOT, "google03df409111b3c858.html"), "w").write("google-site-verification: google03df409111b3c858.html")
print("sitemap:", len(BUILT), "urls")
