import asyncio, httpx, re
from typing import List, Dict, Any
from schemas import Paper

async def fetch_europepmc(query: str, limit: int = 25) -> List[Paper]:
    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
    clean_query = query.strip()
    params = {
        "query": clean_query,
        "format": "json",
        "pageSize": min(limit, 25),
        "resultType": "core"
    }
    papers: List[Paper] = []
    try:
        async with httpx.AsyncClient(timeout=10.0, verify=False) as client:
            resp = await client.get(url, params=params)
            if resp.status_code == 200:
                results = resp.json().get("resultList", {}).get("result", [])
                for item in results:
                    title = item.get("title", "").strip().rstrip(".")
                    abstract = item.get("abstractText", "")
                    cites = item.get("citedByCount", 0)
                    year = int(item.get("pubYear", 2022)) if item.get("pubYear") and item.get("pubYear").isdigit() else 2022
                    authors_raw = item.get("authorString", "")
                    authors = [a.strip() for a in authors_raw.split(",") if a.strip()][:5]
                    venue = item.get("journalTitle") or "Peer-Reviewed Journal"
                    doi = item.get("doi")
                    pid = item.get("id") or item.get("pmcid") or f"epmc_{abs(hash(title))}"
                    
                    if title:
                        papers.append(Paper(
                            id=str(pid),
                            title=title,
                            authors=authors,
                            year=year,
                            citation_count=cites,
                            abstract=abstract,
                            doi=doi,
                            url=f"https://doi.org/{doi}" if doi else f"https://europepmc.org/article/MED/{pid}",
                            venue=venue[:60],
                            publisher=venue[:40],
                            paper_type="article",
                            topics=[clean_query]
                        ))
    except Exception as e:
        print(f"Europe PMC error: {e}")
    return papers

async def test():
    print("Testing Europe PMC for 'metformin longevity'...")
    papers = await fetch_europepmc("metformin longevity", 10)
    for idx, p in enumerate(papers[:5]):
        print(f"{idx+1}. [{p.citation_count} cites] [{p.year}] {p.title}")

    print("\nTesting Europe PMC for 'bone fracture detection'...")
    papers2 = await fetch_europepmc("bone fracture detection", 10)
    for idx, p in enumerate(papers2[:5]):
        print(f"{idx+1}. [{p.citation_count} cites] [{p.year}] {p.title}")

if __name__ == '__main__':
    asyncio.run(test())
