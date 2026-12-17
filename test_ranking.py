import re, math
from typing import List, Dict, Any

ACRONYM_EXPANSIONS = {
    "hed": "Holistically-Nested Edge Detection",
    "yolo": "You Only Look Once",
    "nerf": "Neural Radiance Fields",
    "vit": "Vision Transformer",
    "ddpm": "Denoising Diffusion Probabilistic Models",
    "lora": "Low-Rank Adaptation",
    "rlhf": "Reinforcement Learning from Human Feedback",
    "clip": "Contrastive Language-Image Pre-Training",
    "mamba": "Linear-Time Sequence Modeling",
}

def compute_relevance(query: str, title: str, abstract: str, topics: List[str], cites: int) -> float:
    q_clean = query.lower().strip()
    title_lower = (title or "").lower()
    abs_lower = (abstract or "").lower()
    q_tokens = [w for w in re.findall(r'\b[a-zA-Z0-9]{2,}\b', q_clean)]
    
    # Check acronym expansion
    expanded = ACRONYM_EXPANSIONS.get(q_clean, "")
    
    # 1. Title matching
    title_match = 0.0
    if q_clean in title_lower:
        title_match = 1.0
    elif expanded and expanded.lower() in title_lower:
        title_match = 1.0
    elif q_tokens:
        matched_tokens = sum(1 for t in q_tokens if t in title_lower)
        coverage = matched_tokens / len(q_tokens)
        title_match = coverage

    # 2. Abstract / topic matching
    abs_match = 0.0
    if q_clean in abs_lower or (expanded and expanded.lower() in abs_lower):
        abs_match = 0.8
    elif q_tokens:
        matched_abs = sum(1 for t in q_tokens if t in abs_lower)
        abs_match = (matched_abs / len(q_tokens)) * 0.6

    topic_match = 0.0
    if topics:
        top_str = " ".join(topics).lower()
        if any(t in top_str for t in q_tokens):
            topic_match = 0.5

    # Core semantic match score (0 to 1)
    base_score = title_match * 0.60 + abs_match * 0.30 + topic_match * 0.10

    # ONLY give citation boost if the paper has genuine textual/semantic relevance!
    # If base_score is very low (< 0.25), citation boost is 1.0 (no boost for irrelevant papers)
    if base_score >= 0.25:
        # Subtle logarithmic citation boost that cannot overwhelm topic relevance
        cites_boost = 1.0 + min(0.35, math.log10(1 + cites) * 0.07)
    else:
        cites_boost = 0.5  # Penalize irrelevant papers even if they have 50,000 citations

    final_score = base_score * cites_boost
    return final_score

print("Test computed!")
