with open('preview_bundle.js', 'r', encoding='utf-8') as f:
    text = f.read()

import re
idx = text.find('/research/search')
print(text[idx - 200:idx + 600])
