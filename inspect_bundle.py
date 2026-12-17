import re

with open('preview_bundle.js', 'r', encoding='utf-8') as f:
    text = f.read()

# Find all /api endpoints
apis = set(re.findall(r'[\'"`](/api/[^\'"`\s\?]+)', text))
print('APIs found in bundle:')
for a in sorted(apis):
    print(' ', a)

# Search for openalex or search occurrences
matches = re.findall(r'(.{0,100}(?:/api/search|/api/research|openalex|fetch\([\'"`]/api|axios\.[a-z]+\([\'"`]/api).{0,100})', text, re.IGNORECASE)
print('\nContext around search/api calls:')
for m in matches[:15]:
    print('---')
    print(m.strip())
