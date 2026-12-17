from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field

class ClaimDirection(str, Enum):
    SUPPORT = "support"
    REFUTE = "refute"
    NEUTRAL = "neutral"

class ConsensusVerdict(str, Enum):
    STRONG_CONSENSUS = "Strong Consensus"
    MODERATE_CONSENSUS = "Moderate Consensus"
    MIXED_EVIDENCE = "Mixed / Contested Evidence"
    INSUFFICIENT_EVIDENCE = "Insufficient Evidence"

class EvidenceDistribution(BaseModel):
    total_claims: int = 0
    support_count: int = 0
    support_pct: float = 0.0
    refute_count: int = 0
    refute_pct: float = 0.0
    neutral_count: int = 0
    neutral_pct: float = 0.0
    verdict: ConsensusVerdict = ConsensusVerdict.INSUFFICIENT_EVIDENCE
    summary_explanation: str = ""

class Paper(BaseModel):
    id: str
    title: str
    authors: List[str] = Field(default_factory=list)
    year: Optional[int] = None
    citation_count: int = 0
    abstract: str = ""
    doi: Optional[str] = None
    url: Optional[str] = None
    venue: str = "Peer-Reviewed Journal"
    publisher: str = "Scholarly Publisher"
    paper_type: str = "article"
    semantic_similarity: float = 0.0
    topics: List[str] = Field(default_factory=list)
    referenced_works: List[str] = Field(default_factory=list)

class Claim(BaseModel):
    id: str
    paper_id: str
    paper_title: str
    paper_year: Optional[int] = None
    paper_publisher: str = "Global Academic"
    topic: str
    intervention_or_subject: str
    outcome: str
    direction: ClaimDirection
    evidence_passage: str
    statistical_finding: Optional[str] = None
    confidence: float = 0.85

class ContradictionPair(BaseModel):
    claim_a: Claim
    claim_b: Claim
    similarity_score: float
    confidence_score: float
    explanation: str

class GraphNode(BaseModel):
    id: str
    label: str
    node_type: str
    properties: Dict[str, Any] = Field(default_factory=dict)

class GraphEdge(BaseModel):
    source: str
    target: str
    relationship: str
    weight: float = 1.0
    details: Optional[str] = None

class ResearchGraph(BaseModel):
    nodes: List[GraphNode]
    edges: List[GraphEdge]

class ResearchAnalysisResponse(BaseModel):
    topic: str
    total_papers_analyzed: int
    total_results_found: int = 0
    evidence_distribution: EvidenceDistribution
    extracted_claims: List[Claim]
    contradictions: List[ContradictionPair]
    graph: ResearchGraph
