import asyncio, httpx

async def test():
    headers = {'User-Agent': 'ResearchGraphAI/2.0 (mailto:capstone@university.edu)'}
    async with httpx.AsyncClient(timeout=10.0, verify=False) as client:
        resp = await client.get('https://api.openalex.org/works', params={'search': 'bone fracture detection system', 'sort': 'cited_by_count:desc', 'per-page': 10}, headers=headers)
        print('=== cited_by_count:desc for bone fracture detection system ===')
        for w in resp.json().get('results', []):
            print(f"[{w.get('cited_by_count')} cites] {w.get('title')}")

if __name__ == '__main__':
    asyncio.run(test())
