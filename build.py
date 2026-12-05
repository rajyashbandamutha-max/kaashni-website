#!/usr/bin/env python3
"""Builds every page of the Kaashni site from src/ fragments and data/*.json.

Run:  python3 build.py
Edit projects in data/projects.json and posts in data/posts.json, then rebuild.
The generated .html files are committed, so the site needs no build step to host.
"""
import json, html, os
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
PROJECTS = json.load(open(os.path.join(ROOT, "data/projects.json")))
POSTS = json.load(open(os.path.join(ROOT, "data/posts.json")))
PROJECTS.sort(key=lambda p: p["date"], reverse=True)
POSTS.sort(key=lambda p: p["date"], reverse=True)

E = lambda s: html.escape(s, quote=True)
MONTHS = "January February March April May June July August September October November December".split()


def month(d):  # "2024-11" -> "November 2024"
    y, m = d.split("-")[:2]
    return f"{MONTHS[int(m) - 1]} {y}"


def day(d):  # "2024-07-25" -> "25 July 2024"
    y, m, dd = d.split("-")
    return f"{int(dd)} {MONTHS[int(m) - 1]} {y}"


def wix(media, w, h=None, mode="fill"):
    """Image from Kaashni's existing Wix media library, resized by the Wix CDN."""
    h = h or w
    return f"https://static.wixstatic.com/media/{media}/v1/{mode}/w_{w},h_{h},al_c,q_85,usm_0.66_1.00_0.01,enc_avif,quality_auto/{media}"


LOGO_PATH = open(os.path.join(ROOT, "src/logo-path.txt")).read().strip()


def logo(cls, ring=False, title=None):
    """Kaashni mark: yellow symbol with the red dot as its own element, so it can be animated."""
    t = f"<title>{title}</title>" if title else ""
    hidden = "" if title else ' aria-hidden="true"'
    ring_el = '<circle class="logo__ring" cx="199.7" cy="107.7" r="6.7"/>' if ring else ""
    return (f'<svg class="{cls}" viewBox="62 40 274 320"{hidden} role="img">{t}'
            f'<path class="logo__mark" fill-rule="evenodd" d="{LOGO_PATH}"/>{ring_el}'
            f'<circle class="logo__dot" cx="199.7" cy="107.7" r="6.7"/></svg>')


NAV = [
    ("pearl-concept.html", "Pearl Concept"),
    ("sekkei.html", "Sekkei"),
    ("office-partitions.html", "Partitions"),
    ("portfolio.html", "Work"),
    ("blog.html", "Journal"),
    ("about.html", "About"),
]


def page(path, title, desc, body, theme="white", current=None):
    depth = path.count("/")
    r = "../" * depth
    links = "\n".join(
        f'      <li><a href="{r}{href}"{" aria-current=page" if href == current else ""}>{label}</a></li>'
        for href, label in NAV
    )
    out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="{r}assets/img/logo.svg" type="image/svg+xml">
<script>try{{if(!sessionStorage.getItem("kIntro")&&!matchMedia("(prefers-reduced-motion: reduce)").matches)document.documentElement.classList.add("intro")}}catch(e){{}}</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300..800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{r}assets/css/style.css">
</head>
<body data-theme="{theme}" data-base-theme="{theme}">

<div class="splash" aria-hidden="true">
  <div class="splash__inner">{logo("splash__logo", ring=True)}<p class="splash__word">Kaashni</p></div>
</div>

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
      <h2>Ventures</h2>
      <ul>
        <li><a href="{r}pearl-concept.html">Pearl Concept</a></li>
        <li><a href="{r}sekkei.html">Sekkei</a></li>
        <li><a href="{r}office-partitions.html">Office partitions</a></li>
        <li><a href="{r}hexa.html">Hyderabad</a></li>
      </ul>
    </div>
    <div>
      <h2>Company</h2>
      <ul>
        <li><a href="{r}portfolio.html">Work</a></li>
        <li><a href="{r}blog.html">Journal</a></li>
        <li><a href="{r}about.html">About</a></li>
        <li><a href="{r}contact.html">Contact</a></li>
      </ul>
    </div>
    <div>
      <h2>Visit</h2>
      <p>31 Ragavanagar, Mysore Road<br>New Timberyard Layout<br>Bengaluru 560026</p>
      <p>Monday to Saturday, 11 am to 6 pm</p>
    </div>
    <div>
      <h2>Talk to us</h2>
      <p><a href="tel:+918310259073">+91 83102 59073</a><br><a href="tel:+919742032149">+91 97420 32149</a><br><a href="mailto:hi@kaashni.co.in">hi@kaashni.co.in</a></p>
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
    <span>© {date.today().year} Kaashni Hardwaress, Bengaluru</span>
    <span><a href="https://www.sekkei.in" rel="noopener">sekkei.in</a></span>
  </div>
</footer>

<script src="{r}assets/js/site.js" defer></script>
</body>
</html>
"""
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, "w").write(out)
    print("built", path)


# ---------------------------------------------------------------- shared bits
def project_tile(p, r="", big=False):
    meta = ", ".join(x for x in [p["type"], p["city"], p["date"][:4]] if x)
    return f"""<a class="tile{' tile--big' if big else ''}" href="{r}portfolio/{p['slug']}.html" data-type="{p['type']}">
      <span class="tile__img"><img src="{wix(p['images'][0], 1400 if big else 900, 1000 if big else 1100)}" alt="" loading="lazy"></span>
      <span class="tile__meta">{E(meta)}</span>
      <span class="tile__title">{E(p['title'])}</span>
    </a>"""


def post_card(p, r="", big=False):
    return f"""<a class="post{' post--big' if big else ''}" href="{r}blog/{p['slug']}.html">
      <span class="post__img"><img src="{wix(p['cover'], 1400 if big else 800, 900 if big else 520)}" alt="" loading="lazy"></span>
      <span class="post__meta">{E(p['tag'])}, {day(p['date'])}</span>
      <span class="post__title">{E(p['title'])}</span>
      <span class="post__excerpt">{E(p['excerpt'])}</span>
    </a>"""


def zoom_image(media, alt=""):
    return f"""<figure class="zoom" data-zoom>
    <div class="zoom__frame"><img src="{wix(media, 2000, 1200)}" alt="{E(alt)}"></div>
  </figure>"""


def page_head(kicker, title, lede, actions=""):
    return f"""<section class="phead" data-reveal>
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


def chapters(title, items, zone="white"):
    """Apple-style feature scroll: the picture stays pinned and changes as each text block arrives."""
    imgs = "\n".join(f'<img src="{wix(m, 1400, 1100)}" alt="{E(t)}" data-i="{i}"{" class=on" if i == 0 else ""} loading="lazy">' for i, (t, d, m) in enumerate(items))
    txt = "\n".join(f'<article class="chap" data-i="{i}"><h3>{E(t)}</h3><p>{d}</p></article>' for i, (t, d, m) in enumerate(items))
    return f"""<section class="chapters" data-chapters data-theme-zone="{zone}">
    <h2 class="sec-title">{title}</h2>
    <div class="chapters__grid">
      <div class="chapters__media"><div class="chapters__stick">{imgs}</div></div>
      <div class="chapters__text">{txt}</div>
    </div>
  </section>"""


def strip(title, items, zone="mist", note=""):
    """Horizontal snap-scrolling strip of picture cards."""
    cards = "\n".join(
        f'<figure class="strip__card"><img src="{wix(m, 800, 1000)}" alt="" loading="lazy"><figcaption><strong>{E(t)}</strong>{f"<span>{E(d)}</span>" if d else ""}</figcaption></figure>'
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
    <div class="tiles tiles--row">{tiles}</div>
  </section>"""


# ---------------------------------------------------------------- home
HANDLES = open(os.path.join(ROOT, "src/handles.html")).read().rstrip()
home = open(os.path.join(ROOT, "src/home.html")).read().replace("{{HANDLES}}", HANDLES)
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
    return f'<li{" aria-hidden=true" if hidden else ""}><img src="{wix(media, 360, 200, "fit")}" alt="{"" if hidden else E(name)}" loading="lazy"></li>'


def clients_marquee():
    half = len(CLIENTS) // 2
    rows = []
    for i, part in enumerate([CLIENTS[:half], CLIENTS[half:]]):
        items = "".join(client_logo(n, m) for n, m in part) + "".join(client_logo(n, m, True) for n, m in part)
        rows.append(f'<ul class="marquee__row{" marquee__row--rev" if i else ""}">{items}</ul>')
    return f"""<section class="clientsm" data-theme-zone="mist">
    <div class="sec-row" data-reveal><h2 class="sec-title">Some of the companies we work with</h2><a class="more" href="{{{{R}}}}about.html">Our story</a></div>
    <div class="marquee" aria-label="Client logos">{''.join(rows)}</div>
  </section>"""


feature = next(p for p in PROJECTS if p["slug"] == "quest-learning-academy")
home = home.replace("{{HOME_PARTITIONS}}", f"""<section class="hpart" data-theme-zone="white">
    <div class="hpart__head" data-reveal>
      <p class="phead__kicker">Office partitions</p>
      <h2 class="cta__title">Partitions that move with your office.</h2>
      <p class="hpart__lede">Demountable aluminium and glass partitions in eight series, for offices and hospitals. Made to your layout, and rebuilt when it changes.</p>
      <div class="phead__actions"><a class="btn btn--solid" href="office-partitions.html">Explore partitions</a><a class="btn" href="contact.html">Plan a project</a></div>
    </div>
  </section>
  {zoom_image("dc8280_906acee1a2d0491d987effa397a007f5~mv2.jpg", "An office with aluminium and clear glass partitions")}""")
home = home.replace("{{HOME_CLIENTS}}", clients_marquee().replace("{{R}}", ""))
home = home.replace("{{HOME_FEATURE}}", f"""<section class="feature" data-theme-zone="black">
    <div class="feature__text" data-reveal>
      <p class="phead__kicker">Featured project</p>
      <h2 class="cta__title">{E(feature['title'])}</h2>
      <p class="hpart__lede">{E(feature['summary'])}</p>
      <div class="phead__actions"><a class="btn btn--solid" href="portfolio/{feature['slug']}.html">See the project</a></div>
    </div>
  </section>
  <div class="feature__img" data-theme-zone="black">{zoom_image(feature['images'][0], feature['title'])}</div>""")
home = home.replace("{{HOME_WORK}}", work_section(PROJECTS[:6], "Recent work"))
since = [("2001", "Founded in Bengaluru"), ("2016", "Indaux, sole distributor"), ("2019", "Our own sliding doors"),
         ("2022", "Sekkei Systems"), ("2023", "Pearl Concept"), ("2024", "Hyderabad showroom")]
home = home.replace("{{HOME_SINCE}}", f"""<section class="since" data-theme-zone="white">
    <div class="sec-row" data-reveal><h2 class="sec-title">Since 2001.</h2><a class="more" href="about.html">Our story</a></div>
    <ol class="since__line" data-reveal>{''.join(f'<li><span class="since__y">{y}</span><span>{E(t)}</span></li>' for y, t in since)}</ol>
  </section>""")
home = home.replace("{{HOME_JOURNAL}}", f"""<section class="journal-teaser" data-theme-zone="white">
    <div class="sec-row"><h2 class="sec-title">From the journal</h2><a class="more" href="blog.html">All articles</a></div>
    <div class="posts">{''.join(post_card(p) for p in [x for x in POSTS if x['tag'] != 'Hexa'][:2])}</div>
  </section>""")
page("index.html", "Kaashni — doors, partitions and hardware, Bengaluru",
     "Kaashni builds doors, partitions and furniture hardware in Bengaluru, through Pearl Concept, its hardware experience centre, and Sekkei, its online store for door systems.",
     home, theme="white")

# ---------------------------------------------------------------- Pearl Concept
pearl = page_head("A hardware experience centre in Bengaluru", "Pearl Concept",
    "Door handles, furniture hardware and partitions, fitted and working, so you can try them before you choose.",
    '<a class="btn btn--solid" href="https://www.google.com/maps/search/?api=1&amp;query=31+Ragavanagar+Mysore+Road+Bengaluru+560026" rel="noopener">Get directions</a><a class="btn" href="tel:+918310259073">Call to plan a visit</a>')
pearl += """
  <section class="venture venture--pearl venture--page" data-scrub="pearl" data-theme-zone="mist">
    <div class="venture__body">
      <div class="venture__copy" data-reveal>
        <p class="venture__lede">Hardware is chosen by hand. A catalogue can't tell you how a hinge closes or how a handle sits in your palm.</p>
        <p>At Pearl Concept every piece is mounted and working, in every finish we stock, with Hettich, Häfele and Indaux side by side. Open the drawers, slide the doors, compare the finishes in daylight.</p>
      </div>
      {{HANDLES}}
    </div>
  </section>

  <section class="cards3" data-theme-zone="white" data-reveal>
    <h2 class="sec-title">What you'll find there</h2>
    <div class="cards3__grid">
      <div><h3>Door handles</h3><p>Lever, pull and mortise handles in every finish, mounted on real doors.</p></div>
      <div><h3>Furniture hardware</h3><p>Hinges, drawer systems, runners and lift-ups from Hettich, Häfele and Indaux.</p></div>
      <div><h3>Doors and partitions</h3><p>Working Sekkei sliding systems and office partitions, at full size.</p></div>
    </div>
  </section>
""" + steps("Plan your visit", [
    ("Bring your plans", "Floor plans, a door list, or photos of the space are enough to start."),
    ("Try the hardware", "We walk you through the options that suit each door and cabinet."),
    ("Leave with a schedule", "You go home with a hardware list for the whole project, with prices."),
]) + cta("31 Ragavanagar, Mysore Road", "Open Monday to Saturday, 11 am to 6 pm. Closed on Sundays.",
    '<a class="btn btn--solid" href="https://www.google.com/maps/search/?api=1&amp;query=31+Ragavanagar+Mysore+Road+Bengaluru+560026" rel="noopener">Get directions</a><a class="btn" href="contact.html">Contact us</a>')
pearl = pearl.replace("{{HANDLES}}", HANDLES)
page("pearl-concept.html", "Pearl Concept — hardware experience centre, Bengaluru",
     "Try door handles, furniture hardware and partitions before you buy, at Pearl Concept on Mysore Road, Bengaluru.",
     pearl, current="pearl-concept.html")

# ---------------------------------------------------------------- Sekkei
sk = page_head("Architectural systems, sold online at sekkei.in", "Sekkei",
    "Top-hung sliding, telescopic and folding doors with no track on the floor, and wardrobe shutters made to your size, finish and glass.",
    '<a class="btn btn--solid" href="https://www.sekkei.in" rel="noopener">Shop on sekkei.in</a><a class="btn" href="contact.html">Ask for a quote</a>')
sk += zoom_image("dc8280_772dd81b982741fe91ee8100f5c32b1c~mv2.jpg", "A Sekkei sliding door system")
sk += chapters("The systems", [
    ("Sliding doors", "Single and double glass doors that close softly. One-way and two-way versions.", "dc8280_76c1057219e5474e8daa9aeebc4bf3f4~mv2.jpg"),
    ("Telescopic doors", "One fixed panel with two, three or four sliding panels that stack together. Nothing runs along the floor.", "dc8280_d566e8c5044a45ff8c4a49a1470d90e5~mv2.jpeg"),
    ("Two-way telescopic", "Panels stack to both sides, so a wide opening clears from the middle.", "dc8280_cd03046d9bac4c64bd81fdb6dac24bd3f000.jpg"),
    ("Synchronised doors", "Pull one leaf and the other moves with it, like a lift door.", "dc8280_87aeda4e59c040269f959ce43b8afc00f000.jpg"),
    ("Sliding folding doors", "Slim frames that fold away to one side, from 1+1 up to 1+4 panels.", "dc8280_9d84ddbf7af945d2afd916936e6a5881~mv2.jpeg"),
    ("Sliding wardrobes", "Shutters in glass, wood and other materials, in champagne, black or chrome, on a 17 mm track with 5 mm toughened glass.", "dc8280_696ffe86e00b4ab4a8e81ad5d23ada62~mv2.png"),
    ("Swing and hinged doors", "Glass swing doors with mortise handles and butterfly hinges, and floor-spring doors for entrances.", "dc8280_e80500e252ae4ddfb16e2dac1f030ef6~mv2.jpg"),
])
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
      <figure><img src="%s" alt="" loading="lazy"><figcaption><strong>H and C handles</strong>Profile handles that run the full height of the shutter.</figcaption></figure>
      <figure><img src="%s" alt="" loading="lazy"><figcaption><strong>H and C tracks</strong>Including a 30 mm C track for heavier doors.</figcaption></figure>
      <figure><img src="%s" alt="" loading="lazy"><figcaption><strong>Wheel kit</strong>Anti-dust and anti-tilt, so doors stay smooth and straight.</figcaption></figure>
      <figure><img src="%s" alt="" loading="lazy"><figcaption><strong>Any RAL colour</strong>Profiles in custom RAL shades, subject to availability.</figcaption></figure>
    </div>
  </section>
""" % (wix("dc8280_b690ef54b4d544cd910e0251ff034526~mv2.png", 700, 700, "fit"), wix("dc8280_457bd82520ed429b86e512390b1ac3ab~mv2.jpg", 700, 700),
       wix("dc8280_037017fe2c784add86ab7aaf0dd3f843~mv2.png", 700, 700, "fit"), wix("dc8280_8cf78661b83549878ec1fd1eea233b62~mv2.jpg", 700, 700))
sk += cta("Configure it on sekkei.in", "Choose the system, profile and finish, enter your sizes, and see the price as you build.",
    '<a class="btn btn--solid" href="https://www.sekkei.in" rel="noopener">Open sekkei.in</a><a class="btn" href="pearl-concept.html">See it at Pearl Concept</a>')
page("sekkei.html", "Sekkei — sliding, telescopic and folding door systems",
     "Top-hung sliding, telescopic and folding doors and sliding wardrobes from Kaashni, sold online at sekkei.in.",
     sk, current="sekkei.html")

# ---------------------------------------------------------------- Office partitions
op = page_head("Demountable office partitions", "Partitions that move with your office.",
    "Modular aluminium and glass partitions for offices and hospitals, made to your layout and taken down and rebuilt when it changes.",
    '<a class="btn btn--solid" href="mailto:hi@kaashni.co.in?subject=Partition%20catalogue">Request the catalogue</a><a class="btn" href="contact.html">Plan a project</a>')
op += zoom_image("dc8280_906acee1a2d0491d987effa397a007f5~mv2.jpg", "An office with aluminium and clear glass partitions")
op += """
  <section class="specs" data-theme-zone="white" data-reveal>
    <h2 class="sec-title">Across the range</h2>
    <dl class="specs__grid">
      <div><dt>Glass</dt><dd>6 to 12 mm</dd></div>
      <div><dt>Height</dt><dd>Up to 3,000 mm</dd></div>
      <div><dt>Sound insulation</dt><dd>About 28 to 52 dB</dd></div>
      <div><dt>Series</dt><dd>Eight</dd></div>
    </dl>
  </section>
"""
op += strip("The series", [(n, "", m) for n, m in [
    ("Nano 25", "dc8280_0128705f00204800960df9bb1d83a144~mv2.jpg"), ("Neo 45", "dc8280_ae4cf73e3e464075abde2e8987e17c61~mv2.jpg"),
    ("Pro 75", "dc8280_c5156ef5130e4d90ace52b3b148af0e3~mv2.jpg"), ("Ultra 85", "dc8280_fe2586382d034233aa53168fd90de998~mv2.jpg"),
    ("Max 85", "dc8280_a37f3cc3e68b402e858d518600b348a3~mv2.jpg"), ("Plus 85", "dc8280_9344a950b8f94d19b97661ab9399a15e~mv2.jpg"),
    ("Vista 85", "dc8280_014af614955d4821b77d85a4e16bc3c9~mv2.jpg"), ("Giga 100", "dc8280_b4a8d5ccb35644c39d292e671e658bde~mv2.jpg")]],
    zone="mist", note="Each series has its own catalogue with profile sizes, glass options and acoustic ratings. Ask us for the one that fits your project.")
op += steps("How a partition project runs", [
    ("Consultation", "We visit, measure and understand how the space will be used."),
    ("Design", "Layouts, elevations and the right series for each wall."),
    ("Fabrication", "Profiles and glass are made to the measured sizes."),
    ("Installation", "Our team installs with minimal disruption to the office."),
    ("Maintenance", "We come back to adjust, repair or reconfigure."),
], zone="white")
op += work_section([p for p in PROJECTS if p["type"] in ("Office", "Education")][:3], "Partition projects", zone="white")
op += cta("Planning an office?", "Send us a floor plan and we'll suggest the series and layout.",
    '<a class="btn btn--solid" href="contact.html">Start a project</a><a class="btn" href="mailto:hi@kaashni.co.in?subject=Partition%20catalogue">Request the catalogue</a>')
page("office-partitions.html", "Office partitions — Kaashni",
     "Demountable aluminium and glass office partitions in eight series, designed, made and installed by Kaashni.",
     op, current="office-partitions.html")

# ---------------------------------------------------------------- Hexa
hx = page_head("Kaashni in Hyderabad", "Hexa",
    "Glass and aluminium for homes and offices in Hyderabad, with the same systems and the same team approach as Kaashni in Bengaluru.",
    '<a class="btn btn--solid" href="mailto:hexa@sekkei.in">Write to Hexa</a><a class="btn" href="blog/hexa-opens-in-hyderabad.html">Read the launch story</a>')
hx += zoom_image("dc8280_521c9566f794403ab25fbfdec6916e59~mv2.jpg", "A Hexa glass and aluminium interior")
hx += """
  <section class="statement statement--plain" data-theme-zone="white" data-reveal>
    <p class="statement__text">Hyderabad is building fast. We opened our showroom there on 17 July 2024 to bring Kaashni's quality closer to the architects and homeowners shaping the city.</p>
  </section>
"""
hx += strip("What Hexa makes", [
    ("Office partitions", "", "11062b_a63acb5f181a427e872102c644ee49fa~mv2.jpg"),
    ("Telescopic doors", "", "dc8280_f69acf333b834c93b1019249bf3dd24d~mv2.jpg"),
    ("Synchronised doors", "", "dc8280_d37261c1eea14446b0cf2fa7a56af699~mv2.jpg"),
    ("Shower cubicles", "", "dc8280_a6439fca92e3409c8b843dd5bf607b37~mv2.jpg"),
    ("Sliding wardrobes", "", "dc8280_f16310262c974f73b038e790de7f36a7~mv2.png"),
    ("Profile doors", "", "dc8280_c12fd3083c704d849317c0881fed9446~mv2.webp"),
], zone="black")
hx += """
  <section class="cards3 cards3--4" data-theme-zone="white" data-reveal>
    <h2 class="sec-title">Why Hexa</h2>
    <div class="cards3__grid">
      <div><h3>Craftsmanship</h3><p>The same fabrication standards as our Bengaluru work.</p></div>
      <div><h3>Made to measure</h3><p>Every door and partition built for its opening.</p></div>
      <div><h3>One team, start to finish</h3><p>From the first visit to the final adjustment.</p></div>
      <div><h3>Considered design</h3><p>Slim profiles, premium finishes and glass that does more.</p></div>
    </div>
  </section>
"""
hx += steps("How we work", [
    ("Consultation", "We understand the space and how you'll use it."),
    ("Design", "Drawings, finishes and glass, agreed before anything is made."),
    ("Manufacturing", "Made to your site measurements."),
    ("Installation", "Fitted and adjusted by our own team."),
])
hx += work_section([p for p in PROJECTS if p["city"] == "Hyderabad"][:3], "Hexa projects in Hyderabad", zone="white")
hx += cta("Visit the Hyderabad showroom", "Write to us and we'll send directions and set a time.",
    '<a class="btn btn--solid" href="mailto:hexa@sekkei.in">hexa@sekkei.in</a><a class="btn" href="tel:+918310259073">+91 83102 59073</a>')
page("hexa.html", "Hexa — glass and aluminium interiors, Hyderabad",
     "Hexa is Kaashni's Hyderabad venture: office partitions, telescopic and synchronised doors, wardrobes and shower cubicles.",
     hx, current="hexa.html")

# ---------------------------------------------------------------- Portfolio
types = sorted({p["type"] for p in PROJECTS})
chips = '<button class="chip on" data-filter="all" aria-pressed="true">All</button>' + "".join(
    f'<button class="chip" data-filter="{t}" aria-pressed="false">{t}</button>' for t in types)
pf = page_head("Work", "Openings we've filled.",
    "Homes, offices, shops and schools in Bengaluru and Hyderabad, fitted with Kaashni and Sekkei systems.")
pf += f"""
  <section class="portfolio" data-theme-zone="white">
    <div class="chips" role="group" aria-label="Filter projects">{chips}</div>
    <div class="tiles tiles--grid" data-tiles>
      {''.join(project_tile(p, big=(i == 0)) for i, p in enumerate(PROJECTS))}
    </div>
  </section>
"""
pf += cta("Have a project in mind?", "Tell us about the space and we'll suggest systems that suit it.",
    '<a class="btn btn--solid" href="contact.html">Start a project</a>')
page("portfolio.html", "Work — Kaashni projects", "Residential, office, retail and education projects by Kaashni.",
     pf, current="portfolio.html")

for i, p in enumerate(PROJECTS):
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    facts = [("Completed", month(p["date"])), ("Type", p["type"]), ("Location", p["city"]), ("Client", p["client"]),
             ("Architect", p["architect"]), ("Delivered by", p["by"]), ("Systems", ", ".join(p["systems"]))]
    dl = "".join(f"<div><dt>{k}</dt><dd>{E(v)}</dd></div>" for k, v in facts if v)
    gal = "\n".join(
        f'<button class="gallery__item" data-full="{wix(m, 2000, 2000, "fit")}" aria-label="Open photo {j + 1} of {len(p["images"])}"><img src="{wix(m, 900, 900, "fit")}" alt="" loading="lazy"></button>'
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
    <span class="nextp__img"><img src="{wix(nxt['images'][0], 1600, 700)}" alt="" loading="lazy"></span>
  </a>
  <dialog class="lightbox" aria-label="Photo viewer">
    <img alt="">
    <button class="lightbox__close round" aria-label="Close">×</button>
    <button class="lightbox__prev round" aria-label="Previous photo">‹</button>
    <button class="lightbox__next round" aria-label="Next photo">›</button>
  </dialog>
"""
    page(f"portfolio/{p['slug']}.html", f"{p['title']} — Kaashni", p["summary"], body, current="portfolio.html")

# ---------------------------------------------------------------- Blog
bl = page_head("Journal", "Notes on doors, glass and space.",
    "News from the group, and what we're learning about the places people live and work in.")
bl += f"""
  <section class="blog" data-theme-zone="white">
    {post_card(POSTS[0], big=True)}
    <div class="posts">{''.join(post_card(p) for p in POSTS[1:])}</div>
  </section>
"""
page("blog.html", "Journal — Kaashni", "News and articles from Kaashni.", bl, current="blog.html")

for i, p in enumerate(POSTS):
    parts = []
    for kind, val in p["body"]:
        if kind == "p": parts.append(f"<p>{E(val)}</p>")
        elif kind == "h2": parts.append(f"<h2>{E(val)}</h2>")
        elif kind == "img": parts.append(f'<figure><img src="{wix(val, 1400, 900, "fit")}" alt="" loading="lazy"></figure>')
    others = [o for o in POSTS if o is not p][:2]
    body = f"""
  <div class="readbar" aria-hidden="true"><span></span></div>
  <article class="article" data-theme-zone="white">
    <header class="article__head" data-reveal>
      <p class="phead__kicker"><a href="../blog.html">Journal</a>, {E(p['tag'])}</p>
      <h1 class="article__title">{E(p['title'])}</h1>
      <p class="article__meta">By {E(p['author'])}, {day(p['date'])}</p>
    </header>
    <figure class="article__cover"><img src="{wix(p['cover'], 2000, 1100)}" alt=""></figure>
    <div class="article__body">{''.join(parts)}</div>
  </article>
  <section class="journal-teaser" data-theme-zone="mist">
    <div class="sec-row"><h2 class="sec-title">Keep reading</h2><a class="more" href="../blog.html">All articles</a></div>
    <div class="posts">{''.join(post_card(o, r="../") for o in others)}</div>
  </section>
"""
    page(f"blog/{p['slug']}.html", f"{p['title']} — Kaashni Journal", p["excerpt"], body, current="blog.html")

# ---------------------------------------------------------------- About
milestones = [
    ("2001", "The beginning", "Prakashchand Bandamutha starts the business, making windows and partitions in Bengaluru."),
    ("2016", "Indaux", "Kaashni Hardwaress becomes the sole distributor of Indaux, Spain, in Karnataka."),
    ("2019", "Sliding doors", "We begin manufacturing our own sliding doors."),
    ("2022", "Sekkei Systems", "Top-hung sliding, telescopic and sliding folding doors, with no channel on the floor."),
    ("2023", "Pearl Concept", "Glass partitions and a full furniture hardware range, with a centre to try it all."),
    ("2024", "Hyderabad", "We open a showroom in Hyderabad on 17 July."),
]
tl = "\n".join(f'<li class="tl__item" data-year="{y}"><h3>{E(t)}</h3><p>{E(d)}</p></li>' for y, t, d in milestones)



def client_logo(name, media, hidden=False):
    return f'<li{" aria-hidden=true" if hidden else ""}><img src="{wix(media, 360, 200, "fit")}" alt="{"" if hidden else E(name)}" loading="lazy"></li>'


def clients_marquee():
    half = len(CLIENTS) // 2
    rows = []
    for i, part in enumerate([CLIENTS[:half], CLIENTS[half:]]):
        items = "".join(client_logo(n, m) for n, m in part) + "".join(client_logo(n, m, True) for n, m in part)
        rows.append(f'<ul class="marquee__row{" marquee__row--rev" if i else ""}">{items}</ul>')
    return f"""<section class="clientsm" data-theme-zone="mist">
    <div class="sec-row" data-reveal><h2 class="sec-title">Some of the companies we work with</h2><a class="more" href="{{{{R}}}}about.html">Our story</a></div>
    <div class="marquee" aria-label="Client logos">{''.join(rows)}</div>
  </section>"""


feature = next(p for p in PROJECTS if p["slug"] == "quest-learning-academy")
home = home.replace("{{HOME_PARTITIONS}}", f"""<section class="hpart" data-theme-zone="white">
    <div class="hpart__head" data-reveal>
      <p class="phead__kicker">Office partitions</p>
      <h2 class="cta__title">Partitions that move with your office.</h2>
      <p class="hpart__lede">Demountable aluminium and glass partitions in eight series, for offices and hospitals. Made to your layout, and rebuilt when it changes.</p>
      <div class="phead__actions"><a class="btn btn--solid" href="office-partitions.html">Explore partitions</a><a class="btn" href="contact.html">Plan a project</a></div>
    </div>
  </section>
  {zoom_image("dc8280_906acee1a2d0491d987effa397a007f5~mv2.jpg", "An office with aluminium and clear glass partitions")}""")
home = home.replace("{{HOME_CLIENTS}}", clients_marquee().replace("{{R}}", ""))
home = home.replace("{{HOME_FEATURE}}", f"""<section class="feature" data-theme-zone="black">
    <div class="feature__text" data-reveal>
      <p class="phead__kicker">Featured project</p>
      <h2 class="cta__title">{E(feature['title'])}</h2>
      <p class="hpart__lede">{E(feature['summary'])}</p>
      <div class="phead__actions"><a class="btn btn--solid" href="portfolio/{feature['slug']}.html">See the project</a></div>
    </div>
  </section>
  <div class="feature__img" data-theme-zone="black">{zoom_image(feature['images'][0], feature['title'])}</div>""")
home = home.replace("{{HOME_WORK}}", work_section(PROJECTS[:6], "Recent work"))
since = [("2001", "Founded in Bengaluru"), ("2016", "Indaux, sole distributor"), ("2019", "Our own sliding doors"),
         ("2022", "Sekkei Systems"), ("2023", "Pearl Concept"), ("2024", "Hyderabad showroom")]
home = home.replace("{{HOME_SINCE}}", f"""<section class="since" data-theme-zone="white">
    <div class="sec-row" data-reveal><h2 class="sec-title">Since 2001.</h2><a class="more" href="about.html">Our story</a></div>
    <ol class="since__line" data-reveal>{''.join(f'<li><span class="since__y">{y}</span><span>{E(t)}</span></li>' for y, t in since)}</ol>
  </section>""")
home = home.replace("{{HOME_JOURNAL}}", f"""<section class="journal-teaser" data-theme-zone="white">
    <div class="sec-row"><h2 class="sec-title">From the journal</h2><a class="more" href="blog.html">All articles</a></div>
    <div class="posts">{''.join(post_card(p) for p in [x for x in POSTS if x['tag'] != 'Hexa'][:2])}</div>
  </section>""")
page("index.html", "Kaashni — doors, partitions and hardware, Bengaluru",
     "Kaashni builds doors, partitions and furniture hardware in Bengaluru, through Pearl Concept, its hardware experience centre, and Sekkei, its online store for door systems.",
     home, theme="white")

# ---------------------------------------------------------------- Pearl Concept
pearl = page_head("A hardware experience centre in Bengaluru", "Pearl Concept",
    "Door handles, furniture hardware and partitions, fitted and working, so you can try them before you choose.",
    '<a class="btn btn--solid" href="https://www.google.com/maps/search/?api=1&amp;query=31+Ragavanagar+Mysore+Road+Bengaluru+560026" rel="noopener">Get directions</a><a class="btn" href="tel:+918310259073">Call to plan a visit</a>')
pearl += """
  <section class="venture venture--pearl venture--page" data-scrub="pearl" data-theme-zone="mist">
    <div class="venture__body">
      <div class="venture__copy" data-reveal>
        <p class="venture__lede">Hardware is chosen by hand. A catalogue can't tell you how a hinge closes or how a handle sits in your palm.</p>
        <p>At Pearl Concept every piece is mounted and working, in every finish we stock, with Hettich, Häfele and Indaux side by side. Open the drawers, slide the doors, compare the finishes in daylight.</p>
      </div>
      {{HANDLES}}
    </div>
  </section>

  <section class="cards3" data-theme-zone="white" data-reveal>
    <h2 class="sec-title">What you'll find there</h2>
    <div class="cards3__grid">
      <div><h3>Door handles</h3><p>Lever, pull and mortise handles in every finish, mounted on real doors.</p></div>
      <div><h3>Furniture hardware</h3><p>Hinges, drawer systems, runners and lift-ups from Hettich, Häfele and Indaux.</p></div>
      <div><h3>Doors and partitions</h3><p>Working Sekkei sliding systems and office partitions, at full size.</p></div>
    </div>
  </section>
""" + steps("Plan your visit", [
    ("Bring your plans", "Floor plans, a door list, or photos of the space are enough to start."),
    ("Try the hardware", "We walk you through the options that suit each door and cabinet."),
    ("Leave with a schedule", "You go home with a hardware list for the whole project, with prices."),
]) + cta("31 Ragavanagar, Mysore Road", "Open Monday to Saturday, 11 am to 6 pm. Closed on Sundays.",
    '<a class="btn btn--solid" href="https://www.google.com/maps/search/?api=1&amp;query=31+Ragavanagar+Mysore+Road+Bengaluru+560026" rel="noopener">Get directions</a><a class="btn" href="contact.html">Contact us</a>')
pearl = pearl.replace("{{HANDLES}}", HANDLES)
page("pearl-concept.html", "Pearl Concept — hardware experience centre, Bengaluru",
     "Try door handles, furniture hardware and partitions before you buy, at Pearl Concept on Mysore Road, Bengaluru.",
     pearl, current="pearl-concept.html")

# ---------------------------------------------------------------- Sekkei
sk = page_head("Architectural systems, sold online at sekkei.in", "Sekkei",
    "Top-hung sliding, telescopic and folding doors with no track on the floor, and wardrobe shutters made to your size, finish and glass.",
    '<a class="btn btn--solid" href="https://www.sekkei.in" rel="noopener">Shop on sekkei.in</a><a class="btn" href="contact.html">Ask for a quote</a>')
sk += zoom_image("dc8280_772dd81b982741fe91ee8100f5c32b1c~mv2.jpg", "A Sekkei sliding door system")
sk += chapters("The systems", [
    ("Sliding doors", "Single and double glass doors that close softly. One-way and two-way versions.", "dc8280_76c1057219e5474e8daa9aeebc4bf3f4~mv2.jpg"),
    ("Telescopic doors", "One fixed panel with two, three or four sliding panels that stack together. Nothing runs along the floor.", "dc8280_d566e8c5044a45ff8c4a49a1470d90e5~mv2.jpeg"),
    ("Two-way telescopic", "Panels stack to both sides, so a wide opening clears from the middle.", "dc8280_cd03046d9bac4c64bd81fdb6dac24bd3f000.jpg"),
    ("Synchronised doors", "Pull one leaf and the other moves with it, like a lift door.", "dc8280_87aeda4e59c040269f959ce43b8afc00f000.jpg"),
    ("Sliding folding doors", "Slim frames that fold away to one side, from 1+1 up to 1+4 panels.", "dc8280_9d84ddbf7af945d2afd916936e6a5881~mv2.jpeg"),
    ("Sliding wardrobes", "Shutters in glass, wood and other materials, in champagne, black or chrome, on a 17 mm track with 5 mm toughened glass.", "dc8280_696ffe86e00b4ab4a8e81ad5d23ada62~mv2.png"),
    ("Swing and hinged doors", "Glass swing doors with mortise handles and butterfly hinges, and floor-spring doors for entrances.", "dc8280_e80500e252ae4ddfb16e2dac1f030ef6~mv2.jpg"),
])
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
      <figure><img src="%s" alt="" loading="lazy"><figcaption><strong>H and C handles</strong>Profile handles that run the full height of the shutter.</figcaption></figure>
      <figure><img src="%s" alt="" loading="lazy"><figcaption><strong>H and C tracks</strong>Including a 30 mm C track for heavier doors.</figcaption></figure>
      <figure><img src="%s" alt="" loading="lazy"><figcaption><strong>Wheel kit</strong>Anti-dust and anti-tilt, so doors stay smooth and straight.</figcaption></figure>
      <figure><img src="%s" alt="" loading="lazy"><figcaption><strong>Any RAL colour</strong>Profiles in custom RAL shades, subject to availability.</figcaption></figure>
    </div>
  </section>
""" % (wix("dc8280_b690ef54b4d544cd910e0251ff034526~mv2.png", 700, 700, "fit"), wix("dc8280_457bd82520ed429b86e512390b1ac3ab~mv2.jpg", 700, 700),
       wix("dc8280_037017fe2c784add86ab7aaf0dd3f843~mv2.png", 700, 700, "fit"), wix("dc8280_8cf78661b83549878ec1fd1eea233b62~mv2.jpg", 700, 700))
sk += cta("Configure it on sekkei.in", "Choose the system, profile and finish, enter your sizes, and see the price as you build.",
    '<a class="btn btn--solid" href="https://www.sekkei.in" rel="noopener">Open sekkei.in</a><a class="btn" href="pearl-concept.html">See it at Pearl Concept</a>')
page("sekkei.html", "Sekkei — sliding, telescopic and folding door systems",
     "Top-hung sliding, telescopic and folding doors and sliding wardrobes from Kaashni, sold online at sekkei.in.",
     sk, current="sekkei.html")

# ---------------------------------------------------------------- Office partitions
op = page_head("Demountable office partitions", "Partitions that move with your office.",
    "Modular aluminium and glass partitions for offices and hospitals, made to your layout and taken down and rebuilt when it changes.",
    '<a class="btn btn--solid" href="mailto:hi@kaashni.co.in?subject=Partition%20catalogue">Request the catalogue</a><a class="btn" href="contact.html">Plan a project</a>')
op += zoom_image("dc8280_906acee1a2d0491d987effa397a007f5~mv2.jpg", "An office with aluminium and clear glass partitions")
op += """
  <section class="specs" data-theme-zone="white" data-reveal>
    <h2 class="sec-title">Across the range</h2>
    <dl class="specs__grid">
      <div><dt>Glass</dt><dd>6 to 12 mm</dd></div>
      <div><dt>Height</dt><dd>Up to 3,000 mm</dd></div>
      <div><dt>Sound insulation</dt><dd>About 28 to 52 dB</dd></div>
      <div><dt>Series</dt><dd>Eight</dd></div>
    </dl>
  </section>
"""
op += strip("The series", [(n, "", m) for n, m in [
    ("Nano 25", "dc8280_0128705f00204800960df9bb1d83a144~mv2.jpg"), ("Neo 45", "dc8280_ae4cf73e3e464075abde2e8987e17c61~mv2.jpg"),
    ("Pro 75", "dc8280_c5156ef5130e4d90ace52b3b148af0e3~mv2.jpg"), ("Ultra 85", "dc8280_fe2586382d034233aa53168fd90de998~mv2.jpg"),
    ("Max 85", "dc8280_a37f3cc3e68b402e858d518600b348a3~mv2.jpg"), ("Plus 85", "dc8280_9344a950b8f94d19b97661ab9399a15e~mv2.jpg"),
    ("Vista 85", "dc8280_014af614955d4821b77d85a4e16bc3c9~mv2.jpg"), ("Giga 100", "dc8280_b4a8d5ccb35644c39d292e671e658bde~mv2.jpg")]],
    zone="mist", note="Each series has its own catalogue with profile sizes, glass options and acoustic ratings. Ask us for the one that fits your project.")
op += steps("How a partition project runs", [
    ("Consultation", "We visit, measure and understand how the space will be used."),
    ("Design", "Layouts, elevations and the right series for each wall."),
    ("Fabrication", "Profiles and glass are made to the measured sizes."),
    ("Installation", "Our team installs with minimal disruption to the office."),
    ("Maintenance", "We come back to adjust, repair or reconfigure."),
], zone="white")
op += work_section([p for p in PROJECTS if p["type"] in ("Office", "Education")][:3], "Partition projects", zone="white")
op += cta("Planning an office?", "Send us a floor plan and we'll suggest the series and layout.",
    '<a class="btn btn--solid" href="contact.html">Start a project</a><a class="btn" href="mailto:hi@kaashni.co.in?subject=Partition%20catalogue">Request the catalogue</a>')
page("office-partitions.html", "Office partitions — Kaashni",
     "Demountable aluminium and glass office partitions in eight series, designed, made and installed by Kaashni.",
     op, current="office-partitions.html")

# ---------------------------------------------------------------- Hexa
hx = page_head("Kaashni in Hyderabad", "Hexa",
    "Glass and aluminium for homes and offices in Hyderabad, with the same systems and the same team approach as Kaashni in Bengaluru.",
    '<a class="btn btn--solid" href="mailto:hexa@sekkei.in">Write to Hexa</a><a class="btn" href="blog/hexa-opens-in-hyderabad.html">Read the launch story</a>')
hx += zoom_image("dc8280_521c9566f794403ab25fbfdec6916e59~mv2.jpg", "A Hexa glass and aluminium interior")
hx += """
  <section class="statement statement--plain" data-theme-zone="white" data-reveal>
    <p class="statement__text">Hyderabad is building fast. We opened our showroom there on 17 July 2024 to bring Kaashni's quality closer to the architects and homeowners shaping the city.</p>
  </section>
"""
hx += strip("What Hexa makes", [
    ("Office partitions", "", "11062b_a63acb5f181a427e872102c644ee49fa~mv2.jpg"),
    ("Telescopic doors", "", "dc8280_f69acf333b834c93b1019249bf3dd24d~mv2.jpg"),
    ("Synchronised doors", "", "dc8280_d37261c1eea14446b0cf2fa7a56af699~mv2.jpg"),
    ("Shower cubicles", "", "dc8280_a6439fca92e3409c8b843dd5bf607b37~mv2.jpg"),
    ("Sliding wardrobes", "", "dc8280_f16310262c974f73b038e790de7f36a7~mv2.png"),
    ("Profile doors", "", "dc8280_c12fd3083c704d849317c0881fed9446~mv2.webp"),
], zone="black")
hx += """
  <section class="cards3 cards3--4" data-theme-zone="white" data-reveal>
    <h2 class="sec-title">Why Hexa</h2>
    <div class="cards3__grid">
      <div><h3>Craftsmanship</h3><p>The same fabrication standards as our Bengaluru work.</p></div>
      <div><h3>Made to measure</h3><p>Every door and partition built for its opening.</p></div>
      <div><h3>One team, start to finish</h3><p>From the first visit to the final adjustment.</p></div>
      <div><h3>Considered design</h3><p>Slim profiles, premium finishes and glass that does more.</p></div>
    </div>
  </section>
"""
hx += steps("How we work", [
    ("Consultation", "We understand the space and how you'll use it."),
    ("Design", "Drawings, finishes and glass, agreed before anything is made."),
    ("Manufacturing", "Made to your site measurements."),
    ("Installation", "Fitted and adjusted by our own team."),
])
hx += work_section([p for p in PROJECTS if p["city"] == "Hyderabad"][:3], "Hexa projects in Hyderabad", zone="white")
hx += cta("Visit the Hyderabad showroom", "Write to us and we'll send directions and set a time.",
    '<a class="btn btn--solid" href="mailto:hexa@sekkei.in">hexa@sekkei.in</a><a class="btn" href="tel:+918310259073">+91 83102 59073</a>')
page("hexa.html", "Hexa — glass and aluminium interiors, Hyderabad",
     "Hexa is Kaashni's Hyderabad venture: office partitions, telescopic and synchronised doors, wardrobes and shower cubicles.",
     hx, current="hexa.html")

# ---------------------------------------------------------------- Portfolio
types = sorted({p["type"] for p in PROJECTS})
chips = '<button class="chip on" data-filter="all" aria-pressed="true">All</button>' + "".join(
    f'<button class="chip" data-filter="{t}" aria-pressed="false">{t}</button>' for t in types)
pf = page_head("Work", "Openings we've filled.",
    "Homes, offices, shops and schools in Bengaluru and Hyderabad, fitted with Kaashni and Sekkei systems.")
pf += f"""
  <section class="portfolio" data-theme-zone="white">
    <div class="chips" role="group" aria-label="Filter projects">{chips}</div>
    <div class="tiles tiles--grid" data-tiles>
      {''.join(project_tile(p, big=(i == 0)) for i, p in enumerate(PROJECTS))}
    </div>
  </section>
"""
pf += cta("Have a project in mind?", "Tell us about the space and we'll suggest systems that suit it.",
    '<a class="btn btn--solid" href="contact.html">Start a project</a>')
page("portfolio.html", "Work — Kaashni projects", "Residential, office, retail and education projects by Kaashni.",
     pf, current="portfolio.html")

for i, p in enumerate(PROJECTS):
    nxt = PROJECTS[(i + 1) % len(PROJECTS)]
    facts = [("Completed", month(p["date"])), ("Type", p["type"]), ("Location", p["city"]), ("Client", p["client"]),
             ("Architect", p["architect"]), ("Delivered by", p["by"]), ("Systems", ", ".join(p["systems"]))]
    dl = "".join(f"<div><dt>{k}</dt><dd>{E(v)}</dd></div>" for k, v in facts if v)
    gal = "\n".join(
        f'<button class="gallery__item" data-full="{wix(m, 2000, 2000, "fit")}" aria-label="Open photo {j + 1} of {len(p["images"])}"><img src="{wix(m, 900, 900, "fit")}" alt="" loading="lazy"></button>'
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
    <span class="nextp__img"><img src="{wix(nxt['images'][0], 1600, 700)}" alt="" loading="lazy"></span>
  </a>
  <dialog class="lightbox" aria-label="Photo viewer">
    <img alt="">
    <button class="lightbox__close round" aria-label="Close">×</button>
    <button class="lightbox__prev round" aria-label="Previous photo">‹</button>
    <button class="lightbox__next round" aria-label="Next photo">›</button>
  </dialog>
"""
    page(f"portfolio/{p['slug']}.html", f"{p['title']} — Kaashni", p["summary"], body, current="portfolio.html")

# ---------------------------------------------------------------- Blog
bl = page_head("Journal", "Notes on doors, glass and space.",
    "News from the group, and what we're learning about the places people live and work in.")
bl += f"""
  <section class="blog" data-theme-zone="white">
    {post_card(POSTS[0], big=True)}
    <div class="posts">{''.join(post_card(p) for p in POSTS[1:])}</div>
  </section>
"""
page("blog.html", "Journal — Kaashni", "News and articles from Kaashni.", bl, current="blog.html")

for i, p in enumerate(POSTS):
    parts = []
    for kind, val in p["body"]:
        if kind == "p": parts.append(f"<p>{E(val)}</p>")
        elif kind == "h2": parts.append(f"<h2>{E(val)}</h2>")
        elif kind == "img": parts.append(f'<figure><img src="{wix(val, 1400, 900, "fit")}" alt="" loading="lazy"></figure>')
    others = [o for o in POSTS if o is not p][:2]
    body = f"""
  <div class="readbar" aria-hidden="true"><span></span></div>
  <article class="article" data-theme-zone="white">
    <header class="article__head" data-reveal>
      <p class="phead__kicker"><a href="../blog.html">Journal</a>, {E(p['tag'])}</p>
      <h1 class="article__title">{E(p['title'])}</h1>
      <p class="article__meta">By {E(p['author'])}, {day(p['date'])}</p>
    </header>
    <figure class="article__cover"><img src="{wix(p['cover'], 2000, 1100)}" alt=""></figure>
    <div class="article__body">{''.join(parts)}</div>
  </article>
  <section class="journal-teaser" data-theme-zone="mist">
    <div class="sec-row"><h2 class="sec-title">Keep reading</h2><a class="more" href="../blog.html">All articles</a></div>
    <div class="posts">{''.join(post_card(o, r="../") for o in others)}</div>
  </section>
"""
    page(f"blog/{p['slug']}.html", f"{p['title']} — Kaashni Journal", p["excerpt"], body, current="blog.html")

# ---------------------------------------------------------------- About
milestones = [
    ("2001", "The beginning", "Prakashchand Bandamutha starts the business, making windows and partitions in Bengaluru."),
    ("2016", "Indaux", "Kaashni Hardwaress becomes the sole distributor of Indaux, Spain, in Karnataka."),
    ("2019", "Sliding doors", "We begin manufacturing our own sliding doors."),
    ("2022", "Sekkei Systems", "Top-hung sliding, telescopic and sliding folding doors, with no channel on the floor."),
    ("2023", "Pearl Concept", "Glass partitions and a full furniture hardware range, with a centre to try it all."),
    ("2024", "Hyderabad", "We open a showroom in Hyderabad on 17 July."),
]
tl = "\n".join(f'<li class="tl__item" data-year="{y}"><h3>{E(t)}</h3><p>{E(d)}</p></li>' for y, t, d in milestones)
clients = ["dc8280_4f944318ae5d4e38ac26644a6d8a3ee9~mv2.png", "dc8280_b58eee88282e4064a07c5660e0573e14~mv2.jpg",
           "dc8280_efa7c7b06a7d4231bc4e482d15a5ac3b~mv2.png", "dc8280_7465f13baa474b26b89cdde4b5f86d48~mv2.png",
           "dc8280_e82ffcf2f37e421686a8af2246db18d2~mv2.png", "dc8280_6fb5077338cb49b29ca144612d310852~mv2.png",
           "dc8280_e732f5c3f5774dc39fc8c4105ba88f99~mv2.png", "dc8280_897d7e60037f4944947de26d201fd124~mv2.png",
           "dc8280_f2027f55acc84b59bfdc3db75b4590f2~mv2.png", "dc8280_3fae87a58b5a43df82b799b541b31a68~mv2.jpeg"]
ab = page_head("About Kaashni", "Since 2001.",
    "A family business from Bengaluru that grew from windows and partitions into a group of hardware and interiors ventures.")
ab += f"""
  <section class="tl" data-timeline data-theme-zone="black">
    <div class="tl__stick"><p class="tl__year" aria-hidden="true">2001</p></div>
    <ol class="tl__list">{tl}</ol>
  </section>
  <section class="mission" data-theme-zone="white">
    <div class="mission__text" data-reveal>
      <h2 class="mission__title">Redefining the way we move.</h2>
      <p>Our mission is to change how spaces work with furniture hardware and door systems that are as well made as they look. Craftsmanship, quality and the people we build for guide every decision.</p>
    </div>
    <figure class="mission__img"><img src="{wix('dc8280_cceacbc33a5847d0ab78af4f9e624d1a~mv2.jpg', 1200, 1400)}" alt="" loading="lazy"></figure>
  </section>
  <section class="clients" data-theme-zone="mist" data-reveal>
    <h2 class="sec-title">Some of the companies we work with</h2>
    <ul class="clients__grid">{''.join(client_logo(n, m) for n, m in CLIENTS)}</ul>
  </section>
"""
ab += cta("Work with us", "Visit Pearl Concept, shop Sekkei online, or bring us a project.",
    '<a class="btn btn--solid" href="contact.html">Contact us</a><a class="btn" href="portfolio.html">See our work</a>')
page("about.html", "About — Kaashni", "Kaashni's story, from windows and partitions in 2001 to Sekkei and Pearl Concept.",
     ab, current="about.html")

# ---------------------------------------------------------------- Contact
ct = page_head("Contact", "Bring us an opening.", "A door, a wall, a whole office. Tell us what you're working on and we'll reply within a working day.")
ct += """
  <section class="contactp" data-theme-zone="white">
    <form class="form" data-mailto="hi@kaashni.co.in">
      <div class="form__row">
        <label>First name<input name="first" autocomplete="given-name" required></label>
        <label>Last name<input name="last" autocomplete="family-name"></label>
      </div>
      <label>Email<input name="email" type="email" autocomplete="email" required></label>
      <label>Phone<input name="phone" type="tel" autocomplete="tel"></label>
      <label>What are you working on?
        <select name="topic">
          <option>A home</option><option>An office</option><option>A shop or showroom</option><option>Buying hardware</option><option>Something else</option>
        </select>
      </label>
      <label>Message<textarea name="message" rows="5" required></textarea></label>
      <button class="btn btn--solid" type="submit">Send message</button>
      <p class="form__note" role="status"></p>
    </form>
    <div class="contactp__info">
      <div><h2>Pearl Concept, Bengaluru</h2><p>31 Ragavanagar, Mysore Road<br>New Timberyard Layout<br>Bengaluru 560026</p>
        <p><a href="https://www.google.com/maps/search/?api=1&amp;query=31+Ragavanagar+Mysore+Road+Bengaluru+560026" rel="noopener">Get directions</a></p></div>
      <div><h2>Hours</h2><p>Monday to Saturday, 11 am to 6 pm<br>Closed on Sundays</p></div>
      <div><h2>Call</h2><p><a href="tel:+918310259073">+91 83102 59073</a><br><a href="tel:+919742032149">+91 97420 32149</a></p></div>
      <div><h2>Email</h2><p><a href="mailto:hi@kaashni.co.in">hi@kaashni.co.in</a><br>Hexa, Hyderabad: <a href="mailto:hexa@sekkei.in">hexa@sekkei.in</a></p></div>
    </div>
  </section>
"""
page("contact.html", "Contact — Kaashni", "Visit Pearl Concept on Mysore Road, Bengaluru, call +91 83102 59073, or write to hi@kaashni.co.in.",
     ct, current="contact.html")
