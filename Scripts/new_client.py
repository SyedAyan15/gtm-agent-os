"""Create a client folder from the template.
python Scripts/new_client.py "<client>" """
import json, os, shutil, sys
from common import CLIENTS, ROOT, safe, slurp, stop
if len(sys.argv) != 2: raise SystemExit(__doc__)
name = safe(sys.argv[1], 'client'); target = os.path.join(CLIENTS, name)
if name.lower() in ('example-client', 'new-client-template'): stop('that name is used by this project. Choose another.')
if os.path.exists(target): stop(f'{target} already exists. Nothing was changed.')
shutil.copytree(os.path.join(ROOT, 'Clients', 'new-client-template'), target, ignore=shutil.ignore_patterns('.gitkeep'))
p = os.path.join(target, 'config.json'); c = json.loads(slurp(p)); c['client'] = name
with open(p, 'w', encoding='utf-8') as f: json.dump(c, f, ensure_ascii=False, indent=2)
print(f'Created {target}\nNext: fill in Context and Copies (the /new-client command does this with you), then run python Scripts/check_setup.py "{name}"')
