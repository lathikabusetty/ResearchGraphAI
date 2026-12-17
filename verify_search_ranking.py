import asyncio
from agent_orchestrator import EmergentResearchAgents
from ai_copilot import AICopilotEngine

async def run_checks():
    orch = EmergentResearchAgents()
    copilot = AICopilotEngine()

    print("================== CHECK 1: 'hed' ==================")
    res_hed = await orch.run_discovery_loop("hed", max_papers=6)
    nodes_hed = res_hed.graph.nodes
    assert len(nodes_hed) > 0, "No nodes returned for HED!"
    for i, n in enumerate(nodes_hed[:5]):
        p = n.properties
        print(f"Rank {i+1}: [{p.get('year')}] [{p.get('citations')} cites] [{p.get('semantic_similarity')*100:.0f}% Match] {p.get('title')}")
    assert "holistically-nested" in nodes_hed[0].properties["title"].lower(), f"Rank 1 was {nodes_hed[0].properties['title']}, expected Holistically-Nested Edge Detection"

    print("\n================== CHECK 2: 'Metformin longevity' ==================")
    res_met = await orch.run_discovery_loop("Metformin longevity", max_papers=6)
    nodes_met = res_met.graph.nodes
    assert len(nodes_met) > 0, "No nodes returned for Metformin longevity!"
    for i, n in enumerate(nodes_met[:5]):
        p = n.properties
        print(f"Rank {i+1}: [{p.get('year')}] [{p.get('citations')} cites] [{p.get('semantic_similarity')*100:.0f}% Match] {p.get('title')}")
    # Verify top papers are about metformin and longevity/aging/lifespan
    for n in nodes_met[:3]:
        t_lower = n.properties["title"].lower()
        assert "metformin" in t_lower, f"Paper '{n.properties['title']}' is not about metformin!"

    print("\n================== CHECK 3: 'bone fracture detection system' ==================")
    res_bf = await orch.run_discovery_loop("bone fracture detection system", max_papers=6)
    nodes_bf = res_bf.graph.nodes
    assert len(nodes_bf) > 0, "No nodes returned for bone fracture!"
    for i, n in enumerate(nodes_bf[:5]):
        p = n.properties
        print(f"Rank {i+1}: [{p.get('year')}] [{p.get('citations')} cites] [{p.get('semantic_similarity')*100:.0f}% Match] {p.get('title')}")
    # Verify top papers are about bone fracture
    for n in nodes_bf[:3]:
        t_lower = n.properties["title"].lower()
        assert "fracture" in t_lower, f"Paper '{n.properties['title']}' is not about fracture!"

    print("\n================== CHECK 4: Deep Summarizer Distinctness ==================")
    top_paper_hed = nodes_hed[0].properties
    summary_hed = await copilot.summarize_paper(top_paper_hed)
    print(f"Executive Summary preview: {summary_hed.get('executive_summary', '')[:100]}...")
    print(f"Methodology preview: {summary_hed.get('methodology', '')[:100]}...")
    print(f"Architecture preview: {summary_hed.get('architecture', '')[:100]}...")
    pipeline = summary_hed.get('pipeline', [])
    print(f"Pipeline stages count: {len(pipeline)}")
    assert len(pipeline) == 5, f"Expected 5 pipeline stages, got {len(pipeline)}"
    assert summary_hed['executive_summary'] != summary_hed['methodology'], "Executive summary and methodology must not match!"
    assert summary_hed['methodology'] != summary_hed['architecture'], "Methodology and architecture must not match!"

    print("\nALL BACKEND CHECKS PASSED PERFECTLY!")

if __name__ == '__main__':
    asyncio.run(run_checks())
