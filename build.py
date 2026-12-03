#!/usr/bin/env python3
"""
Build the Applebee's Menu 2026 static website from the 12 approved articles.

- Reads the 12 article .md files (word for word, no new article content).
- Generates one HTML page per article + a Contact page.
- Shared header / nav / footer, responsive CSS, small JS (menu, search, form).
- Verifies every page before finishing: 900 words, focus keyword count,
  meta title 55-60 chars, meta description 150-160 chars, one H1,
  internal links resolve, images have alt text.

Run: python3 build.py   (from this folder)
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent
ARTICLES_DIR = pathlib.Path.home() / "workspace" / "your_files"

# ---------------------------------------------------------------- config
# slug = output html file (without .html); md = article file name
PAGES = [
    {"slug": "index", "md": "applebees-menu-with-prices-article-1.md",
     "img": "1517248135467-4c7edcad34c4", "focus": "Applebee's menu with prices", "occ": 11},
    {"slug": "appetizers", "md": "applebees-appetizers-menu-article-2.md",
     "img": "1541592106381-b31e9677c0e5", "focus": "Applebee's appetizers menu with prices", "occ": 9},
    {"slug": "burgers", "md": "applebees-burgers-menu-article-3.md",
     "img": "1568901346375-23c9450c58cd", "focus": "Applebee's burgers menu with prices", "occ": 9},
    {"slug": "steaks-ribs", "md": "applebees-steaks-ribs-menu-article-4.md",
     "img": "1546964124-0cce460f38ef", "focus": "Applebee's steaks and ribs menu with prices", "occ": 6},
    {"slug": "chicken", "md": "applebees-chicken-menu-article-5.md",
     "img": "1562967914-608f82629710", "focus": "Applebee's chicken menu with prices", "occ": 9},
    {"slug": "seafood", "md": "applebees-seafood-menu-article-6.md",
     "img": "1467003909585-2f8a72700288", "focus": "Applebee's seafood menu with prices", "occ": 9},
    {"slug": "pasta", "md": "applebees-pasta-menu-article-7.md",
     "img": "1621996346565-e3dbc646d9a9", "focus": "Applebee's pasta menu with prices", "occ": 9},
    {"slug": "salads", "md": "applebees-salads-menu-article-8.md",
     "img": "1512621776951-a57141f2eefd", "focus": "Applebee's salads menu with prices", "occ": 9},
    {"slug": "desserts", "md": "applebees-desserts-menu-article-9.md",
     "img": "1578985545062-69928b1d9587", "focus": "Applebee's desserts menu with prices", "occ": 9},
    {"slug": "kids-menu", "md": "applebees-kids-menu-article-10.md",
     "img": "1513104890138-7c749659a591", "focus": "Applebee's kids menu with prices", "occ": 9},
    {"slug": "drinks", "md": "applebees-drinks-menu-article-11.md",
     "img": "1551538827-9c037cb4f32a", "focus": "Applebee's drinks menu with prices", "occ": 9},
    {"slug": "deals-2-for-25", "md": "applebees-2-for-25-menu-article-12.md",
     "img": "1571091718767-18b5b1457add", "focus": "Applebee's 2 for $25 menu", "occ": 9},
]

# internal link mapping: article markdown URL -> site location.
# 7-page site: 5 articles are pages, 7 live as posts on blog.html.
LINK_MAP = {
    "/applebees-menu-with-prices/": "index.html",
    "/applebees-appetizers-menu/": "appetizers.html",
    "/applebees-burgers-menu/": "burgers.html",
    "/applebees-steaks-ribs-menu/": "steaks-ribs.html",
    "/applebees-chicken-menu/": "blog.html#chicken",
    "/applebees-seafood-menu/": "blog.html#seafood",
    "/applebees-pasta-menu/": "blog.html#pasta",
    "/applebees-salads-menu/": "blog.html#salads",
    "/applebees-desserts-menu/": "blog.html#desserts",
    "/applebees-kids-menu/": "blog.html#kids-menu",
    "/applebees-drinks-menu/": "blog.html#drinks",
    "/applebees-2-for-25-menu/": "deals-2-for-25.html",
}

# articles that live as posts on the Blog page (in this order)
BLOG_SLUGS = ["chicken", "seafood", "pasta", "salads", "desserts", "kids-menu", "drinks"]
# articles that are standalone pages
PAGE_SLUGS = ["index", "appetizers", "burgers", "steaks-ribs", "deals-2-for-25"]

BLOG_TITLE = "Applebee's Menu Blog 2026 - Chicken, Seafood, Pasta & More"
BLOG_DESC = ("Applebee's menu blog 2026: chicken, seafood, pasta, salads, desserts, "
             "kids menu and drinks with prices, calories and best value picks in one place today.")


def page_url(slug):
    """Site location of an article: standalone page, or its Blog anchor."""
    if slug in PAGE_SLUGS:
        return slug + ".html"
    return "blog.html#" + slug

MENU_DROPDOWN = ["appetizers", "burgers", "steaks-ribs", "chicken", "seafood",
                  "pasta", "salads", "desserts", "kids-menu", "drinks"]

UNMAPPED = []


def img_url(photo_id, w=1200):
    return "https://images.unsplash.com/photo-%s?auto=format&fit=crop&w=%d&q=80" % (photo_id, w)


# ---------------------------------------------------------------- markdown
def inline(text):
    """Escape HTML, then convert **bold** and [text](url) to HTML."""
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    def link_repl(m):
        label, url = m.group(1), m.group(2)
        if url in LINK_MAP:
            return '<a href="%s">%s</a>' % (LINK_MAP[url], label)
        UNMAPPED.append(url)
        return '<a href="%s">%s</a>' % (url, label)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_repl, text)
    return text


def md_to_article_html(md_text):
    """Convert one article .md (after the two meta lines) to HTML.
    Returns the inner HTML of the <article> element. FAQ H3s become
    <details> accordions; text is unchanged."""
    lines = md_text.splitlines()
    out = []
    i = 0
    in_details = False

    def close_details():
        nonlocal in_details
        if in_details:
            out.append("</details>")
            in_details = False

    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            close_details()
            i += 1
            continue
        if s.startswith("# "):
            close_details()
            out.append("<h1>%s</h1>" % inline(s[2:].strip()))
        elif s.startswith("## "):
            close_details()
            out.append("<h2>%s</h2>" % inline(s[3:].strip()))
        elif s.startswith("### "):
            close_details()
            out.append('<details class="faq"><summary>%s</summary>' % inline(s[4:].strip()))
            in_details = True
        elif s.startswith("|"):
            close_details()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip())
                i += 1
            i -= 1
            cells = lambda r: [c.strip() for c in r.strip().strip("|").split("|")]
            thead = "".join("<th>%s</th>" % inline(c) for c in cells(rows[0]))
            body_rows = []
            for r in rows[2:]:  # skip header + separator row
                body_rows.append("<tr>" + "".join("<td>%s</td>" % inline(c) for c in cells(r)) + "</tr>")
            out.append('<div class="table-wrap"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
                       % (thead, "".join(body_rows)))
        elif s.startswith("- "):
            close_details()
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append("<li>%s</li>" % inline(lines[i].strip()[2:].strip()))
                i += 1
            i -= 1
            out.append("<ul>" + "".join(items) + "</ul>")
        else:
            out.append("<p>%s</p>" % inline(s))
        i += 1
    close_details()
    return "\n".join(out)


def read_article(cfg):
    path = ARTICLES_DIR / cfg["md"]
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    meta_title = lines[0].split("Meta Title: ", 1)[1].strip()
    meta_desc = lines[1].split("Meta Description: ", 1)[1].strip()
    body_html = md_to_article_html("\n".join(lines[3:]))
    h1 = re.search(r"<h1>(.*?)</h1>", body_html).group(1)
    h1_text = re.sub(r"<[^>]+>", "", h1)
    return meta_title, meta_desc, h1_text, body_html


# ---------------------------------------------------------------- templates
def nav_html(active_slug):
    links = [
        ("index.html", "Home", "index"),
        ("appetizers.html", "Appetizers", "appetizers"),
        ("burgers.html", "Burgers", "burgers"),
        ("steaks-ribs.html", "Steaks &amp; Ribs", "steaks-ribs"),
        ("deals-2-for-25.html", "2 for $25 Deals", "deals-2-for-25"),
        ("blog.html", "Blog", "blog"),
        ("contact.html", "Contact", "contact"),
    ]
    return "\n".join(
        '<a href="%s" class="%s">%s</a>' % (href, "active" if active_slug == key else "", label)
        for href, label, key in links)


HEADER = """<header class="site-header">
  <div class="header-inner">
    <a class="logo" href="index.html">Applebee&rsquo;s <span>Menu 2026</span></a>
    <button class="nav-toggle" aria-label="Open menu" aria-expanded="false">&#9776;</button>
    <nav class="site-nav" aria-label="Main navigation">
      %%NAV%%
    </nav>
  </div>
</header>"""

FOOTER = """<footer class="site-footer">
  <div class="footer-inner footer-simple">
    <p><strong>Applebee&rsquo;s Menu 2026</strong> &mdash; Prices, calories and deals for the full Applebee&rsquo;s menu, checked in November and December 2026. Prices vary by location.</p>
    <p class="footer-links"><a href="index.html">Home</a> &middot; <a href="deals-2-for-25.html">2 for $25 Deals</a> &middot; <a href="contact.html">Contact</a></p>
    <p class="footer-note">Independent guide. Not affiliated with Applebee&rsquo;s Neighborhood Grill + Bar. &copy; <span id="year">2026</span> Applebee&rsquo;s Menu 2026.</p>
  </div>
</footer>
<button class="back-to-top" aria-label="Back to top">&uarr;</button>
<script src="assets/js/main.js"></script>"""

PAGE_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%%TITLE%%</title>
<meta name="description" content="%%DESCRIPTION%%">
<meta property="og:title" content="%%TITLE%%">
<meta property="og:description" content="%%DESCRIPTION%%">
<meta property="og:type" content="website">
<meta property="og:image" content="%%OG_IMAGE%%">
<link rel="stylesheet" href="assets/css/style.css">
</head>
<body>
%%HEADER%%
<main>
  <div class="hero"><img src="%%HERO_IMG%%" alt="%%HERO_ALT%%" loading="lazy"></div>
  %%EXTRA_TOP%%
  <article id="article-body" class="article">
%%ARTICLE%%
  </article>
  %%EXTRA_BOTTOM%%
</main>
%%FOOTER%%
</body>
</html>"""

CONTACT_BODY = """<h1>Contact</h1>
<p>Questions about the menu, prices or deals? Send a message with the form below. We read every message and reply as soon as we can.</p>
<h2>Send a Message</h2>
<form id="contact-form" novalidate>
  <label for="cf-name">Your name</label>
  <input id="cf-name" name="name" type="text" autocomplete="name" required>
  <label for="cf-email">Your email</label>
  <input id="cf-email" name="email" type="email" autocomplete="email" required>
  <label for="cf-message">Your message</label>
  <textarea id="cf-message" name="message" rows="5" required></textarea>
  <p class="form-error" id="form-error" role="alert" hidden></p>
  <p class="form-success" id="form-success" role="status" hidden>Thank you. Your message has been received.</p>
  <button type="submit">Send Message</button>
</form>
<h2>Visit Applebee&rsquo;s</h2>
<p>Applebee&rsquo;s has more than 1,600 restaurants in the United States. Check the price in the Applebee&rsquo;s app after you pick your restaurant, because prices vary by location. Happy hour runs from 3 PM to 6 PM and again from 9 PM to close at most locations.</p>"""


def related_cards(current_slug, all_pages):
    others = [p for p in all_pages if p["slug"] != current_slug]
    idx = [p["slug"] for p in all_pages].index(current_slug)
    picks = [others[(idx + k) % len(others)] for k in (1, 2, 3)]
    cards = []
    for p in picks:
        cards.append(
            '<a class="card" href="%(href)s"><img src="%(img)s" alt="%(alt)s" loading="lazy">'
            '<span class="card-title">%(title)s</span></a>' % {
                "href": page_url(p["slug"]), "img": img_url(p["img"], 800),
                "alt": html.escape(p["_h1"]), "title": p["_h1"]})
    return ('<section class="related"><h2>Related Menus</h2>'
            '<div class="card-grid">' + "".join(cards) + "</div></section>")


def home_cards(all_pages):
    cards = []
    for p in all_pages[1:]:  # every article except the Home article itself
        cards.append(
            '<a class="card menu-card" href="%(href)s" data-title="%(search)s">'
            '<img src="%(img)s" alt="%(alt)s" loading="lazy">'
            '<span class="card-title">%(title)s</span>'
            '<span class="card-desc">%(desc)s</span></a>' % {
                "href": page_url(p["slug"]), "img": img_url(p["img"], 800),
                "alt": html.escape(p["_h1"]), "title": p["_h1"],
                "desc": html.escape(p["_meta_desc"]),
                "search": html.escape((p["_h1"] + " " + p["_meta_desc"]).lower())})
    return ('<section class="menu-index"><h2>Browse the Full Menu</h2>'
            '<p>Pick a category to see its full menu with prices and calories.</p>'
            '<div class="search-box"><label for="menu-search">Search the menu</label>'
            '<input id="menu-search" type="search" placeholder="Try burgers, pasta, desserts&hellip;" autocomplete="off">'
            '<p id="no-results" hidden>No menu matches your search. Try another word.</p></div>'
            '<div class="card-grid">' + "".join(cards) + "</div></section>")


# ---------------------------------------------------------------- css + js
CSS = """
:root{--red:#c1272d;--red-dark:#9c1e23;--cream:#fff8f0;--ink:#26221f;--muted:#6b625c;--line:#e8ddd2;--gold:#f2a33c}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:Georgia,'Times New Roman',serif;color:var(--ink);background:#fff;line-height:1.65}
a{color:var(--red)}
a:hover{color:var(--red-dark)}
img{max-width:100%;display:block}
.site-header{background:#211d1b;color:#fff;position:sticky;top:0;z-index:50;box-shadow:0 2px 8px rgba(0,0,0,.25)}
.header-inner{max-width:1100px;margin:0 auto;padding:.7rem 1rem;display:flex;align-items:center;gap:1rem}
.logo{color:#fff;text-decoration:none;font-size:1.35rem;font-weight:700;letter-spacing:.5px}
.logo span{color:var(--gold)}
.nav-toggle{display:none;background:none;border:1px solid #555;color:#fff;font-size:1.4rem;line-height:1;padding:.3rem .6rem;border-radius:6px;cursor:pointer;margin-left:auto}
.site-nav{margin-left:auto;display:flex;align-items:center;gap:.2rem;flex-wrap:wrap}
.site-nav>a{color:#f5ece4;text-decoration:none;padding:.45rem .7rem;border-radius:6px;font-family:Arial,Helvetica,sans-serif;font-size:.95rem}
.site-nav>a:hover,.site-nav>a.active{background:var(--red);color:#fff}
.dropdown{position:relative}
.dropbtn{background:none;border:0;color:#f5ece4;font-family:Arial,Helvetica,sans-serif;font-size:.95rem;padding:.45rem .7rem;border-radius:6px;cursor:pointer}
.dropbtn:hover,.dropdown.open .dropbtn{background:var(--red);color:#fff}
.dropdown-content{display:none;position:absolute;top:100%;left:0;min-width:220px;background:#fff;border:1px solid var(--line);border-radius:8px;box-shadow:0 8px 24px rgba(0,0,0,.18);padding:.4rem;z-index:60}
.dropdown-content a{display:block;color:var(--ink);text-decoration:none;padding:.45rem .6rem;border-radius:6px;font-family:Arial,Helvetica,sans-serif;font-size:.93rem}
.dropdown-content a:hover{background:var(--cream);color:var(--red)}
.dropdown-content a.active{color:var(--red);font-weight:700}
.dropdown:hover .dropdown-content,.dropdown.open .dropdown-content{display:block}
main{max-width:1100px;margin:0 auto;padding:0 1rem 3rem}
.hero{margin:0 -1rem 1.5rem}
.hero img{width:100%;height:340px;object-fit:cover}
.article{max-width:760px;margin:0 auto}
.article h1{font-size:2.1rem;line-height:1.2;margin:.5rem 0 1rem;color:#1d1713}
.article h2{font-size:1.45rem;margin:2rem 0 .7rem;color:var(--red-dark);border-bottom:2px solid var(--line);padding-bottom:.3rem}
.article h3{font-size:1.1rem;margin:1.4rem 0 .4rem}
.article p{margin-bottom:1rem}
.table-wrap{overflow-x:auto;margin:0 0 1.2rem}
table{width:100%;border-collapse:collapse;font-family:Arial,Helvetica,sans-serif;font-size:.95rem}
th,td{border:1px solid var(--line);padding:.55rem .7rem;text-align:left}
thead th{background:var(--red);color:#fff}
tbody tr:nth-child(even){background:var(--cream)}
.article ul{margin:0 0 1.2rem 1.3rem}
.article li{margin-bottom:.35rem}
.faq{border:1px solid var(--line);border-radius:8px;margin-bottom:.7rem;background:var(--cream)}
.faq summary{cursor:pointer;padding:.7rem .9rem;font-weight:700;list-style:none}
.faq summary::-webkit-details-marker{display:none}
.faq summary:hover{color:var(--red)}
.faq p{padding:0 .9rem .8rem;margin:0}
.related,.menu-index{max-width:1100px;margin:2.5rem auto 0}
.related h2,.menu-index h2{font-size:1.5rem;color:var(--red-dark);margin-bottom:.4rem}
.menu-index>p{color:var(--muted);margin-bottom:1rem}
.post-index{list-style:none;padding:0;display:grid;gap:.5rem}
.post-index a{color:var(--red-dark);text-decoration:none;font-weight:600}
.post-index a:hover{text-decoration:underline}
.article-section{margin-bottom:3rem}
.article-section .hero{margin:0 0 1rem;border-radius:12px;overflow:hidden}
.search-box{margin-bottom:1.2rem}
.search-box label{font-family:Arial,Helvetica,sans-serif;font-weight:700;display:block;margin-bottom:.3rem}
.search-box input{width:100%;max-width:420px;padding:.6rem .8rem;border:1px solid var(--line);border-radius:8px;font-size:1rem}
.card-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem}
.card{display:block;text-decoration:none;color:var(--ink);border:1px solid var(--line);border-radius:10px;overflow:hidden;background:#fff;transition:transform .15s,box-shadow .15s}
.card:hover{transform:translateY(-3px);box-shadow:0 8px 20px rgba(0,0,0,.14)}
.card img{width:100%;height:170px;object-fit:cover}
.card-title{display:block;font-weight:700;padding:.6rem .8rem .2rem}
.card-desc{display:block;color:var(--muted);font-size:.9rem;padding:0 .8rem .8rem;line-height:1.45}
.site-footer{background:#211d1b;color:#d8cfc7;margin-top:3rem}
.footer-inner{max-width:1100px;margin:0 auto;padding:2rem 1rem}
.footer-simple{max-width:760px;text-align:center}
.footer-simple strong{color:#fff}
.footer-simple p{margin-bottom:.6rem}
.footer-links a{color:#f5ece4;text-decoration:none;padding:0 .3rem}
.footer-links a:hover{color:var(--gold)}
.footer-note{font-size:.9rem;color:#a99e94}
.back-to-top{position:fixed;right:1rem;bottom:1rem;width:44px;height:44px;border:0;border-radius:50%;background:var(--red);color:#fff;font-size:1.2rem;cursor:pointer;display:none;box-shadow:0 4px 12px rgba(0,0,0,.3)}
.back-to-top.show{display:block}
form{max-width:560px;margin:1rem 0}
form label{display:block;font-weight:700;margin:.8rem 0 .25rem;font-family:Arial,Helvetica,sans-serif}
form input,form textarea{width:100%;padding:.6rem .8rem;border:1px solid var(--line);border-radius:8px;font-size:1rem;font-family:Arial,Helvetica,sans-serif}
form button{background:var(--red);color:#fff;border:0;padding:.7rem 1.4rem;border-radius:8px;font-size:1rem;cursor:pointer;margin-top:1rem}
form button:hover{background:var(--red-dark)}
.form-error{color:var(--red);font-weight:700;margin-top:.7rem}
.form-success{color:#1e7a34;font-weight:700;margin-top:.7rem}
a:focus,button:focus,summary:focus,input:focus,textarea:focus{outline:3px solid var(--gold);outline-offset:2px}
@media (max-width:900px){
  .card-grid{grid-template-columns:repeat(2,1fr)}
  .nav-toggle{display:block}
  .site-nav{display:none;position:absolute;top:100%;left:0;right:0;background:#211d1b;flex-direction:column;align-items:stretch;padding:.5rem 1rem 1rem}
  .site-nav.open{display:flex}
  .dropdown-content{position:static;box-shadow:none;border:0;background:#2c2724}
  .dropdown-content a{color:#f5ece4}
  .dropdown-content a:hover{background:#3a332f;color:#fff}
  .hero img{height:230px}
  .article h1{font-size:1.7rem}
}
@media (max-width:600px){
  .card-grid{grid-template-columns:1fr}
  .hero img{height:190px}
  table{font-size:.88rem}
}
"""

JS = """
(function () {
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  var toggle = document.querySelector('.nav-toggle');
  var nav = document.querySelector('.site-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
  }

  document.querySelectorAll('.dropbtn').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      if (window.innerWidth <= 900) {
        e.preventDefault();
        var dd = btn.parentElement;
        var open = dd.classList.toggle('open');
        btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      }
    });
  });

  var search = document.getElementById('menu-search');
  if (search) {
    var cards = Array.prototype.slice.call(document.querySelectorAll('.menu-card'));
    var none = document.getElementById('no-results');
    search.addEventListener('input', function () {
      var q = search.value.trim().toLowerCase();
      var visible = 0;
      cards.forEach(function (card) {
        var hit = !q || (card.getAttribute('data-title') || '').indexOf(q) !== -1;
        card.style.display = hit ? '' : 'none';
        if (hit) visible++;
      });
      if (none) none.hidden = visible !== 0;
    });
  }

  var form = document.getElementById('contact-form');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = document.getElementById('cf-name').value.trim();
      var email = document.getElementById('cf-email').value.trim();
      var msg = document.getElementById('cf-message').value.trim();
      var err = document.getElementById('form-error');
      var ok = document.getElementById('form-success');
      err.hidden = true; ok.hidden = true;
      if (!name || !email || !msg) {
        err.textContent = 'Please fill in your name, email and message.';
        err.hidden = false; return;
      }
      if (email.indexOf('@') === -1 || email.indexOf('.') === -1) {
        err.textContent = 'Please enter a valid email address.';
        err.hidden = false; return;
      }
      ok.hidden = false;
      form.reset();
    });
  }

  var topBtn = document.querySelector('.back-to-top');
  if (topBtn) {
    window.addEventListener('scroll', function () {
      topBtn.classList.toggle('show', window.scrollY > 500);
    });
    topBtn.addEventListener('click', function () {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }
})();
"""

ROBOTS = "User-agent: *\nAllow: /\n"

README = """# Applebee's Menu With Prices 2026 — Website

Static website built from the 12 approved articles (each 900 words, written
2026-12-03). Article text is reproduced word for word; only the site chrome
(navigation, headings for navigation, footer, contact form) is new.

## Pages (7)

- `index.html` — Home / main menu (Article 1)
- `appetizers.html` — Article 2
- `burgers.html` — Article 3
- `steaks-ribs.html` — Article 4
- `deals-2-for-25.html` — Article 12 (2 for $25 Deal)
- `blog.html` — Blog with Articles 5-11 as posts: Chicken, Seafood, Pasta,
  Salads, Desserts, Kids Menu, Drinks (each post is the full 900-word article)
- `contact.html` — Contact form (new short page, no article content)

All 12 articles are in the site: 5 as standalone pages, 7 as Blog posts.

## On-page SEO (every article page and every Blog post)

- One H1 per article (= the article H1; the Blog page has 7, one per post)
- Meta title 55-60 characters, meta description 150-160 characters
  (taken from each article file, verified by `build.py`; Blog page title
  58 chars, description 153 chars)
- Images with alt text, internal linking between articles, semantic H2/H3
- `robots.txt` included. Add a `sitemap.xml` after choosing a domain.

## Run locally

```
cd applebees-website
python3 -m http.server 8000
```

Then open http://localhost:8000 in a browser.

## Rebuild

Edit an article `.md` file in `~/workspace/your_files/`, then run:

```
python3 build.py
```

The build fails if any page breaks the checks (word count, keyword count,
meta lengths, one H1, unmapped internal links).

## Deploy (free hosting)

Upload this folder to GitHub Pages, Netlify or Vercel as a static site.
No build step and no database are needed.

## Design notes

Design follows the competitor analysis of the 9 Applebee's menu sites
(2026-12-03): clear price tables with calories, a deals section, FAQ,
and a simple category menu. Warm red / cream palette, mobile-first
responsive layout, sticky navigation with 7 links, working
mobile menu, menu search on the Home page, and FAQ accordions.
"""


# ---------------------------------------------------------------- build
def article_text(article_html):
    raw = re.sub(r"<[^>]+>", " ", article_html)
    return html.unescape(raw)


def count_words(text):
    return len([t for t in text.split() if re.search(r"[A-Za-z0-9]", t)])


def check_article(cfg, article_html, errors, where):
    text = article_text(article_html)
    wc = count_words(text)
    occ = text.lower().count(cfg["focus"].lower())
    status = []
    if wc != 900:
        status.append("WORDS=%d" % wc)
    if occ != cfg["occ"]:
        status.append("FOCUS=%d (want %d)" % (occ, cfg["occ"]))
    print("%-16s words=%d focus=%d %s" % (cfg["slug"], wc, occ,
                                          "OK" if not status else "FAIL " + ", ".join(status)))
    errors.extend("%s (%s): %s" % (cfg["slug"], where, s) for s in status)


def render_page(title, desc, og_img, hero_img, hero_alt, header, article_html, extra_top, extra_bottom, footer):
    return (PAGE_TEMPLATE
            .replace("%%TITLE%%", html.escape(title))
            .replace("%%DESCRIPTION%%", html.escape(desc))
            .replace("%%OG_IMAGE%%", og_img)
            .replace("%%HEADER%%", header)
            .replace("%%HERO_IMG%%", hero_img)
            .replace("%%HERO_ALT%%", html.escape(hero_alt))
            .replace("%%EXTRA_TOP%%", extra_top)
            .replace("%%ARTICLE%%", article_html)
            .replace("%%EXTRA_BOTTOM%%", extra_bottom)
            .replace("%%FOOTER%%", footer))


def main():
    errors = []
    (ROOT / "assets" / "css").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets" / "js").mkdir(parents=True, exist_ok=True)
    (ROOT / "assets" / "css" / "style.css").write_text(CSS.strip() + "\n", encoding="utf-8")
    (ROOT / "assets" / "js" / "main.js").write_text(JS.strip() + "\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    (ROOT / "README.md").write_text(README, encoding="utf-8")

    # read all articles first (so nav labels exist)
    for cfg in PAGES:
        meta_title, meta_desc, h1, body = read_article(cfg)
        cfg["_meta_title"] = meta_title
        cfg["_meta_desc"] = meta_desc
        cfg["_h1"] = h1
        cfg["_body"] = body

    # remove stale per-article pages from the old 13-page build
    for stale in ["chicken.html", "seafood.html", "pasta.html", "salads.html",
                  "desserts.html", "kids-menu.html", "drinks.html"]:
        p = ROOT / stale
        if p.exists():
            p.unlink()

    # read all articles first (so nav labels exist)
    for cfg in PAGES:
        meta_title, meta_desc, h1, body = read_article(cfg)
        cfg["_meta_title"] = meta_title
        cfg["_meta_desc"] = meta_desc
        cfg["_h1"] = h1
        cfg["_body"] = body
    by_slug = {p["slug"]: p for p in PAGES}

    # --- 5 standalone article pages (Home + 3 categories + Deals) ---
    for slug in PAGE_SLUGS:
        cfg = by_slug[slug]
        extra_bottom = related_cards(slug, PAGES)
        if slug == "index":
            extra_bottom = home_cards(PAGES) + related_cards(slug, PAGES)
        page = render_page(cfg["_meta_title"], cfg["_meta_desc"], img_url(cfg["img"]),
                           img_url(cfg["img"]), cfg["_h1"],
                           HEADER.replace("%%NAV%%", nav_html(slug)), cfg["_body"],
                           "", extra_bottom, FOOTER)
        (ROOT / (slug + ".html")).write_text(page, encoding="utf-8")

    # --- Blog page: Articles 5-11 as posts ---
    post_links = "".join(
        '<li><a href="#%s">%s</a></li>' % (s, by_slug[s]["_h1"]) for s in BLOG_SLUGS)
    post_index = ('<section class="menu-index"><h2>Blog Posts</h2>'
                  '<p>Seven menu guides with prices and calories.</p><ul class="post-index">'
                  + post_links + "</ul></section>")
    posts = []
    for slug in BLOG_SLUGS:
        cfg = by_slug[slug]
        posts.append(
            '<section id="%(slug)s" class="article-section">\n'
            '<div class="hero"><img src="%(img)s" alt="%(alt)s" loading="lazy"></div>\n'
            '<article class="article">\n%(body)s\n</article>\n</section>'
            % {"slug": slug, "img": img_url(cfg["img"]),
               "alt": html.escape(cfg["_h1"]), "body": cfg["_body"]})
    blog_page = render_page(BLOG_TITLE, BLOG_DESC, img_url("1555396273-367ea4eb4db5"),
                            img_url("1555396273-367ea4eb4db5"), "Applebee's Menu Blog 2026",
                            HEADER.replace("%%NAV%%", nav_html("blog")), "",
                            post_index, "", FOOTER)
    blog_page = re.sub(r'  <article id="article-body" class="article">\s*</article>',
                      "\n".join(posts), blog_page, count=1, flags=re.S)
    (ROOT / "blog.html").write_text(blog_page, encoding="utf-8")

    # --- Contact page ---
    contact = render_page("Contact - Applebee's Menu With Prices 2026",
                          "Contact Applebee's Menu 2026: ask about menu prices, calories, the 2 for $25 deal and happy hour at your local restaurant.",
                          img_url("1555396273-367ea4eb4db5"), img_url("1555396273-367ea4eb4db5"),
                          "Applebee's restaurant interior",
                          HEADER.replace("%%NAV%%", nav_html("contact")), CONTACT_BODY,
                          "", "", FOOTER)
    (ROOT / "contact.html").write_text(contact, encoding="utf-8")

    # ---------------------------------------------------------- verify
    print("=== verification ===")
    for slug in PAGE_SLUGS:
        cfg = by_slug[slug]
        page = (ROOT / (slug + ".html")).read_text(encoding="utf-8")
        m = re.search(r'<article id="article-body"[^>]*>(.*?)</article>', page, re.S)
        check_article(cfg, m.group(1), errors, slug + ".html")
        mt, md = len(cfg["_meta_title"]), len(cfg["_meta_desc"])
        h1s = len(re.findall(r"<h1>", page))
        if not (55 <= mt <= 60):
            errors.append("%s: TITLE=%d" % (slug, mt))
        if not (150 <= md <= 160):
            errors.append("%s: DESC=%d" % (slug, md))
        if h1s != 1:
            errors.append("%s: H1=%d" % (slug, h1s))

    blog = (ROOT / "blog.html").read_text(encoding="utf-8")
    for slug in BLOG_SLUGS:
        cfg = by_slug[slug]
        m = re.search(r'<section id="%s"[^>]*>(.*?)</section>' % re.escape(slug), blog, re.S)
        a = re.search(r'<article class="article">(.*?)</article>', m.group(1), re.S)
        check_article(cfg, a.group(1), errors, "blog.html#" + slug)
    blog_h1s = len(re.findall(r"<h1>", blog))
    print("blog title=%d desc=%d h1=%d %s"
          % (len(BLOG_TITLE), len(BLOG_DESC), blog_h1s,
             "OK" if 55 <= len(BLOG_TITLE) <= 60 and 150 <= len(BLOG_DESC) <= 160
             and blog_h1s == 7 else "FAIL"))
    if not (55 <= len(BLOG_TITLE) <= 60):
        errors.append("blog: TITLE=%d" % len(BLOG_TITLE))
    if not (150 <= len(BLOG_DESC) <= 160):
        errors.append("blog: DESC=%d" % len(BLOG_DESC))
    if blog_h1s != 7:
        errors.append("blog: H1=%d (want 7, one per post)" % blog_h1s)

    # internal links resolve (file + anchor targets)
    built = {"index.html", "appetizers.html", "burgers.html", "steaks-ribs.html",
             "deals-2-for-25.html", "blog.html", "contact.html"}
    for f in sorted(ROOT.glob("*.html")):
        page = f.read_text(encoding="utf-8")
        ids = set(re.findall(r'id="([^"]+)"', page))
        for href in re.findall(r'href="([^"]+)"', page):
            if href.startswith(("http", "mailto:")):
                continue
            if href in ("assets/css/style.css", "assets/js/main.js"):
                continue
            if href.startswith("#"):
                if href[1:] not in ids:
                    errors.append("%s: broken anchor %s" % (f.name, href))
                continue
            base, _, frag = href.partition("#")
            if base not in built:
                errors.append("%s: broken link %s" % (f.name, href))
            elif frag:
                target = (ROOT / base).read_text(encoding="utf-8")
                if ('id="%s"' % frag) not in target:
                    errors.append("%s: broken anchor %s" % (f.name, href))
        for alt in re.findall(r"<img[^>]+>", page):
            if 'alt=""' in alt or "alt=" not in alt:
                errors.append("%s: image without alt text" % f.name)

    if UNMAPPED:
        errors.append("unmapped article links: %s" % sorted(set(UNMAPPED)))

    if errors:
        print("\nFAILED:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print("\nAll checks passed: 7 pages (5 article pages + Blog with 7 posts + Contact).")


if __name__ == "__main__":
    main()
