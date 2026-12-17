import re

with open('preview_page.html', 'r', encoding='utf-8') as f:
    text = f.read()

scripts = re.findall(r'<script[^>]*src=[\'"]([^\'"]+)[\'"]', text)
print('Script sources:')
for s in scripts:
    print(' ', s)

api_calls = re.findall(r'[\'"`](/api/[^\'"`\s]+)[\'"`]', text)
print('API calls in HTML:')
for a in set(api_calls):
    print(' ', a)

# Also check for inline scripts
inline_scripts = re.findall(r'<script(?![^>]*src)[^>]*>(.*?)</script>', text, re.DOTALL)
print('Inline scripts count:', len(inline_scripts))
for i, sc in enumerate(inline_scripts):
    print(f'Inline script {i} length:', len(sc))
    endpoints = re.findall(r'[\'"`](/[^\'"`\s]+)[\'"`]', sc)
    print('  Endpoints in script:', [e for e in endpoints if 'api' in e])
