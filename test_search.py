import asyncio
from agent_orchestrator import EmergentResearchAgents

async def test():
    orch = EmergentResearchAgents()
    queries = ["hed", "bone fracture detection", "deep learning", "graph neural network", "covid vaccine efficacy"]
    for q in queries:
        print(f"\n=================== QUERY: '{q}' ===================")
        res = await orch.run_discovery_loop(topic=q, max_papers=6)
        for idx, n in enumerate(res.graph.nodes[:5]):
            print(f"{idx+1}. [{n.properties.get('citations')} cites] [sim={n.properties.get('semantic_similarity')}] {n.properties.get('title')}")

if __name__ == '__main__':
    asyncio.run(test())
