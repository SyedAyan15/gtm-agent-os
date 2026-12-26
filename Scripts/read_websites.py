"""Step 2. Open every company website and save the text of its most useful pages.
python Scripts/read_websites.py "<client>" "<list>"    reads every company in the list, skipping those already saved
python Scripts/read_websites.py --url <page> ...       prints single pages
python Scripts/read_websites.py --links <page>         prints every link on a page, to find better pages
A site that refuses automated reading is recorded as an error. Nothing here works around it."""
import collections, json, os, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlparse
from common import config, domain, read, slurp, stop, work
try:
    import requests
    from bs4 import BeautifulSoup
except ImportError: stop('Python packages missing. Run: python -m pip install -r requirements.txt')
HEAD = {'User-Agent': 'Mozilla/5.0 (compatible; GTM-Agent-OS/1.0)', 'Accept': 'text/html,application/xhtml+xml', 'Accept-Language': 'en;q=0.9,*;q=0.5'}
KINDS = [('work', r'project|portfolio|case-stud|customer|client|our-work|/work|communit|propert|development|locations?\b'),
         ('about', r'about|who-we-are|company|story|team'),
         ('offer', r'product|service|solution|what-we-do|capabilit|expertise|platform|pricing'),
         ('news', r'news|press|blog|media|insight|update'),
         ('current', r'coming-soon|launch|upcoming|opening|under-construction|now-|events?\b')]
SKIP = r'\.(pdf|jpe?g|png|gif|svg|webp|zip|docx?|xlsx?|mp4)$|career|/jobs|privacy|terms|condition|cookie|login|sign-?in|cart|checkout|wp-json|/feed|/tag/|award|discount'

def get(u):
    if not re.match(r'https?://', u): raise ValueError('not a web address')
    with requests.get(u, headers=HEAD, timeout=(8, 14), stream=True) as r:
        if r.status_code >= 400: raise Exception(f'HTTP {r.status_code}')
        if 'html' not in r.headers.get('content-type', 'html').lower(): raise Exception('not a web page')
        b, t = b'', time.time()
        for c in r.iter_content(65536):
            b += c
            if len(b) > 3_000_000 or time.time() - t > 25: break
        return r.url, BeautifulSoup(b, 'html.parser')

def text(s, cap):
    meta = [(t.get('content') or '') for t in s.find_all('meta') if (t.get('name') or t.get('property') or '').lower() in ('description', 'og:description')]
    title = s.title.get_text(' ', strip=True) if s.title else ''
    for t in s(['script', 'style', 'noscript', 'svg', 'iframe', 'template']): t.decompose()
    out, seen = [], set()
    coord = re.compile(r'[\[(]?[-+]?\d{1,3}\.\d{2,}\s*,\s*[-+]?\d{1,3}\.\d{2,}[\])]?,?$|[-+]?\d{1,3}\.\d{4,}$')
    for l in s.get_text('\n').split('\n'):
        l = re.sub(r'\s+', ' ', l).strip()
        if len(l) < 3 or l.lower() in seen or coord.match(l): continue
        seen.add(l.lower()); out.append(l)
    body = ' / '.join(out)
    return f"TITLE: {title}\nMETA: {(meta or [''])[0][:400]}\n" + body[:cap] + (' [CUT]' if len(body) > cap else '')

def links(s, base, host, skip=SKIP):
    out = []
    for a in s.find_all('a', href=True):
        try: u = urljoin(base, a['href']).split('#')[0]
        except ValueError: continue
        if u.startswith('http') and domain(u) == host and not re.search(skip, u.lower()): out.append((u, a.get_text(' ', strip=True)))
    return out

def top(u): return urlparse(u).path.lower().strip('/').split('/')[0]

def spread(urls, each=6, most=50):
    """Short addresses first, and only a few from each section, so 40 event pages cannot hide the rest."""
    n, out = collections.Counter(), []
    for u in sorted(urls, key=len):
        n[top(u)] += 1
        if n[top(u)] <= each: out.append(u)
    return out[:most]

def site(c, folder, kinds):
    path = os.path.join(folder, re.sub(r'[^\w.-]', '_', c['id']) + '.json')
    if os.path.exists(path):
        try:
            d = json.loads(slurp(path))
            if 'error' not in d: return 'thin' if d.get('thin') else 'ok'
        except ValueError: pass
    d = domain(c['website']); err, s, res = 'no website in the list', None, {'id': c['id'], 'pages': []}
    for u in ((f'https://{d}/', f'https://www.{d}/', f'http://{d}/') if '.' in d else ()):
        try: end, s = get(u); break
        except Exception as e: err = f'{type(e).__name__}: {e}'[:160]
    if s is None: res['error'] = err
    else:
        try:
            host = domain(end); L = links(s, end, host); used = {end.rstrip('/')}
            if host != d: res['forwards_to'] = host
            res['pages'].append({'kind': 'home', 'url': end, 'text': text(s, 12000)})
            for kind, rx in kinds:
                m = [u for u, t in L if u.rstrip('/') not in used and re.search(rx, (urlparse(u).path + ' ' + t.replace(' ', '-')).lower())]
                if not m: continue
                u = min(m, key=lambda x: (not re.search(rx, '/' + top(x)), len(x))); used.add(u.rstrip('/'))
                try:
                    f, p = get(u); L += links(p, f, host)
                    res['pages'].append({'kind': kind, 'url': f, 'text': text(p, 10000)})
                except Exception: pass
            res['more_links'] = spread({u for u, t in L if u.rstrip('/') not in used})
            if sum(len(p['text']) for p in res['pages']) < 500: res['thin'] = True
        except Exception as e: res['error'] = f'could not read the page: {type(e).__name__}'
    with open(path + '.tmp', 'w', encoding='utf-8') as f: json.dump(res, f, ensure_ascii=False, indent=1)
    os.replace(path + '.tmp', path)
    return 'error' if 'error' in res else 'thin' if res.get('thin') else 'ok'

if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == '--url':
        for u in sys.argv[2:]:
            try: f, s = get(u); print('##', f, '\n' + text(s, 20000))
            except Exception as e: print('##', u, 'ERROR', str(e)[:160])
        raise SystemExit
    if len(sys.argv) == 3 and sys.argv[1] == '--links':
        try: f, s = get(sys.argv[2])
        except Exception as e: stop(f'{sys.argv[2]}: {str(e)[:160]}')
        for u, t in dict(links(s, f, domain(f), r'\.(jpe?g|png|gif|svg|webp|zip|mp4)$')).items(): print(u, '|', t[:80])
        raise SystemExit
    if len(sys.argv) != 3: raise SystemExit(__doc__)
    cfg = config(sys.argv[1]); W = work(sys.argv[1], sys.argv[2]); folder = os.path.join(W, 'pages')
    C = read(os.path.join(W, 'companies.csv')); os.makedirs(folder, exist_ok=True); t = time.time()
    own = [('client', '|'.join(re.escape(w.lower()) for w in cfg['page_words']))] if cfg['page_words'] else []
    with ThreadPoolExecutor(30) as ex: R = list(ex.map(lambda c: site(c, folder, own + KINDS), C))
    print(len(C), 'companies', dict(collections.Counter(R)), f'{time.time() - t:.0f}s')
    need = [c['id'] for c, r in zip(C, R) if r != 'ok']
    print(f'{len(need)} need another source:', ', '.join(need) or 'none')
