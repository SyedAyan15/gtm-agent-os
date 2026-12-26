"""Shared helpers. Every tool takes a client folder name first, then a list name."""
import csv, hashlib, html, io, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLIENTS = os.environ.get('GTM_CLIENTS_DIR') or os.path.join(ROOT, 'Clients')
FREE = {'gmail.com', 'googlemail.com', 'yahoo.com', 'yahoo.co.uk', 'hotmail.com', 'hotmail.co.uk', 'outlook.com', 'live.com', 'msn.com',
        'aol.com', 'icloud.com', 'me.com', 'proton.me', 'protonmail.com', 'gmx.com', 'btinternet.com', 'comcast.net'}
SHARED = {'info', 'sales', 'contact', 'contactus', 'hello', 'office', 'admin', 'enquiries', 'enquiry', 'inquiries', 'inquiry', 'marketing',
          'support', 'team', 'mail', 'hr', 'careers', 'jobs', 'accounts', 'accounting', 'billing', 'reception', 'customercare', 'service', 'noreply'}
# A page on these sites describes a company but is not proof, and is not the company's own website.
DIRECTORIES = ('linkedin.com', 'zoominfo.com', 'crunchbase.com', 'apollo.io', 'rocketreach.co', 'dnb.com', 'signalhire.com', 'lusha.com', 'leadiq.com')
NOT_OWN_SITE = DIRECTORIES + ('facebook.com', 'instagram.com', 'twitter.com', 'x.com', 'youtube.com', 'linktr.ee', 'google.com', 'yelp.com', 'tiktok.com')
VERDICTS = {'FIT', 'MAYBE', 'NOT', 'UNCHECKED'}
ALIASES = {
    'first_name': ['First Name', 'first_name', 'FirstName'],
    'last_name': ['Last Name', 'last_name', 'LastName', 'Surname'],
    'title': ['Title', 'Job Title', 'job_title', 'Position'],
    'email': ['Email Business', 'Email', 'Work Email', 'Business Email', 'Email Address', 'email'],
    'company': ['Company Name', 'Company', 'company_name', 'Company Name for Emails', 'Organization'],
    'website': ['Company Website', 'Website', 'Company Domain', 'Domain', 'company_url', 'Company URL'],
    'provider': ['Email Provider', 'Provider', 'ESP', 'Mailbox Provider'],
    'location': ['Company Location', 'Location', 'Company Country', 'Country'],
    'description': ['Company Description', 'Description', 'Short Description', 'SEO Description'],
}
REQUIRED = ('first_name', 'last_name', 'title', 'email', 'company', 'website')
ADDED = ['Clean First Name', 'Clean Last Name', 'Clean Company Name', 'Opening Line']
DEFAULTS = {'columns': {}, 'extra_fields': [], 'page_words': [], 'max_people_per_company': None,
            'line': {'min_words': 12, 'max_words': 28, 'must_include_field': None, 'banned_phrases': []},
            'company_name': {'max_words': 2, 'lowercase': True}}
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass

def slurp(path):
    with open(path, encoding='utf-8-sig') as f: return f.read()

def stop(msg): raise SystemExit('STOP: ' + msg)

def safe(name, what):
    if not name or name in ('.', '..') or re.search(r'[\\/:*?"<>|]', name) or name != name.strip(' .'): stop(f'"{name}" is not a usable {what} name.')
    return name

def client_dir(client):
    p = os.path.join(CLIENTS, safe(client, 'client'))
    if not os.path.isdir(p):
        have = [d for d in sorted(os.listdir(CLIENTS)) if not d.startswith(('_', '.'))] if os.path.isdir(CLIENTS) else []
        stop(f'no client called "{client}". Clients here: {", ".join(have) or "none yet, use /new-client"}')
    return p

def config(client):
    p = os.path.join(client_dir(client), 'config.json')
    try: c = json.loads(slurp(p))
    except FileNotFoundError: stop(f'{p} is missing.')
    except ValueError as e: stop(f'{p} is not valid JSON: {e}')
    out = dict(DEFAULTS, **c)
    for k in ('line', 'company_name'): out[k] = dict(DEFAULTS[k], **(c.get(k) or {}))
    return out

def work(client, name): return os.path.join(client_dir(client), 'Work', safe(name, 'list'))
def final(client, name): return os.path.join(client_dir(client), 'Data', safe(name, 'list') + '.csv')
def extra_names(cfg): return [f['name'] for f in cfg['extra_fields']]

def read(path):
    for enc in ('utf-8-sig', 'cp1252'):
        try:
            with open(path, encoding=enc, newline='') as f: return list(csv.DictReader(f))
        except UnicodeDecodeError: continue
        except FileNotFoundError: stop(f'file not found: {path}')
    stop(f'{path} is not a readable CSV. Save it as "CSV UTF-8" and try again.')

def write(path, header, rows):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, header, extrasaction='ignore', restval=''); w.writeheader(); w.writerows(rows)
    os.replace(tmp, path)

def find_columns(header, cfg):
    low = {h.strip().lower(): h for h in header if h}; out = {}
    for key, names in ALIASES.items():
        chosen = cfg['columns'].get(key)
        if chosen:
            if chosen not in header: stop(f'config.json says the {key} column is "{chosen}", but the file has no such column.')
            out[key] = chosen; continue
        out[key] = next((low[n.lower()] for n in names if n.lower() in low), None)
    miss = [k for k in REQUIRED if not out[k]]
    if miss: stop(f'no column found for: {", ".join(miss)}.\nColumns in the file: {", ".join(h for h in header if h)}\nAdd the right names under "columns" in config.json, for example {{"email": "Work Email"}}.')
    return out

def file_hash(path):
    with open(path, 'rb') as f: return hashlib.sha256(f.read()).hexdigest()

def domain(url):
    d = re.sub(r'^[a-z]+://', '', (url or '').strip().lower()).split('/')[0].split('?')[0].split('#')[0].split(':')[0].strip('.')
    return d[4:] if d.startswith('www.') else d

def on(d, sites): return any(d == s or d.endswith('.' + s) for s in sites)

def flat(s):
    s = html.unescape(s or '')
    for a, b in (('\u2019', "'"), ('\u2018', "'"), ('\u201c', '"'), ('\u201d', '"'), ('\xa0', ' '), ('\u200b', '')): s = s.replace(a, b)
    return re.sub(r'[\s/|]+', ' ', s).lower().strip()

def parts(folder, stem):
    """Rows of verdicts.csv plus verdicts-01.csv, verdicts-02.csv ... written by parallel agents."""
    if not os.path.isdir(folder): return []
    names = sorted(f for f in os.listdir(folder) if re.fullmatch(re.escape(stem) + r'(-\d+)?\.csv', f))
    return [dict({k: (v or '').strip() for k, v in r.items() if isinstance(k, str) and not isinstance(v, list)}, _file=f) for f in names for r in read(os.path.join(folder, f))]

def export_rows(path):
    """Rows of a sending-tool export: a CSV, a JSON list, or the saved result of export_campaign_leads."""
    try: t = slurp(path)
    except FileNotFoundError: stop(f'file not found: {path}')
    if t.lstrip().startswith('{'):
        try: t = json.loads(t)['export']
        except (ValueError, KeyError): stop(f'{path} is not a campaign export.')
    rows = t if isinstance(t, list) else json.loads(t) if t.lstrip().startswith('[') else list(csv.DictReader(io.StringIO(t)))
    if not rows and 'email' in str(t)[:2000].lower(): return []
    for r in rows:
        k = next((k for k in r if k and k.lower() == 'email'), None)
        if not k: stop(f'no email column in {path}')
        r['email'] = (r[k] or '').strip().lower()
    if not rows: stop(f'{path} is empty or not a campaign export.')
    return rows
