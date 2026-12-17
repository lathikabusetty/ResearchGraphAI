with open('preview_bundle.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'(.{0,50}\bur\b.{0,100})', text)
for m in matches[:25]:
    if any(k in m for k in ['http', 'get', 'post', 'api', 'search', 'fetch', 'axios', '${', '`']):
        print('---')
        print(m.strip())
