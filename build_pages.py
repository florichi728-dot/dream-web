# dreams.js 를 읽어 상징별 페이지(dream/<id>/), 사전 목록(dream/), sitemap.xml 을 만듭니다.
# 사전을 고친 뒤 `python build_pages.py` 를 다시 실행하세요.
import json, os, html, datetime

BASE = "https://florichi728-dot.github.io/dream-web/"
SITE = "별들에게 물어봐"
D = [json.loads(l.rstrip(",")) for l in open("dreams.js", encoding="utf-8").read().split("\n") if l.startswith("{")]
BY = {e["id"]: e for e in D}
CATS = [
    ("동물", "pig snake dog cat tiger dragon fish bird bug cow horse rabbit mouse bear monkey lion elephant turtle frog spider butterfly bee whale shark chicken crow"),
    ("자연", "water fire flower fruit mountain tree sun moon star rainbow snow earthquake wind thunder"),
    ("사람·몸", "tooth ancestor blood death baby ex celebrity hair family police military thief ghost"),
    ("장소·이동", "house car bridge stairs elevator door-key school workplace hospital market_shop train_subway bus boat airplane bicycle travel moving_home"),
    ("물건·음식", "money poop mirror shoes clothes bag ring makeup food_meal rice rice_cake meat alcohol vegetables gold_jewelry wallet mobile_phone computer book letter_gift"),
    ("일·감정", "late chase fall fly exam wedding lost bath_shower fight crying laughter singing_dancing sports grave_funeral kiss_date"),
]
ids = [i for _, s in CATS for i in s.split()]
assert sorted(ids) == sorted(BY), (set(BY) - set(ids), set(ids) - set(BY), [i for i in ids if ids.count(i) > 1])
CAT = {i: (n, s.split()) for n, s in CATS for i in s.split()}
esc = html.escape

def page(path, title, desc, body, up):
    url = BASE + path
    out = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)} · {SITE}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#0d0e20">
<meta property="og:type" content="article">
<meta property="og:locale" content="ko_KR">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{BASE}og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="별들에게 물어봐 · 오늘의 꿈해몽">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{up}page.css">
</head>
<body>
<div class="wrap">
<nav><a href="{up}">✦ {SITE}</a><a href="{up}dream/">꿈 사전</a></nav>
{body}
<footer>본 해몽은 전통 상징과 일상 심리를 가볍게 엮은 참고 콘텐츠예요.</footer>
</div>
</body>
</html>
'''
    os.makedirs(path or ".", exist_ok=True)
    open(path + "index.html", "w", encoding="utf-8", newline="\n").write(out)

for e in D:
    cat, mates = CAT[e["id"]]
    k = mates.index(e["id"])
    near = [BY[mates[(k + n) % len(mates)]] for n in range(1, 7)]
    cases = "".join(f'<section class="card" id="s{n}"><h2>{esc(c["label"])}</h2><p>{esc(c["text"])}</p></section>' for n, c in enumerate(e["cases"], 1))
    toc = "".join(f'<a href="#s{n}">{esc(c["label"])}</a>' for n, c in enumerate(e["cases"], 1)) if len(e["cases"]) > 3 else ""
    ones = "".join(f'<dt>{n}</dt><dd>{esc(e["one"][m])}</dd>' for m, n in (("busy", "마감·일정이 몰려 있다면"), ("people", "사람 관계가 걸린다면"), ("change", "진로를 고민 중이라면")))
    links = "".join(f'<a href="../{x["id"]}/">{x["icon"]} {esc(x["title"])}</a>' for x in near)
    body = f'''<header><div class="icon" aria-hidden="true">{e["icon"]}</div><h1>{esc(e["title"])} 해몽</h1><span class="badge">{esc(e["badge"])}</span></header>
<section class="card"><h2>전통 상징</h2><p>{esc(e["trad"])}</p></section>
<nav class="toc">{toc}</nav>
{cases}
<section class="card"><h2>요즘 고민별 한 줄</h2><dl>{ones}</dl></section>
<a class="cta" href="../../">✦ 내 꿈 직접 풀어 보기</a>
<section class="links"><h2>{esc(cat)} 꿈 더 보기</h2>{links}<a href="../">전체 꿈 사전 ›</a></section>'''
    desc = f'{e["title"]} 해몽. {", ".join(c["label"] for c in e["cases"][:3] + e["cases"][3:8])} 상황별 풀이를 확인해 보세요.'
    page(f'dream/{e["id"]}/', f'{e["title"]} 해몽', desc, body, "../../")

body = f'<header><h1>꿈 사전</h1><p>꿈에 나온 상징 {len(D)}가지를 찾아보세요.</p></header>'
for n, s in CATS:
    body += f'<section class="links"><h2>{n}</h2>' + "".join(f'<a href="{i}/">{BY[i]["icon"]} {esc(BY[i]["title"])}</a>' for i in s.split()) + "</section>"
body += '<a class="cta" href="../">✦ 내 꿈 직접 풀어 보기</a>'
page("dream/", "꿈해몽 사전", f"동물·자연·사람·장소 등 꿈 상징 {len(D)}가지의 상황별 해몽을 모았어요.", body, "../")

urls = [BASE, BASE + "dream/"] + [f'{BASE}dream/{e["id"]}/' for e in D]
today = datetime.date.today().isoformat()
open("sitemap.xml", "w", encoding="utf-8", newline="\n").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
print(len(D), "pages,", len(urls), "urls")
