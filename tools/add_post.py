#!/usr/bin/env python3
"""Add a blog post to the Known & Loved site.

Usage (run from the repo root):
  python3 tools/add_post.py DRAFT.txt --slug my-post-slug --excerpt "One or two sentences." [--date YYYY-MM-DD]

DRAFT.txt format: first line is the title, then sections as in tools/README.md.
The script writes blog-<slug>.html, adds the post to blog.html, the homepage cards,
sitemap.xml, llms.txt, and updates the article counts.
"""
import argparse, datetime, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import newposts

DOMAIN = "https://knownlovedcoaching.com"
ROOT = os.getcwd()
MONTHS = ["January","February","March","April","May","June","July","August","September","October","November","December"]

def read(p): return open(os.path.join(ROOT, p), encoding="utf-8").read()
def write(p, s): open(os.path.join(ROOT, p), "w", encoding="utf-8").write(s)

def lint(text):
    problems = []
    if "—" in text or "&mdash;" in text: problems.append("contains an em dash")
    for pat in (r"\byou should\b", r"\byou must\b", r"\byou need to\b", r"\byou have to\b", r"\byou ought\b"):
        for m in re.finditer(pat, text, re.I):
            ctx = text[max(0, m.start()-30): m.end()+30].replace("\n", " ")
            problems.append(f'directive wording: "...{ctx}..."')
    return problems

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft"); ap.add_argument("--slug", required=True)
    ap.add_argument("--excerpt", required=True); ap.add_argument("--date")
    a = ap.parse_args()
    date = a.date or datetime.date.today().isoformat()
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.slug): sys.exit("slug must be lowercase letters, digits, hyphens")
    if os.path.exists(os.path.join(ROOT, f"blog-{a.slug}.html")): sys.exit("a post with that slug already exists")
    raw = open(a.draft, encoding="utf-8").read()
    issues = lint(raw + " " + a.excerpt)
    if issues: sys.exit("Draft needs edits before it can be added:\n- " + "\n- ".join(issues))
    title, body, faq = newposts.render(a.draft)
    if len(faq) < 3: sys.exit("draft needs an FAQ section with at least 3 question and answer pairs")
    if not 30 <= len(title) <= 60: print(f"Note: title is {len(title)} characters; 30 to 60 reads best in search results.")
    y, m, d = map(int, date.split("-")); long_date = f"{MONTHS[m-1]} {d}, {y}"
    img = sum(ord(c) for c in a.slug) % 6 + 1
    url = f"{DOMAIN}/blog-{a.slug}.html"
    desc = a.excerpt if len(a.excerpt) <= 155 else a.excerpt[:152].rsplit(" ", 1)[0] + "..."
    art = {"@context": "https://schema.org", "@type": "Article", "headline": title, "datePublished": date, "dateModified": date,
           "author": {"@type": "Person", "name": "Kate Ferrill", "url": DOMAIN + "/kate-ferrill.html"},
           "publisher": {"@type": "Organization", "name": "Known & Loved Coaching", "url": DOMAIN + "/"},
           "mainEntityOfPage": url, "description": desc, "image": f"{DOMAIN}/hero-{img}.webp"}
    fq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in faq]}
    ld = '<script type="application/ld+json">' + json.dumps([art, fq], ensure_ascii=False) + "</script>"
    page = read("tools/post-template.html")
    for k, v in {"{{TITLE_FULL}}": html.escape(title, quote=True) + " | Known &amp; Loved Coaching", "{{DESC}}": html.escape(desc, quote=True),
                 "{{SLUG}}": a.slug, "{{JSONLD}}": ld, "{{DATE_ISO}}": date, "{{DATE_LONG}}": long_date,
                 "{{TITLE_H1}}": html.escape(title, quote=False), "{{IMG}}": str(img), "{{BODY}}": body}.items():
        page = page.replace(k, v)
    write(f"blog-{a.slug}.html", page)

    # blog index
    b = read("blog.html")
    li = f'    <li>\n<time datetime="{date}">{long_date}</time>\n<a href="blog-{a.slug}.html">{html.escape(title, quote=False)}</a>\n</li>\n'
    marker = '<ul class="post-index">\n'
    assert marker in b; b = b.replace(marker, marker + li, 1)
    n = int(re.search(r"(\d+) articles", b).group(1)) + 1
    b = re.sub(r"\d+ articles", f"{n} articles", b)
    write("blog.html", b)

    # homepage cards: new card first, drop the sixth
    ix = read("index.html")
    card = (f'      <a class="blog-card" href="blog-{a.slug}.html">\n        <img class="blog-card-img" src="hero-{img}.webp" width="1200" height="630" loading="lazy" alt="">\n'
            f'        <div class="blog-card-date">{long_date}</div>\n        <h3 class="blog-card-title">{html.escape(title, quote=False)}</h3>\n'
            f'        <p class="blog-card-excerpt">{html.escape(a.excerpt[:140], quote=False)}{"..." if len(a.excerpt) > 140 else ""}</p>\n'
            f'        <span class="blog-read-more">Read more &rarr;</span>\n      </a>\n')
    gs = ix.index('<div class="blog-grid" id="homeBlogGrid">') + len('<div class="blog-grid" id="homeBlogGrid">\n')
    ge = ix.index("</div>\n", ix.index("</a>", gs))
    grid = ix[gs:ix.index("\n    </div>", gs)]
    cards = re.findall(r'      <a class="blog-card".*?</a>\n?', grid, re.S)
    if len(cards) >= 6: cards = cards[:5]
    new_grid = card + "".join(c if c.endswith("\n") else c + "\n" for c in cards)
    ix = ix[:gs] + new_grid.rstrip("\n") + ix[gs + len(grid):]
    ix = re.sub(r"View all \d+ posts", f"View all {n} posts", ix)
    ix = re.sub(r'(<span class="stat-num">)\d+(</span><span class="stat-label">Free articles)', rf"\g<1>{n}\2", ix)
    write("index.html", ix)

    # sitemap + llms
    sm = read("sitemap.xml")
    entry = f"  <url><loc>{url}</loc><lastmod>{date}</lastmod></url>\n"
    anchor = f"  <url><loc>{DOMAIN}/blog.html</loc>"
    i = sm.index(anchor); j = sm.index("\n", i) + 1
    sm = sm[:j] + entry + sm[j:]
    sm = re.sub(rf"({re.escape(DOMAIN)}/blog.html</loc><lastmod>)[^<]*", rf"\g<1>{date}", sm)
    write("sitemap.xml", sm)
    if os.path.exists("llms.txt"): write("llms.txt", re.sub(r"\d+ articles", f"{n} articles", read("llms.txt")))
    print(f"Added blog-{a.slug}.html ({n} articles total, hero-{img}.webp)")

main()
