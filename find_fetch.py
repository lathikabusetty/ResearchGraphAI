import re

with open('preview_bundle.js', 'r', encoding='utf-8') as f:
    text = f.read()

# Look for fetch or axios
fetches = re.findall(r'(.{0,100}fetch\(.{0,100})', text)
print('Fetch calls found:', len(fetches))
for f_call in fetches[:10]:
    print(' ', f_call.strip())

# Look for URL patterns or endpoints
urls = set(re.findall(r'https?://[^\s\'"`]+', text))
print('\nAbsolute URLs found:')
for u in sorted(urls):
    print(' ', u)

# Search for BACKEND_URL or api
env_vars = set(re.findall(r'[A-Za-z0-9_]*API[A-Za-z0-9_]*', text))
print('\nAPI variables/constants:')
for e in sorted(env_vars)[:20]:
    print(' ', e)
