"""Read the editable content files (what Pages CMS edits) and turn them into the
dicts build_site.py renders.

  data/listings/<slug>.json        one file per listing (物件)
  content/articles/<slug>.md       one Markdown file per article (文章), front matter + body
  data/articles-legacy/<slug>.json the three early articles that use the older section layout
  data/home.json                   home page copy (首頁文案)
"""
import html
import json
import math
import re
from pathlib import Path

SITE = "https://lohateve.github.io"
CATEGORY_LABELS = {"policy": "政策與補貼", "tax": "稅務傳承", "market": "區域與移轉數據"}
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


class ContentError(Exception):
    pass


def site_url(path):
    """'/assets/x.jpg' -> 'https://lohateve.github.io/assets/x.jpg'; full URLs unchanged."""
    if not path:
        return ""
    path = str(path).strip()
    if path.startswith("/"):
        return SITE + path
    return path


def _s(v):
    return "" if v is None else str(v).strip()


def _need(d, key, where):
    v = d.get(key)
    if v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, list) and not v):
        raise ContentError(f"{where}: 缺少必填欄位 {key}")
    return v


# ---------------------------------------------------------------- listings
def load_listings(data_dir: Path) -> list[dict]:
    items = []
    for f in sorted((data_dir / "listings").glob("*.json")):
        raw = json.loads(f.read_text(encoding="utf-8"))
        items.append(normalize_listing(raw, f.name))
    slugs = [x["slug"] for x in items]
    dup = {s for s in slugs if slugs.count(s) > 1}
    if dup:
        raise ContentError(f"物件網址代碼重複：{sorted(dup)}")
    items.sort(key=lambda x: (x["order"], x["slug"]))
    return items


def normalize_listing(raw: dict, where: str) -> dict:
    for k in ("slug", "title", "area", "district_full", "price_wan", "layout", "building_class", "summary", "hero", "hero_alt"):
        _need(raw, k, where)
    slug = _s(raw["slug"])
    if not SLUG_RE.match(slug):
        raise ContentError(f"{where}: 網址代碼只能用小寫英文、數字和 -：{slug}")
    x = dict(raw)
    x["slug"] = slug
    x["status"] = _s(raw.get("status")) or "待售"
    x["order"] = int(raw.get("order") or 999)
    x["price_wan"] = int(round(float(raw["price_wan"])))
    x["price_display"] = _s(raw.get("price_display")) or f"{x['price_wan']:,} 萬"
    x["rooms"] = int(raw.get("rooms") or 0)
    x["parking"] = bool(raw.get("parking"))
    x["badges"] = [_s(b) for b in raw.get("badges") or [] if _s(b)]
    x["statement"] = _s(raw.get("statement"))
    x["specs"] = [(_s(s.get("label")), _s(s.get("value"))) for s in raw.get("specs") or [] if _s(s.get("label"))]
    x["hero_url"] = site_url(raw["hero"])
    photos = []
    for i, p in enumerate([p for p in raw.get("photos") or [] if _s(p.get("image"))], 1):
        cap = _s(p.get("caption")) or f"{x['title']} 實景照片 第 {i:02d} 張"
        photos.append((site_url(p["image"]), cap))
    x["photo_list"] = photos
    x["photo_count"] = len(photos)
    x["floorplan_url"] = site_url(raw.get("floorplan"))
    x["video_url"] = _s(raw.get("video_url")) or None
    x["video_embed"] = (x["video_url"].split("?")[0].rstrip("/") + "/embed/") if x["video_url"] else None
    reg = raw.get("registry") or {}
    x["registry"] = {
        "source": _s(reg.get("source")),
        "date": _s(reg.get("date")),
        "scope": _s(reg.get("scope")),
        "image_url": site_url(reg.get("image")),
        "image_alt": _s(reg.get("image_alt")) or "實價登錄查詢截圖",
    }
    x["highlights"] = [
        {"num": f"{i:02d}", "title": _s(h.get("title")), "desc": _s(h.get("desc")),
         "photo_url": site_url(h.get("photo")), "alt": _s(h.get("alt"))}
        for i, h in enumerate(raw.get("highlights") or [], 1)
    ]
    x["ai_note"] = _s(raw.get("ai_note")) or None
    x["og_url"] = site_url(raw.get("og_image")) or x["hero_url"]
    home = raw.get("home") or {}
    x["home"] = {
        "featured": bool(home.get("featured")),
        "order": int(home.get("order") or 999),
        "group": _s(home.get("group")) or "tianmu",
        "title": _s(home.get("title")) or x["title"],
        "alt": _s(home.get("alt")) or x["hero_alt"],
        "district": _s(home.get("district")) or x["district_full"],
        "summary": _s(home.get("summary")) or x["summary"],
        "search": _s(home.get("search")) or " ".join([x["district_full"], x["title"]]),
    }
    return x


# ---------------------------------------------------------------- articles
NW_UNIT = r"(?:年半|年|個月|月|日|萬元|萬|億元|億|百萬元|元|戶|成|％|坪|倍|次|季|歲|棟|平方公尺|個百分點)"
NW_PATTERNS = [r"\d{4} 年 \d{1,2} 月 \d{1,2} 日", r"\d{4} 年 \d{1,2} 月", r"\d{1,2} 月 \d{1,2} 日",
               r"第 \d+ (?:季|戶|條)", r"\d[\d,\.]* ?" + NW_UNIT]


def auto_nowrap(texts):
    found = set()
    for t in texts:
        for p in NW_PATTERNS:
            found.update(m.group(0) for m in re.finditer(p, t))
    return sorted(found, key=len, reverse=True)


_ESC = "\ue000"


def _unescape_entities(t: str) -> str:
    # only complete entities such as &amp; or &nbsp; (a URL like "law&regunu" stays as written)
    t = re.sub(r"&(#\d+|#x[0-9a-fA-F]+|[A-Za-z][A-Za-z0-9]*);", lambda m: html.unescape(m.group(0)), t)
    return t.replace("\u00a0", " ")


def md_inline(text: str):
    """Markdown inline -> (plain text, [(label, url)]). Keeps the words exactly, drops markup."""
    t = text.rstrip()
    if t.endswith("\\"):
        t = t[:-1]
    # protect backslash escapes
    t = re.sub(r"\\([!-/:-@\[-`{-~])", lambda m: _ESC + format(ord(m.group(1)), "04x"), t)
    links = []

    def link(m):
        label = m.group(1)
        links.append((label, m.group(2)))
        return label

    t = re.sub(r"(?<!!)\[([^\]]*)\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)", link, t)
    t = re.sub(r"<(https?://[^>\s]+)>", r"\1", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(_ESC + r"([0-9a-f]{4})", lambda m: chr(int(m.group(1), 16)), t)
    t = _unescape_entities(t)
    links = [(re.sub(_ESC + r"([0-9a-f]{4})", lambda m: chr(int(m.group(1), 16)), lb), u) for lb, u in links]
    links = [(_unescape_entities(lb), u) for lb, u in links]
    return t.strip(), links


def _split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|") and not line.endswith("\\|"):
        line = line[:-1]
    cells = re.split(r"(?<!\\)\|", line)
    return [md_inline(c.strip().replace("\\|", "|"))[0] for c in cells]


def parse_article_body(body: str, where: str) -> dict:
    sections = [{"heading": "", "blocks": []}]
    sources, sources_heading, checked, checked_after = [], "", "", True
    in_sources = False
    lines = body.replace("\r\n", "\n").split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if not s:
            i += 1
            continue
        m = re.match(r"^(#{2,6})\s+(.*?)\s*#*$", s)
        if m:
            text = md_inline(m.group(2))[0]
            if len(m.group(1)) == 2 and not in_sources:
                sections.append({"heading": text, "blocks": []})
            else:
                in_sources = True
                sources_heading = text
            i += 1
            continue
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i])
                i += 1
            if len(rows) < 2 or not re.match(r"^\|?\s*:?-{2,}", rows[1].strip()):
                raise ContentError(f"{where}: 表格第二行要是 |---|---| 分隔線")
            headers = _split_row(rows[0])
            body_rows = [_split_row(r) for r in rows[2:]]
            if in_sources:
                raise ContentError(f"{where}: 資料來源之後不能再放表格")
            sections[-1]["blocks"].append({"type": "table", "headers": headers, "rows": body_rows})
            continue
        m = re.match(r"^!\[([^\]]*)\]\(<?([^)\s>]+)>?(?:\s+\"([^\"]*)\")?\)$", s)
        if m:
            sections[-1]["blocks"].append({"type": "figure", "alt": m.group(1), "src": site_url(m.group(2)),
                                           "caption": m.group(3) or ""})
            i += 1
            continue
        text, links = md_inline(s)
        m = re.match(r"^(\d+)[.)]\s+(.*)$", s)
        if in_sources and m:
            t, _ = md_inline(m.group(2))
            urls = re.findall(r"https?://\S+", t)
            if not urls:
                raise ContentError(f"{where}: 資料來源第 {m.group(1)} 筆沒有網址")
            sources.append({"title": f"{m.group(1)}. {t}", "url": urls[-1], "num": f"{m.group(1)}."})
            i += 1
            continue
        if text.startswith("資料查核日期"):
            checked = text
            checked_after = in_sources
            i += 1
            continue
        if in_sources:
            raise ContentError(f"{where}: 資料來源區只能放編號清單和「資料查核日期」：{text[:30]}")
        blk = {"type": "p", "text": text}
        if links:
            if len(links) == 1 and links[0][0] == text and links[0][1].startswith("http"):
                blk["href"] = links[0][1]
            else:
                blk["links"] = [{"text": lb, "href": u} for lb, u in links]
        sections[-1]["blocks"].append(blk)
        i += 1
    if not sections[0]["blocks"]:
        sections.pop(0)
    return {"sections": sections, "sources": sources, "sources_heading": sources_heading or "資料來源",
            "checked_date": checked, "checked_after_sources": checked_after}


def _frontmatter(text: str, where: str):
    import yaml  # PyYAML

    if not text.startswith("---"):
        raise ContentError(f"{where}: 開頭缺少 --- 欄位區")
    parts = re.split(r"^---\s*$", text, maxsplit=2, flags=re.M)
    if len(parts) < 3:
        raise ContentError(f"{where}: 欄位區沒有用 --- 結尾")
    fm = yaml.safe_load(parts[1]) or {}
    return fm, parts[2]


def date_display(iso: str) -> str:
    y, m, d = iso.split("-")
    return f"{int(y)} 年 {int(m)} 月 {int(d)} 日"


def load_markdown_article(f: Path) -> dict:
    where = f"content/articles/{f.name}"
    fm, body = _frontmatter(f.read_text(encoding="utf-8"), where)
    for k in ("title", "description", "date", "category", "card_image", "og_image"):
        _need(fm, k, where)
    slug = _s(fm.get("slug")) or f.stem
    if not SLUG_RE.match(slug):
        raise ContentError(f"{where}: 網址代碼只能用小寫英文、數字和 -：{slug}")
    iso = _s(fm["date"])[:10]
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", iso):
        raise ContentError(f"{where}: 日期格式要是 2026-12-10")
    cat = _s(fm["category"])
    if cat not in CATEGORY_LABELS:
        raise ContentError(f"{where}: 分類只能是 {list(CATEGORY_LABELS)}")
    parsed = parse_article_body(body, where)
    tables = [b for s in parsed["sections"] for b in s["blocks"] if b["type"] == "table"]
    for idx in fm.get("wrap_first_tables") or []:
        if 0 <= int(idx) < len(tables):
            tables[int(idx)]["wrap_first"] = True
    title = _s(fm["title"])
    desc = _s(fm["description"])
    texts, chars = [title], 0
    for s in parsed["sections"]:
        texts.append(s["heading"])
        for b in s["blocks"]:
            if b["type"] == "p":
                texts.append(b["text"]); chars += len(b["text"])
            elif b["type"] == "table":
                for r in [b["headers"]] + b["rows"]:
                    texts.extend(r); chars += sum(len(c) for c in r)
    art = {
        "slug": slug, "category": cat, "category_label": CATEGORY_LABELS[cat],
        "title": title, "meta_description": desc,
        "date_display": date_display(iso), "date_iso": iso,
        "read_time": _s(fm.get("read_time")) or f"約 {max(4, math.ceil(chars / 450))} 分鐘閱讀",
        "card_img": site_url(fm["card_image"]), "card_alt": _s(fm.get("card_alt")) or title,
        "og_img": site_url(fm["og_image"]),
        "summary": _s(fm.get("summary")) or desc,
        "callout": [], "kpis": [],
        "title_wbr": [w for w in fm.get("title_wbr") or [] if w],
    }
    if _s(fm.get("cover")):
        cover = _s(fm["cover"])
        lf = {"src": site_url(cover), "alt": _s(fm.get("cover_alt")) or title}
        if fm.get("cover_width") and fm.get("cover_height"):
            lf["width"] = int(fm["cover_width"]); lf["height"] = int(fm["cover_height"])
        if cover.startswith("/"):
            lf["local_src"] = "../.." + cover
        art["lead_figure"] = lf
    art.update(parsed)
    if not art["checked_date"]:
        art["checked_date"] = ""
    nowrap = [w for w in fm.get("nowrap") or [] if w]
    if not nowrap:
        nowrap = auto_nowrap(texts + [art["date_display"], art["checked_date"].split("：", 1)[-1]])
    art["nowrap"] = nowrap
    return art


def load_legacy_article(f: Path) -> dict:
    a = json.loads(f.read_text(encoding="utf-8"))
    where = f"data/articles-legacy/{f.name}"
    for k in ("slug", "title", "meta_description", "date_iso", "category", "card_img", "og_img"):
        _need(a, k, where)
    a["date_iso"] = _s(a["date_iso"])[:10]
    a["sources"] = [{"title": _s(x.get("title")), "url": _s(x.get("url"))} for x in a.get("sources") or [] if _s(x.get("url"))]
    a["callout"] = [_s(x) for x in a.get("callout") or [] if _s(x)]
    a["kpis"] = [k for k in a.get("kpis") or [] if _s(k.get("value"))]
    a["card_img"] = site_url(a["card_img"])
    a["og_img"] = site_url(a["og_img"])
    a["category_label"] = a.get("category_label") or CATEGORY_LABELS.get(a["category"], "")
    a["date_display"] = date_display(a["date_iso"])
    a.setdefault("summary", a["meta_description"])
    a.setdefault("callout", [])
    a.setdefault("kpis", [])
    for sec in a["sections"]:
        fig = sec.get("figure")
        if fig and _s(fig.get("src")):
            fig["src"] = site_url(fig["src"])
            fig["alt"] = _s(fig.get("alt"))
            fig["caption"] = _s(fig.get("caption"))
        else:
            sec.pop("figure", None)
        for key in ("paragraphs", "after_paragraphs", "tail_paragraphs", "numbered_list"):
            sec[key] = [_s(x) for x in sec.get(key) or [] if _s(x)]
        sec["tables"] = sec.get("tables") or []
        for t in sec.get("tables", []):
            t["rows"] = [r["cells"] if isinstance(r, dict) else r for r in t["rows"]]
        if not sec.get("related_link") or not _s(sec["related_link"].get("href")):
            sec.pop("related_link", None)
    return a


def load_articles(base_dir: Path) -> list[dict]:
    arts = [load_legacy_article(f) for f in sorted((base_dir / "data" / "articles-legacy").glob("*.json"))]
    arts += [load_markdown_article(f) for f in sorted((base_dir / "content" / "articles").glob("*.md"))]
    slugs = [a["slug"] for a in arts]
    dup = {s for s in slugs if slugs.count(s) > 1}
    if dup:
        raise ContentError(f"文章網址代碼重複：{sorted(dup)}")
    arts.sort(key=lambda a: (a["date_iso"], a["slug"]), reverse=True)
    return arts


def load_home(data_dir: Path) -> dict:
    return json.loads((data_dir / "home.json").read_text(encoding="utf-8"))
