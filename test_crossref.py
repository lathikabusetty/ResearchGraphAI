import asyncio, httpx

async def t():
    async with httpx.AsyncClient(timeout=10.0, verify=False) as c:
        headers = {'User-Agent': 'ResearchGraphAI/2.0 (mailto:scholar.capstone@university.edu)'}
        url = 'https://api.crossref.org/works'
        
        # 1. Test hed
        params = {'query': 'hed Holistically-Nested Edge Detection', 'rows': 5}
        r = await c.get(url, params=params, headers=headers)
        print('CrossRef HED Status:', r.status_code)
        if r.status_code == 200:
            for item in r.json().get('message', {}).get('items', []):
                t = item.get('title', [''])[0]
                cites = item.get('is-referenced-by-count', 0)
                print(f"[{cites} cites] {t}")

        # 2. Test Metformin longevity
        params2 = {'query': 'metformin longevity', 'rows': 5}
        r2 = await c.get(url, params=params2, headers=headers)
        print('\nCrossRef Metformin Status:', r2.status_code)
        if r2.status_code == 200:
            for item in r2.json().get('message', {}).get('items', []):
                t = item.get('title', [''])[0]
                cites = item.get('is-referenced-by-count', 0)
                print(f"[{cites} cites] {t}")

if __name__ == '__main__':
    asyncio.run(t())
