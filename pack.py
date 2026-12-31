"""Reassemble the original self-contained offline HTML from the static site."""
from pathlib import Path
import json
import re
import hashlib

root = Path(__file__).resolve().parent
source = (root / 'index.html').read_text(encoding='utf-8')
start = source.index('<script>const DATA=')
end = source.index("<script>'use strict';", start)
tags = source[start:end]
obj = json.loads(tags.split('const DATA=', 1)[1].split(';</script>', 1)[0])
for name, field in re.findall(r'<script src="./(data/(pages|rows)-[0-9]+\.js)"></script>', tags):
    script = (root / name).read_text(encoding='utf-8').strip()
    prefix = 'DATA.' + field + '.push(...'
    if not script.startswith(prefix) or not script.endswith(');'):
        raise ValueError('Invalid data file ' + name)
    obj[field].extend(json.loads(script[len(prefix):-2]))

payload = json.dumps(obj, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
html = (source[:start] + '<script>const DATA=' + payload + ';</script>' + source[end:]).encode()
if hashlib.sha256(html).hexdigest() != '5fc2bedbb57630977c362293d41492fbe69e23bd1cbff1c2a13d6e7599eff74e':
    raise ValueError('The reassembled HTML differs from the initial release.')
output = root / 'BTS-HK-118.html'
if output.exists() and output.read_bytes() != html:
    raise FileExistsError('A different file already exists at ' + str(output))
output.write_bytes(html)
print('Verified', output.name, len(obj['pages']), 'pages,', len(obj['rows']), 'records.')
