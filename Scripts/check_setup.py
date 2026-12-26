"""Check that this computer and one client are ready before any list is run.
python Scripts/check_setup.py ["<client>"]"""
import importlib.util, os, re, sys
from common import ALIASES, client_dir, config, extra_names, slurp
bad, look = [], []
if sys.version_info < (3, 9): bad.append('Python 3.9 or newer is needed.')
for mod, pip in (('requests', 'requests'), ('bs4', 'beautifulsoup4')):
    if importlib.util.find_spec(mod) is None: bad.append(f'Python package missing. Run: python -m pip install {pip}')
if len(sys.argv) > 1:
    client = sys.argv[1]; D = client_dir(client); cfg = config(client); text = {}
    for f in ('Context/client.md', 'Context/fit.md', 'Context/campaigns.md', 'Copies/emails.md'):
        try: text[f] = slurp(os.path.join(D, f))
        except FileNotFoundError: bad.append(f'{f} is missing.'); continue
        n = text[f].count('[FILL IN')
        if n: bad.append(f'{f} still has {n} places marked [FILL IN].')
    if '[FILL IN' in slurp(os.path.join(D, 'config.json')): bad.append('config.json still has places marked [FILL IN].')
    extra = extra_names(cfg)
    for f in cfg['extra_fields']:
        if not f.get('name') or not f.get('what'): bad.append('config.json: every extra field needs a "name" and a "what".')
        if re.search(r'[{}|]', f.get('name', '')): bad.append(f"config.json: field name {f['name']} has a banned character.")
    if len(set(extra)) != len(extra): bad.append('config.json: two extra fields have the same name.')
    must = cfg['line']['must_include_field']
    if must and must not in extra: bad.append(f'config.json: line.must_include_field is "{must}", which is not one of the extra fields.')
    if not 1 <= cfg['line']['min_words'] <= cfg['line']['max_words']: bad.append('config.json: line.min_words and line.max_words do not make sense.')
    for k in cfg['columns']:
        if k not in ALIASES: bad.append(f'config.json: unknown column key "{k}". Use one of: {", ".join(ALIASES)}')
    copy = text.get('Copies/emails.md', '')
    blocks = re.findall(r'```[^\n]*\n(.*?)```', copy, re.S); body = '\n'.join(blocks)
    known = {'first_name', 'last_name', 'company_name', 'Opening Line', *extra}
    used = set(re.findall(r'\{\{\s*([^{}]+?)\s*\}\}', body))
    if copy and not blocks: bad.append('Copies/emails.md: put each email inside a ``` block, so it can be checked.')
    for u in sorted(used - known): bad.append(f'Copies/emails.md uses {{{{{u}}}}}, but no list will ever fill it. Fix the name or add it to extra_fields.')
    if blocks and 'Opening Line' not in used: bad.append('Copies/emails.md never uses {{Opening Line}}.')
    for e in sorted(set(extra) - used): look.append(f'the field "{e}" is filled for every person, but no email uses it.')
    for i, b in enumerate(blocks, 1):
        if b.count('{') != b.count('}'): bad.append(f'Copies/emails.md, block {i}: the curly brackets do not match.')
        if re.search('[\u2013\u2014]', b): bad.append(f'Copies/emails.md, block {i}: has a long dash.')
        if re.search(r'quick question|just following up|hope this (email )?finds you|circling back|touching base', b, re.I): bad.append(f'Copies/emails.md, block {i}: has a worn-out phrase.')
        if re.search(r'https?://|www\.', b): look.append(f'Copies/emails.md, block {i}: has a link. Links in a first email can hurt delivery.')
for b in bad: print('FIX  ', b)
for l in look: print('LOOK ', l)
print('READY' if not bad else f'NOT READY: {len(bad)} to fix'); raise SystemExit(1 if bad else 0)
