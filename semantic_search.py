import re
import math
import numpy as np
from typing import List, Tuple
from schemas import Paper

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

ACRONYM_MAP = {
    "hed": "Holistically-Nested Edge Detection",
    "yolo": "You Only Look Once",
    "nerf": "Neural Radiance Fields",
    "vit": "Vision Transformer",
    "ddpm": "Denoising Diffusion Probabilistic Models",
    "lora": "Low-Rank Adaptation",
    "rlhf": "Reinforcement Learning from Human Feedback",
    "clip": "Contrastive Language-Image Pre-Training",
    "mamba": "Linear-Time Sequence Modeling",
    "bert": "Bidirectional Encoder Representations from Transformers",
    "gan": "Generative Adversarial Networks",
    "rag": "Retrieval Augmented Generation",
    "cnn": "Convolutional Neural Network",
    "gnn": "Graph Neural Network",
}

class SemanticSearchEngine:
    """
    Dense/Semantic Re-Ranking Engine.
    Takes candidate papers retrieved from global repositories (IEEE, Nature, ACM, arXiv, Europe PMC)
    and computes true semantic relevance scores against the user's research question.
    """

    def rank_papers_semantically(self, query: str, papers: List[Paper]) -> List[Paper]:
        if not papers:
            return []

        q_clean = query.lower().strip()
        q_words = set(re.findall(r'\b[a-zA-Z0-9]{3,}\b', q_clean))
        expanded = ACRONYM_MAP.get(q_clean, "")
        exp_words = set(re.findall(r'\b[a-zA-Z0-9]{3,}\b', expanded.lower())) if expanded else set()

        if not SKLEARN_AVAILABLE:
            for idx, p in enumerate(papers):
                title_lower = p.title.lower()
                p_tokens = set(re.findall(r'\w+', (p.title + " " + p.abstract).lower()))
                sim = len(q_words & p_tokens) / max(1, len(q_words | p_tokens)) if q_words else 0.5
                if q_clean in title_lower or (expanded and expanded.lower() in title_lower):
                    sim = max(sim, 0.85)
                p.semantic_similarity = round(float(sim), 2)
            return sorted(papers, key=lambda x: (x.semantic_similarity, x.citation_count), reverse=True)

        # Build corpus: query doc (including canonical acronym expansion if present) + each paper's Title, Abstract, and Concepts
        query_doc = f"{query} {expanded}".strip() if expanded else query
        corpus = [query_doc]
        for p in papers:
            doc_text = f"{p.title} {p.title} {p.title}. {p.abstract} {' '.join(p.topics)}"
            corpus.append(doc_text)

        # Compute n-gram TF-IDF semantic embeddings (captures bigrams like "edge detection", "bone fracture", "deep learning")
        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            stop_words='english',
            sublinear_tf=True
        )
        try:
            tfidf_matrix = vectorizer.fit_transform(corpus)
            query_vector = tfidf_matrix[0:1]
            doc_vectors = tfidf_matrix[1:]

            # Cosine similarity between query vector and every paper
            similarities = cosine_similarity(query_vector, doc_vectors)[0]

            for idx, p in enumerate(papers):
                sim = float(similarities[idx])
                title_lower = p.title.lower()
                title_words = set(re.findall(r'\b[a-zA-Z0-9]{3,}\b', title_lower))

                # Check keyword overlap in title
                title_overlap = len(q_words & title_words) / max(1, len(q_words)) if q_words else 0.0

                # Exact query phrase or acronym expansion match in title
                exact_match = False
                if q_clean in title_lower:
                    title_overlap = 1.0
                    exact_match = True
                elif expanded and (expanded.lower() in title_lower or (exp_words and len(exp_words & title_words) >= len(exp_words) - 1)):
                    title_overlap = 1.0
                    exact_match = True
                elif len(q_clean) <= 6:
                    # Acronym initialism check
                    title_initials = "".join([w[0] for w in re.findall(r'[a-zA-Z]+', title_lower) if w.lower() not in {'the', 'a', 'an', 'in', 'on', 'of', 'for', 'and'}])
                    if q_clean in title_initials or re.search(rf'\b{re.escape(q_clean)}\b', title_lower):
                        title_overlap = max(title_overlap, 0.90)
                        exact_match = True

                # Abstract / concept mention check
                abs_lower = (p.abstract or "").lower()
                if f"({q_clean})" in abs_lower or (expanded and expanded.lower() in abs_lower):
                    title_overlap = max(title_overlap, 0.80)

                # Combined score: 60% semantic similarity + 40% title keyword precision
                combined = sim * 0.60 + title_overlap * 0.40

                # Baseline openalex position prior (keeps verified top-ranked results prominent)
                rank_boost = max(0.0, (len(papers) - idx) / len(papers) * 0.15)

                # Gated citation bonus: only for papers that are actually relevant!
                cites = p.citation_count or 0
                if title_overlap >= 0.20 or sim >= 0.18 or exact_match:
                    # Mild logarithmic scaling, capped at +0.10 so it acts as an evidence tie-breaker without hijacking
                    citation_boost = min(0.10, math.log10(1 + cites) * 0.025)
                else:
                    citation_boost = -0.15  # Penalize off-topic papers

                final_score = min(0.99, max(0.40, (combined + rank_boost + citation_boost) * 1.15))
                p.semantic_similarity = round(final_score, 2)

            # Re-rank papers by combined semantic relevance, breaking ties with citation count
            ranked = sorted(papers, key=lambda x: (x.semantic_similarity, x.citation_count), reverse=True)
            return ranked
        except Exception as e:
            print(f"[Semantic Ranker Warning] {e}")
            return papers
