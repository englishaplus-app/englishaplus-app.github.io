#!/usr/bin/env python3
"""Build the English A+ site pages from _src/*.html fragments.

Same setup as the LockPilot site. Each fragment starts with a JSON block
between <!--META and META--> giving title, description, path, ct (campaign
code), type (home|guide|index|plain), and for guides: h1, crumb, published,
modified.

Run:  python3 _tools/build.py      (writes the .html files at the repo root)
support.html and privacy.html are hand-written and left untouched, because
the App Store listing links to them.
Fill PT once anh Vu has the provider token from an App Store Connect campaign
link; until then the App Store buttons use the plain app link.
Jekyll ignores folders that start with "_", so _src and _tools are not published.
"""
import json, re, html, pathlib, datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://englishaplus-app.github.io"
APP_NAME = "English A+: Ôn Thi Tiểu Học"
APP_ID = "6839638043"
PT = ""          # provider token from an App Store Connect campaign link (optional)
GSC = ""         # optional google-site-verification token
CONTACT = "englisha.app@gmail.com"


def store_url(ct):
    if PT:
        return f"https://apps.apple.com/vn/app/apple-store/id{APP_ID}?pt={PT}&ct={ct}&mt=8"
    return f"https://apps.apple.com/vn/app/id{APP_ID}"


LOGO_SVG = ('<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="15" fill="#0E7C66"/>'
            '<text x="31" y="43" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="30" fill="#fff">A</text>'
            '<text x="49" y="30" text-anchor="middle" font-family="Arial,Helvetica,sans-serif" font-weight="900" font-size="20" fill="#FFD166">+</text></svg>')
APPLE_SVG = ('<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><path d="M16.4 12.6c0-2.5 2-3.7 2.1-3.8-1.2-1.7-3-1.9-3.6-1.9-1.5-.2-3 .9-3.8.9-.8 0-2-.9-3.3-.9-1.7 0-3.3 1-4.2 2.6-1.8 3.1-.5 7.7 1.3 10.2.9 1.2 1.9 2.6 3.2 2.6 1.3-.1 1.8-.8 3.3-.8 1.6 0 2 .8 3.4.8 1.4 0 2.3-1.3 3.1-2.5 1-1.4 1.4-2.8 1.4-2.9 0 0-2.7-1-2.9-4.3zM13.9 5.3c.7-.9 1.2-2 1-3.2-1 0-2.3.7-3 1.6-.7.8-1.3 2-1.1 3.1 1.2.1 2.3-.6 3.1-1.5z"/></svg>')


def head(meta):
    title = meta["title"]
    desc = meta["description"]
    url = SITE + meta["path"]
    ct = meta["ct"]
    extra = []
    if meta.get("type") == "home" and GSC:
        extra.append(f'<meta name="google-site-verification" content="{GSC}">')
    robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else ""
    banner = f"app-id={APP_ID}" + (f", affiliate-data=pt={PT}&amp;ct={ct}" if PT else "")
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{'<link rel="canonical" href="' + url + '">' if not meta.get("noindex") else ''}
{robots}
<meta name="apple-itunes-app" content="{banner}">
<meta name="theme-color" content="#0E7C66">
<meta property="og:type" content="{'article' if meta.get('type') == 'guide' else 'website'}">
<meta property="og:locale" content="vi_VN">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:site_name" content="English A+">
<meta property="og:image" content="{SITE}/assets/shots/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/icon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/assets/icon.svg">
<link rel="stylesheet" href="/assets/site.css">
{chr(10).join(extra)}
{jsonld(meta)}
</head>"""


def jsonld(meta):
    blocks = []
    url = SITE + meta["path"]
    if meta.get("type") == "home":
        blocks.append({
            "@context": "https://schema.org", "@type": "SoftwareApplication",
            "name": APP_NAME, "operatingSystem": "iOS, iPadOS", "applicationCategory": "EducationalApplication",
            "inLanguage": "vi", "description": meta["description"], "url": url,
            "downloadUrl": f"https://apps.apple.com/vn/app/id{APP_ID}",
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "VND"},
            "author": {"@type": "Person", "name": "Vũ Đình Long"},
        })
    if meta.get("type") in ("guide", "index"):
        crumbs = [("Trang chủ", SITE + "/"), ("Hướng dẫn", SITE + "/huong-dan/")]
        if meta.get("type") == "guide":
            crumbs.append((meta["crumb"], url))
        blocks.append({
            "@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u}
                                for i, (n, u) in enumerate(crumbs)],
        })
    if meta.get("type") == "guide":
        blocks.append({
            "@context": "https://schema.org", "@type": "Article", "inLanguage": "vi",
            "headline": meta["h1"], "description": meta["description"],
            "datePublished": meta["published"], "dateModified": meta["modified"],
            "author": {"@type": "Person", "name": "Vũ Đình Long"},
            "publisher": {"@type": "Organization", "name": "English A+",
                          "logo": {"@type": "ImageObject", "url": SITE + "/assets/icon.svg"}},
            "mainEntityOfPage": url,
        })
    return "\n".join('<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False) + "</script>"
                     for b in blocks)


def header(current):
    def a(href, label, key, cls=""):
        cur = ' aria-current="page"' if key == current else ""
        c = f' class="{cls}"' if cls else ""
        return f'<a href="{href}"{cur}{c}>{label}</a>'
    return f"""<body>
<a class="skip" href="#main">Bỏ qua, tới nội dung</a>
<header class="site-header"><div class="wrap">
  <a class="brand" href="/">{LOGO_SVG}<span>English A<span class="aplus">+</span></span></a>
  <nav class="site-nav" aria-label="Menu chính">
    {a('/huong-dan/', 'Hướng dẫn', 'guides')}
    {a('/support.html', 'Hỗ trợ', 'support', 'hide-sm')}
    <a class="btn btn-primary btn-sm" href="{{{{STORE}}}}">{APPLE_SVG}Tải app</a>
  </nav>
</div></header>
<main id="main">"""


def footer():
    year = datetime.date.today().year
    return f"""</main>
<footer class="site-footer"><div class="wrap">
  <div><strong>English A+</strong> · Ôn thi tiếng Anh tiểu học Lớp 1–5 theo sách Global Success<br>© {year} Vũ Đình Long · <a href="mailto:{CONTACT}">{CONTACT}</a><br><span style="font-size:13px">Ứng dụng độc lập, không phải sản phẩm chính thức của nhà xuất bản.</span></div>
  <nav aria-label="Chân trang">
    <a href="/huong-dan/">Hướng dẫn</a><a href="/support.html">Hỗ trợ</a><a href="/privacy.html">Quyền riêng tư</a>
  </nav>
</div></footer>
</body>
</html>
"""


def build(src):
    text = src.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--META(.*?)META-->", text, re.S)
    meta = json.loads(m.group(1))
    body = text[m.end():]
    page = head(meta) + "\n" + header(meta.get("nav", "")) + "\n" + body.strip() + "\n" + footer()
    for part in sorted((ROOT / "_tools/partials").glob("*.html")):
        page = page.replace("{{" + part.stem.upper() + "}}", part.read_text(encoding="utf-8"))
    page = page.replace("{{STORE}}", store_url(meta["ct"]).replace("&", "&amp;"))
    page = page.replace("{{CT}}", meta["ct"])
    page = re.sub(r"\n\s*\n+", "\n", page)
    out = ROOT / meta["path"].lstrip("/")
    if meta["path"].endswith("/"):
        out = out / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    return meta


def main():
    metas = [build(p) for p in sorted((ROOT / "_src").rglob("*.html"))]
    urls = [(SITE + m["path"], m.get("modified", m.get("lastmod"))) for m in metas if not m.get("noindex")]
    urls += [(SITE + "/support.html", None), (SITE + "/privacy.html", None)]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        lines.append(f"  <url><loc>{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>")
    lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"built {len(metas)} pages + sitemap.xml")


if __name__ == "__main__":
    main()
