"""Is the repository fit to be published? Links, front matter, versions, private paths, functions that the documentation names.
   python tests/check_repo.py"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, 'skills', 'fivem-cinematics')
bad = []
read = lambda *p: open(os.path.join(*p), encoding='utf-8').read()


def ok(v, text):
    if not v:
        bad.append(text)


files = []
for d, dirs, names in os.walk(ROOT):
    dirs[:] = [x for x in dirs if x not in ('.git', 'node_modules', '__pycache__', '.cut', 'out')]
    files += [os.path.join(d, n) for n in names]
texts = {f: read(f) for f in files if f.endswith(('.md', '.lua', '.js', '.mjs', '.py', '.json', '.html', '.yml'))}

# front matter of the skill
head = re.match(r'---\n(.*?)\n---\n', texts[os.path.join(SKILL, 'SKILL.md')], re.S)
ok(head, 'SKILL.md has no front matter in its first line')
meta = dict(re.findall(r'^(\w[\w-]*): (.+)$', head.group(1), re.M)) if head else {}
ok(meta.get('name') == 'fivem-cinematics', 'the name of the skill is not that of its folder')
ok(80 < len(meta.get('description', '')) <= 1024, f"description: {len(meta.get('description', ''))} characters, 1024 are allowed")
ok(': ' not in meta.get('description', ''), 'a colon with a space in the description breaks the YAML')
ok(texts[os.path.join(SKILL, 'SKILL.md')].count('\n') < 500, 'SKILL.md is longer than 500 lines')

# versions
plugin, market = json.loads(read(ROOT, '.claude-plugin', 'plugin.json')), json.loads(read(ROOT, '.claude-plugin', 'marketplace.json'))
ok(plugin['name'] == market['plugins'][0]['name'], 'plugin.json and marketplace.json name different plugins')
ok(f"## {plugin['version']}" in read(ROOT, 'CHANGELOG.md'), 'the version of plugin.json is not in the changelog')

for f, t in texts.items():
    name = os.path.relpath(f, ROOT).replace('\\', '/')
    if f.endswith('.json'):
        try: json.loads(t)
        except ValueError as e: bad.append(f'{name}: {e}')
    if f.endswith('.md'):
        for link in re.findall(r'\]\((?!https?:|#|mailto:)([^)#\s]+)', t):
            ok(os.path.exists(os.path.join(os.path.dirname(f), link)), f'{name}: link to {link} leads nowhere')
        for path in re.findall(r'`((?:references|scripts|assets)/[\w./-]+\.\w+)`', t):
            base = SKILL
            ok(os.path.exists(os.path.join(base, path)), f'{name}: {path} does not exist')
    if name != 'tests/check_repo.py':
        for pat, what in ((r'[A-Za-z]:[\\/]+Users[\\/]+(?!<)\w+', 'a path with a user name'), (r'/home/(?!runner)\w+', 'a path with a user name'), (r'[\w.+-]+@(?:gmail|hotmail|outlook|proton)\.\w+', 'an e-mail address'),
                          (r'(?:ghp|gho|github_pat)_\w{20,}|cfxk_\w+|sk-[A-Za-z0-9]{20,}', 'a key')):
            m = re.search(pat, t)
            ok(not m, f'{name}: {what}: {m.group(0) if m else ""}')

# what the documentation calls has to exist
kit = texts[os.path.join(SKILL, 'assets', 'cinekit', 'client', 'stage.lua')] + texts[os.path.join(SKILL, 'assets', 'cinekit', 'client', 'director.lua')]
have = set(re.findall(r'function K\.(\w+)', kit))
for f, t in texts.items():
    if f.endswith('.md') or '/films/' in f.replace('\\', '/'):
        for n in set(re.findall(r'\bk\.(\w+)\(', t)) | (set(re.findall(r'`k\.(\w+)', t))):
            ok(n in have, f'{os.path.relpath(f, ROOT)}: k.{n} is not in the kit')
api = texts[os.path.join(SKILL, 'references', 'shot-api.md')]
for n in sorted(have):
    ok(re.search(rf'\bk\.{n}\b', api) or n in ('ground', 'model', 'driver'), f'k.{n} is not described in shot-api.md')

if bad:
    print('\n'.join('- ' + b for b in bad))
    sys.exit(f'{len(bad)} things to put right')
print(f'{len(files)} files, {len(have)} functions of the kit: fit to be published')
