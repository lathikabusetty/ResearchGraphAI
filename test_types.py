import httpx

url = 'https://api.openalex.org/works'

# Check types in OpenAlex
with httpx.Client(timeout=10, verify=False) as client:
    r = client.get(url, params={'search': 'hed', 'per_page': 50})
    works = r.json().get('results', [])
    types = set(w.get('type') for w in works if w.get('type'))
    print("Types found in search results:", types)

    # Let's inspect Holistically-Nested Edge Detection type
    r2 = client.get(url, params={'search': 'Holistically-Nested Edge Detection', 'per_page': 2})
    w2 = r2.json().get('results', [])
    if w2:
        print("\nXie & Tu 2015 paper type:", w2[0].get('type'))
        print("Xie & Tu primary location:", w2[0].get('primary_location'))
