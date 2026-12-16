#!/usr/bin/env python3
"""Build index.html for the portfolio site from content.json (Notion snapshot)."""
import json, html, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent
data = json.loads((ROOT / "content.json").read_text(encoding="utf-8"))

CATS = ["마케팅·에디터", "창업·운영", "교육·강의", "학력"]
CAT_COUNTS = {c: sum(1 for x in data["career"] if x["cat"] == c) for c in CATS}


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def runs_html(runs, external=True):
    out = []
    for r in runs:
        t = esc(r.get("t", ""))
        link = r.get("l")
        if link and r.get("dead"):
            out.append(
                f'<span class="dead-link" title="2026년 12월 기준 원본 페이지가 닫혔습니다">{t}'
                f'<em>접속 불가</em></span>'
            )
        elif link:
            rel = ' target="_blank" rel="noopener noreferrer"'
            out.append(f'<a href="{esc(link)}"{rel}>{t}</a>')
        else:
            out.append(t)
    return "".join(out)


def plain(runs):
    return "".join(r.get("t", "") for r in runs)


# ---------- external links (the 7 links from the public Notion page) ----------
EXT_LINKS = [
    {"label": "인스텝스", "url": "https://insteps.company", "dead": False},
    {"label": "국제디지털노마드협회", "url": "https://cafe.naver.com/ncvgs", "dead": False},
    {"label": "자유펫", "url": "https://jayupet.co.kr/", "dead": False},
    {"label": "스톤브랜드커뮤니케이션즈", "url": "http://stonebc.com", "dead": False},
    {"label": "패션포스트", "url": "http://fpost.co.kr/board/bbs/board.php?bo_table=fsp48", "dead": False},
    {"label": "교보북살롱 ‘안녕, 노마드’", "url": "https://www.shareus.co.kr/lecture/1097", "dead": True},
    {"label": "아이디어스", "url": "https://idus.kr/ye1U", "dead": False},
]

KEYWORDS = ["마케터", "에디터", "카피라이팅", "콘텐츠 기획", "브랜드 마케팅", "강의", "플리마켓"]

# ---------- hero ----------
hero = data["hero"]
intro_html = "".join(f"<p>{esc(line)}</p>" for line in data["intro"])
invite_line = next((l for l in hero["lines"] if "제안" in l), "")

ext_items = []
for l in EXT_LINKS:
    if l["dead"]:
        ext_items.append(
            f'<span class="ext-link is-dead" title="2026년 12월 기준 접속되지 않습니다">{esc(l["label"])}'
            f'<em>접속 불가</em></span>'
        )
    else:
        ext_items.append(
            f'<a class="ext-link" href="{esc(l["url"])}" target="_blank" rel="noopener noreferrer">'
            f'{esc(l["label"])}<span aria-hidden="true">↗</span></a>'
        )
ext_html = "\n            ".join(ext_items)

keywords_html = "".join(f'<li>{esc(k)}</li>' for k in KEYWORDS)

# ---------- career ----------
career_items = []
for i, item in enumerate(data["career"], 1):
    cat = item["cat"]
    career_items.append(
        f'<li class="career-item" data-cat="{esc(cat)}">'
        f'<span class="career-no">{i:02d}</span>'
        f'<span class="career-text">{runs_html(item["runs"])}</span>'
        f'<span class="career-tag">{esc(cat)}</span>'
        f"</li>"
    )
career_html = "\n            ".join(career_items)

cat_chips = [
    f'<button class="chip is-active" type="button" data-filter="all" aria-pressed="true">전체 <b>{len(data["career"])}</b></button>'
]
for c in CATS:
    cat_chips.append(
        f'<button class="chip" type="button" data-filter="{esc(c)}" aria-pressed="false">{esc(c)} <b>{CAT_COUNTS[c]}</b></button>'
    )
cat_chips_html = "\n            ".join(cat_chips)

# ---------- activities ----------
act_items = []
for i, a in enumerate(data["activities"], 1):
    act_items.append(
        f'<li class="act-item"><span class="act-no">{i:02d}</span>'
        f'<p>{runs_html(a["runs"])}</p></li>'
    )
acts_html = "\n            ".join(act_items)

# ---------- working ----------
working_html = "".join(f"<p>{runs_html(p)}</p>" for p in data["working"][1:])
values_html = "\n            ".join(
    f'<li><span class="check" aria-hidden="true">✓</span><span>{esc(v)}</span></li>' for v in data["values"]
)

# ---------- cases ----------
case_cards = []
for i, c in enumerate(data["cases"], 1):
    paras = "".join(f"<p>{runs_html(p)}</p>" for p in c["paras"])
    title = c["title"].lstrip("✍").strip()
    case_cards.append(
        f'<article class="case-card">'
        f'<span class="case-no">{i:02d}</span>'
        f'<h3>{esc(title)}</h3>'
        f'<div class="case-body">{paras}</div>'
        f"</article>"
    )
cases_html = "\n            ".join(case_cards)

# ---------- portfolio ----------
# filter order
TYPE_ORDER = ["상세페이지", "월간레터", "주간레터", "인스타", "매거진", "블로그", "카피라이팅", "전자책"]
types = []
for p in data["portfolio"]:
    for c in p["cats"]:
        if c in TYPE_ORDER and c not in types:
            types.append(c)
types = [t for t in TYPE_ORDER if t in types]

cards = []
for i, p in enumerate(data["portfolio"]):
    thumb = p["images"][0] if p["images"] else ""
    primary_cat = next((c for c in p["cats"] if c in TYPE_ORDER), p["cats"][0] if p["cats"] else "")
    extra_cat = next((c for c in p["cats"] if c not in TYPE_ORDER), "")
    cards.append(
        f'<button class="work-card" type="button" data-index="{i}" data-cats="{esc("|".join(p["cats"]))}" aria-label="{esc(p["titleClean"])} 자세히 보기">'
        f'<span class="work-thumb"><img src="assets/img/thumb/{esc(thumb)}" alt="" loading="lazy" decoding="async"></span>'
        f'<span class="work-meta"><span class="work-cat">{esc(primary_cat)}</span>'
        f'<h3 class="work-title">{esc(p["titleClean"])}</h3>'
        f'<span class="work-more" aria-hidden="true">↗</span></span>'
        f"</button>"
    )
cards_html = "\n            ".join(cards)

pf_chips = [
    f'<button class="chip is-active" type="button" data-filter="all" aria-pressed="true">전체 <b>{len(data["portfolio"])}</b></button>'
]
for t in types:
    n = sum(1 for p in data["portfolio"] if t in p["cats"])
    pf_chips.append(
        f'<button class="chip" type="button" data-filter="{esc(t)}" aria-pressed="false">{esc(t)} <b>{n}</b></button>'
    )
pf_chips_html = "\n            ".join(pf_chips)

# data for modal (description runs + images + url)
modal_data = []
for p in data["portfolio"]:
    desc = []
    for b in p["desc"]:
        if b["type"] == "p":
            desc.append({"type": "p", "runs": b["runs"]})
        elif b["type"] == "divider":
            desc.append({"type": "divider"})
        elif b["type"] == "image":
            desc.append({"type": "image"})
        elif b["type"] == "file":
            desc.append({"type": "file", "name": b["name"], "href": "assets/attachment5-jaco-wadiz.docx"})
    modal_data.append(
        {
            "title": p["titleClean"],
            "cats": p["cats"],
            "url": p.get("url") or "",
            "linkDead": bool(p.get("linkDead")),
            "images": ["assets/img/" + x for x in p["images"]],
            "desc": desc,
        }
    )
modal_json = json.dumps(modal_data, ensure_ascii=False).replace("</", "<\\/")

# ---------- personal ----------
personal_cards = []
for i, c in enumerate(data["personal"], 1):
    paras = "".join(f"<p>{runs_html(p)}</p>" for p in c["paras"])
    title = c["title"].lstrip("✍").strip()
    personal_cards.append(
        f'<article class="personal-card">'
        f'<span class="case-no">{i:02d}</span>'
        f'<h3>{esc(title)}</h3>'
        f'<div class="case-body">{paras}</div>'
        f"</article>"
    )
personal_html = "\n            ".join(personal_cards)

# ---------- contact ----------
contact_html = "".join(f"<p>{runs_html(p)}</p>" for p in data["contact"])

DOC = f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>글쓰는 마케터, 김현아</title>
  <meta name="description" content="마케터, 에디터로 일하는 글쓰는 마케터 김현아의 포트폴리오. 브랜드 마케팅, 카피라이팅, 콘텐츠 기획, 강의와 플리마켓까지의 작업 기록.">
  <meta name="theme-color" content="#F6F2EA">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://kimhyuna-portfolio.vercel.app/">
  <meta property="og:title" content="글쓰는 마케터, 김현아">
  <meta property="og:description" content="마케터, 에디터로 일하는 글쓰는 마케터 김현아의 포트폴리오.">
  <meta property="og:image" content="https://kimhyuna-portfolio.vercel.app/assets/img/hero-profile.jpg">
  <meta property="og:locale" content="ko_KR">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="canonical" href="https://kimhyuna-portfolio.vercel.app/">
  <link rel="icon" href="favicon.svg" type="image/svg+xml">
  <script type="application/ld+json">{json.dumps({"@context": "https://schema.org", "@type": "Person", "name": "김현아", "jobTitle": "마케터, 에디터", "email": "mailto:atoz_story@naver.com", "url": "https://kimhyuna-portfolio.vercel.app/", "sameAs": ["https://blog.naver.com/atoz_story", "https://www.instagram.com/hyun.a.007"]}, ensure_ascii=False)}</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@400;500;600;700;900&display=swap">
  <link rel="stylesheet" href="style.css">
  <script type="application/json" id="portfolio-data">{modal_json}</script>
</head>
<body>
  <a class="skip-link" href="#main">본문으로 건너뛰기</a>

  <header class="site-header" id="top">
    <div class="header-inner">
      <a class="brand" href="#top" aria-label="맨 위로">
        <span class="brand-mark" aria-hidden="true">ㄱ</span>
        <span class="brand-text">김현아 <small>글쓰는 마케터</small></span>
      </a>
      <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav">
        <span class="menu-bars" aria-hidden="true"></span>
        <span class="sr-only">메뉴</span>
      </button>
      <nav class="site-nav" id="site-nav" aria-label="주요 섹션">
        <a href="#about">소개</a>
        <a href="#overview">한눈에</a>
        <a href="#approach">일하는 방식</a>
        <a href="#cases">작업 사례</a>
        <a href="#work">포트폴리오</a>
        <a href="#contact">연락</a>
      </nav>
    </div>
  </header>

  <main id="main">
    <!-- ============ Hero ============ -->
    <section class="hero" id="about">
      <div class="container hero-grid">
        <div class="hero-copy reveal">
          <p class="eyebrow"><span class="eyebrow-line"></span>PORTFOLIO — 글쓰는 마케터, 김현아</p>
          <h1>글을 쓰는 일을<br>업으로 삼고,<br><em>오늘도</em> 타자를 칩니다.</h1>
          <div class="hero-intro">
            {intro_html}
            <p class="hero-invite">{esc(invite_line)}</p>
          </div>
          <ul class="keywords" aria-label="핵심 키워드">
            {keywords_html}
          </ul>
          <div class="hero-actions">
            <a class="btn btn-primary" href="mailto:{esc(hero["email"])}">협업 문의하기 <span aria-hidden="true">→</span></a>
            <a class="btn btn-ghost" href="#work">포트폴리오 보기</a>
          </div>
          <div class="hero-contact">
            <a href="mailto:{esc(hero["email"])}"><span class="contact-k">Email</span>{esc(hero["email"])}</a>
            <a href="{esc(hero["blog"])}" target="_blank" rel="noopener noreferrer"><span class="contact-k">Blog</span>blog.naver.com/atoz_story <span aria-hidden="true">↗</span></a>
            <a href="{esc(hero["instagram"])}" target="_blank" rel="noopener noreferrer"><span class="contact-k">Instagram</span>@hyun.a.007 <span aria-hidden="true">↗</span></a>
          </div>
        </div>
        <div class="hero-visual reveal">
          <div class="hero-photo-frame">
            <img class="hero-photo" src="{esc(hero["photo"])}" alt="김현아 프로필 사진" width="1080" height="1080" fetchpriority="high">
          </div>
          <p class="hero-photo-caption">김현아 <span>마케터 · 에디터 · 카피라이터</span></p>
          <div class="hero-stamp" aria-hidden="true">
            <span>nice to<br>meet you</span>
          </div>
        </div>
      </div>

      <div class="container hero-links reveal">
        <div class="hero-links-head">
          <span class="hero-links-label">외부 링크</span>
          <span class="hero-links-count">07</span>
        </div>
        <div class="ext-links">
            {ext_html}
        </div>
      </div>

      <div class="container">
        <nav class="hero-index" aria-label="한눈에 보기">
          <a href="#overview"><b>21</b><span>경력</span></a>
          <a href="#work"><b>18</b><span>포트폴리오 작업</span></a>
          <a href="#overview-activities"><b>07</b><span>활동 · 콘텐츠</span></a>
          <a href="#cases"><b>04</b><span>일한 방식</span></a>
        </nav>
      </div>
    </section>

    <!-- ============ 02 한눈에 보기 ============ -->
    <section class="section" id="overview">
      <div class="container">
        <div class="section-head reveal">
          <p class="eyebrow"><span class="eyebrow-line"></span><span>02</span> 한눈에 보기</p>
          <h2>이런 일들을 했어요</h2>
          <p class="section-lead">마케팅과 에디터 일부터 브랜드 마케팅, 강의, 창업까지 — 지금까지 해 온 일과 관심사, 그리고 지금 하고 있는 일을 정리했습니다.</p>
        </div>

        <div class="filter-row reveal">
          <div class="chips" role="group" aria-label="경력 분야 필터">
            {cat_chips_html}
          </div>
          <p class="filter-count" id="career-count" aria-live="polite">전체 {len(data["career"])}건</p>
        </div>

        <ol class="career-list reveal" id="career-list">
            {career_html}
        </ol>

        <div class="subhead reveal" id="overview-activities">
          <h3>저는 이런 사람이에요</h3>
          <p>평일엔 마케터, 에디터로. 주말엔 캐리어를 끌고 플리마켓에 나갑니다.</p>
        </div>
        <ul class="acts-list reveal">
            {acts_html}
        </ul>
      </div>
    </section>

    <!-- ============ 03 어떻게 일하고 있나요 ============ -->
    <section class="section section-tinted" id="approach">
      <div class="container">
        <div class="section-head reveal">
          <p class="eyebrow"><span class="eyebrow-line"></span><span>03</span> 어떻게 일하고 있나요</p>
          <h2>프리랜서이자,<br>N잡러의 형태로 일합니다.</h2>
        </div>
        <div class="approach-grid">
          <div class="approach-copy reveal">
            {working_html}
          </div>
          <aside class="values-card reveal" aria-label="일하면서 중요하게 생각하는 것들">
            <h3>일하면서 중요하게<br>생각하는 것들</h3>
            <ul class="values-list">
            {values_html}
            </ul>
          </aside>
        </div>
      </div>
    </section>

    <!-- ============ 04 그래서 어떤 작업들을 했나요 ============ -->
    <section class="section" id="cases">
      <div class="container">
        <div class="section-head reveal">
          <p class="eyebrow"><span class="eyebrow-line"></span><span>04</span> 그래서 어떤 작업들을 했나요</p>
          <h2>브랜드를 만들고,<br>콘텐츠로 고객을 움직였습니다.</h2>
        </div>
        <div class="cases-grid">
            {cases_html}
        </div>
      </div>
    </section>

    <!-- ============ 05 포트폴리오 ============ -->
    <section class="section section-dark" id="work">
      <div class="container">
        <div class="section-head reveal">
          <p class="eyebrow"><span class="eyebrow-line"></span><span>05</span> 포트폴리오</p>
          <h2>직접 만든 콘텐츠 기록</h2>
          <p class="section-lead">상세페이지, 레터, 인스타그램, 매거진, 블로그, 카피라이팅, 전자책까지 — 직접 기획하고 쓴 작업물들을 모았습니다. 카드를 누르면 작업 설명과 이미지를 볼 수 있습니다.</p>
        </div>

        <div class="filter-row reveal">
          <div class="chips chips-dark" role="group" aria-label="포트폴리오 작업 유형 필터">
            {pf_chips_html}
          </div>
          <p class="filter-count" id="work-count" aria-live="polite">전체 {len(data["portfolio"])}건</p>
        </div>

        <div class="work-grid" id="work-grid">
            {cards_html}
        </div>
      </div>
    </section>

    <!-- ============ 06 개인적으로 벌인 일들 ============ -->
    <section class="section" id="personal">
      <div class="container">
        <div class="section-head reveal">
          <p class="eyebrow"><span class="eyebrow-line"></span><span>06</span> 개인적으로 또 어떤 재미있는 일들을 벌였나요</p>
          <h2>브랜딩과 마케팅을<br>내 일에도 적용합니다.</h2>
        </div>
        <div class="personal-grid">
            {personal_html}
        </div>
      </div>
    </section>

    <!-- ============ 07 함께이야기 ============ -->
    <section class="section section-contact" id="contact">
      <div class="container contact-inner reveal">
        <p class="eyebrow"><span class="eyebrow-line"></span><span>07</span> 함께하면 좋은 일이 있어요</p>
        <h2>관심 있는 일이라면,<br>언제든지 <em>제안</em>해 주세요.</h2>
        <div class="contact-body">
          <div class="contact-copy">
            {contact_html}
          </div>
          <div class="contact-cta">
            <a class="contact-mail" href="mailto:{esc(hero["email"])}">{esc(hero["email"])} <span aria-hidden="true">→</span></a>
            <p class="contact-hint">진행 과업, 기간, 페이 등이 정리되어 있으면 협의하기 좋습니다.</p>
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer class="site-footer">
    <div class="container footer-inner">
      <div class="footer-brand">
        <p class="footer-name">글쓰는 마케터, 김현아</p>
        <p class="footer-desc">마케터 · 에디터 · 카피라이터</p>
      </div>
      <div class="footer-links">
        <a href="mailto:{esc(hero["email"])}">atoz_story@naver.com</a>
        <a href="{esc(hero["blog"])}" target="_blank" rel="noopener noreferrer">Blog ↗</a>
        <a href="{esc(hero["instagram"])}" target="_blank" rel="noopener noreferrer">Instagram ↗</a>
        <a href="#top">맨 위로 ↑</a>
      </div>
      <p class="footer-copy">© 2026 김현아. All rights reserved.</p>
    </div>
  </footer>

  <!-- ============ 포트폴리오 상세 모달 ============ -->
  <div class="modal" id="work-modal" hidden>
    <div class="modal-backdrop" data-close></div>
    <div class="modal-panel" role="dialog" aria-modal="true" aria-labelledby="modal-title" tabindex="-1">
      <div class="modal-head">
        <div>
          <p class="modal-cats" id="modal-cats"></p>
          <h2 class="modal-title" id="modal-title"></h2>
        </div>
        <button class="modal-close" type="button" data-close aria-label="닫기">×</button>
      </div>
      <div class="modal-body" id="modal-body"></div>
      <div class="modal-foot" id="modal-foot"></div>
    </div>
  </div>

  <script src="app.js" defer></script>
</body>
</html>
"""

(ROOT / "index.html").write_text(DOC, encoding="utf-8")
print("wrote index.html", len(DOC), "bytes")
