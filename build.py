"""정적 홈페이지 빌드: content/posts/<slug>/index.md -> posts/<slug>/index.html

사용법: python3 build.py
새 글은 content/posts/<slug>/index.md 에 넣고(이미지도 같은 폴더), 다시 빌드하면 됩니다.
"""
import html
import re
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import markdown
import yaml

ROOT = Path(__file__).parent
SITE = {
    "url": "https://bbhouse1027.github.io/drbosung.github.io",  # 사용자명을 drbosung으로 바꾸면 https://drbosung.github.io
    "name": "옆볼 채우는 의사 김보성 원장 칼럼",
    "tagline": "강남아이디의원 김보성 원장이 직접 쓰는 옆볼·얼굴 볼륨 이야기",
    "author": "김보성",
    "clinic": "강남아이디의원",
    "phone": "1855-0050",
    "address": "서울특별시 서초구 강남대로 437, 11층",
    "naver": "https://blog.naver.com/gnidclinc_",
}

BASE = urlparse(SITE["url"]).path.rstrip("/")  # 사이트 하위 경로 (없으면 "")

CSS = """
:root{--ink:#1f2328;--muted:#5b6470;--line:#e6e2dc;--bg:#fbfaf7;--accent:#b5523b;--card:#fff}
*{box-sizing:border-box}
body{margin:0;font-family:"Pretendard","Apple SD Gothic Neo","Noto Sans KR",system-ui,sans-serif;color:var(--ink);background:var(--bg);line-height:1.8;word-break:keep-all}
a{color:var(--accent)}
header.site,footer.site{max-width:760px;margin:0 auto;padding:28px 20px}
header.site a.brand{font-weight:700;font-size:1.05rem;color:var(--ink);text-decoration:none}
header.site p{margin:4px 0 0;color:var(--muted);font-size:.9rem}
main{max-width:760px;margin:0 auto;padding:0 20px 40px}
article h1{font-size:1.9rem;line-height:1.35;margin:.6em 0 .4em}
article h2{font-size:1.35rem;margin:2em 0 .6em;padding-top:.6em;border-top:1px solid var(--line)}
article img{max-width:100%;height:auto;border-radius:12px;display:block;margin:1.2em auto}
blockquote{margin:1.4em 0;padding:16px 20px;background:var(--card);border-left:4px solid var(--accent);border-radius:8px}
blockquote p{margin:0}
table{width:100%;border-collapse:collapse;margin:1em 0;background:var(--card);font-size:.95rem}
th,td{border:1px solid var(--line);padding:10px 12px;text-align:left;vertical-align:top}
th{background:#f3efe9}
hr{border:0;border-top:1px solid var(--line);margin:2em 0}
.meta{color:var(--muted);font-size:.9rem}
.post-list{list-style:none;padding:0}
.post-list li{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:18px 20px;margin:14px 0}
.post-list a{font-weight:700;font-size:1.1rem;color:var(--ink);text-decoration:none}
.post-list p{margin:6px 0 0;color:var(--muted);font-size:.95rem}
.profile{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:20px;margin:20px 0}
footer.site{color:var(--muted);font-size:.85rem;border-top:1px solid var(--line)}
"""


def esc(s):
    return html.escape(str(s), quote=True)


def page(title, description, canonical, body, head_extra="", og_type="website"):
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<link rel="canonical" href="{esc(canonical)}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical)}">
<meta property="og:locale" content="ko_KR">
<link rel="alternate" type="application/rss+xml" title="{esc(SITE['name'])}" href="{SITE['url']}/feed.xml">
<style>{CSS}</style>
{head_extra}
</head>
<body>
<header class="site">
  <a class="brand" href="{BASE}/">{esc(SITE['name'])}</a>
  <p>{esc(SITE['tagline'])}</p>
</header>
<main>
{body}
</main>
<footer class="site">
  <p><strong>{esc(SITE['clinic'])}</strong> · {esc(SITE['author'])} 원장 · {esc(SITE['address'])} · {esc(SITE['phone'])}</p>
  <p>모든 치료는 개인에 따라 부작용이 발생할 수 있으니 의료진과 충분히 상담한 후 신중하게 결정하시길 바랍니다.</p>
</footer>
</body>
</html>
"""


def load_posts():
    posts = []
    for md_path in sorted((ROOT / "content/posts").glob("*/index.md")):
        raw = md_path.read_text(encoding="utf-8")
        _, fm, body = raw.split("---", 2)
        meta = yaml.safe_load(fm)
        ld = re.findall(r'<script type="application/ld\+json">.*?</script>', body, re.S)
        body = re.sub(r'<!-- =====.*?-->\s*', "", body, flags=re.S)
        body = re.sub(r'<script type="application/ld\+json">.*?</script>', "", body, flags=re.S)
        meta["slug"] = md_path.parent.name
        meta["src_dir"] = md_path.parent
        meta["body_md"] = body
        meta["jsonld"] = ld
        meta["date"] = str(meta.get("date", date.today()))
        posts.append(meta)
    posts.sort(key=lambda p: p["date"], reverse=True)
    return posts


def build():
    posts = load_posts()
    out_posts = ROOT / "posts"
    if out_posts.exists():
        shutil.rmtree(out_posts)

    for p in posts:
        url = f"{SITE['url']}/posts/{p['slug']}/"
        dest = out_posts / p["slug"]
        dest.mkdir(parents=True)
        for f in p["src_dir"].iterdir():
            if f.name != "index.md":
                shutil.copy(f, dest / f.name)
        html_body = markdown.markdown(p["body_md"], extensions=["tables", "sane_lists"])
        ld = "\n".join(s.replace('"MedicalWebPage",', f'"MedicalWebPage",\n      "url": "{url}",', 1) for s in p["jsonld"])
        art = f"""<article>
<p class="meta">{esc(p['date'])} · {esc(p.get('author', SITE['author']))}</p>
{html_body}
</article>"""
        (dest / "index.html").write_text(
            page(p["title"], p["description"], url, art, head_extra=ld + f'\n<meta property="article:published_time" content="{p["date"]}">', og_type="article"),
            encoding="utf-8",
        )

    items = "\n".join(
        f'<li><a href="{BASE}/posts/{p["slug"]}/">{esc(p["title"])}</a><p>{esc(p["description"])}</p><p class="meta">{esc(p["date"])}</p></li>'
        for p in posts
    )
    home_ld = f"""<script type="application/ld+json">
{{"@context":"https://schema.org","@graph":[
 {{"@type":"WebSite","name":"{SITE['name']}","url":"{SITE['url']}/","inLanguage":"ko-KR"}},
 {{"@type":"Physician","name":"{SITE['author']}","jobTitle":"원장","worksFor":{{"@type":"MedicalClinic","name":"{SITE['clinic']}","telephone":"{SITE['phone']}","address":"{SITE['address']}"}},"sameAs":["{SITE['naver']}"]}}
]}}
</script>"""
    home = f"""<section class="profile">
<h1 style="margin-top:0;font-size:1.5rem">옆볼 채우는 의사, 김보성입니다</h1>
<p>{esc(SITE['clinic'])} 김보성 원장입니다. 옆볼꺼짐, 땅콩형 얼굴, 중안부 고민처럼 얼굴 볼륨에 관한 질문에 직접 답하는 칼럼을 씁니다.</p>
<p class="meta">네이버 블로그: <a href="{SITE['naver']}">{SITE['naver']}</a></p>
</section>
<h2>칼럼</h2>
<ul class="post-list">
{items}
</ul>"""
    (ROOT / "index.html").write_text(page(SITE["name"], SITE["tagline"], SITE["url"] + "/", home, head_extra=home_ld), encoding="utf-8")

    urls = [SITE["url"] + "/"] + [f"{SITE['url']}/posts/{p['slug']}/" for p in posts]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(f"  <url><loc>{u}</loc></url>" for u in urls)
        + "\n</urlset>\n",
        encoding="utf-8",
    )
    (ROOT / "robots.txt").write_text(
        "# 검색엔진과 AI 검색 크롤러 모두 허용\nUser-agent: *\nAllow: /\n\n"
        + "".join(f"User-agent: {b}\nAllow: /\n\n" for b in ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "PerplexityBot", "Google-Extended", "Yeti"])
        + f"Sitemap: {SITE['url']}/sitemap.xml\n",
        encoding="utf-8",
    )
    (ROOT / "llms.txt").write_text(
        f"# {SITE['name']}\n\n> {SITE['tagline']}. 작성자: {SITE['clinic']} {SITE['author']} 원장 ({SITE['address']}, {SITE['phone']}).\n\n## 칼럼\n\n"
        + "\n".join(f"- [{p['title']}]({SITE['url']}/posts/{p['slug']}/): {p['description']}" for p in posts)
        + "\n",
        encoding="utf-8",
    )
    rss_items = "\n".join(
        f"<item><title>{esc(p['title'])}</title><link>{SITE['url']}/posts/{p['slug']}/</link><guid>{SITE['url']}/posts/{p['slug']}/</guid><description>{esc(p['description'])}</description><pubDate>{p['date']}</pubDate></item>"
        for p in posts
    )
    (ROOT / "feed.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{esc(SITE["name"])}</title><link>{SITE["url"]}/</link><description>{esc(SITE["tagline"])}</description><language>ko</language>\n{rss_items}\n</channel></rss>\n',
        encoding="utf-8",
    )
    (ROOT / ".nojekyll").write_text("")
    print(f"built {len(posts)} post(s)")


if __name__ == "__main__":
    build()
