"""Step 7b. Check a final file. Every ERROR must be fixed before anything is uploaded.
python Scripts/check_list.py "<client>" "<list>" --proof
--proof opens every source page again and looks for each quote. Uploading is only possible after a clean run with --proof."""
import collections, datetime, json, os, re, sys
from concurrent.futures import ThreadPoolExecutor
from common import SHARED, config, extra_names, file_hash, final, flat, parts, read, slurp, stop, work
A = [x for x in sys.argv[1:] if x != '--proof']
if len(A) != 2: raise SystemExit(__doc__)
client, name = A; cfg = config(client); W = work(client, name); F = final(client, name); extra = extra_names(cfg); R = read(F)
need = ['Final Email', 'Clean First Name', 'Clean Last Name', 'Clean Company Name', 'Opening Line', *extra]
if not R or [c for c in need if c not in R[0]]: stop(f'{F} is empty or was not made by build_final.py.')
rule, cn = cfg['line'], cfg['company_name']; must = rule['must_include_field']; E, look = [], []
seen, ends, people, lines = set(), collections.Counter(), collections.Counter(), {}
for r in R:
    e = r['Final Email']; n = r['Clean Company Name']; l = r['Opening Line']
    def err(t): E.append(f'{e}: {t}')
    if e in seen: err('duplicate email')
    seen.add(e)
    if not re.fullmatch(r"[^@\s,;]+@[^@\s,;]+\.[^@\s,;.]{2,}", e): err('bad email')
    if e.split('@')[0] in SHARED: err('shared mailbox')
    for f in need:
        if not (r[f] or '').strip(): err(f'{f} is empty')
        if re.search(r'[{}\[\]<>]|\bN/?A\b|\bTODO\b', r[f] or ''): err(f'{f} looks unfinished: {r[f]}')
    if re.search(r'[\d@,(|/]', r['Clean First Name'] + r['Clean Last Name']): err(f"name is not clean: {r['Clean First Name']} {r['Clean Last Name']}")
    for f in ('Clean First Name', 'Clean Last Name'):
        if len(r[f]) > 2 and r[f].isascii() and r[f].isalpha() and (r[f].isupper() or r[f].islower()): look.append(f'{e}: check the capitals: {r[f]}')
    if not re.fullmatch(r'[a-z0-9 ]+' if cn['lowercase'] else r'[A-Za-z0-9 ]+', n) or '  ' in n or n != n.strip(): err(f'company name not normalised: {n}')
    elif len(n.split()) > cn['max_words'] and not re.search(r' (and|by) ', n, re.I): look.append(f'{e}: company name is long, keep only if a shorter one would be wrong: {n}')
    if re.search(r'\b(llc|ltd|inc|gmbh|plc|llp|corp)$', n, re.I): err(f'company name still has a legal ending: {n}')
    lines.setdefault(l, (e, n, r)); people[l] += 1
for l, (e, n, r) in lines.items():
    if people[l] > 1: e += f' and {people[l] - 1} more'
    k = len(l.split())
    if not rule['min_words'] <= k <= rule['max_words']: E.append(f"{e}: line has {k} words, allowed {rule['min_words']} to {rule['max_words']}: {l}")
    if re.search('[\u2013\u2014;!|]', l): E.append(f'{e}: long dash or banned mark: {l}')
    if not re.search(r'[.?]$', l): E.append(f'{e}: line does not end with a full stop: {l}')
    m = re.search(r'\b(this (year|month|week)|recently|currently|right now|these days|nowadays|just (launched|opened|announced|completed|finished))\b', l, re.I)
    if m: E.append(f'{e}: "{m[0]}" goes stale: {l}')
    m = re.search(r"\b(congrats|congratulations|impressive|impressed|amazing|awesome|love (what|how|your)|great (work|job)|quick question|hope (this|you)|came across|stumbled)\b", l, re.I)
    if m: E.append(f'{e}: "{m[0]}" is a compliment or a tired phrase: {l}')
    for b in rule['banned_phrases']:
        if re.search(r'(?<!\w)' + re.escape(b) + r'(?!\w)', l, re.I): E.append(f'{e}: banned phrase "{b}": {l}')
    for y in re.findall(r'\b(20[0-4]\d)\b', l):
        if int(y) < datetime.date.today().year - 1: look.append(f'{e}: mentions {y}, is this still news: {l}')
    if must and not re.search(r'(?<!\w)' + re.escape(r[must]) + r'(?!\w)', l, re.I): E.append(f'{e}: {must} is "{r[must]}" but the line does not say it: {l}')
    if len(n) > 3 and re.search(r'\b' + re.escape(n) + r'\b', l, re.I): look.append(f'{e}: line repeats the company name "{n}": {l}')
    ends[re.split(r"(?i)\b(?:i believe|i imagine|i'd guess|i guess|i'd imagine)\b", l)[-1].strip(' .,?').lower()] += 1
for t, k in ends.items():
    if k > max(5, len(lines) * 0.05): look.append(f'{k} different lines end the same way: "{t}"')
if '--proof' in sys.argv:
    from read_websites import get, text
    P = [dict(r, _what='line') for r in parts(W, 'lines')]; V = {}
    for stem in ('verdicts', 'second-look'):
        for r in parts(W, stem): V[r['id']] = r
    P = [r for r in P if (V.get(r['id']) or {}).get('verdict') == 'FIT'] + [dict(r, _what='verdict') for r in V.values() if r['verdict'] == 'FIT']
    if not P: stop('no proof found in the Work folder, so nothing can be confirmed.')
    saved = {}
    pages = os.path.join(W, 'pages')
    for f in os.listdir(pages) if os.path.isdir(pages) else []:
        if f.endswith('.json'):
            for p in json.loads(slurp(os.path.join(pages, f)))['pages']: saved[p['url'].rstrip('/')] = flat(p['text'])
    def page(u):
        for i in (1, 2):
            try: return flat(text(get(u)[1], 2_000_000))
            except Exception as x: why = f'UNREADABLE {str(x)[:60]}'
        return why
    U = sorted({r['source_url'] for r in P}); T = dict(zip(U, ThreadPoolExecutor(20).map(page, U))); unread = 0
    for r in P:
        u = r['source_url']; q = flat(r['quote']); t = T[u]
        if q and (q in t or q in saved.get(u.rstrip('/'), '')): continue
        if t.startswith('UNREADABLE'): unread += 1; look.append(f"{r['id']}: the page for the {r['_what']} could not be opened, confirm the quote another way: {u}")
        else: E.append(f"{r['id']}: the quote for the {r['_what']} is not on the page: \"{r['quote'][:90]}\" {u}")
    print(f'{len(P)} proof quotes checked, {unread} on pages that could not be opened')
print(f'{len(R)} people, {len(lines)} different lines, {len(E)} errors, {len(look)} to look at')
for x in E: print('ERROR', x)
for x in look[:80]: print('LOOK ', x)
if len(look) > 80: print(f'... and {len(look) - 80} more to look at')
stamp = os.path.join(W, 'checked.json')
if E:
    if os.path.exists(stamp): os.remove(stamp)
elif '--proof' in sys.argv:
    with open(stamp, 'w') as f: json.dump({'people': len(R), 'sha256': file_hash(F), 'checked': datetime.datetime.now().isoformat(timespec='seconds')}, f)
    print('PASSED. This exact file may be uploaded.')
else: print('No errors, but proof was not checked. Run again with --proof before uploading.')
raise SystemExit(1 if E else 0)
