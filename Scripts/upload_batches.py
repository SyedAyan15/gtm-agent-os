"""Step 8. Write the people to upload as batches of 100, only if this exact file passed check_list.py --proof.
python Scripts/upload_batches.py "<client>" "<list>" """
import json, os, shutil, sys
from common import config, extra_names, file_hash, final, read, slurp, stop, work
if len(sys.argv) != 3: raise SystemExit(__doc__)
client, name = sys.argv[1:]; extra = extra_names(config(client)); W = work(client, name); F = final(client, name); p = os.path.join(W, 'checked.json')
R = read(F)
if not os.path.exists(p): stop('this list has not passed check_list.py --proof.')
if json.loads(slurp(p))['sha256'] != file_hash(F): stop('the file in Data changed after it was checked. Run check_list.py --proof again.')
L = [{'email': r['Final Email'], 'first_name': r['Clean First Name'], 'last_name': r['Clean Last Name'], 'company_name': r['Clean Company Name'], 'custom_fields': {k: r[k] for k in ['Opening Line', *extra]}} for r in R]
D = os.path.join(W, 'upload'); shutil.rmtree(D, ignore_errors=True); os.makedirs(D)
for n, i in enumerate(range(0, len(L), 100), 1):
    with open(os.path.join(D, f'batch-{n:02d}.json'), 'w', encoding='utf-8') as f: json.dump(L[i:i + 100], f, ensure_ascii=False, indent=1)
print(f'{len(L)} people in {n} batches in {D}')
