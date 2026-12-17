import asyncio, httpx
import xml.etree.ElementTree as ET

async def t():
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, verify=False) as c:
        url = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi'
        params = {'db': 'pmc', 'term': 'metformin longevity', 'retmode': 'json', 'retmax': 5}
        r = await c.get(url, params=params)
        print('PubMed PMC status:', r.status_code)
        print(r.json())

if __name__ == '__main__':
    asyncio.run(t())
