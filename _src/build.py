#!/usr/bin/env python3
"""IR Labs(아이알랩스) 홈페이지 빌드 스크립트.

_src/pages/*.html 조각에 공통 머리말(head)·메뉴·푸터를 붙여 각 주소의 index.html을 만들고,
sitemap.xml도 함께 갱신합니다. 사이트를 고칠 때는 _src 안의 파일을 고친 뒤 실행하세요.

    python3 _src/build.py

_src 폴더는 밑줄로 시작해 GitHub Pages(Jekyll)가 공개하지 않습니다.
"""
import json
import pathlib
import re
from datetime import date
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src" / "pages"
SITE = "https://www.irlabs.co.kr"
TODAY = date.today().isoformat()

NAV = [
    ("view", "/#view", "Our View"),
    ("services", "/services/", "Services"),
    ("programs", "/programs/", "Programs"),
    ("difference", "/difference/", "Our Difference"),
    ("insights", "/insights/", "Insights"),
    ("about", "/about/", "About"),
]

FOOTER_LINKS = [
    ("/services/", "서비스"),
    ("/programs/listed-company-ir/", "상장사 IR"),
    ("/programs/financial-pr/", "Financial PR"),
    ("/programs/ipo-ir-pr/", "IPO IR·PR"),
    ("/difference/", "차별점"),
    ("/insights/", "인사이트"),
    ("/news/", "언론 보도"),
    ("/about/", "회사소개"),
    ("/contact/", "자문 문의"),
]

LOGO_SVG = ('<svg class="logo-mark" viewBox="0 0 64 64" aria-hidden="true"><path d="M49.32 28.82 A20 20 0 1 1 35.18 14.68" '
            'fill="none" stroke="currentColor" stroke-width="7"/><circle cx="44.14" cy="19.86" r="6" fill="#1E9E8F"/></svg>')

ORG_ID = SITE + "/#organization"

# 언론 보도: 새 기사가 나오면 여기에 한 줄 추가합니다. /news/ 페이지와 구조화 데이터에 함께 반영됩니다.
PRESS = [
    ("뉴스핌", "아이알랩스 출범, IR·PR·주주관계 통합 자문", "2026-12-01", "https://www.newspim.com/news/view/20261201000539"),
    ("서울경제TV", "아이알랩스 “공식 출범…IR·PR·SR 통합 자문에 IPO IR 대행까지”", "2026-12-01", "https://www.sentv.co.kr/article/view/sentv202612010051"),
    ("핀포인트뉴스", "아이알랩스, 상장 전후 IR 대행·PR 자문 나선다...통합 자문사 출범", "2026-12-01", "https://www.pinpointnews.co.kr/news/articleView.html?idxno=510050"),
    ("이데일리", "IR·PR 자문사 '아이알랩스' 출범", "2026-12-01", "https://edaily.co.kr/News/Read?mediaCodeNo=257&newsId=05015126645674256"),
    ("데일리포스트", "IR·PR 전문 자문사 아이알랩스 공식 출범…기업 생애주기 맞춤형 지원", "2026-12-01", "https://www.thedailypost.kr/news/articleView.html?idxno=117473"),
    ("벤처스퀘어", "아이알랩스 출범…IPO부터 주주행동주의 대응까지 자본시장 통합 자문", "2026-12-01", "https://www.venturesquare.net/1133131"),
    ("서플", "IPO부터 주주행동주의 대응까지… 자본시장 자문사 아이알랩스 출범", "2026-12-01", "https://supple.kr/news/cmx402fjucp4okwp8hw8ii20v"),
]

# 링크드인·네이버 블로그·스마트플레이스 등 공식 프로필이 생기면 주소를 여기에 넣습니다.
SAME_AS = []

ORGANIZATION = {
    "@type": ["Organization", "ProfessionalService"],
    "@id": ORG_ID,
    "name": "IR Labs",
    "legalName": "아이알랩스",
    "alternateName": ["아이알랩스", "IR Labs(아이알랩스)", "아이알랩스(IR Labs)", "IR랩스"],
    "url": SITE + "/",
    "logo": SITE + "/apple-touch-icon.png",
    "image": SITE + "/media/ir-labs-film-poster.jpg",
    "email": "Dongsu.shin@irlabs.co.kr",
    "description": "아이알랩스(IR Labs)는 상장사와 상장 준비 기업을 위한 IR·PR 전문 자문사입니다. 상장사 IR, Financial PR, IPO IR·PR을 통합 자문하며, 주주 대응과 경영 정당성 확보까지 함께 다룹니다.",
    "slogan": "Your Value, Fully Recognized.",
    "taxID": "378-24-02251",
    "foundingDate": "2026",
    "founder": {"@id": SITE + "/#ceo"},
    "employee": {"@id": SITE + "/#ceo"},
    "address": {"@type": "PostalAddress", "streetAddress": "진황도로 90 9층 918호", "addressLocality": "강동구",
                "addressRegion": "서울특별시", "addressCountry": "KR"},
    "areaServed": {"@type": "Country", "name": "대한민국"},
    "knowsAbout": ["IR(Investor Relations)", "IR 자문", "IR 대행", "Financial PR", "IPO IR", "공모 IR", "주주 관리(SR)",
                   "주주행동주의 대응", "경영권 분쟁 대응", "기업가치 제고(밸류업)", "자금 조달", "Peer 밸류에이션"],
    "hasOfferCatalog": {"@type": "OfferCatalog", "name": "IR Labs(아이알랩스) 프로그램", "itemListElement": [
        {"@type": "Offer", "itemOffered": {"@id": SITE + "/programs/listed-company-ir/#service"}},
        {"@type": "Offer", "itemOffered": {"@id": SITE + "/programs/financial-pr/#service"}},
        {"@type": "Offer", "itemOffered": {"@id": SITE + "/programs/ipo-ir-pr/#service"}},
    ]},
    "subjectOf": [{"@type": "NewsArticle", "headline": t, "datePublished": d, "url": u,
                   "publisher": {"@type": "Organization", "name": m}} for m, t, d, u in PRESS],
}
if SAME_AS:
    ORGANIZATION["sameAs"] = SAME_AS

CEO = {"@type": "Person", "@id": SITE + "/#ceo", "name": "신동수", "alternateName": "Dongsu Shin",
       "jobTitle": "대표", "worksFor": {"@id": ORG_ID}}
WEBSITE = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "IR Labs 아이알랩스",
           "alternateName": ["아이알랩스", "IR Labs"], "inLanguage": "ko-KR", "publisher": {"@id": ORG_ID}}


def read_page(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"<!--META\n(.*?)\n-->\n", text, re.S)
    meta = json.loads(m.group(1))
    meta["body"] = text[m.end():]
    return meta


def faq_items(body):
    """본문의 <details class="faq-item">에서 질문·답을 읽어 FAQPage 데이터를 만듭니다."""
    items = []
    for q, a in re.findall(r'<details class="faq-item">\s*<summary>(.*?)</summary>\s*<div class="faq-a">(.*?)</div>', body, re.S):
        a_text = re.sub(r"<[^>]+>", "", a)
        a_text = re.sub(r"\s+", " ", a_text).strip()
        items.append({"@type": "Question", "name": q.strip(),
                      "acceptedAnswer": {"@type": "Answer", "text": a_text}})
    return items


def page_graph(meta):
    url = SITE + meta["path"]
    graph = []
    if meta["path"] in ("/", "/about/"):
        graph += [ORGANIZATION, CEO, WEBSITE]
    crumbs = [{"@type": "ListItem", "position": 1, "name": "IR Labs 아이알랩스", "item": SITE + "/"}]
    for i, (name, href) in enumerate(meta.get("crumbs", []), start=2):
        crumbs.append({"@type": "ListItem", "position": i, "name": name, "item": SITE + href})
    page = {"@type": meta.get("pageType", "WebPage"), "@id": url + "#webpage", "url": url, "name": meta["title"],
            "description": meta["description"], "inLanguage": "ko-KR", "isPartOf": {"@id": SITE + "/#website"},
            "about": {"@id": ORG_ID}}
    if meta.get("crumbs"):
        page["breadcrumb"] = {"@id": url + "#breadcrumb"}
        graph.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb", "itemListElement": crumbs})
    graph.append(page)
    if meta.get("service"):
        s = meta["service"]
        graph.append({"@type": "Service", "@id": url + "#service", "name": s["name"], "serviceType": s["type"],
                      "description": meta["description"], "provider": {"@id": ORG_ID}, "url": url,
                      "areaServed": {"@type": "Country", "name": "대한민국"}})
    if meta.get("article"):
        a = meta["article"]
        graph.append({"@type": "Article", "@id": url + "#article", "headline": a["headline"],
                      "description": meta["description"], "datePublished": a["date"], "dateModified": a["date"],
                      "inLanguage": "ko-KR", "author": {"@id": ORG_ID}, "publisher": {"@id": ORG_ID},
                      "mainEntityOfPage": {"@id": url + "#webpage"},
                      "image": SITE + "/media/ir-labs-film-poster.jpg"})
    faqs = faq_items(meta["body"])
    if faqs:
        graph.append({"@type": "FAQPage", "@id": url + "#faq", "mainEntity": faqs})
    return {"@context": "https://schema.org", "@graph": graph}


def press_list():
    rows = []
    for media, title, d, url in PRESS:
        rows.append(f'            <li><span class="mono">{escape(media)}</span>'
                    f'<a class="title" href="{escape(url)}" target="_blank" rel="noopener">{escape(title)}</a>'
                    f'<span class="when">{d.replace("-", ".")}</span></li>')
    return "\n".join(rows)


def render(meta):
    path = meta["path"]
    url = SITE + path
    title = meta["title"]
    desc = meta["description"]
    active = meta.get("nav", "")
    nav = "\n".join(
        f'      <a href="{href}"{" class=\"is-active\" aria-current=\"page\"" if key == active else ""}>{label}</a>'
        for key, href, label in NAV)
    cta_cls = "nav-cta is-active" if active == "contact" else "nav-cta"
    footer_links = "\n".join(f'      <li><a href="{h}">{t}</a></li>' for h, t in FOOTER_LINKS)
    crumbs_html = ""
    if meta.get("crumbs"):
        parts = ['<a href="/">IR Labs</a>']
        for i, (name, href) in enumerate(meta["crumbs"]):
            if i == len(meta["crumbs"]) - 1:
                parts.append(f'<span aria-current="page">{name}</span>')
            else:
                parts.append(f'<a href="{href}">{name}</a>')
        crumbs_html = ('  <nav class="crumbs" aria-label="현재 위치"><div class="wrap">'
                       + '<span aria-hidden="true">/</span>'.join(parts) + '</div></nav>\n')
    body = meta["body"].replace("{{PRESS_LIST}}", press_list())
    verification = ""
    if path == "/":
        verification = ('<meta name="naver-site-verification" content="39b1f3c232d4b09973dff36d5b6d03c90f7e12e7">\n'
                        '<meta name="google-site-verification" content="Jb_MLtdAqEQ15y4n3WRz9wuMWlSAbPJcWoAAAgRfWUU">\n')
    ld = json.dumps(page_graph(meta), ensure_ascii=False, separators=(",", ":"))
    og_type = "article" if meta.get("article") else "website"
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="keywords" content="{escape(meta.get('keywords', 'IR Labs, 아이알랩스, IR 자문, IR 대행, IPO IR, Financial PR, 주주 대응'))}">
<meta name="robots" content="{'noindex, follow' if meta.get('noindex') else 'index, follow'}">
{verification}{'' if meta.get('noindex') else f'<link rel="canonical" href="{url}">'}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="IR Labs 아이알랩스">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/media/ir-labs-film-poster.jpg">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{ld}
</script>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Hahmlet:wght@500;600&family=Inter+Tight:wght@500;700&family=IBM+Plex+Mono:wght@500;600&family=IBM+Plex+Sans+KR:wght@400;500;600&display=swap">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#0E1B33">
<link rel="stylesheet" href="/style.css">
</head>
<body class="page-{meta['slug']}">
<header class="site-header">
  <div class="wrap">
    <a href="/" class="logo" aria-label="IR Labs 아이알랩스 홈">{LOGO_SVG}<span>IR Labs</span></a>
    <nav class="nav" aria-label="주요 메뉴">
{nav}
      <a href="/contact/" class="{cta_cls}">Contact</a>
    </nav>
  </div>
</header>
{crumbs_html}
<main id="top">
{body.rstrip()}
</main>

<footer class="site-footer">
  <div class="wrap">
    <div>
      <p class="logo">{LOGO_SVG}<span>IR Labs</span></p>
      <p class="footer-tag">아이알랩스(IR Labs) · Your Value, Fully Recognized.</p>
    </div>
    <div class="footer-cols">
      <ul class="footer-links">
{footer_links}
      </ul>
      <ul class="biz">
        <li>상호 아이알랩스(IR Labs)</li>
        <li>대표 신동수</li>
        <li>사업자등록번호 378-24-02251</li>
        <li>서울 강동구 진황도로 90, 9층 918호</li>
        <li>Dongsu.shin@irlabs.co.kr</li>
      </ul>
    </div>
    <p class="copy">© 2026 IR Labs(아이알랩스). All rights reserved.</p>
  </div>
</footer>
<script src="/site.js" defer></script>
</body>
</html>
"""


def main():
    pages = [read_page(p) for p in sorted(SRC.glob("*.html"))]
    urls = []
    for meta in pages:
        rel = meta["path"].strip("/")
        out = ROOT / (rel + "/index.html" if rel else "index.html")
        if meta.get("file"):
            out = ROOT / meta["file"]
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(meta), encoding="utf-8")
        if not meta.get("noindex"):
            urls.append((meta["path"], meta.get("priority", "0.7")))
        print("built", out.relative_to(ROOT))
    urls.sort(key=lambda u: (u[0] != "/", u[0]))
    entries = "\n".join(
        f"  <url>\n    <loc>{SITE}{p}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <priority>{pr}</priority>\n  </url>"
        for p, pr in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + entries + "\n</urlset>\n", encoding="utf-8")
    print("sitemap.xml:", len(urls), "URLs")


if __name__ == "__main__":
    main()
