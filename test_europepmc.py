import asyncio, httpx

async def t():
    async with httpx.AsyncClient(timeout=10.0, verify=False) as c:
        url = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search'
        
        # 1. Test hed
        params = {'query': 'Holistically-Nested Edge Detection', 'format': 'json', 'pageSize': 5}
        r = await c.get(url, params=params)
        print('Europe PMC HED Status:', r.status_code)
        if r.status_code == 200:
            for item in r.json().get('resultList', {}).get('result', []):
                print(f"[{item.get('citedByCount')} cites] {item.get('title')}")

        # 2. Test Metformin longevity
        params2 = {'query': 'metformin longevity', 'format': 'json', 'pageSize': 5}
        r2 = await c.get(url, params=params2)
        print('\nEurope PMC Metformin Status:', r2.status_code)
        if r2.status_code == 200:
            for item in r2.json().get('resultList', {}).get('result', []):
                print(f"[{item.get('citedByCount')} cites] {item.get('title')}")

        # 3. Test bone fracture detection
        params3 = {'query': 'bone fracture detection system', 'format': 'json', 'pageSize': 5}
        r3 = await c.get(url, params=params3)
        print('\nEurope PMC Bone Fracture Status:', r3.status_code)
        if r3.status_code == 200:
            for item in r3.json().get('resultList', {}).get('result', []):
                print(f"[{item.get('citedByCount')} cites] {item.get('title')}")

if __name__ == '__main__':
    asyncio.run(t())
