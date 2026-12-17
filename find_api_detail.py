with open('preview_bundle.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = [m.start() for m in re.finditer(r'https://litgraph-ai--82l87doe\.preview\.emergentagent\.com/api', text)]
for idx in matches:
    print('--- MATCH ---')
    print(text[max(0, idx - 50):min(len(text), idx + 250)])
