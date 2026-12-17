import asyncio
from agent_orchestrator import EmergentResearchAgents

async def main():
    orc = EmergentResearchAgents()
    print("=== TESTING HED SEARCH ===")
    res = await orc.run_discovery_loop('hed', max_papers=10)
    for i, n in enumerate(res.graph.nodes[:10]):
        p = n.properties
        print(f"  [{i+1}] {p.get('title')} ({p.get('year')}) | {p.get('venue')} | Citations: {p.get('citations')} | Sim: {p.get('semantic_similarity')}")

asyncio.run(main())
