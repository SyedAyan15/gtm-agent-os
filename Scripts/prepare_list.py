"""Step 1. Turn a raw lead CSV into companies, contacts and batches.
python Scripts/prepare_list.py "<client>" "<raw.csv>" "<list>" --older <export> [<export> ...]
  --first-campaign   use instead of --older when nobody was ever contacted for this client
  --provider NAME    keep only one mailbox type: google, microsoft or other
  --batch N          companies per batch (default 25)"""
import argparse, collections, os, re, shutil
from common import FREE, NOT_OWN_SITE, SHARED, config, domain, export_rows, find_columns, final, on, read, stop, work, write
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
a.add_argument('client'); a.add_argument('source'); a.add_argument('name'); a.add_argument('--older', nargs='+', default=[])
a.add_argument('--first-campaign', action='store_true'); a.add_argument('--provider', choices=['google', 'microsoft', 'other']); a.add_argument('--batch', type=int, default=25)
a = a.parse_args(); cfg = config(a.client); W = work(a.client, a.name)
if a.batch < 1: stop('--batch must be 1 or more.')
if os.path.exists(W): stop(f'{W} already exists. Continue that list, or use another name.')
if os.path.exists(final(a.client, a.name)): stop(f'Data already has a file called {a.name}. Use another name.')
if not a.older and not a.first_campaign: stop('give the exports of all earlier campaigns with --older, or say --first-campaign if there are none. Otherwise people could be emailed twice.')
rows = read(a.source)
if not rows: stop('the file has no rows.')
H = [h for h in rows[0] if h]; col = find_columns(H, cfg)
G = lambda r, k: (r.get(col[k]) or '').strip() if col[k] else ''
kind = lambda v: 'google' if 'google' in v.lower() or 'gmail' in v.lower() else 'microsoft' if re.search('microsoft|outlook|office', v.lower()) else 'other'
total = len(rows); mix = collections.Counter(kind(G(r, 'provider')) for r in rows) if col['provider'] else {}
if a.provider:
    if not col['provider']: stop('the file has no mailbox provider column.')
    rows = [r for r in rows if kind(G(r, 'provider')) == a.provider]
    if not rows: stop(f'nobody in the file uses {a.provider}.')
old = {x['email'] for f in a.older for x in export_rows(f) if x['email']}
olddom = {e.split('@')[-1] for e in old} - FREE
C, contacts, seen = {}, [], set()
for n, r in enumerate(rows, 1):
    e = G(r, 'email').lower(); ed = e.split('@')[-1] if '@' in e else ''; d = domain(G(r, 'website'))
    if '.' not in d or on(d, NOT_OWN_SITE): d = ''
    cid = re.sub(r'[^\w.-]+', '-', d or (ed if ed and ed not in FREE else '') or G(r, 'company').lower()).strip('-.') or f'row-{n}'
    c = C.setdefault(cid, {'id': cid, 'company': G(r, 'company'), 'website': d or (ed if ed not in FREE else ''), 'location': G(r, 'location'), 'people': 0, 'email_domains': set(), 'database_description_not_proof': G(r, 'description')[:600]})
    c['people'] += 1; c['email_domains'].add(ed)
    flag, drop = '', ''
    if not re.fullmatch(r"[^@\s,;]+@[^@\s,;]+\.[^@\s,;.]{2,}", e): drop = 'No usable email address'
    elif e in seen: drop = 'Duplicate email'
    elif e in old: drop = 'Already in an earlier campaign'
    elif ed in olddom: drop = 'Colleague of someone in an earlier campaign'
    elif e.split('@')[0] in SHARED: drop = 'Shared mailbox, not a person'
    elif not G(r, 'first_name') or not G(r, 'last_name'): flag = 'First or last name missing'
    elif re.search(r'\d', G(r, 'first_name') + G(r, 'last_name')): flag = 'Number inside the name, clean it'
    elif ed in FREE: flag = 'Personal email address'
    elif ed != cid and not ed.endswith('.' + cid) and not cid.endswith('.' + ed): flag = f'Email domain {ed} differs from website {cid}'
    seen.add(e)
    contacts.append({'row': n, 'email': e, 'id': cid, 'first_name': G(r, 'first_name'), 'last_name': G(r, 'last_name'), 'title': G(r, 'title'), 'location': G(r, 'location'), 'flag': flag, 'flag_settled': '', 'decision': 'DROP' if drop else '', 'reason': drop})
clash = collections.Counter(re.sub(r'[^\w.-]', '_', i).lower() for i in C)
CH = ['id', 'company', 'website', 'location', 'people', 'email_domains', 'database_description_not_proof']
L = [dict(c, email_domains=' '.join(sorted(c['email_domains']))) for c in C.values()]
need = {c['id'] for c in contacts if not c['decision']}
B = [c for c in L if c['id'] in need]
tmp = W + '.preparing'; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
write(os.path.join(tmp, 'source.csv'), H, rows); write(os.path.join(tmp, 'companies.csv'), CH, B); write(os.path.join(tmp, 'contacts.csv'), list(contacts[0]), contacts)
nb = 0
for nb, i in enumerate(range(0, len(B), a.batch), 1): write(os.path.join(tmp, 'batches', f'companies-{nb:02d}.csv'), CH, B[i:i + a.batch])
os.rename(tmp, W)
print(f'{len(rows)} people at {len(L)} companies. {len(B)} companies to research in {nb} batches. Saved in {W}')
if a.provider: print(f'{total - len(rows)} people in the file use another mailbox type and are not in this list.')
if mix: print('Mailbox types in the file:', dict(mix))
print('Left out automatically:', dict(collections.Counter(c['reason'] for c in contacts if c['reason'])) or 'nobody')
print('For the contact-filter to settle:', dict(collections.Counter(re.sub(r'domain .*', 'domain differs from website', c['flag']) for c in contacts if c['flag'])) or 'nothing')
print(f'Compared with {len(old)} people from {len(a.older)} earlier exports.' if a.older else 'No earlier campaigns (you said this is the first).')
