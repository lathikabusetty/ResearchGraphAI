import httpx, json

url = 'https://litgraph-ai--82l87doe.preview.emergentagent.com/api/research/search'
queries = ['bone fracture detection system', 'hed', 'metformin longevity']

with httpx.Client(timeout=15, verify=False) as client:
    for q in queries:
        payload = {'query': q, 'mode': 'semantic', 'year_from': 2019, 'per_page': 10}
        try:
            r = client.post(url, json=payload)
            print(f'=== Query: {q} === Status: {r.status_code}')
            if r.status_code == 200:
                data = r.json()
                results = data.get('results', [])
                print(f'Found {len(results)} results')
                for i, p in enumerate(results[:3]):
                    print(f"  [{i+1}] {p.get('title')} ({p.get('year')}) - {p.get('venue')}")
            else:
                print('Error response:', r.text[:200])
        except Exception as e:
            print('Request error:', e)
