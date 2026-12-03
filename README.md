# Applebee's Menu With Prices 2026 — Website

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
