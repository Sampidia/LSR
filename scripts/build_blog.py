import json
import os
import re
import shutil
from pathlib import Path

ROOT = Path.cwd()
PUBLIC_BLOG_DIR = ROOT / 'public' / 'blog'
DIST_BLOG_DIR = ROOT / 'dist' / 'blog'
PUBLIC_IMG_DIR = ROOT / 'public' / 'assets' / 'blog'
DIST_IMG_DIR = ROOT / 'dist' / 'assets' / 'blog'
SITE_URL = 'https://lsr.sampidia.com'

# Parse BLOG_POSTS from scripts/blog-posts-data.mjs
raw = (ROOT / 'scripts' / 'blog-posts-data.mjs').read_text(encoding='utf-8')

def extract_posts(src: str):
    posts = []
    # Split each post object by "\n  {\n    slug:"
    blocks = re.split(r'\n  \{\n    slug:', src)[1:]
    for idx, blk in enumerate(blocks):
        blk = '    slug:' + blk
        def get_str(key):
            m = re.search(rf"{key}:\s*'((?:\\'|[^'])*)'", blk)
            return m.group(1).replace("\\'", "'") if m else ''
        def get_backtick(key):
            m = re.search(rf"{key}:\s*`([\s\S]*?)`", blk)
            return m.group(1).strip() if m else ''
        def get_list(key):
            m = re.search(rf"{key}:\s*\[([\s\S]*?)\]", blk)
            if not m:
                return []
            return [x.replace("\\'", "'") for x in re.findall(r"'((?:\\'|[^'])*)'", m.group(1))]
        def get_faqs():
            m = re.search(r"faqs:\s*\[([\s\S]*?)\]\s*\n  \}", blk)
            if not m:
                m = re.search(r"faqs:\s*\[([\s\S]*?)\]", blk)
            if not m:
                return []
            faqs = []
            for qm in re.finditer(r"q:\s*'((?:\\'|[^'])*)',\s*a:\s*'((?:\\'|[^'])*)'", m.group(1)):
                faqs.append({'q': qm.group(1).replace("\\'", "'"), 'a': qm.group(2).replace("\\'", "'")})
            return faqs

        posts.append({
            'slug': get_str('slug'),
            'title': get_str('title'),
            'metaTitle': get_str('metaTitle'),
            'metaDescription': get_str('metaDescription'),
            'category': get_str('category'),
            'datePublished': get_str('datePublished'),
            'dateModified': get_str('dateModified'),
            'readTime': get_str('readTime'),
            'image': get_str('image'),
            'imageAlt': get_str('imageAlt'),
            'imageCaption': get_str('imageCaption'),
            'excerpt': get_str('excerpt'),
            'quickAnswer': get_str('quickAnswer'),
            'quickBullets': get_list('quickBullets'),
            'bodyHtml': get_backtick('bodyHtml'),
            'faqs': get_faqs(),
        })
    return posts

BLOG_POSTS = extract_posts(raw)

AD_728X90 = """
<div class="ad-slot ad-desktop-728" data-ad-key="b9e6f3bd29d22d1fa424821a8efd89e7" data-ad-width="728" data-ad-height="90">
  <div class="ad-label">Advertisement</div>
</div>"""

AD_320X50 = """
<div class="ad-slot ad-mobile-320" data-ad-key="1e8607ee50b123bfe0caba9264072542" data-ad-width="320" data-ad-height="50">
  <div class="ad-label">Advertisement</div>
</div>"""

AD_468X60 = """
<div class="ad-slot ad-desktop-468" data-ad-key="a17715ea07b1b1610aa56994fd732a79" data-ad-width="468" data-ad-height="60">
  <div class="ad-label">Advertisement</div>
</div>"""

AD_160X600 = """
<div class="ad-slot" data-ad-key="944f71b25855f80a7f4d96a5c74de298" data-ad-width="160" data-ad-height="600">
  <div class="ad-label">Sponsored</div>
</div>"""

AD_160X300 = """
<div class="ad-slot" data-ad-key="1ec3f7bb3db906aeadbc24e1e080028d" data-ad-width="160" data-ad-height="300">
  <div class="ad-label">Sponsored</div>
</div>"""

AD_300X250 = """
<div class="ad-slot" data-ad-key="d63c5535d695dc8fc37ba5d09d406934" data-ad-width="300" data-ad-height="250">
  <div class="ad-label">Advertisement</div>
</div>"""

AD_NATIVE = """
<div class="ad-native-wrap">
  <div class="ad-label">Recommended</div>
  <script async fetchpriority="high" data-cfasync="false" src="https://bauval.org/21/76723116ca7089c7b3bd074e2fd88c3f"></script>
  <div id="container-76723116ca7089c7b3bd074e2fd88c3f"></div>
</div>"""

AD_SOCIAL_AND_POPUNDER = """
<section class="ad-formats-section" aria-label="Sponsored Ad Formats">
  <div class="ad-format-card">
    <h3>Social Ads</h3>
    <p>Interactive partner highlights &amp; updates</p>
    <script data-cfasync="false" src="https://bauval.org/14/b81774a4b961b1fd12fb56c0638e7784"></script>
  </div>
  <div class="ad-format-card">
    <h3>Popunder Ads</h3>
    <p>Featured sponsor offers</p>
    <script data-cfasync="false" src="https://abscloud.org/1/9fc5c28d296cf255dc1baaca33663b8e"></script>
  </div>
</section>"""

AD_SEQUENTIAL_LOADER = """
<script>
  (function () {
    const slots = Array.from(document.querySelectorAll('.ad-slot[data-ad-key]'))
      .filter((el) => el.offsetParent !== null);
    let idx = 0;
    function loadNext() {
      if (idx >= slots.length) return;
      const slot = slots[idx++];
      const key = slot.getAttribute('data-ad-key');
      const width = Number(slot.getAttribute('data-ad-width'));
      const height = Number(slot.getAttribute('data-ad-height'));
      window.atOptions = {
        key: key,
        format: 'iframe',
        height: height,
        width: width,
        params: {}
      };
      const s = document.createElement('script');
      s.setAttribute('data-cfasync', 'false');
      s.src = 'https://bauval.org/22/' + key;
      let done = false;
      const finish = () => {
        if (done) return;
        done = true;
        loadNext();
      };
      s.onload = finish;
      s.onerror = finish;
      setTimeout(finish, 2500);
      slot.appendChild(s);
    }
    loadNext();
  })();
</script>"""

def esc(s: str) -> str:
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def render_nav() -> str:
    return """
  <header class="site-nav">
    <div class="nav-inner">
      <a href="/" class="nav-brand">
        <span>LAGOS STREET RACE</span>
        <span class="nav-badge">Blog</span>
      </a>
      <nav class="nav-links" aria-label="Primary Navigation">
        <a href="/blog" class="active">All Articles</a>
        <a href="/garage.html">Garage</a>
        <a href="/about.html">About</a>
        <a href="/" class="nav-cta">Play Game</a>
      </nav>
    </div>
  </header>"""

def render_footer() -> str:
    return f"""
  {AD_SOCIAL_AND_POPUNDER}
  <footer class="site-footer">
    <div>&copy; 2026 Lagos Street Race &bull; Built in Lagos, Nigeria</div>
    <div class="footer-links">
      <a href="/">Play Now</a>
      <a href="/blog">Blog</a>
      <a href="/garage.html">Garage</a>
      <a href="/about.html">About</a>
      <a href="/privacy.html">Privacy</a>
      <a href="/terms.html">Terms</a>
    </div>
  </footer>
  {AD_SEQUENTIAL_LOADER}"""

def render_grid_page() -> str:
    categories = ['All'] + list(dict.fromkeys(p['category'] for p in BLOG_POSTS))
    canonical = f"{SITE_URL}/blog"
    og_image = f"{SITE_URL}{BLOG_POSTS[0]['image']}"

    schema_graph = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'CollectionPage',
                '@id': canonical,
                'url': canonical,
                'name': 'Lagos Street Race Blog — Racing Games & African Game Development',
                'description': 'In-depth guides on 3D WebGL racing games, Nigerian game development, Lagos traffic AI, and African indie studios in 2026.',
                'isPartOf': {'@id': f"{SITE_URL}/#website"},
            },
            {
                '@type': 'ItemList',
                'itemListElement': [
                    {
                        '@type': 'ListItem',
                        'position': i + 1,
                        'url': f"{SITE_URL}/blog/{p['slug']}",
                        'name': p['title'],
                    }
                    for i, p in enumerate(BLOG_POSTS)
                ],
            },
        ],
    }

    cards = []
    for idx, p in enumerate(BLOG_POSTS):
        search_str = esc((p['title'] + ' ' + p['excerpt'] + ' ' + p['category']).lower())
        loading = 'eager' if idx < 3 else 'lazy'
        cards.append(f"""    <article class="post-card" data-category="{esc(p['category'])}" data-search="{search_str}">
      <a href="/blog/{p['slug']}" class="post-thumb">
        <img src="{p['image']}" alt="{esc(p['imageAlt'])}" loading="{loading}" width="1280" height="720">
      </a>
      <div class="post-body">
        <div class="post-meta">
          <span class="cat-pill">{esc(p['category'])}</span>
          <time datetime="{p['datePublished']}">{p['datePublished']}</time>
          <span>&bull; {esc(p['readTime'])}</span>
        </div>
        <h2 class="post-title"><a href="/blog/{p['slug']}">{esc(p['title'])}</a></h2>
        <p class="post-excerpt">{esc(p['excerpt'])}</p>
        <a href="/blog/{p['slug']}" class="read-more">Read Article &rarr;</a>
      </div>
    </article>""")

    pills = [
        f'<button type="button" class="filter-btn {"active" if i == 0 else ""}" data-filter="{esc(c)}">{esc(c)}</button>'
        for i, c in enumerate(categories)
    ]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Blog — Racing Games &amp; Game Development in Nigeria &amp; Africa | Lagos Street Race</title>
  <meta name="description" content="Explore 15 in-depth 2026 articles on 3D WebGL racing games, game development in Nigeria and Africa, Lagos traffic AI, and indie studio growth.">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Lagos Street Race Blog — Racing Games &amp; African Game Dev">
  <meta property="og:description" content="Guides, engineering breakdowns, and industry insights on racing games and game development in Nigeria and Africa.">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og_image}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Lagos Street Race Blog — Racing Games &amp; African Game Dev">
  <meta name="twitter:description" content="Guides, engineering breakdowns, and industry insights on racing games and game development in Nigeria and Africa.">
  <meta name="twitter:image" content="{og_image}">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32-DQ1sWQGl.png">
  <link rel="stylesheet" href="/assets/blog/blog.css?v=1">
  <script type="application/ld+json">{json.dumps(schema_graph)}</script>
</head>
<body>
  {render_nav()}

  <div class="page-shell">
    <aside class="ad-rail" aria-label="Left Sidebar Advertisement">
      {AD_160X600}
    </aside>

    <main class="main-col grid-col">
      {AD_728X90}
      {AD_320X50}

      <section class="blog-hero">
        <span class="hero-kicker">Editorial &amp; Engineering Hub &bull; 2026 Edition</span>
        <h1>Racing Games &amp; Game Development in Nigeria &amp; Africa</h1>
        <p>Deep dives into Three.js WebGL performance, Third Mainland Bridge track design, Nigerian game studios, and arcade racing mechanics.</p>
        <div class="filter-bar">
          <div class="filter-pills" role="group" aria-label="Filter articles by category">
            {''.join(pills)}
          </div>
          <input type="search" id="blogSearch" class="search-input" placeholder="Search articles..." aria-label="Search blog articles">
        </div>
      </section>

      {AD_468X60}

      <section class="blog-grid" id="blogGrid" aria-label="Blog Articles">
        {''.join(cards)}
      </section>

      {AD_NATIVE}
      {AD_300X250}
    </main>

    <aside class="ad-rail" aria-label="Right Sidebar Advertisement">
      {AD_160X300}
    </aside>
  </div>

  {render_footer()}

  <script>
    (function () {{
      const buttons = document.querySelectorAll('.filter-btn');
      const cards = document.querySelectorAll('.post-card');
      const searchInput = document.getElementById('blogSearch');
      let currentCat = 'All';

      function applyFilters() {{
        const q = (searchInput.value || '').trim().toLowerCase();
        cards.forEach((card) => {{
          const cat = card.getAttribute('data-category');
          const text = card.getAttribute('data-search') || '';
          const matchCat = currentCat === 'All' || cat === currentCat;
          const matchSearch = !q || text.includes(q);
          card.style.display = matchCat && matchSearch ? 'flex' : 'none';
        }});
      }}

      buttons.forEach((btn) => {{
        btn.addEventListener('click', () => {{
          buttons.forEach((b) => b.classList.remove('active'));
          btn.classList.add('active');
          currentCat = btn.getAttribute('data-filter');
          applyFilters();
        }});
      }});

      searchInput.addEventListener('input', applyFilters);
    }})();
  </script>
</body>
</html>"""

def render_post_page(post: dict, idx: int) -> str:
    canonical = f"{SITE_URL}/blog/{post['slug']}"
    og_image = f"{SITE_URL}{post['image']}"
    related = [p for p in BLOG_POSTS if p['slug'] != post['slug']][:3]

    schema_graph = {
        '@context': 'https://schema.org',
        '@graph': [
            {
                '@type': 'BlogPosting',
                '@id': f"{canonical}#article",
                'mainEntityOfPage': {'@type': 'WebPage', '@id': canonical},
                'headline': post['title'],
                'description': post['metaDescription'],
                'image': [og_image],
                'datePublished': post['datePublished'],
                'dateModified': post['dateModified'],
                'author': {'@type': 'Organization', 'name': 'Lagos Street Race Editorial', 'url': SITE_URL},
                'publisher': {
                    '@type': 'Organization',
                    'name': 'Lagos Street Race',
                    'url': SITE_URL,
                    'logo': {'@type': 'ImageObject', 'url': f"{SITE_URL}/assets/favicon-64-Ckz-V5wt.png"},
                },
                'articleSection': post['category'],
            },
            {
                '@type': 'BreadcrumbList',
                'itemListElement': [
                    {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE_URL},
                    {'@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': f"{SITE_URL}/blog"},
                    {'@type': 'ListItem', 'position': 3, 'name': post['title'], 'item': canonical},
                ],
            },
            {
                '@type': 'FAQPage',
                'mainEntity': [
                    {
                        '@type': 'Question',
                        'name': f['q'],
                        'acceptedAnswer': {'@type': 'Answer', 'text': f['a']},
                    }
                    for f in post['faqs']
                ],
            },
        ],
    }

    bullets_html = '\n'.join(f'<li>{esc(b)}</li>' for b in post['quickBullets'])
    faqs_html = '\n'.join(
        f'<div class="faq-item"><h3>{esc(f["q"])}</h3><p>{esc(f["a"])}</p></div>'
        for f in post['faqs']
    )
    related_html = '\n'.join(
        f'<a href="/blog/{r["slug"]}" class="related-link"><small>{esc(r["category"])}</small><strong>{esc(r["title"])}</strong></a>'
        for r in related
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(post['metaTitle'])}</title>
  <meta name="description" content="{esc(post['metaDescription'])}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="{esc(post['title'])}">
  <meta property="og:description" content="{esc(post['metaDescription'])}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og_image}">
  <meta property="article:published_time" content="{post['datePublished']}">
  <meta property="article:modified_time" content="{post['dateModified']}">
  <meta property="article:section" content="{esc(post['category'])}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{esc(post['title'])}">
  <meta name="twitter:description" content="{esc(post['metaDescription'])}">
  <meta name="twitter:image" content="{og_image}">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32-DQ1sWQGl.png">
  <link rel="stylesheet" href="/assets/blog/blog.css?v=1">
  <script type="application/ld+json">{json.dumps(schema_graph)}</script>
</head>
<body>
  {render_nav()}

  <div class="page-shell">
    <aside class="ad-rail" aria-label="Left Sidebar Advertisement">
      {AD_160X600}
    </aside>

    <main class="main-col article-col">
      {AD_728X90}
      {AD_320X50}

      <article class="article-card">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a>
          <span>/</span>
          <a href="/blog">Blog</a>
          <span>/</span>
          <span>{esc(post['category'])}</span>
        </nav>

        <header class="article-header">
          <div class="post-meta">
            <span class="cat-pill">{esc(post['category'])}</span>
            <time datetime="{post['datePublished']}">Published {post['datePublished']}</time>
            <span>&bull; Updated {post['dateModified']}</span>
            <span>&bull; {esc(post['readTime'])}</span>
          </div>
          <h1>{esc(post['title'])}</h1>
        </header>

        <figure class="article-hero-figure">
          <img src="{post['image']}" alt="{esc(post['imageAlt'])}" loading="eager" fetchpriority="high" width="1280" height="720">
          <figcaption>{esc(post['imageCaption'])}</figcaption>
        </figure>

        {AD_468X60}

        <section class="ai-summary-box" aria-label="Key Takeaways">
          <div class="ai-summary-title">Key Takeaways &amp; Quick Answer</div>
          <p>{esc(post['quickAnswer'])}</p>
          <ul>
            {bullets_html}
          </ul>
        </section>

        <div class="article-content">
          {post['bodyHtml']}
        </div>

        {AD_300X250}
        {AD_NATIVE}

        <section class="faq-section" aria-label="Frequently Asked Questions">
          <h2>Frequently Asked Questions</h2>
          {faqs_html}
        </section>

        <section class="related-box" aria-label="Related Articles">
          <h2>More from Lagos Street Race Blog</h2>
          <div class="related-grid">
            {related_html}
          </div>
        </section>
      </article>
    </main>

    <aside class="ad-rail" aria-label="Right Sidebar Advertisement">
      {AD_160X300}
    </aside>
  </div>

  {render_footer()}
</body>
</html>"""

def render_sitemap() -> str:
    static_pages = [
        ('/', '2026-12-23', 'weekly', '1.0'),
        ('/blog', '2026-12-23', 'weekly', '0.9'),
        ('/garage.html', '2026-10-31', 'monthly', '0.7'),
        ('/hangar.html', '2026-10-27', 'monthly', '0.7'),
        ('/about.html', '2026-10-30', 'monthly', '0.5'),
        ('/privacy.html', '2026-10-30', 'yearly', '0.3'),
        ('/terms.html', '2026-10-30', 'yearly', '0.3'),
    ]
    urls = []
    for path_str, lastmod, changefreq, priority in static_pages:
        urls.append(
            f"  <url>\n"
            f"    <loc>{SITE_URL}{path_str}</loc>\n"
            f"    <lastmod>{lastmod}</lastmod>\n"
            f"    <changefreq>{changefreq}</changefreq>\n"
            f"    <priority>{priority}</priority>\n"
            f"  </url>"
        )
    for post in BLOG_POSTS:
        urls.append(
            f"  <url>\n"
            f"    <loc>{SITE_URL}/blog/{post['slug']}</loc>\n"
            f"    <lastmod>{post['dateModified']}</lastmod>\n"
            f"    <changefreq>monthly</changefreq>\n"
            f"    <priority>0.8</priority>\n"
            f"  </url>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + '\n'.join(urls)
        + '\n</urlset>\n'
    )

def render_robots() -> str:
    return (
        "User-agent: *\n"
        "Allow: /\n\n"
        f"Sitemap: {SITE_URL}/sitemap.xml\n"
    )

def write_out(rel_path: str, content: str):
    for base in (PUBLIC_BLOG_DIR, DIST_BLOG_DIR):
        target = base / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding='utf-8')

def write_root_out(filename: str, content: str):
    for base in (ROOT / 'public', ROOT / 'dist'):
        target = base / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding='utf-8')

write_out('index.html', render_grid_page())
for i, post in enumerate(BLOG_POSTS):
    write_out(f"{post['slug']}/index.html", render_post_page(post, i))

write_root_out('sitemap.xml', render_sitemap())
write_root_out('robots.txt', render_robots())

DIST_IMG_DIR.mkdir(parents=True, exist_ok=True)
if PUBLIC_IMG_DIR.exists():
    for f in PUBLIC_IMG_DIR.iterdir():
        if f.is_file():
            shutil.copy2(f, DIST_IMG_DIR / f.name)

print(f"Generated /blog grid + {len(BLOG_POSTS)} blog posts into public/blog and dist/blog.")

