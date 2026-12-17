import asyncio
import re
from typing import List, Dict, Any, Set, Optional
from schemas import (
    Paper, Claim, ContradictionPair, ResearchGraph, 
    GraphNode, GraphEdge, ResearchAnalysisResponse, EvidenceDistribution, ConsensusVerdict
)
from openalex_client import OpenAlexClient
from nli_engine import NLIEvidenceEngine
from semantic_search import SemanticSearchEngine

class EmergentResearchAgents:
    """
    Coordinates multi-agent dialectical research discovery:
    1. Scout Agent (OpenAlex API global citation retrieval: IEEE, Nature, ACM, etc.)
    2. Semantic Ranker (Dense vector cosine similarity re-ranking)
    3. Extraction Agent (Sentence-level claim extraction)
    4. Skeptic Agent (Autonomous counter-querying to test hypothesis)
    5. Arbiter Agent (Evidence distribution & similarity/co-citation graph linking)
    """

    def __init__(self):
        self.openalex = OpenAlexClient()
        self.semantic_ranker = SemanticSearchEngine()
        self.nli = NLIEvidenceEngine()

    async def run_discovery_loop(
        self, 
        topic: str, 
        max_papers: int = 12, 
        publisher_filter: Optional[str] = "ALL",
        year_from: Optional[int] = None,
        year_to: Optional[int] = None,
        paper_type: Optional[str] = "ALL",
        mode: str = "semantic"
    ) -> ResearchAnalysisResponse:
        print(f"[*] [Scout Agent] Searching global literature (Publisher Filter: {publisher_filter}, Mode: {mode}, YearFrom: {year_from}, Type: {paper_type}) for: '{topic}'")
        
        # 1. Scout: Initial discovery across 250M+ global works (IEEE, ACM, Elsevier, etc.)
        primary_papers = await self.openalex.search_papers(
            query=topic, 
            limit=max_papers + 6, 
            publisher_filter=publisher_filter,
            year_from=year_from,
            year_to=year_to,
            paper_type=paper_type,
            mode=mode
        )
        
        if not primary_papers:
            return ResearchAnalysisResponse(
                topic=topic,
                total_papers_analyzed=0,
                evidence_distribution=EvidenceDistribution(
                    total_claims=0,
                    verdict=ConsensusVerdict.INSUFFICIENT_EVIDENCE,
                    summary_explanation="No academic papers found for this query."
                ),
                extracted_claims=[],
                contradictions=[],
                graph=ResearchGraph(nodes=[], edges=[])
            )

        # 2. Semantic Re-ranking: Rank papers by dense vector similarity to user query
        print(f"[*] [Semantic Ranker] Re-ranking {len(primary_papers)} papers using vector cosine similarity...")
        primary_papers = self.semantic_ranker.rank_papers_semantically(query=topic, papers=primary_papers)[:max_papers]

        # 3. Extractor: Extract claims from abstracts
        print(f"[*] [Extractor Agent] Mining claims across {len(primary_papers)} ranked papers...")
        all_claims: List[Claim] = []
        paper_id_map: Dict[str, Paper] = {p.id: p for p in primary_papers}

        for paper in primary_papers:
            claims = self.nli.extract_claims_from_paper(paper)
            all_claims.extend(claims)

        # 4. Skeptic (Emergent Adversarial Step):
        support_count = sum(1 for c in all_claims if c.direction.value == "support")
        refute_count = sum(1 for c in all_claims if c.direction.value == "refute")
        print(f"[*] [Skeptic Agent] Current Stance Count -> Support: {support_count}, Refute: {refute_count}")

        if support_count > refute_count:
            skeptic_query = f"{topic} (ineffective OR failed OR adverse OR 'no significant difference')"
            print(f"[*] [Skeptic Agent] Executing counter-query: '{skeptic_query}'")
            skeptic_papers = await self.openalex.search_papers(
                query=skeptic_query, 
                limit=4,
                publisher_filter=publisher_filter
            )
            
            for sp in skeptic_papers:
                if sp.id not in paper_id_map:
                    sp.semantic_similarity = round(0.48, 2)
                    paper_id_map[sp.id] = sp
                    primary_papers.append(sp)
                    claims = self.nli.extract_claims_from_paper(sp)
                    all_claims.extend(claims)

        # 5. Arbiter: Contradiction detection & evidence distribution calculation
        print(f"[*] [Arbiter Agent] Synthesizing {len(all_claims)} claims and detecting contradictory pairs...")
        contradictions = self.nli.detect_contradictions(all_claims)
        distribution = self.nli.compute_evidence_distribution(all_claims, topic)

        # Build Graph Nodes
        nodes: List[GraphNode] = []
        seen_nodes: Set[str] = set()

        def clean_node_label(p: Paper) -> str:
            year = str(p.year) if p.year else "2023"
            stopwords = {"the", "a", "an", "and", "or", "in", "on", "for", "with", "study", "report", "group", "team", "trial", "research"}
            author_candidate = ""
            
            if p.authors:
                for auth in p.authors:
                    if isinstance(auth, str) and auth.strip():
                        parts = [x.strip(' ,.') for x in auth.strip().split() if x.strip(' ,.')]
                        if parts:
                            last = parts[-1]
                            if len(last) > 1 and last.lower() not in stopwords:
                                author_candidate = last
                                break
            
            if not author_candidate or author_candidate.lower() in stopwords:
                clean_title = re.sub(r'[^a-zA-Z0-9\s]', ' ', p.title or "")
                words = [w for w in clean_title.split() if len(w) > 3 and w.lower() not in stopwords]
                if words:
                    author_candidate = words[0].capitalize()
                else:
                    author_candidate = "Paper"

            return f"{author_candidate}, {year}"

        for paper in primary_papers:
            if paper.id not in seen_nodes:
                lbl = clean_node_label(paper)
                first_auth = lbl.split(',')[0].strip()

                nodes.append(GraphNode(
                    id=paper.id,
                    label=lbl,
                    node_type="paper",
                    properties={
                        "title": paper.title,
                        "authors": paper.authors,
                        "first_author": first_auth,
                        "year": paper.year,
                        "citations": paper.citation_count,
                        "venue": paper.venue,
                        "publisher": paper.publisher,
                        "paper_type": paper.paper_type,
                        "semantic_similarity": paper.semantic_similarity,
                        "doi": paper.doi or "",
                        "topics": paper.topics,
                        "abstract": paper.abstract or ""
                    }
                ))
                seen_nodes.add(paper.id)

        # Build Graph Edges (Direct citations + Co-Citation / k-NN similarity)
        edges: List[GraphEdge] = []
        edge_keys: Set[str] = set()

        # Direct Citation Edges
        for paper in primary_papers:
            for ref_id in paper.referenced_works:
                if ref_id in paper_id_map and ref_id != paper.id:
                    key = f"{paper.id}->{ref_id}"
                    if key not in edge_keys:
                        edges.append(GraphEdge(
                            source=paper.id,
                            target=ref_id,
                            relationship="CITES",
                            weight=1.0
                        ))
                        edge_keys.add(key)

        # Co-Citation & Semantic Similarity Edges
        for i in range(len(primary_papers)):
            similarities = []
            for j in range(len(primary_papers)):
                if i != j:
                    p1 = primary_papers[i]
                    p2 = primary_papers[j]
                    sim = self.nli.calculate_topic_similarity(p1.title + " " + p1.abstract, p2.title + " " + p2.abstract)
                    similarities.append((sim, p2.id))
            
            similarities.sort(key=lambda x: x[0], reverse=True)
            for sim, target_id in similarities[:2]:
                pair_key_a = f"{primary_papers[i].id}->{target_id}"
                pair_key_b = f"{target_id}->{primary_papers[i].id}"
                if pair_key_a not in edge_keys and pair_key_b not in edge_keys:
                    edges.append(GraphEdge(
                        source=primary_papers[i].id,
                        target=target_id,
                        relationship="SIMILAR_CO_CITATION",
                        weight=round(max(0.25, sim), 2)
                    ))
                    edge_keys.add(pair_key_a)

        # Contradiction Edges
        for c in contradictions:
            edges.append(GraphEdge(
                source=c.claim_a.paper_id,
                target=c.claim_b.paper_id,
                relationship="CONTRADICTS",
                weight=c.confidence_score,
                details=c.explanation
            ))

        # Connectivity Guarantee: Ensure every single node is connected to the graph network
        connected_node_ids = set()
        for e in edges:
            connected_node_ids.add(e.source)
            connected_node_ids.add(e.target)

        for i, paper in enumerate(primary_papers):
            if paper.id not in connected_node_ids and len(primary_papers) > 1:
                # Link to root node or adjacent paper
                target_p = primary_papers[0] if paper.id != primary_papers[0].id else primary_papers[1]
                pair_key = f"{paper.id}->{target_p.id}"
                if pair_key not in edge_keys:
                    edges.append(GraphEdge(
                        source=paper.id,
                        target=target_p.id,
                        relationship="SIMILAR_CO_CITATION",
                        weight=0.5
                    ))
                    edge_keys.add(pair_key)
                    connected_node_ids.add(paper.id)

        return ResearchAnalysisResponse(
            topic=topic,
            total_papers_analyzed=len(primary_papers),
            total_results_found=self.openalex.last_total_count,
            evidence_distribution=distribution,
            extracted_claims=all_claims,
            contradictions=contradictions,
            graph=ResearchGraph(nodes=nodes, edges=edges)
        )
