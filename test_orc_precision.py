import asyncio
from agent_orchestrator import EmergentResearchAgents

async def main():
    orc = EmergentResearchAgents()
    for q in ['bone fracture detection system', 'hed', 'metformin longevity']:
        print(f"\n=================== ORCHESTRATOR TEST: {q} ===================")
        res = await orc.run_discovery_loop(q, max_papers=6)
        print(f"Total Papers Returned: {len(res.graph.nodes)}")
        for i, node in enumerate(res.graph.nodes[:5]):
            p = node.properties
            print(f"  [{i+1}] {p.get('title')} ({p.get('year')}) | Sim: {p.get('semantic_similarity')} | Citations: {p.get('citations')}")

asyncio.run(main())
