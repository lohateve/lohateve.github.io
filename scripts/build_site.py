import html
import json
import os
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from content_loader import ContentError, load_articles, load_home, load_listings  # noqa: E402

# Number of listings currently for sale (set in main from the data files).
ACTIVE_COUNT = 0

ARROW_RIGHT_SVG = (
    '<svg class="icon-svg" viewBox="0 0 256 256" fill="none" stroke="currentColor" '
    'stroke-width="16" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="40" y1="128" x2="216" y2="128"/>'
    '<polyline points="144 56 216 128 144 200"/>'
    "</svg>"
)

ARROW_LEFT_SVG = (
    '<svg class="icon-svg" viewBox="0 0 256 256" fill="none" stroke="currentColor" '
    'stroke-width="16" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<line x1="216" y1="128" x2="40" y2="128"/>'
    '<polyline points="112 56 40 128 112 200"/>'
    "</svg>"
)

SEARCH_SVG = (
    '<svg class="icon-svg search-icon" viewBox="0 0 256 256" fill="none" stroke="currentColor" '
    'stroke-width="16" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<circle cx="116" cy="116" r="84"/>'
    '<line x1="175.4" y1="175.4" x2="224" y2="224"/>'
    "</svg>"
)

GOOGLE_FONTS_HEAD = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '  <link href="https://fonts.googleapis.com/css2?family=Geist+Mono:wght@400;500;600&'
    'family=Manrope:wght@400;500;600&family=Noto+Sans+TC:wght@400;500;600&display=swap" rel="stylesheet">'
)


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def render_head(
    *,
    title: str,
    description: str,
    canonical: str,
    og_image: str,
    prefix: str,
    robots: str = "index, follow",
    og_type: str = "website",
    extra_jsonld: str = "",
) -> str:
    return f"""<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}">
  <meta name="robots" content="{esc(robots)}">
  <meta name="theme-color" content="#131209">
  <link rel="canonical" href="{esc(canonical)}">
  <link rel="icon" href="{prefix}assets/icons/favicon.svg" type="image/svg+xml">
  <meta property="og:type" content="{esc(og_type)}">
  <meta property="og:locale" content="zh_TW">
  <meta property="og:site_name" content="天母的優格">
  <meta property="og:title" content="{esc(title)}">
  <meta property="og:description" content="{esc(description)}">
  <meta property="og:url" content="{esc(canonical)}">
  <meta property="og:image" content="{esc(og_image)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(title)}">
  <meta name="twitter:description" content="{esc(description)}">
  <meta name="twitter:image" content="{esc(og_image)}">
  {GOOGLE_FONTS_HEAD}
  <link rel="stylesheet" href="{prefix}assets/css/site.css">
{extra_jsonld}
</head>"""


def render_nav(active: str, prefix: str) -> str:
    def current(key: str) -> str:
        return ' aria-current="page"' if active == key else ""

    home_href = f"{prefix}" if prefix else "index.html"
    if prefix == "/":
        home_href = "/"

    cta_href = f"{prefix}contact/#consult-form" if active != "contact" else "#consult-form"
    if active == "home":
        cta_href = "#valuation"

    return f"""  <a class="skip-link button-sm" href="#main-content">跳至主要內容</a>

  <header class="nav-wrapper">
    <nav class="floating-nav" aria-label="主導覽列">
      <a class="brand-link" href="{home_href}">
        <img class="brand-mark" src="{prefix}assets/icons/favicon.svg" alt="天母的優格標誌" width="24" height="24">
        <span class="title-3">天母的優格</span>
      </a>
      <ul class="nav-links">
        <li><a class="nav-link title-4" href="{home_href}"{current("home")}>首頁</a></li>
        <li><a class="nav-link title-4" href="{prefix}about/"{current("about")}>關於</a></li>
        <li><a class="nav-link title-4" href="{prefix}for-sale/"{current("for-sale")}>待售物件</a></li>
        <li><a class="nav-link title-4" href="{prefix}articles/"{current("articles")}>市場筆記</a></li>
        <li><a class="nav-link title-4" href="{prefix}contact/"{current("contact")}>聯絡</a></li>
      </ul>
      <div class="nav-actions">
        <a class="btn btn-primary button-sm nav-desktop-cta" href="{cta_href}">預約評估</a>
        <button id="menu-toggle" class="menu-toggle" type="button" aria-expanded="false" aria-controls="mobile-menu" aria-label="開啟導覽選單">
          <span class="menu-toggle-lines" aria-hidden="true">
            <span class="menu-line menu-line-top"></span>
            <span class="menu-line menu-line-bottom"></span>
          </span>
        </button>
      </div>
    </nav>
  </header>

  <div id="mobile-menu" class="mobile-menu" aria-hidden="true">
    <ul class="mobile-menu-list">
      <li class="mobile-menu-item">
        <a class="mobile-menu-link title-2" href="{home_href}"{current("home")}>
          <span>首頁</span>
          <span class="caption-3 mono-num">01</span>
        </a>
      </li>
      <li class="mobile-menu-item">
        <a class="mobile-menu-link title-2" href="{prefix}about/"{current("about")}>
          <span>關於簡琛祐</span>
          <span class="caption-3 mono-num">02</span>
        </a>
      </li>
      <li class="mobile-menu-item">
        <a class="mobile-menu-link title-2" href="{prefix}for-sale/"{current("for-sale")}>
          <span>待售物件</span>
          <span class="caption-3 mono-num">03</span>
        </a>
      </li>
      <li class="mobile-menu-item">
        <a class="mobile-menu-link title-2" href="{prefix}articles/"{current("articles")}>
          <span>市場與稅務筆記</span>
          <span class="caption-3 mono-num">04</span>
        </a>
      </li>
      <li class="mobile-menu-item">
        <a class="mobile-menu-link title-2" href="{prefix}contact/"{current("contact")}>
          <span>聯絡據點</span>
          <span class="caption-3 mono-num">05</span>
        </a>
      </li>
    </ul>
    <div class="mobile-menu-footer">
      <a class="btn btn-primary button-md" href="{cta_href}">預約免費行情評估</a>
      <p class="caption-2 muted-text">簡琛祐 · 中信房屋天母忠誠加盟店 · 0916 601 973</p>
    </div>
  </div>"""


def render_footer(prefix: str) -> str:
    home_href = f"{prefix}" if prefix else "index.html"
    if prefix == "/":
        home_href = "/"

    return f"""  <footer class="site-footer">
    <div class="container">
      <div class="footer-grid">
        <div class="footer-col">
          <div class="brand-link">
            <img class="brand-mark" src="{prefix}assets/icons/favicon.svg" alt="天母的優格標誌" width="24" height="24">
            <span class="title-2">天母的優格</span>
          </div>
          <p class="body-6 muted-text">經紀業：圓璽不動產股份有限公司（中信房屋天母忠誠加盟店）</p>
          <p class="caption-2 muted-text">統一編號：62159905 · 地址：台北市士林區忠誠路二段 114 之 1 號</p>
          <p class="caption-2 muted-text">電話：(02) 2875 6777 · 傳真：(02) 2875 5577</p>
          <p class="caption-2 muted-text">經紀人：廖宜慈 (96)北縣字第001406號</p>
          <p class="caption-2 muted-text">營業員：簡琛祐 (113)登字第460109號</p>
          <p class="caption-5 subtle-text">※ 房屋登載資料依不動產說明書及最新謄本為準</p>
        </div>

        <div class="footer-col">
          <h3 class="title-4">網站導覽</h3>
          <ul class="footer-list">
            <li><a class="footer-link body-6" href="{home_href}">首頁</a></li>
            <li><a class="footer-link body-6" href="{prefix}about/">關於簡琛祐</a></li>
            <li><a class="footer-link body-6" href="{prefix}for-sale/">待售物件</a></li>
            <li><a class="footer-link body-6" href="{prefix}articles/">市場與稅務筆記</a></li>
            <li><a class="footer-link body-6" href="{prefix}contact/">聯絡與門市資訊</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h3 class="title-4">專屬諮詢管道</h3>
          <ul class="footer-list">
            <li><a class="footer-link body-6" href="https://line.me/ti/p/G1rRvflCQE" target="_blank" rel="noopener noreferrer">LINE 一對一聯繫</a></li>
            <li><a class="footer-link body-6 mono-num" href="tel:+886916601973">手機 0916 601 973</a></li>
            <li><a class="footer-link body-6" href="https://ig.me/m/TMD_yogurt" target="_blank" rel="noopener noreferrer">Instagram 私訊</a></li>
            <li><a class="footer-link body-6" href="https://www.instagram.com/TMD_yogurt/" target="_blank" rel="noopener noreferrer">追蹤 Instagram</a></li>
          </ul>
        </div>

        <div class="footer-col">
          <h3 class="title-4">屋主與買方表單</h3>
          <ul class="footer-list">
            <li><a class="footer-link body-6" href="{prefix}contact/#consult-form">線上預約諮詢</a></li>
            <li><a class="footer-link body-6" href="https://docs.google.com/forms/d/e/1FAIpQLSfgd1Gr5Ier1Zw3FLSIcCSLkbBQtFWSE0MMMrSNYqtbVR_wrg/viewform" target="_blank" rel="noopener noreferrer">我要賣屋（Google 表單）</a></li>
            <li><a class="footer-link body-6" href="https://docs.google.com/forms/d/e/1FAIpQLSfwgAmoFwXzCyb_sa5NgNKXgEsrNvfC2p3hT3B3Zudo0klbyQ/viewform" target="_blank" rel="noopener noreferrer">我要買屋（Google 表單）</a></li>
            <li><a class="footer-link body-6" href="{prefix}404.html">品牌 404 頁面預覽</a></li>
          </ul>
        </div>
      </div>

      <div class="footer-bottom">
        <p class="caption-2 muted-text">© 2026 天母的優格 簡琛祐 · 圓璽不動產股份有限公司</p>
        <div class="footer-legal-links">
          <button class="footer-link caption-2" type="button" data-legal="privacy">隱私權保護政策</button>
          <button class="footer-link caption-2" type="button" data-legal="terms">服務條款與不動產聲明</button>
        </div>
      </div>
    </div>
  </footer>

  <dialog id="legal-dialog" class="legal-dialog" aria-labelledby="legal-dialog-title">
    <div class="dialog-header">
      <h2 id="legal-dialog-title" class="heading-5">法律聲明</h2>
      <button id="legal-dialog-close" class="btn btn-secondary button-sm" type="button" aria-label="關閉視窗">關閉</button>
    </div>
    <div id="legal-dialog-body" class="dialog-body"></div>
  </dialog>

  <aside id="cookie-banner" class="cookie-banner" aria-label="隱私與偏好設定通知" hidden>
    <p class="body-6">
      本頁面僅在您的瀏覽器本機記憶頁面偏好與評估設定，不會主動追蹤或外洩您的聯絡身分。
    </p>
    <div class="result-actions">
      <button id="cookie-accept" class="btn btn-primary button-sm" type="button">了解並繼續</button>
      <button id="cookie-essential" class="btn btn-ghost button-sm" type="button">僅保留必要項目</button>
    </div>
  </aside>

  <script src="{prefix}assets/js/site.js"></script>
  <script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "189dc45e78c54d2ebfdc06c9483c843a"}}'></script>
</body>
</html>"""


def home_article_card(art: dict) -> str:
    hc = art.get("home_card") or {}
    saved = list(_NW_UNITS)
    set_nw_units(art)
    try:
        return f"""            <article class="article-card">
              <a href="articles/{art['slug']}/">
                <img class="article-img" src="{esc(art['card_img'])}" alt="{esc(hc.get('alt') or art['card_alt'])}" width="{int(hc.get('width') or 800)}" height="{int(hc.get('height') or 450)}" loading="lazy">
              </a>
              <div class="article-body">
                <p class="caption-4 gold-text mono-num">{esc(art['date_display'])} · {esc(art['read_time'])}</p>
                <h3 class="title-2"><a href="articles/{art['slug']}/">{esc_nw(art['title'])}</a></h3>
                <p class="body-6 muted-text">{esc_nw(art['summary'])}</p>
              </div>
            </article>"""
    finally:
        set_nw_units({"nowrap": saved})


HOME_GROUP_LABELS = {"tianmu": "天母精選", "flagship": "跨區豪宅"}


def home_listing_card(item: dict) -> str:
    h = item["home"]
    return f"""            <article class="listing-card" data-category="{esc(h['group'])}" data-search="{esc(h['search'])}">
              <a href="listings/{item['slug']}/">
                <img class="listing-img" src="{esc(item['hero_url'])}" alt="{esc(h['alt'])}" width="1600" height="1200" loading="lazy">
              </a>
              <div class="listing-body">
                <div class="listing-meta-row">
                  <span class="badge-tag caption-3">{esc(HOME_GROUP_LABELS.get(h['group'], h['group']))}</span>
                  <span class="caption-1 gold-text mono-num">{esc(item['price_display'])}</span>
                </div>
                <div class="section-header-text">
                  <p class="caption-2 muted-text">{esc(h['district'])}</p>
                  <h3 class="title-1"><a href="listings/{item['slug']}/">{esc(h['title'])}</a></h3>
                  <p class="body-6 muted-text">{esc(h['summary'])}</p>
                </div>
              </div>
            </article>"""


def _fill_gen(content: str, name: str, inner: str) -> str:
    pat = re.compile(r"(<!--gen:" + re.escape(name) + r"-->)(.*?)(<!--/gen:" + re.escape(name) + r"-->)", re.DOTALL)
    if not pat.search(content):
        raise SystemExit(f"index.html: marker gen:{name} not found")
    return pat.sub(lambda m: m.group(1) + inner + m.group(3), content, count=1)


def _home_value(home: dict, key: str) -> str:
    cur = home
    for part in key.split("."):
        if not isinstance(cur, dict) or part not in cur:
            raise SystemExit(f"data/home.json: missing {key}")
        cur = cur[part]
    return str(cur).strip()


def update_index_html(articles: list[dict], listings: list[dict], home: dict) -> None:
    index_path = BASE_DIR / "index.html"
    content = index_path.read_text(encoding="utf-8")
    replacements = [
        ("assets/css/landing.css", "assets/css/site.css"),
        ("assets/js/landing.js", "assets/js/site.js"),
        ("https://lohateve.github.io/about/", "about/"),
        ("https://lohateve.github.io/for-sale/", "for-sale/"),
        ("https://lohateve.github.io/articles/", "articles/"),
        ("https://lohateve.github.io/contact/", "contact/"),
        ("https://lohateve.github.io/listings/", "listings/"),
    ]
    for old, new in replacements:
        content = content.replace(old, new)

    # Home copy edited in data/home.json (between <!--cms:key--> ... <!--/cms--> markers)
    content = re.sub(
        r"<!--cms:([\w.]+)-->.*?<!--/cms-->",
        lambda m: f"<!--cms:{m.group(1)}-->{esc(_home_value(home, m.group(1)))}<!--/cms-->",
        content,
        flags=re.DOTALL,
    )
    proof = "\n".join(
        f"""          <div class="proof-pill">
            <span class="caption-3 mono-num proof-pill-label">{esc(p['label'])}</span>
            <span class="body-2 proof-pill-value">{esc(p['value'])}</span>
          </div>"""
        for p in home.get("proof", [])
    )
    content = _fill_gen(content, "proof", "\n" + proof + "\n")

    # Featured listings on home (物件 → 首頁精選)
    featured = sorted([x for x in listings if x["home"]["featured"]], key=lambda x: (x["home"]["order"], x["order"]))
    counts = {g: sum(1 for x in featured if x["home"]["group"] == g) for g in HOME_GROUP_LABELS}
    tabs = [f'              <button class="filter-tab button-sm" type="button" data-filter="all" aria-pressed="true">全部精選（{len(featured)}）</button>']
    for g, label in HOME_GROUP_LABELS.items():
        tabs.append(f'              <button class="filter-tab button-sm" type="button" data-filter="{g}" aria-pressed="false">{label}（{counts[g]}）</button>')
    content = _fill_gen(content, "listing-tabs", "\n" + "\n".join(tabs) + "\n")
    content = _fill_gen(content, "home-listings", "\n" + "\n\n".join(home_listing_card(x) for x in featured) + "\n")
    content = _fill_gen(content, "listing-count", str(len(listings)))

    # Article cards on home, newest first
    content = _fill_gen(content, "home-articles", "\n" + "\n\n".join(home_article_card(a) for a in articles) + "\n")
    index_path.write_text(content, encoding="utf-8")


def build_404() -> str:
    head = render_head(
        title="找不到頁面｜天母的優格 簡琛祐",
        description="您造訪的頁面可能已調整網址或完成成交，歡迎返回天母的優格首頁或查看目前在售精選住宅。",
        canonical="https://lohateve.github.io/404.html",
        og_image="https://lohateve.github.io/assets/images/listings/changhong-tianmu/og.jpg",
        prefix="/",
        robots="noindex",
    )
    nav = render_nav("none", "/")
    footer = render_footer("/")
    body = f"""{head}
<body>
{nav}

  <main id="main-content" class="error-page-main">
    <div class="container">
      <article class="error-card">
        <p class="eyebrow caption-3 mono-num">
          <span class="eyebrow-dot" aria-hidden="true"></span>
          <span>404 PAGE NOT FOUND</span>
        </p>
        <h1 class="heading-2">這個頁面可能已下架或調整網址</h1>
        <p class="body-3 muted-text">
          您造訪的物件或許已完成成交或移至新路徑。您可以返回首頁預約免費行情評估，或直接瀏覽目前在售之天母與台北精選住宅。
        </p>
        <div class="result-actions">
          <a class="btn btn-primary button-md" href="/">返回天母的優格首頁</a>
          <a class="btn btn-secondary button-md" href="/for-sale/">查看全部待售物件</a>
        </div>
      </article>
    </div>
  </main>

{footer}
"""
    return body


def build_about() -> str:
    prefix = "../"
    head = render_head(
        title="關於天母的優格｜簡琛祐 技術型不動產顧問",
        description="自 2010 年起深耕天母與北投，曾任室內設計公司合夥人與批踢踢房地產買賣板板主。把時間花在設計、工程、攝影、剪輯與自架網站技術，為屋主與買方呈現真實價值。",
        canonical="https://lohateve.github.io/about/",
        og_image="https://lohateve.github.io/assets/images/about/story.webp",
        prefix=prefix,
    )
    nav = render_nav("about", prefix)
    footer = render_footer(prefix)

    skills = [
        ("室內設計", "這是我的專長。看房子先看採光、格局與動線，還有怎麼改會更好住，協助屋主把空間潛力轉化為售價支撐。"),
        ("裝修工程流程", "從開工到完工每一步怎麼走我都熟。買了舊屋想整修，或老屋委售面對屋況疑問，我都能陪您把順序排對。"),
        ("空間現場攝影", "親自掌鏡把房子現場真實的尺度與光線拍出來，讓準買方在螢幕前就能先走進空間感受氛圍。"),
        ("節奏剪輯影片", "把看屋影片剪成看得完的長度，格局關係和動線優點一支短片講清楚，有效過濾無效帶看。"),
        ("誠實白話文案", "不用空泛華麗的話術堆砌，用白話直接講清楚房屋的好處與需要注意的地方，加速雙方互信。"),
        ("獨立網頁架設", "您現在瀏覽的整個網站架構，就是我自己寫碼設計與架設維護，讓每一間委託物件獲得專屬的獨立物件網頁。"),
    ]
    skill_cards = "\n".join(
        f"""          <article class="benefit-card" data-reveal>
            <span class="caption-3 gold-text mono-num">SKILL 0{i}</span>
            <h3 class="heading-6">{esc(title)}</h3>
            <p class="body-6 muted-text">{esc(desc)}</p>
          </article>"""
        for i, (title, desc) in enumerate(skills, 1)
    )

    return f"""{head}
<body>
{nav}

  <main id="main-content">
    <section class="page-hero">
      <div class="container page-hero-inner">
        <nav class="breadcrumb caption-2" aria-label="麵包屑導覽">
          <a href="{prefix}">首頁</a>
          <span aria-hidden="true">/</span>
          <span>關於天母的優格</span>
        </nav>
        <p class="eyebrow caption-3">
          <span class="eyebrow-dot" aria-hidden="true"></span>
          <span>ABOUT STORY CHIEN · 買賣租賃，我來搞定</span>
        </p>
        <h1 class="heading-1 hero-title">
          <span class="hero-line">我是技術型房仲</span>
          <span class="hero-line">不是話術型房仲</span>
        </h1>
        <p class="body-3 hero-subheadline">
          話講得再漂亮，房子也不會自己變好。我把時間花在把事情做好的技術上，讓屋主與買方都看得到具體成果。
        </p>
      </div>
    </section>

    <section class="section-elevated">
      <div class="container proof-stack">
        <article class="advisor-card" data-reveal>
          <img
            class="advisor-portrait"
            src="https://lohateve.github.io/assets/images/about/story.webp"
            alt="天母不動產顧問 簡琛祐（天母的優格）肖像"
            width="1400"
            height="2100"
          >
          <div class="advisor-body">
            <div class="section-header-text">
              <span class="caption-3 gold-text">我的背景 · REAL EXPERIENCE</span>
              <h2 class="heading-3">簡琛祐（天母的優格）</h2>
              <p class="body-3 muted-text">
                2010 年開始從事房仲，以前是室內設計公司的合夥人，也曾任批踢踢（PTT）房地產買賣板板主。現在任職於圓璽不動產股份有限公司（中信房屋天母忠誠加盟店），專注服務天母與北投的買、賣、租賃委託。
              </p>
            </div>

            <div class="skills-grid">
              <div class="skill-chip">
                <span class="caption-3 gold-text mono-num">2010 年起</span>
                <span class="title-3">逾十六年房地產實務資歷</span>
              </div>
              <div class="skill-chip">
                <span class="caption-3 gold-text mono-num">DESIGN</span>
                <span class="title-3">前室內設計公司合夥人</span>
              </div>
              <div class="skill-chip">
                <span class="caption-3 gold-text mono-num">COMMUNITY</span>
                <span class="title-3">曾任批踢踢房地產買賣板板主</span>
              </div>
              <div class="skill-chip">
                <span class="caption-3 gold-text mono-num">AREA</span>
                <span class="title-3">深耕天母、北投與跨區高質宅</span>
              </div>
            </div>

            <div class="result-actions">
              <a class="btn btn-primary button-md" href="{prefix}contact/#consult-form">
                <span>預約一對一諮詢</span>
                {ARROW_RIGHT_SVG}
              </a>
              <a class="btn btn-secondary button-md" href="https://www.instagram.com/TMD_yogurt/" target="_blank" rel="noopener noreferrer">追蹤 Instagram</a>
            </div>
          </div>
        </article>

        <figure class="craft-banner" data-reveal>
          <img
            class="craft-banner-img"
            src="{prefix}assets/images/methodology-craft.jpg"
            alt="建築平面藍圖、黃銅比例尺、石材實木色板與全片幅相機工作桌"
            width="1200"
            height="900"
            loading="lazy"
          >
          <figcaption class="craft-banner-copy">
            <span class="caption-3 gold-text">服務範圍與後盾</span>
            <h2 class="heading-4">從天母核心巷弄到雙北五大門市聯賣</h2>
            <p class="body-3 muted-text">
              核心服務區域為天母與北投，無論是想賣房、想買房或想租房，都能直接找我討論；所屬圓璽不動產同步串聯天母忠誠、天母蘭雅、仁愛敦南、信義 101 與林口 A9 據點，以及商仲、土開與資產管理部門。
            </p>
            <div class="result-actions">
              <a class="btn btn-secondary button-sm" href="{prefix}for-sale/">瀏覽全部 {ACTIVE_COUNT} 件待售案件</a>
              <a class="btn btn-ghost button-sm" href="{prefix}contact/">查看門市與聯繫資訊</a>
            </div>
          </figcaption>
        </figure>
      </div>
    </section>

    <section class="section-obsidian">
      <div class="container">
        <header class="section-header" data-reveal>
          <p class="eyebrow caption-3">
            <span class="eyebrow-dot" aria-hidden="true"></span>
            <span>MY SIX CORE CRAFTS</span>
          </p>
          <h2 class="heading-3">我的六項實作技術</h2>
          <p class="body-3 muted-text">
            每一項技術都是為了讓屋主的資產不被低估、讓買方在最短時間看懂房子真正的居住價值。
          </p>
        </header>

        <div class="benefits-grid">
{skill_cards}
        </div>
      </div>
    </section>

    <section class="section-elevated">
      <div class="container">
        <article class="article-callout" data-reveal>
          <span class="caption-3 gold-text">想聊聊嗎</span>
          <h2 class="heading-3">想賣房、想買房、想租房，都可以直接私訊我</h2>
          <p class="body-3 muted-text">
            不論是先盤點手邊天母房產的實價行情，還是正在尋找合適的天母或雙北好宅，歡迎隨時透過 LINE、電話、Instagram 私訊或預約單展開對話。
          </p>
          <div class="result-actions">
            <a class="btn btn-primary button-md" href="{prefix}contact/#consult-form">
              <span>前往預約評估或看屋</span>
              {ARROW_RIGHT_SVG}
            </a>
            <a class="btn btn-secondary button-md" href="https://line.me/ti/p/G1rRvflCQE" target="_blank" rel="noopener noreferrer">LINE 直接聯繫</a>
            <a class="btn btn-ghost button-md" href="tel:+886916601973">撥打 0916 601 973</a>
          </div>
        </article>
      </div>
    </section>
  </main>

{footer}
"""


def render_listing_card(item: dict, link_prefix: str) -> str:
    slug = item["slug"]
    search_blob = " ".join(
        [
            item["title"],
            item["area"],
            item["district_full"],
            item["layout"],
            item["building_class"],
            item["summary"],
        ]
    )
    img_url = item["hero_url"]
    parking_val = "1" if item["parking"] else "0"

    return f"""            <article
              class="listing-card"
              data-order="{item['order']}"
              data-area="{esc(item['area'])}"
              data-price="{item['price_wan']}"
              data-rooms="{item['rooms']}"
              data-parking="{parking_val}"
              data-type="{esc(item['building_class'])}"
              data-search="{esc(search_blob)}"
            >
              <a href="{link_prefix}{slug}/">
                <img class="listing-img" src="{esc(img_url)}" alt="{esc(item['hero_alt'])}" width="1600" height="1200" loading="lazy">
              </a>
              <div class="listing-body">
                <div class="listing-meta-row">
                  <span class="badge-tag caption-3">{esc(item['area'])}區 · {esc(item['building_class'])}</span>
                  <span class="caption-1 gold-text mono-num">{esc(item['price_display'])}</span>
                </div>
                <div class="section-header-text">
                  <p class="caption-2 muted-text">{esc(item['district_full'])}</p>
                  <h2 class="title-1"><a href="{link_prefix}{slug}/">{esc(item['title'])}</a></h2>
                  <p class="body-6 muted-text">{esc(item['summary'])}</p>
                </div>
              </div>
            </article>"""


def build_for_sale(listings: list[dict]) -> str:
    prefix = "../"
    head = render_head(
        title="待售物件｜天母的優格 簡琛祐",
        description=f"瀏覽天母、士林、北投與台北市精華區共 {ACTIVE_COUNT} 件待售案件，提供區域、總價、房數、車位與建物類型即時篩選。",
        canonical="https://lohateve.github.io/for-sale/",
        og_image="https://lohateve.github.io/assets/images/listings/changhong-tianmu/og.jpg",
        prefix=prefix,
    )
    nav = render_nav("for-sale", prefix)
    footer = render_footer(prefix)

    cards_html = "\n".join(render_listing_card(item, "../listings/") for item in listings)

    return f"""{head}
<body>
{nav}

  <main id="main-content">
    <section class="page-hero">
      <div class="container page-hero-inner">
        <nav class="breadcrumb caption-2" aria-label="麵包屑導覽">
          <a href="{prefix}">首頁</a>
          <span aria-hidden="true">/</span>
          <span>待售物件</span>
        </nav>
        <p class="eyebrow caption-3">
          <span class="eyebrow-dot" aria-hidden="true"></span>
          <span>FOR SALE PORTFOLIO · 中信房屋天母忠誠加盟店</span>
        </p>
        <h1 class="heading-1 hero-title">
          <span class="hero-line">嚴選天母與雙北在售住宅</span>
        </h1>
        <p class="body-3 hero-subheadline">
          全站 {len(listings)} 件待售案件皆附完整權狀坪數拆解與實價登錄查詢基礎。如需未公開上網之口袋名單，歡迎直接聯繫配對。
        </p>
      </div>
    </section>

    <section class="section-elevated">
      <div class="container portfolio-block">
        <div class="catalog-filter-card" data-reveal>
          <div class="filter-controls-grid">
            <div class="field-group">
              <label class="title-4" for="filter-area">區域</label>
              <select id="filter-area" class="field-select body-5">
                <option value="all">全部區域</option>
                <option value="士林">士林區（含天母）</option>
                <option value="北投">北投區（含北士科）</option>
                <option value="信義">信義區</option>
                <option value="松山">松山區</option>
                <option value="中山">中山區</option>
                <option value="內湖">內湖區</option>
              </select>
            </div>

            <div class="field-group">
              <label class="title-4" for="filter-price">總價帶</label>
              <select id="filter-price" class="field-select body-5">
                <option value="all">不限總價</option>
                <option value="under3000">3,000 萬以下</option>
                <option value="3000to5000">3,000 萬至 5,000 萬</option>
                <option value="5000to8000">5,000 萬至 8,000 萬</option>
                <option value="over8000">8,000 萬以上</option>
              </select>
            </div>

            <div class="field-group">
              <label class="title-4" for="filter-rooms">房數</label>
              <select id="filter-rooms" class="field-select body-5">
                <option value="all">不限房數</option>
                <option value="1">1 房</option>
                <option value="2">2 房</option>
                <option value="3">3 房</option>
                <option value="4+">4 房以上</option>
              </select>
            </div>

            <div class="field-group">
              <label class="title-4" for="filter-parking">車位</label>
              <select id="filter-parking" class="field-select body-5">
                <option value="all">不限車位</option>
                <option value="1">有車位</option>
                <option value="0">無車位</option>
              </select>
            </div>

            <div class="field-group">
              <label class="title-4" for="filter-type">建物類型</label>
              <select id="filter-type" class="field-select body-5">
                <option value="all">不限類型</option>
                <option value="社區大樓">社區大樓</option>
                <option value="華廈">華廈</option>
                <option value="公寓">公寓</option>
              </select>
            </div>

            <div class="field-group">
              <label class="title-4" for="filter-sort">排序方式</label>
              <select id="filter-sort" class="field-select body-5">
                <option value="default">精選預設排序</option>
                <option value="price-desc">總價由高至低</option>
                <option value="price-asc">總價由低至高</option>
              </select>
            </div>

            <div class="field-group" style="grid-column: span 2;">
              <label class="title-4" for="catalog-search">關鍵字搜尋</label>
              <div class="search-box">
                {SEARCH_SVG}
                <input id="catalog-search" class="search-input body-5" type="search" placeholder="輸入社區名、路名或特色，例：長虹天母">
              </div>
            </div>
          </div>

          <div class="catalog-status-bar">
            <p id="catalog-count" class="caption-1 gold-text mono-num">目前顯示 {len(listings)} 件（共 {len(listings)} 件在售物件）</p>
            <button id="catalog-reset-btn" class="btn btn-ghost button-sm" type="button">清除篩選條件</button>
          </div>
        </div>

        <div id="catalog-grid" class="listings-grid">
{cards_html}
        </div>

        <div id="catalog-empty" class="empty-state" hidden>
          <h2 class="heading-5">沒有符合目前篩選條件的公開物件</h2>
          <p class="body-3 muted-text">
            部分高資產屋主委託採不公開上架模式。您可以清除條件瀏覽全部待售案件，或直接填寫理想條件由顧問協助一對一配對。
          </p>
          <div class="result-actions">
            <button id="catalog-empty-reset-btn" class="btn btn-secondary button-sm" type="button">重設全部篩選</button>
            <a class="btn btn-primary button-sm" href="{prefix}contact/#consult-form">詢問未公開待售名單</a>
          </div>
        </div>
      </div>
    </section>
  </main>

{footer}
"""


def build_listing_detail(item: dict, all_listings: list[dict]) -> str:
    prefix = "../../"
    slug = item["slug"]
    hero_img_url = item["hero_url"]
    og_img_url = item["og_url"]
    canonical = f"https://lohateve.github.io/listings/{slug}/"

    jsonld = f"""  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "RealEstateListing",
    "name": "{esc(item['title'])}",
    "description": "{esc(item['district_full'])} {esc(item['summary'])} 開價 {esc(item['price_display'])}",
    "url": "{canonical}",
    "image": "{hero_img_url}",
    "offers": {{
      "@type": "Offer",
      "price": "{item['price_wan'] * 10000}",
      "priceCurrency": "TWD"
    }}
  }}
  </script>"""

    head = render_head(
        title=f"{item['title']}｜天母的優格",
        description=f"{item['district_full']} {item['title']}，{item['summary']}，開價 {item['price_display']}。",
        canonical=canonical,
        og_image=og_img_url,
        prefix=prefix,
        extra_jsonld=jsonld,
    )
    nav = render_nav("for-sale", prefix)
    footer = render_footer(prefix)

    badges_html = "\n".join(
        f'          <span class="badge-tag caption-1">{esc(b)}</span>' for b in item["badges"]
    )

    specs_html = "\n".join(
        f"""              <div class="spec-item">
                <span class="caption-3 gold-text">{esc(k)}</span>
                <span class="body-2">{esc(v)}</span>
              </div>"""
        for k, v in item["specs"]
    )

    highlights_section = ""
    if item["highlights"]:
        cards = []
        for hl in item["highlights"]:
            hl_img = hl["photo_url"]
            cards.append(
                f"""              <article class="highlight-card">
                <img class="highlight-thumb" src="{esc(hl_img)}" alt="{esc(hl['alt'])}" width="1600" height="1200" loading="lazy">
                <div class="section-header-text">
                  <span class="caption-3 gold-text mono-num">HIGHLIGHT {esc(hl['num'])}</span>
                  <h3 class="heading-6">{esc(hl['title'])}</h3>
                  <p class="body-3 muted-text">{esc(hl['desc'])}</p>
                </div>
              </article>"""
            )
        highlights_section = f"""
            <div class="portfolio-block" data-reveal>
              <h2 class="heading-4">屋況與空間重點</h2>
              {"".join(cards)}
            </div>"""

    ai_note_html = ""
    if item["ai_note"]:
        ai_note_html = f'<p class="caption-2 gold-text">{esc(item["ai_note"])}</p>'

    # Photo gallery
    gallery_items = []
    for i, (purl, cap) in enumerate(item["photo_list"], 1):
        gallery_items.append(
            f"""              <button class="gallery-btn" type="button" data-lightbox-src="{esc(purl)}" data-lightbox-caption="{esc(cap)}">
                <img class="gallery-thumb" src="{esc(purl)}" alt="{esc(cap)}" width="1600" height="1200" loading="lazy">
                <span class="caption-4 muted-text mono-num">PHOTO {i:02d}</span>
              </button>"""
        )
    gallery_html = "\n".join(gallery_items)

    # Floorplan section
    floorplan_section = ""
    if item["floorplan_url"]:
        plan_url = item["floorplan_url"]
        floorplan_section = f"""
            <div class="portfolio-block">
              <h2 class="heading-4">格局配置圖</h2>
              <div class="plan-frame">
                <button class="gallery-btn" type="button" data-lightbox-src="{esc(plan_url)}" data-lightbox-caption="格局圖，僅供參考，實際以房屋現場為準">
                  <img class="plan-img" src="{esc(plan_url)}" alt="格局圖，僅供參考，實際以房屋現場為準" width="1400" height="1000" loading="lazy">
                </button>
                <p class="caption-2 muted-text">※ 格局圖僅供動線與配置參考，點擊可放大檢視，實際尺寸與現況以房屋現場及最新謄本為準。</p>
              </div>
            </div>"""

    # Video section
    video_section = ""
    if item["video_embed"]:
        video_section = f"""
            <div class="portfolio-block" data-reveal>
              <div class="section-header section-header--row">
                <h2 class="heading-4">動態看屋影片</h2>
                <a class="btn btn-secondary button-sm" href="{esc(item['video_url'])}" target="_blank" rel="noopener noreferrer">於 Instagram 開啟原片</a>
              </div>
              <div class="video-frame">
                <iframe class="video-iframe" src="{esc(item['video_embed'])}" title="{esc(item['title'])} 動態看屋影片" loading="lazy" allowfullscreen></iframe>
              </div>
            </div>"""

    # Registry section
    reg = item["registry"]
    reg_img_html = ""
    if reg["image_url"]:
        reg_img_url = reg["image_url"]
        reg_img_html = f"""
                <button class="gallery-btn" type="button" data-lightbox-src="{esc(reg_img_url)}" data-lightbox-caption="{esc(reg['image_alt'])}">
                  <img class="plan-img" src="{esc(reg_img_url)}" alt="{esc(reg['image_alt'])}" loading="lazy">
                </button>"""

    # Related listings (pick 3 others preferring same area, then others)
    same_area = [x for x in all_listings if x["slug"] != slug and x["area"] == item["area"]]
    other_area = [x for x in all_listings if x["slug"] != slug and x["area"] != item["area"]]
    related = (same_area + other_area)[:3]
    related_html = "\n".join(render_listing_card(x, "../") for x in related)

    return f"""{head}
<body>
{nav}

  <main id="main-content">
    <section class="page-hero">
      <div class="container page-hero-inner">
        <nav class="breadcrumb caption-2" aria-label="麵包屑導覽">
          <a href="{prefix}">首頁</a>
          <span aria-hidden="true">/</span>
          <a href="{prefix}for-sale/">待售物件</a>
          <span aria-hidden="true">/</span>
          <span>{esc(item['title'])}</span>
        </nav>

        <div class="section-header section-header--row" style="margin-bottom: var(--space-0);">
          <div class="section-header-text">
            <p class="eyebrow caption-3">
              <span class="eyebrow-dot" aria-hidden="true"></span>
              <span>{esc(item['district_full'])}</span>
            </p>
            <h1 class="heading-1 hero-title">
              <span class="hero-line">{esc(item['title'])}</span>
            </h1>
          </div>
          <div class="proof-pill">
            <span class="caption-3 gold-text">開價</span>
            <span class="heading-3 mono-num">{esc(item['price_display'])}</span>
          </div>
        </div>

        <div class="listing-chip-row">
{badges_html}
        </div>
        {ai_note_html}

        <figure class="hero-visual-frame">
          <img class="hero-visual-img" src="{esc(hero_img_url)}" alt="{esc(item['hero_alt'])}" width="1600" height="1200" fetchpriority="high">
          <figcaption class="hero-visual-bar">
            <span class="caption-1">{esc(item['hero_alt'])}</span>
            <span class="caption-2 muted-text">{esc(item['statement'])}</span>
          </figcaption>
        </figure>
      </div>
    </section>

    <section class="section-elevated">
      <div class="container listing-detail-grid">
        <div class="listing-main-col">
          <div class="portfolio-block">
            <h2 class="heading-4">格局與權狀坪數明細</h2>
            <div class="spec-grid">
{specs_html}
            </div>
          </div>
{highlights_section}
          <div class="portfolio-block">
            <div class="section-header section-header--row" style="margin-bottom: var(--space-0);">
              <h2 class="heading-4">實景攝影相簿（共 {item['photo_count']} 張）</h2>
              <span class="caption-2 muted-text">點擊任一相片可放大瀏覽</span>
            </div>
            <div class="gallery-grid">
{gallery_html}
            </div>
          </div>
{floorplan_section}
{video_section}
          <div class="portfolio-block" data-reveal>
            <h2 class="heading-4">實價登錄查詢基礎</h2>
            <article class="article-callout">
              <p class="body-3">資料來源：{esc(reg['source'])}</p>
              <p class="body-3">查詢日期：<span class="mono-num">{esc(reg['date'])}</span></p>
              <p class="body-3">查詢範圍：{esc(reg['scope'])}</p>
{reg_img_html}
            </article>
          </div>
        </div>

        <aside class="listing-sticky-aside" aria-label="顧問約看與諮詢">
          <article class="form-card">
            <span class="caption-3 gold-text">專屬看屋預約 · 簡琛祐</span>
            <h2 class="heading-5">索取完整不動產說明書與實價分析</h2>
            <p class="body-6 muted-text">
              安排一對一實屋鑑賞前，可先透過 LINE 或電話索取最新謄本重點、同社區實價明細與格局改裝可行性評估。
            </p>
            <div class="direct-channels">
              <a class="btn btn-primary button-md" href="https://line.me/ti/p/G1rRvflCQE" target="_blank" rel="noopener noreferrer">
                <span>LINE 預約看屋諮詢</span>
                {ARROW_RIGHT_SVG}
              </a>
              <a class="btn btn-secondary button-md mono-num" href="tel:+886916601973">撥打 0916 601 973</a>
              <a class="btn btn-ghost button-sm" href="https://ig.me/m/TMD_yogurt" target="_blank" rel="noopener noreferrer">Instagram 私訊詢問</a>
              <a class="btn btn-ghost button-sm" href="{prefix}contact/#consult-form">填寫線上看屋預約單</a>
            </div>
            <p class="caption-5 subtle-text">
              圓璽不動產股份有限公司（中信房屋天母忠誠加盟店）· 營業員簡琛祐 (113)登字第460109號
            </p>
          </article>

          <article class="guarantee-card">
            <span class="caption-3 gold-text">開價摘要</span>
            <p class="heading-4 mono-num">{esc(item['price_display'])}</p>
            <p class="body-6 muted-text">{esc(item['summary'])}</p>
          </article>
        </aside>
      </div>
    </section>

    <section class="section-obsidian">
      <div class="container portfolio-block">
        <div class="section-header section-header--row" data-reveal>
          <div class="section-header-text">
            <span class="caption-3 gold-text">MORE PROPERTIES</span>
            <h2 class="heading-3">其他精選委售物件</h2>
          </div>
          <a class="btn btn-secondary button-sm" href="{prefix}for-sale/">
            <span>返回全部 {len(all_listings)} 件在售物件</span>
            {ARROW_RIGHT_SVG}
          </a>
        </div>
        <div class="listings-grid">
{related_html}
        </div>
      </div>
    </section>
  </main>

  <!-- Interactive Gallery Lightbox -->
  <dialog id="lightbox-dialog" class="lightbox-dialog" aria-label="相片放大檢視">
    <div class="lightbox-stage">
      <div class="lightbox-top">
        <span id="lightbox-counter" class="caption-1 gold-text mono-num">01 / 01</span>
        <button id="lightbox-close" class="btn btn-secondary button-sm" type="button">關閉</button>
      </div>
      <img id="lightbox-img" class="lightbox-img" src="{esc(hero_img_url)}" alt="{esc(item['hero_alt'])}">
      <div class="lightbox-bottom">
        <p id="lightbox-caption" class="body-6 muted-text">{esc(item['hero_alt'])}</p>
        <div class="result-actions">
          <button id="lightbox-prev" class="btn btn-secondary button-sm" type="button">
            {ARROW_LEFT_SVG}
            <span>上一張</span>
          </button>
          <button id="lightbox-next" class="btn btn-secondary button-sm" type="button">
            <span>下一張</span>
            {ARROW_RIGHT_SVG}
          </button>
        </div>
      </div>
    </div>
  </dialog>

{footer}
"""



_NW_UNITS: list[str] = []


def set_nw_units(art: dict) -> None:
    global _NW_UNITS
    _NW_UNITS = sorted({u for u in (art.get("nowrap") or []) if u}, key=len, reverse=True)


def esc_nw(text: str) -> str:
    """Escape text and wrap listed phrases in <span class="nw">. Characters unchanged."""
    out = esc(text)
    if not _NW_UNITS:
        return out
    marks = []
    for u in _NW_UNITS:
        eu = esc(u)
        start = 0
        while True:
            i = out.find(eu, start)
            if i < 0:
                break
            marks.append((i, i + len(eu)))
            start = i + len(eu)
    marks.sort(key=lambda m: (m[0], -(m[1] - m[0])))
    picked = []
    for a, b in marks:
        if any(a < pb and b > pa for pa, pb in picked):
            continue
        picked.append((a, b))
    picked.sort()
    res, pos = [], 0
    for a, b in picked:
        res.append(out[pos:a])
        res.append(f'<span class="nw">{out[a:b]}</span>')
        pos = b
    res.append(out[pos:])
    return "".join(res)

def render_article_card(art: dict, link_prefix: str) -> str:
    _saved_units = list(_NW_UNITS)
    set_nw_units(art)
    try:
        return _render_article_card(art, link_prefix)
    finally:
        set_nw_units({"nowrap": _saved_units})


def _render_article_card(art: dict, link_prefix: str) -> str:
    slug = art["slug"]
    search_blob = " ".join([art["title"], art["category_label"], art["summary"]])
    return f"""            <article class="article-card" data-category="{esc(art['category'])}" data-search="{esc(search_blob)}">
              <a href="{link_prefix}{slug}/">
                <img class="article-img" src="{esc(art['card_img'])}" alt="{esc(art['card_alt'])}" width="800" height="450" loading="lazy">
              </a>
              <div class="article-body">
                <div class="listing-meta-row">
                  <span class="badge-tag caption-3">{esc(art['category_label'])}</span>
                  <span class="caption-4 gold-text mono-num">{esc(art['date_display'])}</span>
                </div>
                <h2 class="title-2"><a href="{link_prefix}{slug}/">{esc_nw(art['title'])}</a></h2>
                <p class="body-6 muted-text">{esc_nw(art['summary'])}</p>
                <p class="caption-4 subtle-text">{esc(art['read_time'])}</p>
              </div>
            </article>"""


def build_articles_index(articles: list[dict]) -> str:
    prefix = "../"
    head = render_head(
        title="市場與稅務筆記｜天母的優格 簡琛祐",
        description="彙整天母、士林與北投建物買賣移轉數據、輝達北士科總部進度與 116 年遺產贈與稅免稅額整理，協助高資產屋主掌握市場與傳承節奏。",
        canonical="https://lohateve.github.io/articles/",
        og_image="https://lohateve.github.io/assets/images/articles/estate-gift-tax-2027/og.jpg",
        prefix=prefix,
    )
    nav = render_nav("articles", prefix)
    footer = render_footer(prefix)
    cards_html = "\n".join(render_article_card(art, "") for art in articles)
    tabs = [("all", "全部筆記")]
    for a in articles:
        if (a["category"], a["category_label"]) not in tabs:
            tabs.append((a["category"], a["category_label"]))
    tab_lines = []
    for key, label in tabs:
        n = len(articles) if key == "all" else sum(1 for a in articles if a["category"] == key)
        pressed = "true" if key == "all" else "false"
        tab_lines.append(
            f'            <button class="filter-tab button-sm" type="button" data-article-filter="{esc(key)}" aria-pressed="{pressed}">{esc(label)}（{n}）</button>'
        )
    filter_tabs = "\n".join(tab_lines)

    return f"""{head}
<body>
{nav}

  <main id="main-content">
    <section class="page-hero">
      <div class="container page-hero-inner">
        <nav class="breadcrumb caption-2" aria-label="麵包屑導覽">
          <a href="{prefix}">首頁</a>
          <span aria-hidden="true">/</span>
          <span>市場與稅務筆記</span>
        </nav>
        <p class="eyebrow caption-3">
          <span class="eyebrow-dot" aria-hidden="true"></span>
          <span>RESEARCH & TAX NOTES · 簡琛祐撰寫</span>
        </p>
        <h1 class="heading-1 hero-title">
          <span class="hero-line">給天母屋主的數據與稅務筆記</span>
        </h1>
        <p class="body-3 hero-subheadline">
          不追逐聳動標題，只整理經查證的地政過戶移轉量、北士科重大開發與財政部最新稅制公告，協助屋主做出冷靜且具依據的資產判斷。
        </p>
      </div>
    </section>

    <section class="section-elevated">
      <div class="container portfolio-block">
        <div class="portfolio-toolbar" data-reveal>
          <div class="filter-tabs" role="group" aria-label="文章主題分類">
{filter_tabs}
          </div>
          <div class="search-box">
            {SEARCH_SVG}
            <label class="sr-only" for="article-search">搜尋文章關鍵字</label>
            <input id="article-search" class="search-input body-6" type="search" placeholder="搜尋關鍵字，例：遺產稅、北士科">
          </div>
        </div>

        <div id="articles-grid" class="articles-grid">
{cards_html}
        </div>

        <div id="articles-empty" class="empty-state" hidden>
          <h2 class="heading-5">目前沒有符合此關鍵字的筆記文章</h2>
          <p class="body-3 muted-text">您可以清除搜尋條件瀏覽全部筆記，或直接聯繫簡琛祐針對您的稅務與售屋時程進行一對一試算。</p>
          <div class="result-actions">
            <button id="articles-reset-btn" class="btn btn-secondary button-sm" type="button">顯示全部文章</button>
            <a class="btn btn-primary button-sm" href="{prefix}contact/#consult-form">預約一對一諮詢</a>
          </div>
        </div>
      </div>
    </section>
  </main>

{footer}
"""


def render_table(tbl: dict) -> str:
    ths = "".join(f'<th class="caption-1">{esc(h)}</th>' for h in tbl["headers"])
    trs = []
    for row in tbl["rows"]:
        tds = "".join(f'<td class="body-6">{esc_nw(cell)}</td>' for cell in row)
        trs.append(f"                  <tr>{tds}</tr>")
    rows_html = "\n".join(trs)
    cap = ""
    if tbl.get("caption"):
        cap = f'\n              <caption class="caption-2 muted-text" style="text-align:left; padding: var(--space-75) var(--space-100);">{esc(tbl["caption"])}</caption>'
    return f"""            <div class="data-table-wrap">
              <table class="data-table{' wrap-first' if tbl.get('wrap_first') else ''}">{cap}
                <thead>
                  <tr>{ths}</tr>
                </thead>
                <tbody>
{rows_html}
                </tbody>
              </table>
            </div>"""


def render_figure(fig: dict, lazy: bool = True) -> str:
    load = ' loading="lazy"' if lazy else ""
    dims = ""
    if fig.get("width") and fig.get("height"):
        dims = f' width="{int(fig["width"])}" height="{int(fig["height"])}"'
    cap = ""
    if fig.get("caption"):
        cap = f'\n              <figcaption class="article-figure-cap caption-2">{esc(fig["caption"])}</figcaption>'
    return f"""            <figure class="article-figure">
              <img class="article-figure-img" src="{esc(fig.get("local_src") or fig["src"])}" alt="{esc(fig['alt'])}"{dims}{load}>{cap}
            </figure>"""


def render_block(blk: dict) -> str:
    if blk["type"] == "table":
        return render_table(blk)
    if blk["type"] == "figure":
        return render_figure(blk, lazy=blk.get("lazy", True))
    if blk["type"] == "p":
        cls = blk.get("class", "body-3 muted-text")
        if blk.get("href"):
            return (
                f'            <p class="{cls}"><a class="article-inline-link" href="{esc(blk["href"])}"'
                f' target="_blank" rel="noopener noreferrer">{esc_nw(blk["text"])}</a></p>'
            )
        if blk.get("links"):
            text = blk["text"]
            spans = []
            for lk in blk["links"]:
                i = text.find(lk["text"])
                if i < 0:
                    raise ValueError(f"link text not found: {lk['text']}")
                spans.append((i, i + len(lk["text"]), lk["href"]))
            spans.sort()
            out, pos = [], 0
            for a, b, href in spans:
                out.append(esc_nw(text[pos:a]))
                out.append(f'<a class="article-inline-link" href="{esc(href)}">{esc_nw(text[a:b])}</a>')
                pos = b
            out.append(esc_nw(text[pos:]))
            return f'            <p class="{cls}">{"".join(out)}</p>'
        return f'            <p class="{cls}">{esc_nw(blk["text"])}</p>'
    raise ValueError(f"unknown block type {blk['type']}")


def title_with_breaks(art: dict) -> str:
    """Title with optional <wbr> break points ("before|after") so a long unbroken run can wrap on phones."""
    out = esc_nw(art["title"])
    for spec in art.get("title_wbr") or []:
        a, b = spec.split("|")
        needle = esc(a) + esc(b)
        if out.count(needle) != 1:
            raise ValueError(f"title_wbr point not found once: {spec}")
        out = out.replace(needle, esc(a) + "<wbr>" + esc(b))
    return out


def build_article_detail(art: dict, all_articles: list[dict]) -> str:
    prefix = "../../"
    slug = art["slug"]
    canonical = f"https://lohateve.github.io/articles/{slug}/"

    jsonld = f"""  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "Article",
    "headline": "{esc(art['title'])}",
    "description": "{esc(art['meta_description'])}",
    "datePublished": "{esc(art['date_iso'])}",
    "image": "{esc(art['og_img'])}",
    "author": {{
      "@type": "Person",
      "name": "簡琛祐"
    }},
    "publisher": {{
      "@type": "Organization",
      "name": "天母的優格｜圓璽不動產股份有限公司"
    }},
    "mainEntityOfPage": "{canonical}"
  }}
  </script>"""

    head = render_head(
        title=f"{art['title']}｜天母的優格",
        description=art["meta_description"],
        canonical=canonical,
        og_image=art["og_img"],
        prefix=prefix,
        og_type="article",
        extra_jsonld=jsonld,
    )
    nav = render_nav("articles", prefix)
    footer = render_footer(prefix)
    set_nw_units(art)

    callout_paras = "\n".join(f'            <p class="body-2">{esc(p)}</p>' for p in art["callout"])

    if art.get("callout_label", "核心重點摘要"):
        callout_open = (
            '          <div class="article-callout">\n'
            f'            <span class="caption-3 gold-text">{esc(art.get("callout_label", "核心重點摘要"))}</span>\n'
        )
    else:
        callout_open = '          <div class="article-callout">\n'
    if not art["callout"] and not art["kpis"]:
        callout_open = None

    lead_html = ""
    if art.get("lead_figure"):
        lead_html = (
            '        <div class="article-lead-figure">\n'
            + render_figure(art["lead_figure"], lazy=False).replace("            <", "          <")
            + "\n        </div>\n"
        )

    kpis_html = ""
    if art["kpis"]:
        kpi_cards = "\n".join(
            f"""              <div class="stat-kpi-card">
                <span class="caption-3 gold-text">{esc(k['label'])}</span>
                <span class="heading-3 mono-num">{esc(k['value'])}</span>
                <span class="caption-2 muted-text">{esc(k['detail'])}</span>
              </div>"""
            for k in art["kpis"]
        )
        kpis_html = f"""
            <div class="stat-duo-grid">
{kpi_cards}
            </div>"""

    sec_blocks = []
    for sec in art["sections"]:
        parts = [f'          <section class="article-section-block">']
        if sec.get("heading"):
            parts.append(f'            <h2 class="heading-4">{esc(sec["heading"])}</h2>')
        if sec.get("blocks"):
            for blk in sec["blocks"]:
                parts.append(render_block(blk))
            parts.append("          </section>")
            sec_blocks.append("\n".join(parts))
            continue
        for p in sec.get("paragraphs", []):
            parts.append(f'            <p class="body-3 muted-text">{esc(p)}</p>')
        if sec.get("numbered_list"):
            items = "\n".join(
                f"""              <li class="article-numbered-item">
                <span class="step-num caption-1 mono-num">0{idx}</span>
                <p class="body-3">{esc(li)}</p>
              </li>"""
                for idx, li in enumerate(sec["numbered_list"], 1)
            )
            parts.append(f'            <ol class="article-numbered-list">\n{items}\n            </ol>')
        if sec.get("figure"):
            fig = sec["figure"]
            parts.append(
                f"""            <figure class="article-figure">
              <img class="article-figure-img" src="{esc(fig.get("local_src") or fig["src"])}" alt="{esc(fig['alt'])}" loading="lazy">
              <figcaption class="article-figure-cap caption-2">{esc(fig['caption'])}</figcaption>
            </figure>"""
            )
        for p in sec.get("after_paragraphs", []):
            parts.append(f'            <p class="body-3 muted-text">{esc(p)}</p>')
        for tbl in sec.get("tables", []):
            ths = "".join(f'<th class="caption-1">{esc(h)}</th>' for h in tbl["headers"])
            trs = []
            for row in tbl["rows"]:
                tds = "".join(f'<td class="body-6">{esc_nw(cell)}</td>' for cell in row)
                trs.append(f"                  <tr>{tds}</tr>")
            rows_html = "\n".join(trs)
            parts.append(
                f"""            <div class="data-table-wrap">
              <table class="data-table">
                <caption class="caption-2 muted-text" style="text-align:left; padding: var(--space-75) var(--space-100);">{esc(tbl['caption'])}</caption>
                <thead>
                  <tr>{ths}</tr>
                </thead>
                <tbody>
{rows_html}
                </tbody>
              </table>
            </div>"""
            )
        for p in sec.get("tail_paragraphs", []):
            parts.append(f'            <p class="body-3 muted-text">{esc(p)}</p>')
        if sec.get("related_link"):
            rl = sec["related_link"]
            parts.append(
                f'            <div><a class="btn btn-secondary button-sm" href="{esc(rl["href"])}">{esc(rl["label"])}</a></div>'
            )
        parts.append("          </section>")
        sec_blocks.append("\n".join(parts))

    sections_html = "\n\n".join(sec_blocks)

    sources_html = "\n".join(
        f"""              <li class="source-item">
                <a class="source-link body-6" href="{esc(s['url'])}" target="_blank" rel="noopener noreferrer">
                  <span>{esc_nw(s['title'])}</span>
                  {ARROW_RIGHT_SVG}
                </a>
              </li>"""
        for s in art["sources"]
    )

    if callout_open is None:
        callout_block = ""
    else:
        callout_block = callout_open + callout_paras + "\n" + kpis_html + "\n          </div>\n"

    sources_heading = art.get("sources_heading", "官方與新聞查核資料來源")
    checked_html = f'            <p class="caption-2 muted-text">{esc(art["checked_date"])}</p>'
    sources_list = f"""            <ul class="source-list">
{sources_html}
            </ul>"""
    if art.get("checked_after_sources"):
        inner = f"{sources_list}\n{checked_html}"
    else:
        inner = f"{checked_html}\n{sources_list}"
    sources_section = f"""          <section class="article-section-block">
            <h2 class="heading-4">{esc(sources_heading)}</h2>
{inner}
          </section>"""

    other_articles = [a for a in all_articles if a["slug"] != slug]
    other_html = "\n".join(render_article_card(a, "../") for a in other_articles)
    set_nw_units(art)

    return f"""{head}
<body class="article-detail">
{nav}

  <main id="main-content">
    <section class="page-hero">
      <div class="container page-hero-inner">
        <nav class="breadcrumb caption-2" aria-label="麵包屑導覽">
          <a href="{prefix}">首頁</a>
          <span aria-hidden="true">/</span>
          <a href="{prefix}articles/">市場與稅務筆記</a>
          <span aria-hidden="true">/</span>
          <span>{esc(art['category_label'])}</span>
        </nav>
        <div class="listing-chip-row">
          <span class="badge-tag caption-3">{esc(art['category_label'])}</span>
          <span class="caption-2 muted-text mono-num">{esc(art['date_display'])} · {esc(art['read_time'])}</span>
        </div>
        <h1 class="heading-2 hero-title">
          <span class="hero-line">{title_with_breaks(art)}</span>
        </h1>
        <p class="caption-1 gold-text">作者：簡琛祐（STORY｜天母的優格）</p>
{lead_html}      </div>
    </section>

    <section class="section-elevated">
      <div class="container">
        <article class="article-prose">
{callout_block}
{sections_html}

{sources_section}

          <article class="guarantee-card" data-reveal>
            <span class="caption-3 gold-text">延伸服務</span>
            <h2 class="heading-5">想針對天母住宅評估最新成交區間或安排一對一討論嗎</h2>
            <p class="body-3 muted-text">
              若您正在評估名下房產出售、換屋或規劃家族長遠配置，歡迎透過 LINE 或線上預約表單與簡琛祐討論。
            </p>
            <div class="result-actions">
              <a class="btn btn-primary button-md" href="{prefix}contact/#consult-form">
                <span>預約免費行情評估</span>
                {ARROW_RIGHT_SVG}
              </a>
              <a class="btn btn-secondary button-md" href="https://www.instagram.com/TMD_yogurt/" target="_blank" rel="noopener noreferrer">追蹤天母的優格 IG</a>
            </div>
          </article>
        </article>
      </div>
    </section>

    <section class="section-obsidian">
      <div class="container portfolio-block">
        <div class="section-header section-header--row" data-reveal>
          <h2 class="heading-3">繼續閱讀其他筆記</h2>
          <a class="btn btn-secondary button-sm" href="{prefix}articles/">返回筆記列表</a>
        </div>
        <div class="articles-grid" style="grid-template-columns: repeat(2, minmax(0, 1fr));">
{other_html}
        </div>
      </div>
    </section>
  </main>

{footer}
"""


def build_contact() -> str:
    prefix = "../"
    jsonld = """  <script type="application/ld+json">
  {
    "@context": "https://schema.org",
    "@type": "RealEstateAgent",
    "name": "中信房屋 天母忠誠加盟店",
    "legalName": "圓璽不動產股份有限公司",
    "url": "https://lohateve.github.io/contact/",
    "telephone": "+886-2-2875-6777",
    "faxNumber": "+886-2-2875-5577",
    "email": "story.cy.chien@sealproperty.com.tw",
    "taxID": "62159905",
    "address": {
      "@type": "PostalAddress",
      "streetAddress": "台北市士林區忠誠路二段 114-1 號",
      "addressLocality": "士林區",
      "addressRegion": "台北市",
      "addressCountry": "TW"
    }
  }
  </script>"""

    head = render_head(
        title="聯絡與門市據點｜天母的優格 簡琛祐",
        description="聯繫簡琛祐（天母的優格）：LINE 一對一諮詢、電話 0916 601 973、Email、我要賣屋／我要買屋線上預約，以及圓璽不動產與中信房屋五大門市據點資訊。",
        canonical="https://lohateve.github.io/contact/",
        og_image="https://lohateve.github.io/assets/images/about/story.webp",
        prefix=prefix,
        extra_jsonld=jsonld,
    )
    nav = render_nav("contact", prefix)
    footer = render_footer(prefix)

    yuansi_depts = [
        ("天母忠誠店", "台北市士林區忠誠路二段 114 之 1 號", "台北市士林區忠誠路二段114-1號"),
        ("商仲事業部", "台北市大安區仁愛路四段 28 號", "台北市大安區仁愛路四段28號"),
        ("土地開發部", "台北市士林區文林路 418 號 2 樓", "台北市士林區文林路418號2樓"),
        ("資產管理部", "台北市士林區忠誠路二段 52 號 3 樓", "台北市士林區忠誠路二段52號3樓"),
    ]
    chinatrust_branches = [
        ("天母忠誠加盟店", "台北市士林區忠誠路二段 114 之 1 號", "台北市士林區忠誠路二段114-1號"),
        ("天母蘭雅加盟店", "台北市士林區忠誠路二段 54 號", "台北市士林區忠誠路二段54號"),
        ("仁愛敦南加盟店", "台北市大安區仁愛路四段 28 號", "台北市大安區仁愛路四段28號"),
        ("信義 101 加盟店", "台北市信義區莊敬路 224 號", "台北市信義區莊敬路224號"),
        ("林口 A9 加盟店", "新北市林口區仁愛二路 31 巷 16 號", "新北市林口區仁愛二路31巷16號"),
    ]

    def map_items(rows: list[tuple[str, str, str]]) -> str:
        from urllib.parse import quote
        out = []
        for name, disp_addr, q_addr in rows:
            url = f"https://www.google.com/maps/search/?api=1&query={quote(q_addr)}"
            out.append(
                f"""              <li class="source-item">
                <a class="source-link" href="{url}" target="_blank" rel="noopener noreferrer">
                  <div>
                    <p class="body-1">{esc(name)}</p>
                    <p class="caption-2 muted-text">{esc(disp_addr)}</p>
                  </div>
                  <span class="caption-1 gold-text">Google 地圖</span>
                </a>
              </li>"""
            )
        return "\n".join(out)

    return f"""{head}
<body>
{nav}

  <main id="main-content">
    <section class="page-hero">
      <div class="container page-hero-inner">
        <nav class="breadcrumb caption-2" aria-label="麵包屑導覽">
          <a href="{prefix}">首頁</a>
          <span aria-hidden="true">/</span>
          <span>聯絡與門市據點</span>
        </nav>
        <p class="eyebrow caption-3">
          <span class="eyebrow-dot" aria-hidden="true"></span>
          <span>CONTACT & OFFICES · 中信房屋天母忠誠加盟店</span>
        </p>
        <h1 class="heading-1 hero-title">
          <span class="hero-line">一對一專人聯繫</span>
          <span class="hero-line">與天母服務據點</span>
        </h1>
        <p class="body-3 hero-subheadline">
          無論是天母資產估價、低調委售、預約看屋或家族不動產規劃，皆由簡琛祐本人親自回覆與接待。
        </p>
      </div>
    </section>

    <section id="consult-form" class="section-elevated">
      <div class="container conversion-grid">
        <div class="contact-panel" data-reveal>
          <div class="section-header-text">
            <span class="caption-3 gold-text">DIRECT CHANNELS</span>
            <h2 class="heading-3">選擇您最方便的聯繫方式</h2>
          </div>

          <div class="direct-channels">
            <a class="channel-row" href="https://line.me/ti/p/G1rRvflCQE" target="_blank" rel="noopener noreferrer">
              <div class="channel-left">
                <div>
                  <p class="body-1">LINE 一對一諮詢</p>
                  <p class="caption-2 muted-text">傳送物件門牌或買屋需求立即開啟對話</p>
                </div>
              </div>
              <span class="caption-1 gold-text">加入 LINE</span>
            </a>

            <a class="channel-row" href="tel:+886916601973">
              <div class="channel-left">
                <div>
                  <p class="body-1 mono-num">0916 601 973</p>
                  <p class="caption-2 muted-text">簡琛祐專屬手機</p>
                </div>
              </div>
              <span class="caption-1 gold-text">立即撥打</span>
            </a>

            <a class="channel-row" href="tel:+886228756777">
              <div class="channel-left">
                <div>
                  <p class="body-1 mono-num">(02) 2875 6777</p>
                  <p class="caption-2 muted-text">天母忠誠加盟店門市專線 · 傳真 (02) 2875 5577</p>
                </div>
              </div>
              <span class="caption-1 gold-text">撥打門市</span>
            </a>

            <a class="channel-row" href="https://ig.me/m/TMD_yogurt" target="_blank" rel="noopener noreferrer">
              <div class="channel-left">
                <div>
                  <p class="body-1">Instagram 私訊（@TMD_yogurt）</p>
                  <p class="caption-2 muted-text">歡迎關注天母生活與看屋影片更新</p>
                </div>
              </div>
              <span class="caption-1 gold-text">IG 私訊</span>
            </a>

            <a class="channel-row" href="mailto:story.cy.chien@sealproperty.com.tw">
              <div class="channel-left">
                <div>
                  <p class="body-1">story.cy.chien@sealproperty.com.tw</p>
                  <p class="caption-2 muted-text">適合傳送謄本、平面圖或完整家族規劃需求</p>
                </div>
              </div>
              <span class="caption-1 gold-text">寄送郵件</span>
            </a>
          </div>

          <div class="result-actions">
            <a class="btn btn-secondary button-sm" href="https://docs.google.com/forms/d/e/1FAIpQLSfgd1Gr5Ier1Zw3FLSIcCSLkbBQtFWSE0MMMrSNYqtbVR_wrg/viewform" target="_blank" rel="noopener noreferrer">我要賣屋（Google 表單）</a>
            <a class="btn btn-ghost button-sm" href="https://docs.google.com/forms/d/e/1FAIpQLSfwgAmoFwXzCyb_sa5NgNKXgEsrNvfC2p3hT3B3Zudo0klbyQ/viewform" target="_blank" rel="noopener noreferrer">我要買屋（Google 表單）</a>
          </div>
        </div>

        <div class="form-card" data-reveal>
          <div class="section-header-text">
            <h2 class="heading-4">線上預約諮詢表單</h2>
            <p class="body-6 muted-text">切換「我要賣屋／估價」或「我要買屋／賞屋」模式，完成後可一鍵複製摘要寄交簡琛祐。</p>
          </div>

          <div class="mode-tabs" role="tablist" aria-label="諮詢類型切換">
            <button class="mode-tab button-sm" type="button" role="tab" data-consult-mode="sell" aria-selected="true">我要賣屋 / 資產評估</button>
            <button class="mode-tab button-sm" type="button" role="tab" data-consult-mode="buy" aria-selected="false">我要買屋 / 預約賞屋</button>
          </div>

          <form id="valuation-form" novalidate>
            <input id="consult-mode-input" type="hidden" name="consultMode" value="委託售屋與行情評估">
            <div id="form-status-error" class="form-status-box body-6" role="alert" hidden></div>

            <div class="form-grid">
              <div class="field-group">
                <label class="title-4" for="owner-name">貴賓稱謂（必填）</label>
                <input id="owner-name" class="field-input body-3" name="ownerName" type="text" autocomplete="name" placeholder="例：陳先生 或 林女士" required>
                <p id="error-owner-name" class="field-error caption-2" aria-live="polite"></p>
              </div>

              <div class="field-group">
                <label class="title-4" for="owner-contact">手機或電子郵件（必填）</label>
                <input id="owner-contact" class="field-input body-3" name="ownerContact" type="text" autocomplete="tel" placeholder="例：0916 601 973 或您的電子郵件" required>
                <p id="error-owner-contact" class="field-error caption-2" aria-live="polite"></p>
              </div>

              <div class="field-group field-group--full">
                <label id="location-field-label" class="title-4" for="property-location">物件門牌地址（必填）</label>
                <input id="property-location" class="field-input body-3" name="propertyLocation" type="text" placeholder="例：台北市士林區忠誠路一段 XX 號 X 樓" required>
                <p id="error-property-location" class="field-error caption-2" aria-live="polite"></p>
              </div>

              <div class="field-group">
                <label class="title-4" for="property-size">坪數級距</label>
                <select id="property-size" class="field-select body-3" name="propertySize">
                  <option value="30 坪以下">30 坪以下</option>
                  <option value="30 至 45 坪">30 至 45 坪</option>
                  <option value="45 至 70 坪" selected>45 至 70 坪</option>
                  <option value="70 至 100 坪">70 至 100 坪</option>
                  <option value="100 坪以上或透天別墅">100 坪以上或透天別墅</option>
                  <option value="尚未確認實際坪數">尚未確認實際坪數</option>
                </select>
              </div>

              <div class="field-group">
                <label class="title-4" for="consult-goal">諮詢需求</label>
                <select id="consult-goal" class="field-select body-3" name="consultGoal">
                  <option value="委託售屋與行情評估" selected>委託售屋與行情評估</option>
                  <option value="先掌握目前天母實價行情">先掌握目前天母實價行情</option>
                  <option value="低調不公開上網委託">低調不公開上網委託</option>
                  <option value="老屋翻新前先評售屋或自住價值">老屋翻新前先評售屋或自住價值</option>
                  <option value="家族資產配置與稅務時點試算">家族資產配置與稅務時點試算</option>
                  <option value="預約一對一看屋與買方需求配對">預約一對一看屋與買方需求配對</option>
                </select>
              </div>

              <div class="field-group field-group--full">
                <label class="title-4" for="property-notes">補充說明或方便聯繫時段（選填）</label>
                <textarea id="property-notes" class="field-textarea body-3" name="propertyNotes" placeholder="例如：希望了解長虹天母實價與看屋安排，方便平日下午聯繫"></textarea>
              </div>

              <div class="field-group field-group--full">
                <button class="btn btn-primary button-md" type="submit">
                  <span>生成專屬預約摘要</span>
                  {ARROW_RIGHT_SVG}
                </button>
              </div>
            </div>
          </form>

          <div id="form-skeleton" class="form-skeleton" aria-hidden="true" hidden>
            <div class="skeleton-bar skeleton-bar--title"></div>
            <div class="skeleton-bar"></div>
            <div class="skeleton-bar skeleton-bar--block"></div>
            <div class="skeleton-bar"></div>
          </div>

          <div id="form-result" class="form-result" aria-live="polite" hidden>
            <p class="title-2">已完成預約摘要準備</p>
            <p class="body-6 muted-text">請複製下方摘要並透過 LINE 或電子郵件傳交簡琛祐，或切換至官方 Google 表單完成留存。</p>
            <pre id="summary-preview" class="summary-preview caption-2 mono-num"></pre>
            <div class="result-actions">
              <button id="copy-summary-btn" class="btn btn-primary button-sm" type="button">複製預約摘要</button>
              <a class="btn btn-secondary button-sm" href="https://line.me/ti/p/G1rRvflCQE" target="_blank" rel="noopener noreferrer">前往 LINE 傳送</a>
              <a id="email-submit-link" class="btn btn-secondary button-sm" href="mailto:story.cy.chien@sealproperty.com.tw">使用 Email 寄出</a>
              <a id="result-official-form-link" class="btn btn-ghost button-sm" href="https://docs.google.com/forms/d/e/1FAIpQLSfgd1Gr5Ier1Zw3FLSIcCSLkbBQtFWSE0MMMrSNYqtbVR_wrg/viewform" target="_blank" rel="noopener noreferrer">官方賣屋表單</a>
              <button id="reset-form-btn" class="btn btn-ghost button-sm" type="button">重新填寫</button>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="section-obsidian">
      <div class="container portfolio-block">
        <header class="section-header" data-reveal>
          <p class="eyebrow caption-3">
            <span class="eyebrow-dot" aria-hidden="true"></span>
            <span>OFFICES & LEGAL CREDENTIALS</span>
          </p>
          <h2 class="heading-3">經紀業法定資訊與跨區服務據點</h2>
        </header>

        <div class="spec-grid" data-reveal>
          <div class="spec-item"><span class="caption-3 gold-text">加盟品牌</span><span class="body-2">中信房屋 天母忠誠加盟店</span></div>
          <div class="spec-item"><span class="caption-3 gold-text">經紀業名稱</span><span class="body-2">圓璽不動產股份有限公司</span></div>
          <div class="spec-item"><span class="caption-3 gold-text">門市地址</span><span class="body-2">台北市士林區忠誠路二段 114 之 1 號</span></div>
          <div class="spec-item"><span class="caption-3 gold-text">電話與傳真</span><span class="body-2 mono-num">(02) 2875 6777 · 傳真 (02) 2875 5577</span></div>
          <div class="spec-item"><span class="caption-3 gold-text">統一編號</span><span class="body-2 mono-num">62159905</span></div>
          <div class="spec-item"><span class="caption-3 gold-text">不動產經紀人</span><span class="body-2">廖宜慈 (96)北縣字第001406號</span></div>
          <div class="spec-item"><span class="caption-3 gold-text">不動產營業員</span><span class="body-2">簡琛祐 (113)登字第460109號</span></div>
          <div class="spec-item"><span class="caption-3 gold-text">電子信箱</span><span class="body-2">story.cy.chien@sealproperty.com.tw</span></div>
        </div>

        <div class="office-grid" data-reveal>
          <article class="office-card">
            <h3 class="heading-5">圓璽不動產事業部體系</h3>
            <ul class="source-list">
{map_items(yuansi_depts)}
            </ul>
          </article>

          <article class="office-card">
            <h3 class="heading-5">中信房屋跨區聯賣門市</h3>
            <ul class="source-list">
{map_items(chinatrust_branches)}
            </ul>
          </article>
        </div>
      </div>
    </section>
  </main>

{footer}
"""


def build_sitemap(listings: list[dict], articles: list[dict]) -> str:
    urls = [
        ("https://lohateve.github.io/", "2026-12-08"),
        ("https://lohateve.github.io/about/", "2026-12-08"),
        ("https://lohateve.github.io/for-sale/", "2026-12-08"),
        ("https://lohateve.github.io/contact/", "2026-12-08"),
        ("https://lohateve.github.io/articles/", "2026-12-08"),
    ]
    for item in listings:
        urls.append((f"https://lohateve.github.io/listings/{item['slug']}/", "2026-12-08"))
    for art in articles:
        urls.append((f"https://lohateve.github.io/articles/{art['slug']}/", art["date_iso"]))

    url_blocks = "\n".join(
        f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{lastmod}</lastmod>
  </url>"""
        for loc, lastmod in urls
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{url_blocks}
</urlset>
"""


def strip_visible_text(raw_html: str) -> str:
    cleaned = re.sub(r"<!--.*?-->", " ", raw_html, flags=re.DOTALL)
    # Source lists keep the draft's raw URLs word for word, so their hyphens are not style text.
    cleaned = re.sub(r'<ul class="source-list">.*?</ul>', " ", cleaned, flags=re.DOTALL)
    cleaned = re.sub(r"<script\b[^>]*>.*?</script>", " ", cleaned, flags=re.DOTALL | re.IGNORECASE)
    cleaned = re.sub(r"<style\b[^>]*>.*?</style>", " ", cleaned, flags=re.DOTALL | re.IGNORECASE)
    # Remove head content completely
    body_match = re.search(r"<body\b[^>]*>(.*)</body>", cleaned, flags=re.DOTALL | re.IGNORECASE)
    if body_match:
        cleaned = body_match.group(1)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = html.unescape(cleaned)
    return cleaned


def verify_site(listings: list[dict], articles: list[dict]) -> int:
    errors = []
    expected_html = [
        BASE_DIR / "index.html",
        BASE_DIR / "404.html",
        BASE_DIR / "about" / "index.html",
        BASE_DIR / "for-sale" / "index.html",
        BASE_DIR / "articles" / "index.html",
        BASE_DIR / "contact" / "index.html",
    ]
    for item in listings:
        expected_html.append(BASE_DIR / "listings" / item["slug"] / "index.html")
    for art in articles:
        expected_html.append(BASE_DIR / "articles" / art["slug"] / "index.html")

    if not (BASE_DIR / "sitemap.xml").exists():
        errors.append("Missing sitemap.xml")

    for page in expected_html:
        if not page.exists():
            errors.append(f"Missing page: {page}")
            continue
        raw = page.read_text(encoding="utf-8")
        if len(raw) < 500:
            errors.append(f"Page suspiciously short: {page}")

        # Check visible text for ASCII hyphen '-'
        visible = strip_visible_text(raw)
        if "-" in visible:
            for idx, line in enumerate(visible.splitlines(), 1):
                if "-" in line:
                    errors.append(f"Hyphen in visible text of {page.relative_to(BASE_DIR)}: {line.strip()[:80]}")
                    break

        # Check local relative links and assets
        for attr, val in re.findall(r'(href|src)="([^"]+)"', raw):
            if val.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
                continue
            target_path = val.split("#")[0].split("?")[0]
            if not target_path:
                continue
            if target_path.startswith("/"):
                resolved = BASE_DIR / target_path.lstrip("/")
            else:
                resolved = (page.parent / target_path).resolve()
            if resolved.is_dir():
                resolved = resolved / "index.html"
            if not resolved.exists():
                errors.append(f"Broken relative {attr}={val!r} in {page.relative_to(BASE_DIR)} -> {resolved}")

    # Verify CSS rules (strip CSS comments first)
    css_path = BASE_DIR / "assets" / "css" / "site.css"
    css = re.sub(r"/\*.*?\*/", " ", css_path.read_text(encoding="utf-8"), flags=re.DOTALL)
    for banned_font in ("Inter", "Roboto", "Arial", "Open Sans", "Helvetica"):
        if re.search(rf"\b{re.escape(banned_font)}\b", css):
            errors.append(f"Banned font {banned_font} found in site.css")
    if re.search(r"font-style:\s*italic", css):
        errors.append("Italic rule found in site.css")
    if re.search(r"border-(top|right|bottom|left)\s*:", css):
        errors.append("Single-sided border rule found in site.css")
    gradients = re.findall(r"[^\n]*gradient[^\n]*", css)
    for g in gradients:
        if "#FFFFFF" not in g and "#9B9B9B" not in g:
            errors.append(f"Unexpected gradient in site.css: {g.strip()}")

    if errors:
        print("VERIFICATION FAILED:")
        for err in errors:
            print(" -", err)
        return 1

    print(f"VERIFICATION PASSED: {len(expected_html)} HTML pages + sitemap.xml + site.css audited with 0 errors.")
    return 0


def remove_orphan_pages(folder: str, keep: set[str]) -> list[str]:
    """Delete generated pages whose entry was deleted or marked 已售 (images are left alone)."""
    removed = []
    root = BASE_DIR / folder
    for d in sorted(p for p in root.iterdir() if p.is_dir()):
        page = d / "index.html"
        if d.name not in keep and page.exists():
            page.unlink()
            removed.append(f"{folder}/{d.name}/")
            if not any(d.iterdir()):
                d.rmdir()
    return removed


def main() -> int:
    global ACTIVE_COUNT
    try:
        all_listings = load_listings(DATA_DIR)
        articles = load_articles(BASE_DIR)  # newest first
        home = load_home(DATA_DIR)
    except ContentError as exc:
        print(f"CONTENT ERROR: {exc}")
        return 1
    listings = [x for x in all_listings if x["status"] != "已售"]
    ACTIVE_COUNT = len(listings)

    # Update root pages
    update_index_html(articles, listings, home)
    (BASE_DIR / "404.html").write_text(build_404(), encoding="utf-8")

    # Core pages
    for folder in ("about", "for-sale", "articles", "contact"):
        (BASE_DIR / folder).mkdir(parents=True, exist_ok=True)
    (BASE_DIR / "about" / "index.html").write_text(build_about(), encoding="utf-8")
    (BASE_DIR / "for-sale" / "index.html").write_text(build_for_sale(listings), encoding="utf-8")
    (BASE_DIR / "articles" / "index.html").write_text(build_articles_index(articles), encoding="utf-8")
    (BASE_DIR / "contact" / "index.html").write_text(build_contact(), encoding="utf-8")

    # Listing detail pages (for-sale only)
    for item in listings:
        dest_dir = BASE_DIR / "listings" / item["slug"]
        dest_dir.mkdir(parents=True, exist_ok=True)
        (dest_dir / "index.html").write_text(build_listing_detail(item, listings), encoding="utf-8")

    # Article detail pages
    for art in articles:
        dest_dir = BASE_DIR / "articles" / art["slug"]
        dest_dir.mkdir(parents=True, exist_ok=True)
        (dest_dir / "index.html").write_text(build_article_detail(art, articles), encoding="utf-8")

    removed = remove_orphan_pages("listings", {x["slug"] for x in listings})
    removed += remove_orphan_pages("articles", {a["slug"] for a in articles})
    for r in removed:
        print(f"Removed page no longer in content: {r}")

    # Sitemap
    (BASE_DIR / "sitemap.xml").write_text(build_sitemap(listings, articles), encoding="utf-8")

    print(f"Generated full site: 6 core/error pages + {len(listings)} listings + {len(articles)} articles + sitemap.xml")

    if "--verify" in sys.argv:
        return verify_site(listings, articles)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
