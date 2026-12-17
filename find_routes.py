with open('preview_bundle.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
routes = set(re.findall(r'[\'"`](/api[^\'"`]*)[\'"`]', text))
for r in sorted(routes):
    print(r)
