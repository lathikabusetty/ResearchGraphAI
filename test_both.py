import asyncio
from schemas import Paper
from semantic_search import SemanticSearchEngine
from openalex_client import OpenAlexClient

async def test():
    client = OpenAlexClient()
    ranker = SemanticSearchEngine()

    print("Fetching 'hed' candidates...")
    papers_hed = await client.search_papers("hed", limit=20)
    ranked_hed = ranker.rank_papers_semantically("hed", papers_hed)
    print("\n=== TOP 5 HED ===")
    for i, p in enumerate(ranked_hed[:5]):
        print(f"{i+1}. [{p.citation_count} cites] [sim={p.semantic_similarity}] {p.title}")

    print("\nFetching 'bone fracture detection system' candidates...")
    papers_bf = await client.search_papers("bone fracture detection system", limit=20)
    ranked_bf = ranker.rank_papers_semantically("bone fracture detection system", papers_bf)
    print("\n=== TOP 5 BONE FRACTURE ===")
    for i, p in enumerate(ranked_bf[:5]):
        print(f"{i+1}. [{p.citation_count} cites] [sim={p.semantic_similarity}] {p.title}")

if __name__ == '__main__':
    asyncio.run(test())
