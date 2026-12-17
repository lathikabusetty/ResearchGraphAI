import asyncio, httpx

async def t():
    async with httpx.AsyncClient(timeout=10.0, verify=False) as c:
        url = 'https://api.semanticscholar.org/graph/v1/paper/search'
        
        # 1. Test hed
        params = {'query': 'hed', 'limit': 5, 'fields': 'title,abstract,authors,year,citationCount,venue'}
        r = await c.get(url, params=params)
        print('Semantic Scholar HED Status:', r.status_code)
        for p in r.json().get('data', []):
            print(f"[{p.get('citationCount')} cites] {p.get('title')}")

        # 2. Test Metformin longevity
        params2 = {'query': 'Metformin longevity', 'limit': 5, 'fields': 'title,abstract,authors,year,citationCount,venue'}
        r2 = await c.get(url, params=params2)
        print('\nSemantic Scholar Metformin Status:', r2.status_code)
        for p in r2.json().get('data', []):
            print(f"[{p.get('citationCount')} cites] {p.get('title')}")

        # 3. Test bone fracture detection system
        params3 = {'query': 'bone fracture detection system', 'limit': 5, 'fields': 'title,abstract,authors,year,citationCount,venue'}
        r3 = await c.get(url, params=params3)
        print('\nSemantic Scholar Bone Fracture Status:', r3.status_code)
        for p in r3.json().get('data', []):
            print(f"[{p.get('citationCount')} cites] {p.get('title')}")

if __name__ == '__main__':
    asyncio.run(t())
