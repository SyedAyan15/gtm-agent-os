"""Runs the whole pipeline on made-up companies served from this computer. No internet needed."""
import csv, functools, http.server, json, os, re, shutil, subprocess, sys, tempfile, threading, unittest
TOOLS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT = os.path.dirname(TOOLS); sys.path.insert(0, TOOLS)
import common
LINE = 'You are opening a fourth restaurant in Leeds in March, and I imagine managers want the first rota sorted before the doors open.'
QUOTE = 'Our fourth restaurant opens in Leeds in March'
PAGE = '<html><title>Kettle</title><body><h1>Copper Kettle</h1><p>We run three restaurants in Yorkshire.</p><p>Our fourth restaurant opens in Leeds in March</p><a href="/news.html">News</a><a href="/about.html">About</a></body></html>'

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

def slurp(p):
    with open(p, encoding='utf-8') as f: return f.read()
def put(p, t):
    with open(p, 'w', encoding='utf-8') as f: f.write(t)
def save(path, rows, header=None): common.write(path, header or list(rows[0]), rows)
def load(path): return common.read(path)

class Pipeline(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.t, True)
        self.clients = os.path.join(self.t, 'Clients'); os.mkdir(self.clients)
        www = os.path.join(self.t, 'www'); os.mkdir(www)
        for f in ('index.html', 'news.html', 'about.html'): put(os.path.join(www, f), PAGE)
        self.s = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=www))
        threading.Thread(target=self.s.serve_forever, daemon=True).start(); self.addCleanup(self.s.server_close); self.addCleanup(self.s.shutdown)
        self.url = f'http://127.0.0.1:{self.s.server_port}/news.html'
        self.ok('new_client.py', 'Acme')
        d = self.d = os.path.join(self.clients, 'Acme'); shutil.rmtree(d); shutil.copytree(os.path.join(ROOT, 'Clients', 'example-client'), d)
        self.w = os.path.join(d, 'Work', 'L'); self.csv = os.path.join(self.t, 'leads.csv')
        P = lambda f, l, e, c, w, t='Director', m='google': {'First Name': f, 'Last Name': l, 'Job Title': t, 'Work Email': e, 'Company': c, 'Website': w, 'Email Provider': m}
        save(self.csv, [P('DANA', 'Whitlock', 'dana@kettle.test', 'Copper Kettle Ltd', 'https://www.kettle.test/home'),
                        P('Sam', 'Reed 020 555', 'sam@kettle.test', 'Copper Kettle Ltd', 'kettle.test'),
                        P('Dana', 'Whitlock', 'dana@kettle.test', 'Copper Kettle Ltd', 'kettle.test'),
                        P('Front', 'Desk', 'info@kettle.test', 'Copper Kettle Ltd', 'kettle.test'),
                        P('Lee', 'Marsh', 'lee@forks.test', 'Forks Supply', 'forks.test'),
                        P('Old', 'Friend', 'new.person@known.test', 'Known', 'known.test'),
                        P('Ann', 'Page', 'ann@pagecafe.test', 'Page Cafe', 'https://facebook.com/pagecafe', m='microsoft')])
        self.old = os.path.join(self.t, 'old.json')
        put(self.old, json.dumps({'export': 'id,email\n1,someone@known.test\n'}))

    def run_tool(self, tool, *a):
        r = subprocess.run([sys.executable, '-B', os.path.join(TOOLS, tool), *a], capture_output=True, text=True, encoding='utf-8', env=dict(os.environ, GTM_CLIENTS_DIR=self.clients, PYTHONIOENCODING='utf-8'))
        self.assertNotIn('Traceback', r.stderr, r.stderr); return r.returncode, r.stdout + r.stderr
    def ok(self, *a):
        c, o = self.run_tool(*a); self.assertEqual(c, 0, o); return o
    def refuses(self, why, *a):
        c, o = self.run_tool(*a); self.assertNotEqual(c, 0, o); self.assertIn(why, o); return o
    def f(self, n): return os.path.join(self.w, n)

    def answers(self, **ch):
        v = lambda i, x, r='': {'id': i, 'verdict': x, 'what_they_do': 'runs restaurants', 'quote': QUOTE if x == 'FIT' else '', 'source_url': self.url if x == 'FIT' else '', 'reason': r}
        save(self.f('verdicts-01.csv'), [v('kettle.test', 'FIT'), v('forks.test', 'NOT', 'Supplier'), v('pagecafe.test', 'UNCHECKED', 'No site')])
        save(self.f('second-look-01.csv'), [v('pagecafe.test', 'NOT', 'One cafe only')])
        save(self.f('names.csv'), [{'id': 'kettle.test', 'company_name': ch.get('name', 'copper kettle')}])
        save(self.f('lines-01.csv'), [{'id': 'kettle.test', 'line': ch.get('line', LINE), 'Audience': 'managers', 'Company Type': 'restaurant groups', 'quote': ch.get('quote', QUOTE), 'source_url': ch.get('url', self.url)}])
        C = load(self.f('contacts.csv'))
        for c in C:
            if c['id'] == 'kettle.test' and not c['decision']:
                c['decision'] = 'KEEP'; c['first_name'] = c['first_name'].title()
                if c['flag'] and ch.get('settle', True): c['last_name'] = 'Reed'; c['flag_settled'] = 'phone number removed'
        save(self.f('contacts.csv'), C)
    def prepared(self): return self.ok('prepare_list.py', 'Acme', self.csv, 'L', '--older', self.old)

    def test_whole_run(self):
        o = self.prepared(); self.assertIn('7 people', o)
        R = {c['row']: c for c in load(self.f('contacts.csv'))}
        self.assertEqual([R[str(i)]['reason'] for i in range(1, 8)], ['', '', 'Duplicate email', 'Shared mailbox, not a person', '', 'Colleague of someone in an earlier campaign', ''])
        self.assertIn('Number', R['2']['flag'])
        self.assertEqual({c['id'] for c in load(self.f('companies.csv'))}, {'kettle.test', 'forks.test', 'pagecafe.test'})
        self.refuses('no verdict', 'build_final.py', 'Acme', 'L')
        self.answers(); self.assertIn('2 people at 1 companies', self.ok('build_final.py', 'Acme', 'L'))
        self.assertEqual(len(load(self.f('left-out.csv'))), 5)
        self.refuses('has not passed', 'upload_batches.py', 'Acme', 'L')
        self.ok('check_list.py', 'Acme', 'L'); self.refuses('has not passed', 'upload_batches.py', 'Acme', 'L')
        self.assertIn('PASSED', self.ok('check_list.py', 'Acme', 'L', '--proof')); self.ok('upload_batches.py', 'Acme', 'L')
        B = json.loads(slurp(self.f('upload/batch-01.json')))
        self.assertEqual([(b['first_name'], b['last_name'], b['company_name']) for b in B], [('Dana', 'Whitlock', 'copper kettle'), ('Sam', 'Reed', 'copper kettle')])
        self.assertEqual(B[0]['custom_fields'], {'Opening Line': LINE, 'Audience': 'managers', 'Company Type': 'restaurant groups'})
        ex = self.f('export.json'); put(ex, json.dumps(B)); self.assertIn('0 differences', self.ok('compare_campaign.py', 'Acme', 'L', ex))
        B[0]['custom_fields']['Audience'] = 'owners'; put(ex, json.dumps(B)); self.refuses('1 differences', 'compare_campaign.py', 'Acme', 'L', ex)
        put(ex, json.dumps(B[1:])); self.refuses('missing from the campaign', 'compare_campaign.py', 'Acme', 'L', ex)
        self.refuses('exists', 'build_final.py', 'Acme', 'L')
        F = os.path.join(self.d, 'Data', 'L.csv'); X = load(F); X[0]['Opening Line'] += ' '; save(F, X)
        self.refuses('changed after it was checked', 'upload_batches.py', 'Acme', 'L')

    def test_prepare_refuses(self):
        self.refuses('--first-campaign', 'prepare_list.py', 'Acme', self.csv, 'L')
        self.refuses('no client called', 'prepare_list.py', 'Nobody', self.csv, 'L', '--first-campaign')
        self.refuses('not a usable', 'prepare_list.py', 'Acme', self.csv, '../L', '--first-campaign')
        bad = os.path.join(self.t, 'bad.csv'); save(bad, [{'Name': 'x', 'Email': 'y@z.com'}]); self.refuses('no column found', 'prepare_list.py', 'Acme', bad, 'L', '--first-campaign')
        self.refuses('file not found', 'prepare_list.py', 'Acme', self.csv, 'L', '--older', 'missing.json')
        self.prepared(); self.refuses('already exists', 'prepare_list.py', 'Acme', self.csv, 'L', '--first-campaign')

    def test_provider_split(self):
        self.assertIn('1 people', self.ok('prepare_list.py', 'Acme', self.csv, 'M', '--first-campaign', '--provider', 'microsoft'))

    def test_build_refuses(self):
        self.prepared()
        for why, ch in (('nobody settled the flag', {'settle': False}), ('database or LinkedIn', {'url': 'https://www.linkedin.com/company/kettle'}), ('without a quote', {'quote': ''}), ('too short', {'quote': 'Leeds'}), ('no short name', {'name': ''})):
            with self.subTest(why):
                C = load(self.f('contacts.csv'))
                for c in C:
                    if c['decision'] == 'KEEP': c['decision'] = c['flag_settled'] = ''
                save(self.f('contacts.csv'), C); self.answers(**ch); self.refuses(why, 'build_final.py', 'Acme', 'L')
        self.answers(); save(self.f('verdicts-02.csv'), load(self.f('verdicts-01.csv'))); self.refuses('appears twice', 'build_final.py', 'Acme', 'L')

    def test_check_refuses(self):
        self.prepared()
        for why, ch in (('not on the page', {'quote': 'We won an award for the best soup'}), ('long dash', {'line': LINE.replace(', and', ' \u2014 and')}), ('goes stale', {'line': LINE.replace('are opening', 'recently opened')}),
                        ('tired phrase', {'line': 'Congrats! ' + LINE}), ('does not say it', {'line': LINE.replace('managers', 'people')}), ('allowed 12 to 28', {'line': 'You run restaurants and managers care.'}),
                        ('not normalised', {'name': 'Copper-Kettle'}), ('legal ending', {'name': 'kettle ltd'}), ('banned phrase', {'line': LINE.replace('restaurant', 'foodie place')})):
            with self.subTest(why):
                self.answers(**ch); self.ok('build_final.py', 'Acme', 'L', '--replace'); self.refuses(why, 'check_list.py', 'Acme', 'L', '--proof')
                self.refuses('has not passed', 'upload_batches.py', 'Acme', 'L')

    def test_reader(self):
        import read_websites as rw
        host = f'127.0.0.1:{self.s.server_port}'; real = rw.get
        rw.get = lambda u: real(re.sub(r'https?://(www\.)?kettle\.test', f'http://{host}', u)) if 'kettle' in u or '127.0.0.1' in u else (_ for _ in ()).throw(Exception('no such site'))
        self.addCleanup(setattr, rw, 'get', real); out = os.path.join(self.t, 'pages'); os.mkdir(out)
        self.assertIn(rw.site({'id': 'kettle.test', 'website': 'kettle.test'}, out, rw.KINDS), ('ok', 'thin'))
        d = json.loads(slurp(os.path.join(out, 'kettle.test.json'))); self.assertIn(QUOTE, d['pages'][0]['text']); self.assertGreaterEqual(len(d['pages']), 3)
        self.assertEqual(len(rw.spread([f'https://a.test/events/{i}' for i in range(40)] + ['https://a.test/our-long-locations-page'])), 7)
        self.assertEqual(rw.site({'id': 'gone', 'website': 'gone.test'}, out, rw.KINDS), 'error'); self.assertEqual(rw.site({'id': 'none', 'website': ''}, out, rw.KINDS), 'error')

    def test_setup_check(self):
        self.ok('check_setup.py'); self.assertIn('READY', self.ok('check_setup.py', 'Acme'))
        self.ok('new_client.py', 'Fresh Co'); self.refuses('[FILL IN]', 'check_setup.py', 'Fresh Co'); self.refuses('already exists', 'new_client.py', 'Fresh Co'); self.refuses('used by this project', 'new_client.py', 'example-client')
        p = os.path.join(self.d, 'Copies', 'emails.md'); put(p, slurp(p).replace('{{Audience}}', '{{Audiance}}', 1))
        self.refuses('Audiance', 'check_setup.py', 'Acme')

class Project(unittest.TestCase):
    def test_agents_and_skills(self):
        d = os.path.join(ROOT, '.claude'); files = [os.path.join(d, 'agents', f) for f in os.listdir(os.path.join(d, 'agents'))] + [os.path.join(d, 'skills', s, 'SKILL.md') for s in os.listdir(os.path.join(d, 'skills'))]
        self.assertEqual(len(files), 12)
        for f in files:
            h = slurp(f).split('---')[1]; name = re.search(r'^name: ([a-z-]+)$', h, re.M)[1]
            self.assertIn(name, f); self.assertNotIn(': ', re.search(r'^description: (.+)$', h, re.M)[1], f)
    def test_guard(self):
        g = json.loads(slurp(os.path.join(ROOT, '.claude', 'settings.json')))['hooks']['PreToolUse'][0]
        for t in ('mcp__Smartlead__update_campaign_status', 'mcp__claude_ai_Smartlead_MCP__bulk_update_campaign_status', 'mcp__x__delete_campaign'): self.assertRegex(t, g['matcher'])
        for t in ('mcp__Smartlead__update_campaign_schedule', 'mcp__Smartlead__create_campaign', 'Bash'): self.assertNotRegex(t, g['matcher'])
        cmd = g['hooks'][0]['command']; self.assertTrue(cmd.startswith("echo '") and cmd.endswith("'")); self.assertEqual(json.loads(cmd[6:-1])['hookSpecificOutput']['permissionDecision'], 'deny')
    def test_links_and_dashes(self):
        for base, dirs, fs in os.walk(ROOT):
            dirs[:] = [x for x in dirs if x not in ('.git', 'Work', '.venv', 'venv') and not (base.endswith('Clients') and x not in ('example-client', 'new-client-template'))]
            for f in fs:
                if not f.endswith('.md'): continue
                s = slurp(os.path.join(base, f)); self.assertNotIn('\u2014', s, f)
                for l in re.findall(r'\]\(([^)#]+)\)', s):
                    if not l.startswith('http'): self.assertTrue(os.path.exists(os.path.join(base, l)), f'{f}: {l}')

if __name__ == '__main__': unittest.main()
