import fs from 'node:fs';
import path from 'node:path';
import { BLOG_POSTS, SITE_URL } from './blog-posts-data.mjs';

const ROOT = process.cwd();
const PUBLIC_BLOG_DIR = path.join(ROOT, 'public', 'blog');
const DIST_BLOG_DIR = path.join(ROOT, 'dist', 'blog');
const PUBLIC_IMG_DIR = path.join(ROOT, 'public', 'assets', 'blog');
const DIST_IMG_DIR = path.join(ROOT, 'dist', 'assets', 'blog');

// All Adsterra ad units (sequential viewport-aware loader prevents atOptions collisions & hidden impressions)
const AD_728X90 = `
<div class="ad-slot ad-desktop-728" data-ad-key="b9e6f3bd29d22d1fa424821a8efd89e7" data-ad-width="728" data-ad-height="90">
  <div class="ad-label">Advertisement</div>
</div>`;

const AD_320X50 = `
<div class="ad-slot ad-mobile-320" data-ad-key="1e8607ee50b123bfe0caba9264072542" data-ad-width="320" data-ad-height="50">
  <div class="ad-label">Advertisement</div>
</div>`;

const AD_468X60 = `
<div class="ad-slot ad-desktop-468" data-ad-key="a17715ea07b1b1610aa56994fd732a79" data-ad-width="468" data-ad-height="60">
  <div class="ad-label">Advertisement</div>
</div>`;

const AD_160X600 = `
<div class="ad-slot" data-ad-key="944f71b25855f80a7f4d96a5c74de298" data-ad-width="160" data-ad-height="600">
  <div class="ad-label">Sponsored</div>
</div>`;

const AD_160X300 = `
<div class="ad-slot" data-ad-key="1ec3f7bb3db906aeadbc24e1e080028d" data-ad-width="160" data-ad-height="300">
  <div class="ad-label">Sponsored</div>
</div>`;

const AD_300X250 = `
<div class="ad-slot" data-ad-key="d63c5535d695dc8fc37ba5d09d406934" data-ad-width="300" data-ad-height="250">
  <div class="ad-label">Advertisement</div>
</div>`;

const AD_NATIVE = `
<div class="ad-native-wrap">
  <div class="ad-label">Recommended</div>
  <script async fetchpriority="high" data-cfasync="false" src="https://bauval.org/21/76723116ca7089c7b3bd074e2fd88c3f"></script>
  <div id="container-76723116ca7089c7b3bd074e2fd88c3f"></div>
</div>`;

const AD_SOCIAL_AND_POPUNDER = `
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
</section>`;

const AD_SEQUENTIAL_LOADER = `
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
</script>`;

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function renderNav(active = 'blog') {
  return `
  <header class="site-nav">
    <div class="nav-inner">
      <a href="/" class="nav-brand">
        <span>LAGOS STREET RACE</span>
        <span class="nav-badge">Blog</span>
      </a>
      <nav class="nav-links" aria-label="Primary Navigation">
        <a href="/blog" class="${active === 'blog' ? 'active' : ''}">All Articles</a>
        <a href="/garage.html">Garage</a>
        <a href="/about.html">About</a>
        <a href="/" class="nav-cta">Play Game</a>
      </nav>
    </div>
  </header>`;
}

function renderFooter() {
  return `
  ${AD_SOCIAL_AND_POPUNDER}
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
  ${AD_SEQUENTIAL_LOADER}`;
}

function renderBlogGridPage() {
  const categories = ['All', ...new Set(BLOG_POSTS.map((p) => p.category))];
  const canonical = `${SITE_URL}/blog`;
  const ogImage = `${SITE_URL}${BLOG_POSTS[0].image}`;

  const schemaGraph = {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'CollectionPage',
        '@id': canonical,
        'url': canonical,
        'name': 'Lagos Street Race Blog — Racing Games & African Game Development',
        'description': 'In-depth guides on 3D WebGL racing games, Nigerian game development, Lagos traffic AI, and African indie studios in 2026.',
        'isPartOf': { '@id': `${SITE_URL}/#website` }
      },
      {
        '@type': 'ItemList',
        'itemListElement': BLOG_POSTS.map((p, idx) => ({
          '@type': 'ListItem',
          'position': idx + 1,
          'url': `${SITE_URL}/blog/${p.slug}`,
          'name': p.title
        }))
      }
    ]
  };

  const cardsHtml = BLOG_POSTS.map(
    (p, idx) => `
    <article class="post-card" data-category="${escapeHtml(p.category)}" data-search="${escapeHtml((p.title + ' ' + p.excerpt + ' ' + p.category).toLowerCase())}">
      <a href="/blog/${p.slug}" class="post-thumb">
        <img src="${p.image}" alt="${escapeHtml(p.imageAlt)}" loading="${idx < 3 ? 'eager' : 'lazy'}" width="1280" height="720">
      </a>
      <div class="post-body">
        <div class="post-meta">
          <span class="cat-pill">${escapeHtml(p.category)}</span>
          <time datetime="${p.datePublished}">${p.datePublished}</time>
          <span>&bull; ${escapeHtml(p.readTime)}</span>
        </div>
        <h2 class="post-title"><a href="/blog/${p.slug}">${escapeHtml(p.title)}</a></h2>
        <p class="post-excerpt">${escapeHtml(p.excerpt)}</p>
        <a href="/blog/${p.slug}" class="read-more">Read Article &rarr;</a>
      </div>
    </article>`
  ).join('\n');

  const pillsHtml = categories
    .map(
      (cat, idx) =>
        `<button type="button" class="filter-btn ${idx === 0 ? 'active' : ''}" data-filter="${escapeHtml(cat)}">${escapeHtml(cat)}</button>`
    )
    .join('\n');

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Blog — Racing Games &amp; Game Development in Nigeria &amp; Africa | Lagos Street Race</title>
  <meta name="description" content="Explore 15 in-depth 2026 articles on 3D WebGL racing games, game development in Nigeria and Africa, Lagos traffic AI, and indie studio growth.">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <link rel="canonical" href="${canonical}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="Lagos Street Race Blog — Racing Games &amp; African Game Dev">
  <meta property="og:description" content="Guides, engineering breakdowns, and industry insights on racing games and game development in Nigeria and Africa.">
  <meta property="og:url" content="${canonical}">
  <meta property="og:image" content="${ogImage}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="Lagos Street Race Blog — Racing Games &amp; African Game Dev">
  <meta name="twitter:description" content="Guides, engineering breakdowns, and industry insights on racing games and game development in Nigeria and Africa.">
  <meta name="twitter:image" content="${ogImage}">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32-DQ1sWQGl.png">
  <link rel="stylesheet" href="/assets/blog/blog.css?v=1">
  <script type="application/ld+json">${JSON.stringify(schemaGraph)}</script>
</head>
<body>
  ${renderNav('blog')}

  <div class="page-shell">
    <aside class="ad-rail" aria-label="Left Sidebar Advertisement">
      ${AD_160X600}
    </aside>

    <main class="main-col grid-col">
      ${AD_728X90}
      ${AD_320X50}

      <section class="blog-hero">
        <span class="hero-kicker">Editorial &amp; Engineering Hub &bull; 2026 Edition</span>
        <h1>Racing Games &amp; Game Development in Nigeria &amp; Africa</h1>
        <p>Deep dives into Three.js WebGL performance, Third Mainland Bridge track design, Nigerian game studios, and arcade racing mechanics.</p>
        <div class="filter-bar">
          <div class="filter-pills" role="group" aria-label="Filter articles by category">
            ${pillsHtml}
          </div>
          <input type="search" id="blogSearch" class="search-input" placeholder="Search articles..." aria-label="Search blog articles">
        </div>
      </section>

      ${AD_468X60}

      <section class="blog-grid" id="blogGrid" aria-label="Blog Articles">
        ${cardsHtml}
      </section>

      ${AD_NATIVE}
      ${AD_300X250}
    </main>

    <aside class="ad-rail" aria-label="Right Sidebar Advertisement">
      ${AD_160X300}
    </aside>
  </div>

  ${renderFooter()}

  <script>
    (function () {
      const buttons = document.querySelectorAll('.filter-btn');
      const cards = document.querySelectorAll('.post-card');
      const searchInput = document.getElementById('blogSearch');
      let currentCat = 'All';

      function applyFilters() {
        const q = (searchInput.value || '').trim().toLowerCase();
        cards.forEach((card) => {
          const cat = card.getAttribute('data-category');
          const text = card.getAttribute('data-search') || '';
          const matchCat = currentCat === 'All' || cat === currentCat;
          const matchSearch = !q || text.includes(q);
          card.style.display = matchCat && matchSearch ? 'flex' : 'none';
        });
      }

      buttons.forEach((btn) => {
        btn.addEventListener('click', () => {
          buttons.forEach((b) => b.classList.remove('active'));
          btn.classList.add('active');
          currentCat = btn.getAttribute('data-filter');
          applyFilters();
        });
      });

      searchInput.addEventListener('input', applyFilters);
    })();
  </script>
</body>
</html>`;
}

function renderBlogPostPage(post, index) {
  const canonical = `${SITE_URL}/blog/${post.slug}`;
  const ogImage = `${SITE_URL}${post.image}`;

  // Pick 3 related posts
  const related = BLOG_POSTS.filter((p) => p.slug !== post.slug).slice(0, 3);

  const schemaGraph = {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'BlogPosting',
        '@id': `${canonical}#article`,
        'mainEntityOfPage': { '@type': 'WebPage', '@id': canonical },
        'headline': post.title,
        'description': post.metaDescription,
        'image': [ogImage],
        'datePublished': post.datePublished,
        'dateModified': post.dateModified,
        'author': {
          '@type': 'Organization',
          'name': 'Lagos Street Race Editorial',
          'url': SITE_URL
        },
        'publisher': {
          '@type': 'Organization',
          'name': 'Lagos Street Race',
          'url': SITE_URL,
          'logo': {
            '@type': 'ImageObject',
            'url': `${SITE_URL}/assets/favicon-64-Ckz-V5wt.png`
          }
        },
        'articleSection': post.category
      },
      {
        '@type': 'BreadcrumbList',
        'itemListElement': [
          { '@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE_URL },
          { '@type': 'ListItem', 'position': 2, 'name': 'Blog', 'item': `${SITE_URL}/blog` },
          { '@type': 'ListItem', 'position': 3, 'name': post.title, 'item': canonical }
        ]
      },
      {
        '@type': 'FAQPage',
        'mainEntity': post.faqs.map((f) => ({
          '@type': 'Question',
          'name': f.q,
          'acceptedAnswer': {
            '@type': 'Answer',
            'text': f.a
          }
        }))
      }
    ]
  };

  const quickBulletsHtml = post.quickBullets.map((b) => `<li>${escapeHtml(b)}</li>`).join('\n');
  const faqsHtml = post.faqs
    .map(
      (f) => `
      <div class="faq-item">
        <h3>${escapeHtml(f.q)}</h3>
        <p>${escapeHtml(f.a)}</p>
      </div>`
    )
    .join('\n');

  const relatedHtml = related
    .map(
      (r) => `
      <a href="/blog/${r.slug}" class="related-link">
        <small>${escapeHtml(r.category)}</small>
        <strong>${escapeHtml(r.title)}</strong>
      </a>`
    )
    .join('\n');

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${escapeHtml(post.metaTitle)}</title>
  <meta name="description" content="${escapeHtml(post.metaDescription)}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <link rel="canonical" href="${canonical}">
  <meta property="og:type" content="article">
  <meta property="og:title" content="${escapeHtml(post.title)}">
  <meta property="og:description" content="${escapeHtml(post.metaDescription)}">
  <meta property="og:url" content="${canonical}">
  <meta property="og:image" content="${ogImage}">
  <meta property="article:published_time" content="${post.datePublished}">
  <meta property="article:modified_time" content="${post.dateModified}">
  <meta property="article:section" content="${escapeHtml(post.category)}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="${escapeHtml(post.title)}">
  <meta name="twitter:description" content="${escapeHtml(post.metaDescription)}">
  <meta name="twitter:image" content="${ogImage}">
  <link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32-DQ1sWQGl.png">
  <link rel="stylesheet" href="/assets/blog/blog.css?v=1">
  <script type="application/ld+json">${JSON.stringify(schemaGraph)}</script>
</head>
<body>
  ${renderNav('blog')}

  <div class="page-shell">
    <aside class="ad-rail" aria-label="Left Sidebar Advertisement">
      ${AD_160X600}
    </aside>

    <main class="main-col article-col">
      ${AD_728X90}
      ${AD_320X50}

      <article class="article-card">
        <nav class="breadcrumb" aria-label="Breadcrumb">
          <a href="/">Home</a>
          <span>/</span>
          <a href="/blog">Blog</a>
          <span>/</span>
          <span>${escapeHtml(post.category)}</span>
        </nav>

        <header class="article-header">
          <div class="post-meta">
            <span class="cat-pill">${escapeHtml(post.category)}</span>
            <time datetime="${post.datePublished}">Published ${post.datePublished}</time>
            <span>&bull; Updated ${post.dateModified}</span>
            <span>&bull; ${escapeHtml(post.readTime)}</span>
          </div>
          <h1>${escapeHtml(post.title)}</h1>
        </header>

        <figure class="article-hero-figure">
          <img src="${post.image}" alt="${escapeHtml(post.imageAlt)}" loading="eager" fetchpriority="high" width="1280" height="720">
          <figcaption>${escapeHtml(post.imageCaption)}</figcaption>
        </figure>

        ${AD_468X60}

        <section class="ai-summary-box" aria-label="Key Takeaways">
          <div class="ai-summary-title">Key Takeaways &amp; Quick Answer</div>
          <p>${escapeHtml(post.quickAnswer)}</p>
          <ul>
            ${quickBulletsHtml}
          </ul>
        </section>

        <div class="article-content">
          ${post.bodyHtml}
        </div>

        ${AD_300X250}
        ${AD_NATIVE}

        <section class="faq-section" aria-label="Frequently Asked Questions">
          <h2>Frequently Asked Questions</h2>
          ${faqsHtml}
        </section>

        <section class="related-box" aria-label="Related Articles">
          <h2>More from Lagos Street Race Blog</h2>
          <div class="related-grid">
            ${relatedHtml}
          </div>
        </section>
      </article>
    </main>

    <aside class="ad-rail" aria-label="Right Sidebar Advertisement">
      ${AD_160X300}
    </aside>
  </div>

  ${renderFooter()}
</body>
</html>`;
}

function renderSitemap() {
  const staticPages = [
    ['/', '2026-12-23', 'weekly', '1.0'],
    ['/blog', '2026-12-23', 'weekly', '0.9'],
    ['/garage.html', '2026-10-31', 'monthly', '0.7'],
    ['/hangar.html', '2026-10-27', 'monthly', '0.7'],
    ['/about.html', '2026-10-30', 'monthly', '0.5'],
    ['/privacy.html', '2026-10-30', 'yearly', '0.3'],
    ['/terms.html', '2026-10-30', 'yearly', '0.3']
  ];
  const urls = [
    ...staticPages.map(([p, lastmod, changefreq, priority]) =>
      `  <url>\n    <loc>${SITE_URL}${p}</loc>\n    <lastmod>${lastmod}</lastmod>\n    <changefreq>${changefreq}</changefreq>\n    <priority>${priority}</priority>\n  </url>`
    ),
    ...BLOG_POSTS.map((post) =>
      `  <url>\n    <loc>${SITE_URL}/blog/${post.slug}</loc>\n    <lastmod>${post.dateModified}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.8</priority>\n  </url>`
    )
  ];
  return `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.join('\n')}\n</urlset>\n`;
}

function renderRobots() {
  return `User-agent: *\nAllow: /\n\nSitemap: ${SITE_URL}/sitemap.xml\n`;
}

function writeOut(relPath, content) {
  for (const base of [PUBLIC_BLOG_DIR, DIST_BLOG_DIR]) {
    const full = path.join(base, relPath);
    fs.mkdirSync(path.dirname(full), { recursive: true });
    fs.writeFileSync(full, content, 'utf8');
  }
}

function writeRootOut(filename, content) {
  for (const base of [path.join(ROOT, 'public'), path.join(ROOT, 'dist')]) {
    const full = path.join(base, filename);
    fs.mkdirSync(path.dirname(full), { recursive: true });
    fs.writeFileSync(full, content, 'utf8');
  }
}

// 1. Write /blog grid page
writeOut('index.html', renderBlogGridPage());

// 2. Write all 15 /blog/<slug>/index.html pages
BLOG_POSTS.forEach((post, idx) => {
  writeOut(path.join(post.slug, 'index.html'), renderBlogPostPage(post, idx));
});

// 3. Write sitemap.xml & robots.txt
writeRootOut('sitemap.xml', renderSitemap());
writeRootOut('robots.txt', renderRobots());

// 3. Copy CSS & blog images from public/assets/blog to dist/assets/blog
fs.mkdirSync(DIST_IMG_DIR, { recursive: true });
if (fs.existsSync(PUBLIC_IMG_DIR)) {
  for (const file of fs.readdirSync(PUBLIC_IMG_DIR)) {
    fs.copyFileSync(path.join(PUBLIC_IMG_DIR, file), path.join(DIST_IMG_DIR, file));
  }
}

console.log(`Generated /blog grid + ${BLOG_POSTS.length} blog posts into public/blog and dist/blog.`);

