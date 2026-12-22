"""Build an entirely static bilingual newsroom from persistent JSON posts."""
import html
import json
import posixpath
import shutil
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

from newsroom import ROOT, POSTS, CATEGORIES, valid_url

OUT = ROOT / "_site"
LABELS = {
    "en": {k: k for k in CATEGORIES},
    "bn": dict(zip(CATEGORIES, ["বিশ্ব", "বাংলাদেশ", "অর্থনীতি", "প্রযুক্তি", "খেলা", "বিজ্ঞান", "সংস্কৃতি"])),
}
UI = {
    "en": dict(edition="Global edition", home="Home", breaking="Trending now", latest="Latest stories",
               featured="Featured", sections="Explore sections", read="Read story", source="Sources",
               archive="News archive", empty="No stories yet. Check back after the next sync.",
               search="Search stories", admin="Newsroom admin", brief="Trend brief", related="More stories"),
    "bn": dict(edition="বাংলা সংস্করণ", home="প্রচ্ছদ", breaking="এখন ট্রেন্ডিং", latest="সর্বশেষ সংবাদ",
               featured="বিশেষ সংবাদ", sections="বিভাগসমূহ", read="বিস্তারিত", source="তথ্যসূত্র",
               archive="সংবাদ আর্কাইভ", empty="এখনো কোনো সংবাদ নেই। পরবর্তী সিঙ্কের পর দেখুন।",
               search="সংবাদ খুঁজুন", admin="নিউজরুম অ্যাডমিন", brief="ট্রেন্ড সংক্ষিপ্তসার", related="আরও সংবাদ"),
}
ART = {
    "World": '<circle cx="120" cy="75" r="49"/><ellipse cx="120" cy="75" rx="22" ry="49"/><path d="M71 75h98M78 50h84M78 100h84"/>',
    "Bangladesh": '<path d="M76 109h88M84 105V63l36-23 36 23v42M78 63h84M96 71v29m16-29v29m16-29v29m16-29v29"/>',
    "Business": '<path d="M69 110h103M83 105V76h17v29m10 0V61h17v44m10 0V44h17v61M72 62l32-18 20 3 34-25"/>',
    "Technology": '<rect x="84" y="38" width="72" height="72" rx="9"/><rect x="99" y="53" width="42" height="42" rx="4"/><path d="M96 27v11m16-11v11m16-11v11m16-11v11M96 110v11m16-11v11m16-11v11m16-11v11M73 50h11m-11 16h11m-11 16h11m-11 16h11m72-48h11m-11 16h11m-11 16h11m-11 16h11"/>',
    "Sports": '<circle cx="120" cy="75" r="49"/><path d="m120 52 22 16-8 25h-28l-8-25zM120 52V27m22 41 25-8m-33 33 14 23m-42-23-14 23m6-48-25-8"/>',
    "Science": '<ellipse cx="120" cy="75" rx="52" ry="18"/><ellipse cx="120" cy="75" rx="52" ry="18" transform="rotate(60 120 75)"/><ellipse cx="120" cy="75" rx="52" ry="18" transform="rotate(120 120 75)"/><circle cx="120" cy="75" r="5"/>',
    "Culture": '<path d="M73 111h94M83 104V66l37-29 37 29v38M76 66h88M96 73v29m16-29v29m16-29v29m16-29v29"/>',
}
COLORS = dict(zip(CATEGORIES, ["#365e78", "#28766a", "#906343", "#495c99", "#a34c40", "#36786e", "#79516c"]))

def esc(value):
    return html.escape(str(value or ""), quote=True)

def art(category, globe=False):
    if globe:
        return '<div class="art globe-art" aria-hidden="true"><img src="{GLOBE}" alt=""></div>'
    shape = ART.get(category, ART["World"])
    color = COLORS.get(category, COLORS["World"])
    return (f'<div class="art" aria-hidden="true"><svg viewBox="0 0 240 150" preserveAspectRatio="xMidYMid slice">'
            f'<rect width="240" height="150" fill="{color}"/><path d="M0 150L150 0h90L90 150Z" fill="#fff" opacity=".10"/>'
            '<g fill="none" stroke="#fff" opacity=".13">' +
            ''.join(f'<path d="M{x} 150l150 -150"/>' for x in range(-120, 241, 20)) +
            f'</g><g fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="2.3" stroke-linejoin="round" stroke-linecap="round">{shape}</g></svg></div>')

def load_posts():
    posts = []
    for path in sorted(POSTS.glob("*.json")):
        try:
            p = json.loads(path.read_text(encoding="utf-8"))
            ident = p["id"]
            if ident != path.stem or not ident or any(c not in "abcdefghijklmnopqrstuvwxyz0123456789-" for c in ident):
                raise ValueError("Invalid ID")
            if p.get("status") != "published" or p.get("category") not in CATEGORIES:
                continue
            if not any(isinstance(t, dict) and t.get("title") and t.get("body")
                       for t in p.get("translations", {}).values()):
                continue
            posts.append(p)
        except (ValueError, KeyError, TypeError) as exc:
            print(f"Skipping invalid post {path.name}: {exc}")
    return sorted(posts, key=lambda p: str(p.get("published", "")), reverse=True)

def route(page, dest):
    return posixpath.relpath(dest, posixpath.dirname(page) or ".")

def home(lang):
    return "bn/index.html" if lang == "bn" else "index.html"

def section(lang, cat):
    return ("bn/" if lang == "bn" else "") + "sections/" + cat.lower() + "/index.html"

def article(lang, ident):
    return ("bn/" if lang == "bn" else "") + "articles/" + ident + "/index.html"

def tr(post, lang):
    t = post.get("translations", {}).get(lang, {})
    return t if isinstance(t, dict) and t.get("title") and t.get("body") else None

def date_label(value, lang):
    try:
        d = datetime.fromisoformat(value.replace("Z", "+00:00"))
        d = d.astimezone(ZoneInfo("Asia/Dhaka" if lang == "bn" else "UTC"))
        s = d.strftime("%d %b %Y · %H:%M")
        if lang == "bn":
            s = s.translate(str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯"))
        return s + (" BST" if lang == "bn" else " UTC")
    except (ValueError, TypeError, AttributeError):
        return ""

def header(page, lang, title):
    ui = UI[lang]
    link = lambda dest: esc(route(page, dest))
    nav = f'<a href="{link(home(lang))}">{ui["home"]}</a>'
    nav += ''.join(f'<a href="{link(section(lang, c))}">{LABELS[lang][c]}</a>' for c in CATEGORIES)
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{esc(title)} | Trending News</title><link rel="stylesheet" href="{link("portal.css")}">'
            f'<script defer src="{link("portal.js")}"></script></head>'
            f'<body data-root="{esc(route(page, "."))}/"><div class="utility"><div class="wrap">'
            f'<span>TRENDING NEWS NETWORK <time id="today"></time></span><div class="editions"><a href="{link(home("en"))}">Global</a>'
            f'<a href="{link(home("bn"))}">বাংলা</a></div></div></div>'
            f'<header class="wrap mast"><a class="brand" href="{link(home(lang))}"><b class="mark">T</b>'
            '<span>Trending<span class="red">News</span><small>NEWSROOM</small></span></a>'
            f'<div class="edition"><i></i>{ui["edition"]}</div></header>'
            f'<nav class="nav"><div class="wrap navinner">{nav}<button id="open-search" aria-label="{ui["search"]}">⌕</button></div></nav>'
            f'<div class="wrap"><div id="search-panel" hidden><input id="search-input" type="search" placeholder="{ui["search"]}">'
            '<div id="search-results"></div></div></div>')

def footer(page, lang):
    return (f'<footer><div class="wrap"><strong>Trending News</strong><span>Independent news briefing</span>'
            f'<a href="{esc(route(page, "admin/index.html"))}">{UI[lang]["admin"]}</a></div></footer></body></html>')

def write(page, content):
    target = OUT / page
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")

def card(page, lang, p, large=False):
    t = tr(p, lang)
    if not t:
        return ""
    cat = p["category"]
    href = esc(route(page, article(lang, p["id"])))
    picture = image_art(p) or art(cat, globe=large).replace("{GLOBE}", esc(route(page, "globe.svg")))
    return (f'<a class="{"lead" if large else "story-card"}" href="{href}">{picture}'
            f'<div class="card-text"><span class="tag">{esc(LABELS[lang][cat])}</span>'
            f'<h{2 if large else 3}>{esc(t["title"])}</h{2 if large else 3}>'
            f'<span class="date">{esc(date_label(p.get("published"), lang))}</span></div></a>')

def image_art(post):
    im = post.get("image") or {}
    if not isinstance(im, dict) or not valid_url(im.get("url", "")) or not im["url"].startswith("https://"):
        return ""
    if not im.get("credit") or not im.get("license") or not valid_url(im.get("source", "")):
        return ""
    return f'<div class="art photo"><img src="{esc(im["url"])}" alt="" loading="lazy" referrerpolicy="no-referrer"></div>'

def page_link(page, target, label):
    return f'<a href="{esc(route(page, target))}">{esc(label)}</a>'

def listing(page, lang, posts, title, next_page=None, prev_page=None):
    ui = UI[lang]
    items = [p for p in posts if tr(p, lang)]
    body = header(page, lang, title)
    if items:
        ticker = ''.join(page_link(page, article(lang, p["id"]), tr(p, lang)["title"]) for p in items[:5])
        body += f'<div class="ticker"><div class="wrap"><b>{ui["breaking"]}</b><div>{ticker}</div></div></div>'
    body += f'<main class="wrap"><div class="heading"><span class="kicker">TRENDING NEWS</span><h1>{esc(title)}</h1></div>'
    if not items:
        body += f'<p class="empty">{ui["empty"]}</p>'
    elif page in (home("en"), home("bn")):
        body += '<div class="feature-grid">' + card(page, lang, items[0], True)
        body += '<div class="side-list"><h2>' + ui["breaking"] + '</h2>'
        for p in items[1:5]:
            t = tr(p, lang)
            body += (f'<a class="side-item" href="{esc(route(page, article(lang, p["id"])))}">'
                     f'{art(p["category"])}<div><span class="tag">{esc(LABELS[lang][p["category"]])}</span>'
                     f'<h3>{esc(t["title"])}</h3></div></a>')
        body += '</div></div>'
        body += f'<div class="section-title"><h2>{ui["latest"]}</h2></div><div class="cards">'
        body += ''.join(card(page, lang, p) for p in items[5:24]) + '</div>'
    else:
        body += '<div class="cards">' + ''.join(card(page, lang, p) for p in items) + '</div>'
    if next_page or prev_page:
        body += '<div class="pagination">'
        if prev_page: body += page_link(page, prev_page, "← Previous")
        if next_page: body += page_link(page, next_page, "Next →")
        body += '</div>'
    body += f'<div class="section-title"><h2>{ui["sections"]}</h2></div><div class="chips">'
    body += ''.join(page_link(page, section(lang, c), LABELS[lang][c]) for c in CATEGORIES)
    write(page, body + '</div></main>' + footer(page, lang))

def build():
    # Only remove the build directory adjacent to this script.
    if OUT.parent != ROOT or OUT.name != "_site":
        raise RuntimeError("Unexpected output path")
    if OUT.exists(): shutil.rmtree(OUT)
    OUT.mkdir()
    for name in ("portal.css", "portal.js", "globe.svg"):
        shutil.copy2(ROOT / name, OUT / name)
    (OUT / "admin").mkdir()
    shutil.copy2(ROOT / "admin.html", OUT / "admin" / "index.html")
    shutil.copy2(ROOT / "admin.js", OUT / "admin" / "admin.js")
    shutil.copy2(ROOT / "site.json", OUT / "site.json")
    posts = load_posts()
    search = []
    for lang in ("en", "bn"):
        active = [p for p in posts if tr(p, lang)]
        listing(home(lang), lang, active[:24], UI[lang]["latest"])
        for cat in CATEGORIES:
            subset = [p for p in active if p["category"] == cat]
            base = section(lang, cat)
            chunks = [subset[i:i+24] for i in range(0, len(subset), 24)] or [[]]
            pages = [base] + [base.replace("index.html", f"page-{n}.html") for n in range(2, len(chunks)+1)]
            for i, chunk in enumerate(chunks):
                listing(pages[i], lang, chunk, LABELS[lang][cat],
                        pages[i+1] if i+1 < len(pages) else None, pages[i-1] if i else None)
        # Complete chronological archive, including stories older than the homepage.
        archive_pages = [("bn/" if lang == "bn" else "") + "archive/index.html"]
        archive_pages += [archive_pages[0].replace("index.html", f"page-{n}.html")
                          for n in range(2, (len(active)+23)//24 + 1)]
        for i, page in enumerate(archive_pages):
            listing(page, lang, active[i*24:(i+1)*24], UI[lang]["archive"],
                    archive_pages[i+1] if i+1 < len(archive_pages) else None,
                    archive_pages[i-1] if i else None)
        for p in active:
            page, t, cat = article(lang, p["id"]), tr(p, lang), p["category"]
            body = header(page, lang, t["title"])
            body += f'<main class="wrap article-wrap"><div class="crumb">{page_link(page, home(lang), UI[lang]["home"])} / {page_link(page, section(lang, cat), LABELS[lang][cat])}</div>'
            body += f'<span class="tag">{esc(LABELS[lang][cat])}</span><h1>{esc(t["title"])}</h1>'
            body += f'<p class="date">{esc(date_label(p.get("published"), lang))}</p>'
            other = "bn" if lang == "en" else "en"
            if tr(p, other):
                body += '<p class="translation">' + page_link(page, article(other, p["id"]), "বাংলা" if other == "bn" else "English") + '</p>'
            body += image_art(p) or art(cat, True).replace("{GLOBE}", esc(route(page, "globe.svg")))
            if image_art(p):
                im = p["image"]
                body += f'<p class="image-credit"><a href="{esc(im["source"])}">{esc(im["credit"])} · {esc(im["license"])}</a></p>'
            body += '<div class="article-body">'
            for para in str(t["body"]).splitlines():
                if para.strip(): body += f'<p>{esc(para)}</p>'
            body += f'<h2>{UI[lang]["source"]}</h2><ul>'
            for s in p.get("sources", []):
                if isinstance(s, dict) and valid_url(s.get("url", "")):
                    body += f'<li><a rel="noopener noreferrer" href="{esc(s["url"])}">{esc(s.get("name"))} — {esc(s.get("title"))}</a></li>'
            body += '</ul></div></main>'
            write(page, body + footer(page, lang))
            search.append({"title": t["title"], "path": page, "lang": lang})
        # Link archives from the edition landing page.
        hp = OUT / home(lang)
        text = hp.read_text(encoding="utf-8").replace("</main>", '<div class="pagination">' +
            page_link(home(lang), archive_pages[0], UI[lang]["archive"]) + '</div></main>')
        hp.write_text(text, encoding="utf-8")
    (OUT / "search.json").write_text(json.dumps(search, ensure_ascii=False), encoding="utf-8")
    (OUT / ".nojekyll").touch()
    print(f"Built {len(posts)} published records.")

if __name__ == "__main__":
    build()
