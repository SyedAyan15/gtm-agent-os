"""Step 9. Compare what is in the sending tool with the final file, person by person and field by field.
python Scripts/compare_campaign.py "<client>" "<list>" "<export file>" """
import json, sys
from common import config, export_rows, extra_names, final, read
if len(sys.argv) != 4: raise SystemExit(__doc__)
client, name, path = sys.argv[1:]; extra = extra_names(config(client)); G = {}
X = export_rows(path)
for x in X: G.setdefault(x['email'], []).append(x)
F = {r['Final Email']: r for r in read(final(client, name))}
bad = [f'missing from the campaign: {e}' for e in F if e not in G] + [f'in the campaign but not in the file: {e}' for e in G if e not in F] + [f'twice in the campaign: {e}' for e, v in G.items() if len(v) > 1]
for e, r in F.items():
    if e not in G: continue
    x = G[e][0]; cf = x.get('custom_fields') or {}; cf = json.loads(cf) if isinstance(cf, str) else cf
    pairs = [('first name', x.get('first_name'), r['Clean First Name']), ('last name', x.get('last_name'), r['Clean Last Name']), ('company', x.get('company_name'), r['Clean Company Name'])] + [(k, cf.get(k, x.get(k)), r[k]) for k in ['Opening Line', *extra]]
    bad += [f'{e}: {k} is "{a or ""}" in the campaign and "{b}" in the file' for k, a, b in pairs if (a or '').strip() != (b or '').strip()]
print(f'{len(X)} in the campaign, {len(F)} in the file, {len(bad)} differences')
if bad: print('\n'.join(bad[:80]))
raise SystemExit(1 if bad else 0)
