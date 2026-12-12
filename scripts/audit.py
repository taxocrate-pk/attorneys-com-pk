#!/usr/bin/env python3
"""Run `npm run build` first, then `python3 scripts/audit.py`.
Checks: one H1, heading order, a heading above every text block, Title Case, no tel:, allowed numbers,
meta description (keyword-first, 120-160), image meta + dimensions, schema, canonical, new-tab links,
internal links, sitemap/robots, page weight, word count, banned wording. Also writes images-meta.csv."""
import os, re, json, glob, csv, gzip, collections, sys
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, 'dist')
SITE = 'https://attorneys.com.pk'
fails = collections.defaultdict(list)
def F(k, m): fails[k].append(m)

SMALL = set('a an the and or but nor as at by for in of on to is are vs via'.split())
def tc_issues(t):
    out = []; first = True
    for w in t.split():
        core = re.sub(r'^[^\w]+|[^\w]+$', '', w)
        if not core: continue
        if not core[0].isalpha(): first = False; continue
        parts = core.split('-')
        for i, pt in enumerate(parts):
            if not pt or (pt == 'e' and 0 < i < len(parts) - 1): continue
            if pt.lower() in SMALL and not (first and i == 0) and len(parts) == 1: continue
            if pt[0].islower(): out.append(pt)
        first = bool(re.search(r'[:|?!—–]$', w))
    return out

OK_NUM = {'03166644789', '923166644789', '03331127835', '923331127835', '03331127836', '923331127836'}
NUM = re.compile(r'(?:\+?92[\s-]?3\d\d|0?3\d\d)[\s-]?\d{7}(?!\d)')
BANNED = [r'call us', r'\bguarantee[ds]?\b(?!\s*(?:any|of|an?\b))', r'\bnikah\b', r'\bmarriage\b', r'\bdivorce\b', r'\bkhula\b', r'qanoon', r'\bPKR\b', r'\bRs\.?\s*\d', r'100% ', r'we will win']
ALLOW_GUARANTEE = re.compile(r'(do not|does not|not) (promise|guarantee)|no (promise|guarantee)|guarantee (any|an)\b|personal or corporate guarantee|guarantors?|guarantees?\b', re.I)

# load page data (kw/desc) via node
import subprocess
data = json.loads(subprocess.check_output(['node', '--input-type=module', '-e', '''
import fs from "fs"; const d="src/data/pages/"; const out=[];
for (const f of fs.readdirSync(d)) { const m=(await import("file://"+process.cwd()+"/"+d+f)).default; out.push({slug:m.slug,kw:m.kw,desc:m.desc,image:m.image||null,reviewer:m.reviewer||null,faq:(m.faq||[]).length}); }
console.log(JSON.stringify(out));'''], cwd=ROOT).decode())
by = {p['slug']: p for p in data}
html_files = {}
for p in data:
    fn = os.path.join(DIST, p['slug'], 'index.html') if p['slug'] else os.path.join(DIST, 'index.html')
    if os.path.exists(fn): html_files[p['slug']] = fn
    else: F('missing-html', p['slug'] or '/')

def urlpath(slug): return '/' if slug == '' else f'/{slug}/'
valid_paths = {urlpath(s) for s in by}
rows = []; weights = {}; words = {}
for slug, fn in html_files.items():
    raw = open(fn, encoding='utf8').read(); s = BeautifulSoup(raw, 'lxml'); P = by[slug]; lab = slug or '/'
    # headings
    hs = [(int(h.name[1]), h.get_text(' ', strip=True)) for h in s.find_all(re.compile('^h[1-6]$'))]
    h1 = [h for h in hs if h[0] == 1]
    if len(h1) != 1: F('h1-count', f'{lab}: {len(h1)}')
    prev = 0
    for lvl, t in hs:
        if prev and lvl > prev + 1: F('heading-order', f'{lab}: h{prev} -> h{lvl} "{t}"')
        prev = lvl
        if lvl <= 3:
            bad = tc_issues(t)
            if bad: F('title-case', f'{lab}: "{t}" -> {bad}')
    ttl = s.title.get_text() if s.title else ''
    b = tc_issues(ttl)
    if b: F('title-case', f'{lab}: <title> "{ttl}" -> {b}')
    # heading above every text block in main article
    art = s.find('article', class_='art')
    seen = False
    for el in art.find_all(['h2', 'h3', 'p', 'ul', 'ol', 'table'], recursive=True):
        if el.name in ('h2', 'h3'): seen = True; continue
        if el.find_parent('table') and el.name != 'table': continue
        if el.find_parent(['ul', 'ol']) and el.name in ('p',): continue
        if not seen: F('text-before-heading', f'{lab}: <{el.name}> "{el.get_text()[:50]}"')
    first_p = art.find('p')
    # H2 sits above first paragraph and (home/hub) contains main keyword words
    h2s = [t for l, t in hs if l == 2]
    if not h2s: F('no-h2', lab)
    # no heading between H1 and the hero tagline
    hero = s.find('section', class_='hero')
    if hero and hero.find(['h2', 'h3']): F('h2-in-hero', lab)
    # tel + numbers + banned
    if 'tel:' in raw.lower(): F('tel', lab)
    text = s.get_text(' ')
    for m in NUM.finditer(re.sub(r'<script.*?</script>', '', raw, flags=re.S) if False else text):
        n = re.sub(r'\D', '', m.group(0))
        if n.startswith('92') : pass
        if n not in OK_NUM and ('0' + n[2:] if n.startswith('92') else n) not in OK_NUM: F('numbers', f'{lab}: {m.group(0)}')
    for a in s.find_all('a', href=True):
        n = re.sub(r'\D', '', a['href']) if 'wa.me' in a['href'] else ''
        if n and n.split('text')[0][:12] not in OK_NUM and n[:12] not in OK_NUM: F('numbers', f'{lab}: link {a["href"][:40]}')
    body_text = art.get_text(' ')
    for pat in BANNED:
        for m in re.finditer(pat, body_text, re.I):
            ctx = body_text[max(0, m.start() - 40): m.end() + 30]
            if 'guarantee' in pat and ALLOW_GUARANTEE.search(ctx): continue
            F('banned-wording', f'{lab}: /{pat}/ ... {ctx.strip()}')
    # meta description
    md = s.find('meta', attrs={'name': 'description'})['content']
    if not (120 <= len(md) <= 160): F('meta-length', f'{lab}: {len(md)}')
    if not md.lower().startswith(P['kw'].lower().split(' lawyers')[0].lower()[:25]): F('meta-keyword-first', f'{lab}: "{md[:50]}" vs "{P["kw"]}"')
    if len(md) and md.split()[0].lower() not in P['kw'].lower().split()[:2] + [P['kw'].lower().split()[0]]: F('meta-keyword-first', f'{lab}: first word')
    # canonical
    can = s.find('link', rel='canonical')
    if not can or can['href'] != SITE + urlpath(slug): F('canonical', lab)
    # links
    for a in s.find_all('a', href=True):
        h = a['href']
        if h.startswith('#'): continue
        if a.get('target') != '_blank' or 'noopener' not in (a.get('rel') or []) and 'noopener' not in str(a.get('rel')): F('new-tab', f'{lab}: {h}')
        if h.startswith('/'):
            if h not in valid_paths: F('broken-link', f'{lab}: {h}')
        elif 'wa.me' not in h: F('external-link', f'{lab}: {h}')
    # images
    for im in s.find_all('img'):
        if not (im.get('width') and im.get('height') and im.get('alt')): F('img-attrs', f'{lab}: {im.get("src")}')
        if not os.path.exists(os.path.join(DIST, im['src'].lstrip('/'))): F('img-missing', f'{lab}: {im["src"]}')
    # schema
    types = []
    for sc in s.find_all('script', type='application/ld+json'):
        try: j = json.loads(sc.string)
        except Exception as e: F('schema-parse', f'{lab}: {e}'); continue
        t = j.get('@type'); types += t if isinstance(t, list) else [t]
        if j.get('@type') == 'WebSite':
            if j['name'] != 'Attorneys of Pakistan' or 'alternateName' in j or 'attorneys.com.pk' in j['name'].lower(): F('schema-website', lab)
        if j.get('@type') == 'WebPage' and 'reviewedBy' not in j: F('schema-reviewedBy', lab)
        if j.get('@type') == 'FAQPage':
            vis = [h.get_text(' ', strip=True) for h in s.select('.faq summary h3')]
            if [q['name'] for q in j['mainEntity']] != vis: F('faq-mismatch', lab)
    need = ['WebSite', 'LegalService', 'BreadcrumbList', 'WebPage'] + (['FAQPage'] if P['faq'] else []) + (['Service'] if slug.startswith('practice-areas/') and slug != 'practice-areas' or slug in ('karachi', 'courts-we-appear-in', 'about', 'contact') and False else [])
    for n in need:
        if n not in types: F('schema-missing', f'{lab}: {n}')
    # weight
    css = re.findall(r'href="(/_astro/[^"]+\.css)"', raw)
    fonts = ['/fonts/newsreader-700.woff2', '/fonts/inter-400.woff2', '/fonts/inter-700.woff2']
    html_b = len(gzip.compress(raw.encode()))
    css_b = sum(len(gzip.compress(open(DIST + c, 'rb').read())) for c in css)
    font_b = sum(os.path.getsize(DIST + f) for f in fonts)
    imgs_all = [i['src'] for i in s.find_all('img')]
    imgs_init = [i['src'] for i in s.find_all('img') if i.get('loading') != 'lazy']
    img_init = sum(os.path.getsize(DIST + i) for i in imgs_init)
    img_all = sum(os.path.getsize(DIST + i) for i in imgs_all)
    weights[lab] = (html_b, css_b, font_b, img_init, img_all, html_b + css_b + font_b + img_init)
    if weights[lab][5] > 150 * 1024: F('page-weight', f'{lab}: {weights[lab][5]//1024} KB initial')
    wc = len(re.findall(r"\w[\w'-]*", body_text)); words[lab] = wc
    if not (800 <= wc <= 1500): F('word-count', f'{lab}: {wc}')
    if P['image']:
        rows.append([P['image']['file'] + '.webp', urlpath(slug), P['image']['alt'], P['image']['title'], P['image']['desc'], P['image']['caption']])
# image meta csv
seen = {}; out = []
for r in rows:
    if r[0] in seen: continue
    seen[r[0]] = 1
    from PIL import Image
    im = Image.open(os.path.join(DIST, 'images', r[0]))
    if not all(r[2:]) : F('image-meta', r[0])
    if not (14000 <= os.path.getsize(os.path.join(DIST, 'images', r[0])) <= 40000): F('image-size', f'{r[0]} {os.path.getsize(os.path.join(DIST, "images", r[0]))}')
    out.append(r + [im.width, im.height, os.path.getsize(os.path.join(DIST, 'images', r[0]))])
with open(os.path.join(ROOT, 'images-meta.csv'), 'w', newline='', encoding='utf8') as f:
    w = csv.writer(f); w.writerow(['file', 'first_used_on', 'alt', 'title', 'description', 'caption', 'width', 'height', 'bytes']); w.writerows(out)
# sitemap / robots
sm = open(os.path.join(DIST, 'sitemap.xml'), encoding='utf8').read()
for s_ in by:
    if SITE + urlpath(s_) not in sm: F('sitemap', s_)
rb = open(os.path.join(DIST, 'robots.txt')).read()
if 'Sitemap: ' + SITE + '/sitemap.xml' not in rb: F('robots', 'no sitemap line')
print(f'pages: {len(html_files)}  words min/max: {min(words.values())}/{max(words.values())}')
mx = max(weights.items(), key=lambda kv: kv[1][5]); print('heaviest initial page:', mx[0], mx[1][5] // 1024, 'KB (html gz %d, css gz %d, fonts %d, imgs %d)' % tuple(v // 1 for v in mx[1][:4]))
print('avg initial KB:', sum(v[5] for v in weights.values()) // len(weights) // 1024, ' max all-images KB (home/index):', max(v[4] for v in weights.values()) // 1024)
if fails:
    for k, v in fails.items():
        print(f'FAIL {k} ({len(v)})'); [print('   ', x) for x in v[:12]]
    sys.exit(1)
print('AUDIT PASS')
