import re
import uuid
from typing import List, Tuple, Optional
from schemas import (
    Paper, Claim, ClaimDirection, ContradictionPair, 
    EvidenceDistribution, ConsensusVerdict
)

class NLIEvidenceEngine:
    """
    Evidence & Contradiction Verification Engine.
    Extracts claims, maps directions (Support vs Refute vs Neutral),
    and computes the transparent empirical evidence distribution.
    """

    SUPPORT_CUES = [
        "significantly improved", "increased", "effective", "beneficial", "associated with reduced",
        "demonstrated efficacy", "higher survival", "positive correlation", "superior to",
        "successfully", "reduces risk", "enhances", "promoted", "statistically significant improvement"
    ]

    REFUTE_CUES = [
        "no significant difference", "failed to", "ineffective", "did not improve", "worsened",
        "increased risk", "adverse", "negative correlation", "inferior", "no evidence of benefit",
        "not statistically significant", "no association", "did not demonstrate"
    ]

    def extract_claims_from_paper(self, paper: Paper) -> List[Claim]:
        if not paper.abstract:
            return []

        sentences = re.split(r'(?<=[.!?])\s+', paper.abstract)
        claims: List[Claim] = []

        for sentence in sentences:
            s_lower = sentence.lower()
            
            pos_matches = [cue for cue in self.SUPPORT_CUES if cue in s_lower]
            neg_matches = [cue for cue in self.REFUTE_CUES if cue in s_lower]

            stat_match = re.search(r'(p\s*[<=<]\s*0?\.\d+|ci\s*[:=]?\s*[\d\.\s,-]+|hr\s*[:=]?\s*\d+\.?\d*)', s_lower)
            statistical_finding = stat_match.group(0) if stat_match else None

            direction = ClaimDirection.NEUTRAL
            if pos_matches and not neg_matches:
                direction = ClaimDirection.SUPPORT
            elif neg_matches:
                direction = ClaimDirection.REFUTE

            # If there's an active direction or statistical finding
            if direction != ClaimDirection.NEUTRAL or statistical_finding:
                topic = paper.topics[0] if paper.topics else "General"
                
                claim = Claim(
                    id=f"claim_{uuid.uuid4().hex[:8]}",
                    paper_id=paper.id,
                    paper_title=paper.title,
                    paper_year=paper.year,
                    topic=topic,
                    intervention_or_subject=paper.title[:70],
                    outcome=sentence[:120],
                    direction=direction,
                    evidence_passage=sentence.strip(),
                    statistical_finding=statistical_finding,
                    confidence=0.90 if statistical_finding else 0.80
                )
                claims.append(claim)

        return claims[:3]

    def calculate_topic_similarity(self, text_a: str, text_b: str) -> float:
        tokens_a = set(re.findall(r'\w+', text_a.lower()))
        tokens_b = set(re.findall(r'\w+', text_b.lower()))
        
        stopwords = {"the", "a", "an", "in", "of", "and", "to", "with", "for", "on", "is", "was", "by", "that", "this"}
        tokens_a -= stopwords
        tokens_b -= stopwords

        if not tokens_a or not tokens_b:
            return 0.0

        intersection = tokens_a.intersection(tokens_b)
        union = tokens_a.union(tokens_b)
        return len(intersection) / len(union)

    def detect_contradictions(self, claims: List[Claim]) -> List[ContradictionPair]:
        contradictions: List[ContradictionPair] = []

        for i in range(len(claims)):
            for j in range(i + 1, len(claims)):
                c1 = claims[i]
                c2 = claims[j]

                if c1.paper_id == c2.paper_id:
                    continue

                similarity = self.calculate_topic_similarity(c1.evidence_passage, c2.evidence_passage)

                # Direct opposing outcome between SUPPORT and REFUTE
                is_contradiction = (
                    (c1.direction == ClaimDirection.SUPPORT and c2.direction == ClaimDirection.REFUTE) or
                    (c1.direction == ClaimDirection.REFUTE and c2.direction == ClaimDirection.SUPPORT)
                )

                if (similarity >= 0.04 or len(set(re.findall(r'\w+', c1.paper_title.lower())) & set(re.findall(r'\w+', c2.paper_title.lower()))) >= 2) and is_contradiction:
                    confidence = round(min(0.96, 0.65 + similarity * 0.8), 2)
                    
                    # Ensure support is claim_a and refute is claim_b
                    pos_claim = c1 if c1.direction == ClaimDirection.SUPPORT else c2
                    neg_claim = c2 if c1.direction == ClaimDirection.SUPPORT else c1
                    
                    explanation = (
                        f"Direct epistemic divergence: '{pos_claim.paper_title}' ({pos_claim.paper_year or 'N/A'}) demonstrates SUPPORT, "
                        f"whereas '{neg_claim.paper_title}' ({neg_claim.paper_year or 'N/A'}) reports REFUTE/NO EFFECT on comparable research endpoints. "
                        f"Divergence commonly stems from variations in trial duration, sample size, or model system differences."
                    )

                    contradictions.append(ContradictionPair(
                        claim_a=pos_claim,
                        claim_b=neg_claim,
                        similarity_score=round(similarity, 3),
                        confidence_score=confidence,
                        explanation=explanation
                    ))

        return contradictions

    def compute_evidence_distribution(self, claims: List[Claim], topic: str) -> EvidenceDistribution:
        total = len(claims)
        if total == 0:
            return EvidenceDistribution(
                total_claims=0,
                verdict=ConsensusVerdict.INSUFFICIENT_EVIDENCE,
                summary_explanation=f"No conclusive clinical/experimental claims extracted for '{topic}'."
            )

        support = sum(1 for c in claims if c.direction == ClaimDirection.SUPPORT)
        refute = sum(1 for c in claims if c.direction == ClaimDirection.REFUTE)
        neutral = sum(1 for c in claims if c.direction == ClaimDirection.NEUTRAL)

        sup_pct = round((support / total) * 100, 1)
        ref_pct = round((refute / total) * 100, 1)
        neu_pct = round((neutral / total) * 100, 1)

        # Categorical Verdict
        if total < 3:
            verdict = ConsensusVerdict.INSUFFICIENT_EVIDENCE
            explanation = f"Only {total} claims identified. Preliminary evidence insufficient for consensus classification."
        elif ref_pct >= 25.0 and sup_pct >= 25.0:
            verdict = ConsensusVerdict.MIXED_EVIDENCE
            explanation = f"Active research controversy: {sup_pct}% of studies report supporting outcomes, while {ref_pct}% report refuting/negative outcomes."
        elif sup_pct >= 75.0:
            verdict = ConsensusVerdict.STRONG_CONSENSUS
            explanation = f"Overwhelming scientific consensus: {sup_pct}% of publications demonstrate supportive evidence."
        elif ref_pct >= 75.0:
            verdict = ConsensusVerdict.STRONG_CONSENSUS
            explanation = f"Strong consensus against efficacy: {ref_pct}% of publications report negative or ineffective outcomes."
        else:
            verdict = ConsensusVerdict.MODERATE_CONSENSUS
            explanation = f"Moderate consensus leaning toward supportive findings ({sup_pct}% support vs {ref_pct}% refute)."

        return EvidenceDistribution(
            total_claims=total,
            support_count=support,
            support_pct=sup_pct,
            refute_count=refute,
            refute_pct=ref_pct,
            neutral_count=neutral,
            neutral_pct=neu_pct,
            verdict=verdict,
            summary_explanation=explanation
        )
