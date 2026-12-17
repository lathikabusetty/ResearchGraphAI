import asyncio, httpx
import xml.etree.ElementTree as ET

async def t():
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True, verify=False) as c:
        url = 'https://export.arxiv.org/api/query?search_query=all:hed+edge+detection&start=0&max_results=5'
        r = await c.get(url)
        print('arXiv status:', r.status_code)
        root = ET.fromstring(r.text)
        ns = {'atom': 'http://www.w3.org/2005/Atom'}
        for entry in root.findall('atom:entry', ns):
            t = entry.find('atom:title', ns).text.strip().replace('\n', ' ')
            print('Paper:', t)

if __name__ == '__main__':
    asyncio.run(t())
