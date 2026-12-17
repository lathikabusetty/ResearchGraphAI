import asyncio
from agent_orchestrator import EmergentResearchAgents

async def test():
    orch = EmergentResearchAgents()
    print("Testing 'hed' with year_from=2015, year_to=2015...")
    res = await orch.run_discovery_loop(topic="hed", max_papers=6, year_from=2015, year_to=2015)
    print("=== RESULTS (year=2015) ===")
    for idx, n in enumerate(res.graph.nodes[:5]):
        print(f"{idx+1}. [{n.properties.get('year')}] [{n.properties.get('citations')} cites] {n.properties.get('title')}")

    print("\nTesting 'hed' with paper_type='conference'...")
    res2 = await orch.run_discovery_loop(topic="hed", max_papers=6, paper_type="conference")
    print("=== RESULTS (paper_type=conference) ===")
    for idx, n in enumerate(res2.graph.nodes[:5]):
        print(f"{idx+1}. [{n.properties.get('paper_type')}] [{n.properties.get('citations')} cites] {n.properties.get('title')}")

if __name__ == '__main__':
    asyncio.run(test())
