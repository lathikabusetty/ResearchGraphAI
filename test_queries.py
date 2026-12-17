import asyncio
from schemas import Paper
from semantic_search import SemanticSearchEngine
from openalex_client import OpenAlexClient

async def test():
    client = OpenAlexClient()
    ranker = SemanticSearchEngine()

    queries = ["image segmentation", "cancer immunotherapy", "quantum computing"]
    for q in queries:
        papers = await client.search_papers(q, limit=10)
        ranked = ranker.rank_papers_semantically(q, papers)
        print(f"\n=== TOP 5 FOR '{q}' ===")
        for i, p in enumerate(ranked[:5]):
            print(f"{i+1}. [{p.citation_count} cites] [sim={p.semantic_similarity}] {p.title}")

if __name__ == '__main__':
    asyncio.run(test())
