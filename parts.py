"""Coded motion pieces for the Kaashni site: product rooms, glass swatches, Sekkei Core,
AR Zone, the Pearl Concept store walk and the aluminium recycling loop.
Nothing here uses photographs; every picture is drawn in HTML, CSS or SVG."""
import html
import zlib

H = lambda s: zlib.crc32(s.encode()) % 10 ** 8

E = lambda s: html.escape(str(s), quote=True)

# =================================================================== product rooms (CSS 3D)
# Room space: 440 wide, 300 high, back wall at z = -560, floor runs forward to z = +150.
# Panels are positioned in room pixels (1 px ~ 1 cm) and pushed back with translateZ.

FIN = {"black": "#2a2a2d", "champagne": "#b7a07a", "bronze": "#5d4838", "gold": "#b8954a", "coffee": "#4a3529"}


def _gl(cls, left, top, w, h, z, extra="", style=""):
    return (f'<i class="gl {cls}" style="left:{left}px;top:{top}px;width:{w}px;height:{h}px;--z:{z}px;{style}">{extra}</i>')


def _sh(left, z, w, d=26):
    """contact shadow on the floor: floor-local y = z + 560"""
    return f'<b class="sc__sh" style="left:{left}px;top:{z + 560 - d / 2:.0f}px;width:{w}px;height:{d}px"></b>'


WINDOW = '<i class="sc__win"><i></i></i>'
PLANT = '<i class="sc__plant" style="left:{x}px;--z:{z}px"><i></i></i>'


def _room(kind, floor_extra, inner, back_extra="", studio=False, finish="black"):
    return (f'<div class="scene scene--{kind}{" scene--studio" if studio else ""}" data-scene style="--fr:{FIN[finish]}" aria-hidden="true">'
            f'<div class="sc__fit"><div class="sc__cam"><div class="sc__room">'
            f'<i class="sc__back">{back_extra}</i><i class="sc__ceil"><i class="sc__cove"></i></i>'
            f'<i class="sc__floor">{floor_extra}</i><i class="sc__wl"></i><i class="sc__wr"></i>'
            f'{inner}</div></div></div></div>')


def scene(kind):
    Z = -230
    if kind == "telescopic":
        inner = f'<i class="sc__rail" style="left:36px;top:44px;width:368px;--z:{Z - 4}px"></i>'
        inner += "".join(_gl("tp", 40 + 90 * i, 48, 90, 252, Z + 5 * i, style=f"--i:{i}") for i in range(3))
        inner += _gl("", 310, 48, 90, 252, Z + 15)
        inner += PLANT.format(x=300, z=-520)
        return _room(kind, _sh(40, Z, 360), inner, WINDOW)
    if kind == "synchro":
        inner = f'<i class="sc__rail" style="left:36px;top:44px;width:368px;--z:{Z - 4}px"></i>'
        inner += _gl("", 40, 48, 90, 252, Z) + _gl("", 310, 48, 90, 252, Z)
        inner += _gl("sy sy--l", 130, 48, 90, 252, Z + 8) + _gl("sy sy--r", 220, 48, 90, 252, Z + 8)
        inner += PLANT.format(x=90, z=-520)
        return _room(kind, _sh(40, Z, 360), inner, WINDOW, finish="champagne")
    if kind == "slide-fold":
        leaf = lambda child: f'<i class="sf"><i class="gl gl--in"></i>{child}</i>'
        nest = leaf(leaf(leaf(leaf(""))))
        inner = f'<i class="sc__rail" style="left:36px;top:44px;width:368px;--z:{Z - 4}px"></i>'
        inner += f'<i class="sfw" style="left:40px;top:48px;--z:{Z}px">{nest}</i>'
        inner += PLANT.format(x=330, z=-520)
        return _room(kind, _sh(40, Z, 360), inner, WINDOW, finish="bronze")
    if kind == "single-sliding":
        inner = f'<i class="sc__rail" style="left:36px;top:44px;width:368px;--z:{Z - 4}px"></i>'
        inner += _gl("gl--band", 40, 48, 180, 252, Z) + _gl("gl--band", 220, 48, 180, 252, Z + 1, style="opacity:.0")
        inner += _gl("ss gl--band", 220, 48, 180, 252, Z + 9, '<i class="pull"></i>')
        inner += '<i class="sc__desk" style="left:60px;--z:-520px"></i>'
        return _room(kind, _sh(40, Z, 360), inner, '<i class="sc__shelf"></i>')
    if kind == "arc-doors":
        inner = '<i class="arc__frame" style="left:92px;top:32px;--z:-250px"></i>'
        inner += _gl("arc arc--l", 100, 40, 120, 260, -246) + _gl("arc arc--r", 220, 40, 120, 260, -246)
        return _room(kind, _sh(92, -250, 256), inner, '<i class="sc__glow"></i>', finish="gold")
    if kind == "profile-doors":
        shelves = '<i class="cab__in"><i></i><i></i><i></i></i>'
        sh = "".join(_gl(f"shut shut--{i}", 0, 0, 100, 230, 0, '<i class="pull pull--c"></i>', style=f"left:{i * 100}px;--d:{i * .18}s") for i in range(3))
        inner = f'<i class="cab" style="left:70px;top:70px;--z:-340px">{shelves}{sh}</i>'
        return _room(kind, _sh(70, -340, 300, 34), inner, "", finish="black")
    if kind == "office-cabins":
        inner = '<i class="sc__desk sc__desk--in" style="left:190px;--z:-420px"></i><i class="sc__chair" style="left:240px;--z:-350px"></i>'
        inner += _gl("gl--band", 80, 60, 180, 240, -200) + _gl("gl--band", 260, 60, 100, 240, -199, style="opacity:.25")
        inner += _gl("cb-door gl--band", 260, 60, 100, 240, -192, '<i class="pull"></i>')
        inner += _gl("gl--band side", 80, 60, 360, 240, -200)
        inner += '<i class="cb-top" style="left:80px;top:54px;width:280px;--z:-200px"></i>'
        return _room(kind, _sh(80, -200, 280) + '<b class="sc__rug"></b>', inner, '<i class="sc__shelf"></i>')
    if kind == "shower-cubicles":
        inner = '<i class="sh__head" style="left:330px;top:60px;--z:-552px"></i>'
        inner += '<i class="sh__water" style="left:300px;top:76px;--z:-430px"><i></i><i></i><i></i><i></i><i></i></i>'
        inner += _gl("gl--clear side", 160, 50, 300, 250, -260) + _gl("gl--clear steam", 260, 50, 180, 250, -260)
        inner += _gl("gl--clear sh-door steam", 160, 50, 100, 250, -256, '<i class="knob"></i>')
        return _room(kind, _sh(160, -260, 280), inner, '<i class="sc__niche"></i>', finish="gold")
    if kind == "sliding-wardrobes":
        clothes = "".join(f'<i style="--c:{c};--w:{w}px"></i>' for c, w in
                          [("#c7b9a6", 24), ("#3d4552", 30), ("#e9e4da", 22), ("#8c6b52", 28), ("#2d2d30", 26), ("#a9b7c0", 24), ("#d8cbb8", 30), ("#5f6a58", 24), ("#efe9df", 22), ("#3a3330", 28)])
        inner = f'<i class="wd__box" style="--z:-470px"><i class="wd__rod"></i><i class="wd__clothes">{clothes}</i><i class="wd__shelf"></i></i>'
        inner += _gl("wd wd--a gl--tint", 20, 40, 136, 260, -400) + _gl("wd wd--c gl--tint", 288, 40, 136, 260, -400)
        inner += _gl("wd wd--b gl--tint", 154, 40, 136, 260, -392)
        return _room(kind, _sh(20, -400, 400), inner, "", finish="black")
    if kind == "laminated-glass":
        layers = '<i class="lam__g"></i><i class="lam__f"></i><i class="lam__g lam__g--b"></i>'
        inner = f'<i class="lam" style="left:120px;top:30px;--z:-330px">{layers}</i>'
        return _room(kind, "", inner, "", studio=True)
    raise ValueError(kind)


# =================================================================== glass families (generated swatches)
_SWN = [0]


def _uniq(svg):
    """give every id in one swatch a suffix, so the same swatch can appear twice on a page"""
    import re
    _SWN[0] += 1
    k = f"_{_SWN[0]}"
    ids = set(re.findall(r'id="([^"]+)"', svg))
    for i in ids:
        svg = svg.replace(f'id="{i}"', f'id="{i}{k}"').replace(f'url(#{i})', f'url(#{i}{k})')
    return svg


def _sw(*a, **kw):
    return _uniq(_sw0(*a, **kw))


def _sw0(pattern_defs, fill, name, tint="#e9eef0", w=240, h=300):
    pid = "p" + str(H(name))
    return (f'<svg class="gsw" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{E(name)}">'
            f'<defs><pattern id="{pid}" patternUnits="userSpaceOnUse" {pattern_defs[0]}>{pattern_defs[1]}</pattern>'
            f'<linearGradient id="{pid}s" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".55"/><stop offset=".28" stop-color="#fff" stop-opacity="0"/>'
            f'<stop offset=".5" stop-color="#fff" stop-opacity=".18"/><stop offset=".62" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
            f'<rect width="{w}" height="{h}" rx="14" fill="{tint}"/>'
            f'<rect width="{w}" height="{h}" rx="14" fill="url(#{pid})"/>{fill}'
            f'<rect class="gsw__sheen" width="{w}" height="{h}" rx="14" fill="url(#{pid}s)"/>'
            f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="13.5" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1.5"/>'
            f'<text x="{w - 16}" y="{h - 16}" text-anchor="end" class="gsw__mark" fill="#fff" fill-opacity=".75" font-size="9" font-family="Inter, Arial, sans-serif" font-weight="600" letter-spacing="2">SEKKEI</text></svg>')


def _weave(c1, c2, s=8):
    return (f'width="{s * 2}" height="{s * 2}"',
            f'<rect width="{s}" height="{s}" fill="{c1}"/><rect x="{s}" y="{s}" width="{s}" height="{s}" fill="{c1}"/>'
            f'<path d="M0 {s / 2}h{s}M{s} {s * 1.5}h{s}" stroke="{c2}" stroke-width="{s * .55}"/>'
            f'<path d="M{s * 1.5} 0v{s}M{s / 2} {s}v{s}" stroke="{c2}" stroke-width="{s * .55}" stroke-opacity=".7"/>')


def _mesh(c, s=5, op=.8):
    return (f'width="{s}" height="{s}"', f'<path d="M0 .5h{s}M.5 0v{s}" stroke="{c}" stroke-width=".9" stroke-opacity="{op}"/>')


def _herring(c1, c2):
    return ('width="24" height="24"', f'<rect width="24" height="24" fill="{c2}"/><path d="M0 12l12-12M12 24l12-12M0 24l12-12l12 12M12 0l12 12" stroke="{c1}" stroke-width="3.2" fill="none"/>')


def _filament_paths(c, n=11, w=240, h=300, amp=7, seed=1):
    import math
    out = []
    for i in range(n):
        x0 = 12 + i * (w - 24) / (n - 1)
        pts = []
        for k in range(0, h + 1, 10):
            x = x0 + amp * math.sin(k / 34 + i * 1.7 + seed) + amp * .4 * math.sin(k / 9 + i)
            pts.append(f"{x:.1f} {k}")
        out.append(f'<path d="M{" L".join(pts)}" fill="none" stroke="{c}" stroke-width="{1.1 + (i % 3) * .5:.1f}" stroke-opacity=".9"/>')
    return "".join(out)


def _reeds(w=240, h=300, step=12):
    return "".join(f'<rect x="{x}" width="{step / 2}" height="{h}" fill="#fff" fill-opacity=".16"/>' for x in range(0, w, step))


def _cane(c):
    return ('width="36" height="36"', f'<path d="M0 18h36M18 0v36M0 0l36 36M36 0L0 36" stroke="{c}" stroke-width="2.4"/>'
            f'<circle cx="18" cy="18" r="9" fill="none" stroke="{c}" stroke-width="2.4"/>')


def _leaves(c):
    leaf = lambda x, y, r: f'<path transform="translate({x} {y}) rotate({r})" d="M0 0c6-10 18-10 24 0c-6 10-18 10-24 0z" fill="{c}" fill-opacity=".85"/>'
    stems = f'<path d="M20 300C40 220 30 150 60 60M120 300c10-90 40-140 30-240M200 300c-20-70 10-150 0-230" stroke="{c}" stroke-width="1.6" fill="none"/>'
    ls = [leaf(30, 250, -60), leaf(36, 200, -20), leaf(44, 150, -70), leaf(52, 100, -30), leaf(128, 250, -110), leaf(135, 190, -40),
          leaf(144, 130, -100), leaf(150, 80, -50), leaf(196, 240, -80), leaf(200, 180, -120), leaf(203, 120, -60), leaf(198, 70, -100)]
    return stems + "".join(ls)


def _lattice(c):
    return ('width="40" height="40"', f'<path d="M20 0L40 20L20 40L0 20Z" fill="none" stroke="{c}" stroke-width="1.6"/><circle cx="20" cy="20" r="3" fill="{c}"/>')


def _dots(c):
    return ('width="10" height="10"', f'<circle cx="5" cy="5" r="1.6" fill="{c}"/>')


def _hue(c1, c2, name):
    return _sw(('width="10" height="10"', ""),
               f'<rect width="240" height="300" rx="14" fill="url(#h{H(name)})"/>'
               f'<defs><linearGradient id="h{H(name)}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient></defs>',
               name, tint=c2)


def _reed(step, hi, lo, name):
    gid = "r" + str(H(name))
    return (f'width="{step}" height="20"', f'<linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{lo}" stop-opacity=".55"/><stop offset=".35" stop-color="{hi}" stop-opacity=".9"/>'
            f'<stop offset=".7" stop-color="{lo}" stop-opacity=".25"/><stop offset="1" stop-color="{lo}" stop-opacity=".6"/></linearGradient><rect width="{step}" height="20" fill="url(#{gid})"/>')


def _hicross(hi, lo):
    return ('width="14" height="14"', f'<path d="M0 0L14 14M14 0L0 14" stroke="{lo}" stroke-width="2.6" stroke-opacity=".9"/><path d="M0 1.5L12.5 14M1.5 0L14 12.5" stroke="{hi}" stroke-width="1.2" stroke-opacity=".95"/>')


def _honey(hi, lo):
    return ('width="24" height="41.6"', f'<path d="M12 0l12 6.9v13.9L12 27.7L0 20.8V6.9zM0 20.8v13.9l12 6.9M24 20.8v13.9l-12 6.9" fill="none" stroke="{lo}" stroke-width="2.4" stroke-opacity=".9"/>'
            f'<path d="M12 2l10 5.8v11.6L12 25.6" fill="none" stroke="{hi}" stroke-width="1.4" stroke-opacity="1"/>')


def _frost(name):
    fid = "f" + str(H(name))
    return ('width="240" height="300"', f'<filter id="{fid}"><feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="2" seed="3"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .55 0"/></filter>'
            f'<rect width="240" height="300" fill="#f7f9fa"/><rect width="240" height="300" filter="url(#{fid})"/>')


GLASS_FAMILIES = [
    ("loom", "Loom", "Woven fabric and fine mesh sealed between two sheets of glass. Basket, band, herringbone and mesh weaves in soft blush, champagne, bronze and carbon.", "5 mm and 9 mm", [
        ("Loom Blush", lambda n: _sw(_weave("#d9c3bb", "#efe2dc", 7), "", n, "#eadad3")),
        ("Loom Basket", lambda n: _sw(_weave("#2f3033", "#9a9ca1", 9), "", n, "#5d5f63")),
        ("Loom Herring", lambda n: _sw(_herring("#b7b2a8", "#d8d4cc"), "", n)),
        ("Loom Bronze Mesh", lambda n: _sw(_mesh("#3e2c21", 4, .9), "", n, "#7a5f4d")),
    ]),
    ("filament", "Filament", "Fine metal and fibre threads laid in light, flowing lines: copper, gold and silver. Also behind reeded glass, as Filament Reeded.", "9 mm", [
        ("Filament Copper", lambda n: _sw(('width="10" height="10"', ""), _filament_paths("#b8693a", 12, seed=1), n, "#efe9e2")),
        ("Filament Gold", lambda n: _sw(('width="10" height="10"', ""), _filament_paths("#c9a24a", 9, amp=10, seed=3), n, "#f1ede4")),
        ("Filament Silver", lambda n: _sw(('width="10" height="10"', ""), _filament_paths("#9aa0a6", 14, amp=5, seed=5), n, "#eef1f3")),
        ("Filament Reeded", lambda n: _sw(('width="10" height="10"', ""), _filament_paths("#b8693a", 10, seed=2) + _reeds(), n, "#e9e4dc")),
    ]),
    ("motif", "Motif", "Figured glass: a texture rolled into the glass itself, so it softens the view while light still pours through. Fluted, slim fluted, Hi-Cross and honeycomb.", "5 mm to 8 mm", [
        ("Fluted", lambda n: _sw(_reed(16, "#ffffff", "#9fb2b8", n), "", n, "#dce6e9")),
        ("Slim fluted", lambda n: _sw(_reed(8, "#ffffff", "#9fb2b8", n), "", n, "#dce6e9")),
        ("Hi-Cross", lambda n: _sw(_hicross("#ffffff", "#8fa4ab"), "", n, "#d8e3e6")),
        ("Honeycomb", lambda n: _sw(_honey("#ffffff", "#8ea2a9"), "", n, "#d9e4e7")),
    ]),
    ("hue", "Hue", "Tinted figured glass: the same rolled textures in a tint, for privacy with warmth or depth. Bronze and grey, fluted or patterned.", None, [
        ("Hue Bronze fluted", lambda n: _sw(_reed(16, "#c9a98a", "#5e4231", n), "", n, "#8a6a52")),
        ("Hue Grey fluted", lambda n: _sw(_reed(16, "#b4b9bd", "#4c5155", n), "", n, "#6f7478")),
        ("Hue Bronze honeycomb", lambda n: _sw(_honey("#d2b394", "#5e4231"), "", n, "#86664f")),
        ("Hue Grey Hi-Cross", lambda n: _sw(_hicross("#c0c5c9", "#4c5155"), "", n, "#6d7276")),
    ]),
    ("plain", "Plain", "Clear and frosted glass for doors, partitions and shutters, cut to your size and toughened where safety needs it.", None, [
        ("Clear", lambda n: _sw(('width="10" height="10"', ""), "", n, "#e7f0f2")),
        ("Frosted", lambda n: _sw(_frost(n), "", n, "#eef1f2")),
    ]),
]

ITEM_THK = {"Fluted": "8 mm", "Slim fluted": "5 mm", "Hi-Cross": "6 mm", "Honeycomb": "5 mm"}
GLASS_KIND = {"loom": "Laminated", "filament": "Laminated", "motif": "Figured", "hue": "Tinted figured", "plain": "Plain"}


def glass_swatch(name):
    for _, _, _, _, items in GLASS_FAMILIES:
        for n, fn in items:
            if n == name:
                return fn(n)
    raise KeyError(name)


def _lace(c):
    return ('width="28" height="28"', f'<circle cx="14" cy="14" r="9" fill="none" stroke="{c}" stroke-width="1.1"/><circle cx="14" cy="14" r="3" fill="{c}"/>'
            f'<circle cx="0" cy="0" r="4" fill="none" stroke="{c}" stroke-width="1"/><circle cx="28" cy="0" r="4" fill="none" stroke="{c}" stroke-width="1"/>'
            f'<circle cx="0" cy="28" r="4" fill="none" stroke="{c}" stroke-width="1"/><circle cx="28" cy="28" r="4" fill="none" stroke="{c}" stroke-width="1"/>')




# =================================================================== Sekkei Core
def _fig(i, inner, cls=""):
    return f'<figure class="core__fig {cls}" data-i="{i}" aria-hidden="true">{inner}</figure>'


_DEFS = ('<defs><pattern id="cdots" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="#fff" fill-opacity=".12"/></pattern>'
         '<pattern id="cflute" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="4" height="8" fill="#fff" fill-opacity=".14"/></pattern>'
         '<pattern id="cfab" width="6" height="6" patternUnits="userSpaceOnUse"><path d="M0 3h6M3 0v6" stroke="#d7b98a" stroke-opacity=".55" stroke-width="1"/></pattern>'
         '<pattern id="chatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0v8" stroke="#fff" stroke-opacity=".25" stroke-width="2"/></pattern>'
         '<linearGradient id="cglass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#cfe3ea" stop-opacity=".35"/><stop offset=".5" stop-color="#cfe3ea" stop-opacity=".08"/><stop offset="1" stop-color="#cfe3ea" stop-opacity=".25"/></linearGradient></defs>'
         '<rect width="400" height="400" fill="url(#cdots)"/>')


def _svg(body):
    return f'<svg viewBox="0 0 400 400">{_DEFS}{body}</svg>'


CORE = [
    ("matrix", "Matrix", "Profile shutters, configured.",
     "Choose a profile family, a finish and the glass or fabric insert. Matrix draws the shutter to your size and prices it as you go.",
     _svg('<rect class="dr" pathLength="1" x="130" y="40" width="140" height="300" rx="3"/>'
          '<rect class="dr dr--2" pathLength="1" x="144" y="54" width="112" height="272"/>'
          '<rect class="ins ins--1" x="144" y="54" width="112" height="272" fill="url(#cglass)"/>'
          '<rect class="ins ins--2" x="144" y="54" width="112" height="272" fill="url(#cflute)"/>'
          '<rect class="ins ins--3" x="144" y="54" width="112" height="272" fill="url(#cfab)"/>'
          '<rect class="hbar" x="264" y="140" width="7" height="110" rx="3"/>'
          '<g class="dim"><path d="M130 362h140M130 356v12M270 356v12M108 40v300M102 40h12M102 340h12"/><text x="200" y="384">450 mm</text><text x="96" y="194" transform="rotate(-90 96 194)">2100 mm</text></g>'
          '<g class="tag"><rect x="290" y="70" width="96" height="26" rx="13"/><text x="338" y="88" class="tag__t">Fluted</text></g>')),
    ("matrix-pro", "Matrix Pro", "A different profile on every side.",
     "The top, hinge side, handle side and bottom each take their own profile, with Kawa leather, Bella, rod or delta handles and glass dividers wherever you want them.",
     _svg('<rect x="130" y="40" width="140" height="300" fill="url(#cglass)"/>'
          '<path class="side side--a" d="M128 40h144"/><path class="side side--b" d="M130 38v304"/><path class="side side--c" d="M270 38v304"/><path class="side side--d" d="M128 340h144"/>'
          '<g class="lbl"><text x="200" y="28">A · top</text><text x="116" y="194" text-anchor="end">B · hinge</text><text x="290" y="160" text-anchor="start" class="lbl--c">C · handle</text><text x="200" y="364">D · bottom</text></g>'
          '<path class="dv dv--1" pathLength="1" d="M132 140h136"/><path class="dv dv--2" pathLength="1" d="M132 240h136"/>'
          '<g class="hd hd--1"><rect x="255" y="150" width="9" height="90" rx="4" fill="#8a5a35"/><text x="330" y="380">Kawa leather</text></g>'
          '<g class="hd hd--2"><rect x="256" y="120" width="6" height="150" rx="3" fill="#d9d9de"/><text x="330" y="380">Bella</text></g>'
          '<g class="hd hd--3"><circle cx="259" cy="195" r="7" fill="none" stroke="#d9d9de" stroke-width="3"/><path d="M259 150v90" stroke="#d9d9de" stroke-width="3"/><text x="330" y="380">Rod</text></g>'
          '<g class="hd hd--4"><path d="M252 170l14 25l-14 25z" fill="#c9a24a"/><text x="330" y="380">Delta</text></g>')),
    ("genesis", "Genesis", "Sliding systems, sized to your opening.",
     "Pick the layout, from telescopic and synchro to slide-and-fold and single sliding, enter the opening height and width and choose the profile. Genesis works out the panels.",
     _svg('<rect x="20" y="60" width="50" height="280" fill="url(#chatch)"/><rect x="330" y="60" width="50" height="280" fill="url(#chatch)"/><path d="M20 340h360" class="floor"/>'
          '<rect class="dr" pathLength="1" x="70" y="60" width="260" height="280"/>'
          '<g class="dim"><path d="M70 44h260M70 38v12M330 38v12M354 60v280M348 60h12M348 340h12"/><text x="200" y="34">3200 mm</text><text x="372" y="204" transform="rotate(90 372 204)">2700 mm</text></g>'
          '<g class="pn">' + "".join(f'<rect class="pn__p" style="--i:{i}" x="{72 + i * 64}" y="62" width="64" height="276"/>' for i in range(4)) + '</g>'
          '<g class="tag"><rect x="110" y="356" width="180" height="26" rx="13"/><text x="200" y="374" class="tag__t">3 + 1 telescopic</text></g>')),
    ("genesis-pro", "Genesis Pro", "Design each door, layer by layer.",
     "Add grids, dividers and patterns to one door, then apply them to every door or mirror them across the opening, so the design stays balanced.",
     _svg(''.join(f'<rect x="{50 + i * 104}" y="50" width="92" height="290" class="door" fill="url(#cglass)"/>' for i in range(3))
          + '<g class="ly ly--1"><path pathLength="1" d="M81 52v286M52 130h88M52 230h88"/></g>'
          + '<g class="ly ly--2"><path pathLength="1" d="M185 52v286M156 130h88M156 230h88"/></g>'
          + '<g class="ly ly--3"><path pathLength="1" d="M319 52v286M260 130h88M260 230h88"/></g>'
          + '<g class="tag tag--a"><rect x="40" y="356" width="120" height="26" rx="13"/><text x="100" y="374" class="tag__t">Door 1</text></g>'
          + '<g class="tag tag--b"><rect x="200" y="356" width="160" height="26" rx="13"/><text x="280" y="374" class="tag__t">Apply mirrored</text></g>')),
    ("axiom", "Axiom", "Partitions, from the floor plan.",
     "Draw the walls and drop in Genesis doors. Axiom finds every corner and T-junction, checks the glass, sends the plan for approval, and shows it in 3D or in your own room.",
     '<div class="iso"><div class="iso__plane">' + _svg('<path class="gridl" d="' + "".join(f"M{x} 40V360" for x in range(40, 361, 40)) + "".join(f"M40 {y}H360" for y in range(40, 361, 40)) + '"/>'
          '<path class="wall" pathLength="1" d="M60 320H200M270 320H340V80H180"/><path class="wall wall--t" pathLength="1" d="M200 320V180"/>'
          '<path class="swing" pathLength="1" d="M200 320A70 70 0 0 1 270 250"/><path class="swing" d="M270 320V250"/>'
          '<g class="bdg bdg--1"><circle cx="340" cy="320" r="13"/><text x="340" y="325">L</text></g><g class="bdg bdg--2"><circle cx="340" cy="80" r="13"/><text x="340" y="85">L</text></g>'
          '<g class="bdg bdg--3"><circle cx="200" cy="320" r="13"/><text x="200" y="325">T</text></g>') + '</div>'
     '<div class="iso__plane iso__plane--top">' + _svg('<path class="wall wall--up" d="M60 320H200M270 320H340V80H180M200 320V180"/>') + '</div></div>'),
    ("origin", "Origin", "Wardrobes, drawn to scale.",
     "Set the size, finish and glass, place dividers on each door, and see the wardrobe drawn to scale and then as a 3D carcass, with the price updating as you go.",
     '<div class="ward"><div class="ward__box"><div class="ward__front">' + _svg(
          ''.join(f'<rect x="{40 + i * 108}" y="30" width="104" height="340" class="door" fill="url(#cglass)"/>' for i in range(3))
          + ''.join(f'<path class="wdv" style="--i:{i}" d="M{42 + (i % 3) * 108} {120 + (i // 3) * 110}h100"/>' for i in range(6))
          + '<path class="hbar2" d="M140 160v90M252 160v90"/>') + '</div><div class="ward__side"></div><div class="ward__top"></div></div></div>'),
]


def core_section(zone="black", title="Sekkei Core", lede=None):
    lede = lede or "Six design tools on sekkei.in turn your sizes into a drawing to scale, a price and a cutting list. Clients, partners and our own team use the same ones."
    figs = "".join(_fig(i, svg, slug) for i, (slug, n, h, t, svg) in enumerate(CORE))
    chaps = "".join(f'<article class="chap" data-i="{i}"><p class="core__n">{E(n)}</p><h3>{E(h)}</h3><p>{E(t)}</p></article>' for i, (slug, n, h, t, svg) in enumerate(CORE))
    return f"""<section class="chapters core" id="core" data-chapters data-theme-zone="{zone}" aria-labelledby="core-title">
    <div class="core__head" data-reveal>
      <h2 id="core-title" class="core__title">{E(title)}</h2>
      <p class="core__lede">{E(lede)}</p>
    </div>
    <div class="chapters__grid">
      <div class="chapters__media"><div class="chapters__stick core__stage">{figs}</div></div>
      <div class="chapters__text">{chaps}</div>
    </div>
  </section>"""


# =================================================================== AR Zone
AR_CHIPS = [("surprise", "Surprise me"), ("telescopic", "Telescopic sliding wall"), ("synchro", "Synchro sliding doors"), ("slidefold", "Slide and fold"),
            ("single", "Single sliding door"), ("shutters", "Profile shutters"), ("cabin", "Office cabin"), ("wardrobe", "Sliding wardrobe")]

IMPORT_MAP = ('<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",'
              '"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"}}</script>')


def ar_zone(r="", zone="mist", start="telescopic", heading="AR Zone", h1=False, compact=False):
    tag = "h1" if h1 else "h2"
    chips = "".join(f'<button class="chip arz__chip" data-kind="{k}" aria-pressed="false">{E(n)}</button>' for k, n in AR_CHIPS)
    more = (f'<a class="btn" href="{r}ar-zone.html">Open the full AR Zone</a>' if compact else
            '<a class="btn" href="https://www.sekkei.in" rel="noopener">Design yours on sekkei.in</a>')
    return f"""<section class="arz{' arz--compact' if compact else ''}" id="ar-zone" data-theme-zone="{zone}" aria-labelledby="arz-title">
    <div class="arz__head" data-reveal>
      <{tag} id="arz-title" class="arz__title">{E(heading)}</{tag}>
      <p class="arz__lede">Play with Sekkei sliding walls, shutters, cabins and wardrobes in 3D, or stand one in your own room through your phone's camera.</p>
    </div>
    <div class="arz__chips" role="group" aria-label="Choose a system">{chips}</div>
    <div class="arz__main" data-arz="{start}">
      <div class="arz__view">
        <video class="arz__cam" playsinline muted aria-hidden="true"></video>
        <canvas class="arz__canvas" aria-label="3D model of the chosen Sekkei system. Drag to turn, pinch or scroll to zoom."></canvas>
        <p class="arz__load">Loading 3D…</p>
        <p class="arz__hint" aria-hidden="true">Drag to turn · pinch or scroll to zoom</p>
      </div>
      <aside class="arz__info">
        <p class="arz__line" data-arz-line>Sekkei</p>
        <h3 class="arz__name" data-arz-name>Telescopic sliding wall</h3>
        <p class="arz__desc" data-arz-desc></p>
        <p class="arz__cfg" data-arz-cfg></p>
        <p class="arz__small">Every model is made up on the spot, with random sizes, glass and profile finishes, to give you a feel for it.</p>
        <div class="arz__btns">
          <button class="btn btn--solid" data-arz-shuffle>Shuffle</button>
          <button class="btn" data-arz-pause>Pause movement</button>
          <button class="btn btn--dark" data-arz-camera>See it in your room</button>
        </div>
        <p class="arz__small" data-arz-note>Your camera picture stays on your device. Nothing is recorded or sent.</p>
        <div class="arz__btns">{more}<a class="btn" href="{r}contact.html">Ask for a quote</a></div>
      </aside>
    </div>
  </section>"""


# =================================================================== Pearl Concept store walk
WALK_CAPS = [
    ("Step inside Pearl Concept.", "Our hardware experience centre on Vanivilas Road, Basavanagudi. Keep scrolling to walk through it."),
    ("The handle wall.", "Pull handles of every length and finish, mounted on full-height door panels so you can hold them and see them at real scale."),
    ("Backlit display niches.", "Knobs, levers and cabinet handles in lit niches along the wall, arranged so you can compare finishes side by side."),
    ("Sit down and plan.", "Bring your floor plan to the long counter or the round oak table. We go through every door and cabinet with you, and you leave with a hardware list."),
    ("Sekkei, in person.", "Samples of Sekkei laminated glass and profiles are here too, so you can choose the glass, the frame and the handle together."),
]


def walk_section(r="", h1=True):
    caps = "".join(
        f'<article class="walk__cap{" on" if i == 0 else ""}">{"<h1" if (h1 and i == 0) else "<h2"} class="walk__h">{E(h)}{"</h1>" if (h1 and i == 0) else "</h2>"}<p>{E(t)}</p>'
        + (f'<div class="phead__actions"><a class="btn btn--solid" href="https://maps.google.com/?cid=14823483691240435346" rel="noopener">Get directions</a><a class="btn" href="tel:+919148441885">Call +91 91484 41885</a></div>' if i == 0 else "")
        + '</article>' for i, (h, t) in enumerate(WALK_CAPS))
    return f"""<section class="walk" data-walk="pin" data-theme-zone="white" aria-label="A walk through Pearl Concept">
    <div class="walk__stage">
      <svg class="walk__svg" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice" aria-hidden="true"></svg>
      <div class="walk__veil" aria-hidden="true"></div>
      <p class="walk__where">Pearl Concept · 31, Sankeshwar Nanda, Vanivilas Road, Basavanagudi</p>
      <div class="walk__caps">{caps}</div>
      <div class="walk__bar" aria-hidden="true"><span></span></div>
    </div>
  </section>"""


def walk_background():
    return '<div class="walk walk--bg" data-walk="pass" aria-hidden="true"><svg class="walk__svg" viewBox="0 0 1600 1000" preserveAspectRatio="xMidYMid slice"></svg><div class="walk__veil"></div></div>'


# =================================================================== aluminium recycling
_LOOP_ICONS = {
    # offcuts: short bars
    "offcuts": '<g class="li"><rect x="-26" y="-14" width="34" height="9" rx="2" transform="rotate(-18)"/><rect x="-10" y="0" width="38" height="9" rx="2" transform="rotate(12)"/><rect x="-30" y="8" width="26" height="9" rx="2"/></g>',
    # sorted and baled: a bale
    "bale": '<g class="li"><rect x="-26" y="-20" width="52" height="40" rx="4"/><path d="M-26 -6h52M-26 8h52M-8 -20v40M10 -20v40"/></g>',
    # remelted: a crucible with heat
    "melt": '<g class="li"><path d="M-24 -8h48l-6 28h-36z"/><path class="li__heat" d="M-10 -14c-6-8 6-10 0-18M4 -14c-6-8 6-10 0-18M16 -14c-6-8 6-10 0-18"/></g>',
    # new profiles: an extrusion section
    "profile": '<g class="li"><path d="M-24 -22h48v12h-36v20h36v12h-48z"/><path d="M-12 -10v20"/></g>',
}
LOOP_STEPS = [("offcuts", "Offcuts and old frames", "Offcuts from our workshop and the old windows and frames we take out on site."),
              ("bale", "Sorted and collected", "Kept apart from other waste, sorted and baled so nothing is lost."),
              ("melt", "Remelted", "Sent back to be melted down. Aluminium melts at about 660 °C."),
              ("profile", "New aluminium", "Cast and extruded again into new profiles, with no loss of quality.")]


def loop_svg():
    import math
    pos = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    nodes = "".join(
        f'<g class="ln" style="--i:{i}" transform="translate({200 + 140 * x} {200 + 140 * y})"><circle r="44"/>{_LOOP_ICONS[k]}</g>'
        for i, ((k, _, _), (x, y)) in enumerate(zip(LOOP_STEPS, pos)))
    return (f'<svg class="loop__svg" viewBox="0 0 400 400" aria-hidden="true">'
            f'<circle class="loop__track" cx="200" cy="200" r="140"/>'
            f'<circle class="loop__arc" cx="200" cy="200" r="140" pathLength="1" transform="rotate(-90 200 200)"/>'
            f'<path class="loop__arrows" d="M296 98l8 6-10 3M302 296l-6 8-3-10M104 302l-8-6 10-3M98 104l6-8 3 10"/>'
            f'<circle class="loop__dot" r="7"/>{nodes}'
            f'<text class="loop__c" x="200" y="196">Al</text><text class="loop__c2" x="200" y="220">again and again</text></svg>')


def loop_section(r="", zone="green", page_link=True, heading="Nothing goes to waste."):
    steps = "".join(f'<li><strong>{E(t)}</strong><span>{E(d)}</span></li>' for _, t, d in LOOP_STEPS)
    link = f'<a class="btn btn--green" href="{r}aluminium-scrap.html">Aluminium scrap and recycling</a>' if page_link else ""
    return f"""<section class="loop" data-loop data-theme-zone="{zone}" aria-labelledby="loop-title">
    <div class="loop__grid">
      <div class="loop__text">
        <p class="loop__kicker" data-reveal>Aluminium, recycled</p>
        <h2 id="loop-title" class="loop__title" data-reveal>{E(heading)}</h2>
        <p class="loop__lede" data-reveal>Every Sekkei system is aluminium, and aluminium can be recycled again and again without losing its quality. So we collect our offcuts and the old frames we take out on site, and send them back to become new aluminium.</p>
        <ol class="loop__steps" data-reveal>{steps}</ol>
        <dl class="loop__facts" data-reveal>
          <div><dt>95%</dt><dd>less energy to recycle aluminium than to make it new from ore</dd></div>
          <div><dt>75%</dt><dd>of all the aluminium ever made is still in use today</dd></div>
        </dl>
        <p class="loop__src" data-reveal>Figures: International Aluminium Institute.</p>
        <div class="phead__actions" data-reveal>{link}</div>
      </div>
      <div class="loop__fig">{loop_svg()}</div>
    </div>
  </section>"""


# =================================================================== home: numbers, glass try-on, 3D profile
NUMBERS = [("2001", "the year Kaashni started building doors and partitions in Bengaluru"), ("5", "kinds of Sekkei glass: Loom and Filament laminated, Motif figured, Hue tinted and plain"),
           ("100+", "aluminium profiles in the Sekkei catalogue"), ("8", "profile finishes, from matte black to wood grain"),
           ("3", "spaces at our Bengaluru hub: a workshop and two warehouses"), ("2", "showrooms: Pearl Concept in Bengaluru and Sekkei in Hyderabad")]


def numbers_band(zone="white"):
    items = "".join(f'<div class="num" data-reveal><strong data-count="{E(n)}">{E(n)}</strong><span>{E(t)}</span></div>' for n, t in NUMBERS)
    return f"""<section class="nums" data-theme-zone="{zone}" aria-label="Kaashni in numbers">
    <div class="nums__grid">{items}</div>
  </section>"""


def glass_try(r=""):
    tabs = "".join(f'<button class="chip gtry__tab" data-fam="{slug}" aria-pressed="{str(i == 0).lower()}">{E(name)}</button>' for i, (slug, name, _, _, _) in enumerate(GLASS_FAMILIES))
    sws = "".join(f'<button class="gtry__sw" data-fam="{slug}" data-name="{E(n)}" aria-label="Show {E(n)} on the doors"{" hidden" if slug != "loom" else ""}>{fn(n)}<span>{E(n)}</span></button>'
                  for slug, name, _, _, items in GLASS_FAMILIES for n, fn in items)
    return f"""<section class="gtry" data-tryglass data-theme-zone="white" aria-labelledby="gtry-title">
    <div class="gtry__head" data-reveal>
      <h2 id="gtry-title" class="gtry__title">Try the glass.</h2>
      <p class="gtry__lede">Tap a glass and watch it fill the doors: Loom and Filament laminated glass, Motif figured glass, Hue tinted figured glass, or plain clear and frosted.</p>
    </div>
    <div class="gtry__grid">
      <div class="gtry__scene">{scene("telescopic").replace('scene scene--telescopic', 'scene scene--telescopic scene--try', 1)}</div>
      <div class="gtry__pick">
        <div class="gtry__tabs" role="group" aria-label="Glass range">{tabs}</div>
        <div class="gtry__sws">{sws}</div>
        <p class="gtry__now" data-gtry-now>Clear glass</p>
        <p class="gtry__note">Drawn to show each range's character. See the real glass at Pearl Concept or on sekkei.in.</p>
        <a class="btn btn--solid" href="{r}glass.html">Explore Sekkei glass</a>
      </div>
    </div>
  </section>"""


P3_PROFILES = [("post", "Partition post"), ("frame", "Shutter frame"), ("handle", "Slim handle"), ("track", "Telescopic track")]
P3_FINISHES = [("black", "Matte black", "#1f1f21"), ("champagne", "Champagne", "#c6ae86"), ("gold", "Brushed gold", "#c9a24a"), ("rose", "Rose gold", "#cf9f8c"),
               ("coffee", "Coffee brown", "#4a3426"), ("silver", "Silver", "#c9cdd2"), ("oak", "Light wood grain", "#c39a6b"), ("walnut", "Dark wood grain", "#5e3f2a")]


def profile_section(r=""):
    profs = "".join(f'<button class="chip" data-prof="{k}" aria-pressed="{str(k == "post").lower()}">{E(n)}</button>' for k, n in P3_PROFILES)
    fins = "".join(f'<button class="p3__fin" data-fin="{k}" aria-pressed="{str(k == "champagne").lower()}" aria-label="{E(n)}" title="{E(n)}" style="--c:{c}"></button>' for k, n, c in P3_FINISHES)
    return f"""<section class="p3" data-profile3d data-theme-zone="black" aria-labelledby="p3-title">
    <div class="p3__stage">
      <div class="p3__text">
        <p class="core__n">Sekkei profiles</p>
        <h2 id="p3-title" class="p3__title">Aluminium,<br>extruded to order.</h2>
        <p class="p3__lede">Every Sekkei system starts as an aluminium profile. More than a hundred of them, from slim handles to partition posts and telescopic tracks, in anodised metal and wood-grain finishes.</p>
        <div class="p3__chips" role="group" aria-label="Profile">{profs}</div>
        <div class="p3__fins" role="group" aria-label="Finish">{fins}</div>
        <p class="p3__label" data-p3-label>Partition post · 45 × 45 mm · Champagne</p>
        <p class="p3__note">Sections drawn for illustration. See every profile, drawn to scale, on sekkei.in.</p>
        <a class="btn btn--solid" href="https://www.sekkei.in" rel="noopener">Browse profiles on sekkei.in</a>
      </div>
      <div class="p3__view"><canvas aria-label="A 3D aluminium profile. Scroll to extrude and turn it."></canvas></div>
    </div>
  </section>"""


HANDLES_HOME = None
