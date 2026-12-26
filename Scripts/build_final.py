"""Step 7a. Join the agents' answers into one final file. Refuses if any company or person was skipped.
python Scripts/build_final.py "<client>" "<list>" [--replace]"""
import collections, json, os, re, sys
from common import ADDED, DIRECTORIES, VERDICTS, config, domain, extra_names, final, on, parts, read, stop, work, write
A = [x for x in sys.argv[1:] if x != '--replace']
if len(A) != 2: raise SystemExit(__doc__)
client, name = A; cfg = config(client); W = work(client, name); extra = extra_names(cfg); bad = []
if not os.path.exists(os.path.join(W, 'contacts.csv')): stop(f'{W} has no prepared list. Run prepare_list.py first.')

def index(stem, key, need):
    out = {}
    for r in parts(W, stem):
        miss = [c for c in need if c not in r]
        if miss: stop(f"{r['_file']} has no column: {', '.join(miss)}")
        if r[key] in out: bad.append(f"{stem}: {r[key]} appears twice ({out[r[key]]['_file']}, {r['_file']})")
        out[r[key]] = r
    return out

VC = ['id', 'verdict', 'what_they_do', 'quote', 'source_url', 'reason']
C = {c['id'] for c in read(os.path.join(W, 'companies.csv'))}
V = index('verdicts', 'id', VC); V.update(index('second-look', 'id', VC))
N = index('names', 'id', ['id', 'company_name']); K = index('contacts', 'row', ['row', 'email', 'id', 'first_name', 'last_name', 'flag', 'flag_settled', 'decision', 'reason'])
L = collections.defaultdict(list)
for r in parts(W, 'lines'):
    miss = [c for c in ['id', 'line', 'quote', 'source_url', *extra] if c not in r]
    if miss: stop(f"{r['_file']} has no column: {', '.join(miss)}")
    L[r['id']].append(r)

def proof(r, what):
    u = r['source_url']
    if not r['quote'] or not u: bad.append(f'{what} without a quote and page: {r["id"]}'); return
    if not re.match(r'https?://[^/\s]+\.[^/\s]+', u) and not re.match(r'http://(localhost|127\.0\.0\.1)[:/]', u): bad.append(f'{what} has a broken page address: {r["id"]}')
    if on(domain(u), DIRECTORIES): bad.append(f'{what} uses a database or LinkedIn page as proof: {r["id"]}')
    if len(r['quote'].split()) < 4 and len(r['quote']) < 20: bad.append(f'{what} has a quote too short to prove anything: {r["id"]}')

bad += [f'no verdict: {i}' for i in sorted(C - set(V))] + [f'verdict for a company not in the list: {i}' for i in sorted(set(V) - C)]
keep = collections.Counter(k['id'] for k in K.values() if k['decision'] == 'KEEP')
for i, v in V.items():
    if v['verdict'] not in VERDICTS: bad.append(f'verdict must be FIT, NOT, MAYBE or UNCHECKED: {i} has "{v["verdict"]}"'); continue
    if v['verdict'] != 'FIT':
        if not v['reason']: bad.append(f'left out without a reason: {i}')
        continue
    proof(v, 'FIT')
    if not keep[i]: continue
    if not (N.get(i) or {}).get('company_name'): bad.append(f'no short name: {i}')
    if not L[i]: bad.append(f'no opening line: {i}')
    for l in L[i]:
        proof(l, 'Opening line'); bad += [f'{c} is empty in the lines: {i}' for c in ['line', *extra] if not l[c]]
    top = cfg['max_people_per_company']
    if top and keep[i] > top: bad.append(f'{keep[i]} people kept at {i}, the limit in config.json is {top}')
S = read(os.path.join(W, 'source.csv')); H = [h for h in S[0] if h and h not in ADDED + extra + ['What They Do']]; X = [*ADDED, *extra, 'What They Do', 'Final Email']
H = [h for h in H if h != 'Final Email']; fit, out, turn, done = [], [], collections.Counter(), set()
if len(K) != len(S): bad.append(f'contacts.csv has {len(K)} rows, the list has {len(S)}')
for n, r in enumerate(S, 1):
    c = K.get(str(n))
    if not c: bad.append(f'no contact row {n}'); continue
    e = c['email'].lower(); gone = lambda why: out.append(dict(r, **{'Left Out Because': why}))
    if c['decision'] == 'DROP':
        if not c['reason']: bad.append(f'dropped without a reason: {e}')
        gone(c['reason']); continue
    v = V.get(c['id'])
    if not v: continue
    if v['verdict'] != 'FIT': gone(f"{v['verdict']}: {v['reason']}"); continue
    if c['decision'] != 'KEEP': bad.append(f'not marked KEEP or DROP: {e}'); continue
    if c['flag'] and not c['flag_settled']: bad.append(f'kept, but nobody settled the flag "{c["flag"]}": {e}')
    if not c['first_name'] or not c['last_name']: bad.append(f'kept without a full name: {e}')
    if e in done: bad.append(f'kept twice: {e}'); continue
    if c['id'] not in N or not L[c['id']]: continue
    done.add(e); l = L[c['id']][turn[c['id']] % len(L[c['id']])]; turn[c['id']] += 1
    fit.append(dict({h: r.get(h) for h in H}, **{'Clean First Name': c['first_name'], 'Clean Last Name': c['last_name'], 'Clean Company Name': N[c['id']]['company_name'], 'Opening Line': l['line'], 'What They Do': v['what_they_do'], 'Final Email': e}, **{x: l[x] for x in extra}))
if bad:
    print(f'STOP: {len(bad)} problems, nothing written.'); print('\n'.join(bad[:80])); raise SystemExit(1)
if len(fit) + len(out) != len(S): stop('the totals do not add up, nothing written.')
if not fit: stop('nobody is left in the final file.')
F = final(client, name)
if os.path.exists(F) and '--replace' not in sys.argv: stop(f'{F} exists. Add --replace only to rebuild this same list.')
for f in ('checked.json',):
    if os.path.exists(os.path.join(W, f)): os.remove(os.path.join(W, f))
write(F, H + X, fit); write(os.path.join(W, 'left-out.csv'), H + ['Left Out Because'], out)
print(f"{len(fit)} people at {len(turn)} companies in Data. {len(out)} left out, each with a reason. Company verdicts: {dict(collections.Counter(v['verdict'] for v in V.values()))}")
empty = [i for i, v in V.items() if v['verdict'] == 'FIT' and not turn[i]]
if empty: print('Fitting companies with nobody to email:', ', '.join(empty))
