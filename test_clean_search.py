import asyncio, re, math, httpx
from typing import List, Dict, Any, Optional
from schemas import Paper
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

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

async def search_and_rank(query: str, limit: int = 25):
    endpoint = "https://api.openalex.org/works"
    headers = {"User-Agent": "ResearchGraphAI/2.0 (mailto:scholar.research.capstone@gmail.com)"}
    clean_query = query.strip()
    q_lower = clean_query.lower()
    target_limit = max(limit + 5, 20)

    # 1. Fetch from OpenAlex BM25 relevance search with 429 backoff
    params = {"search": clean_query, "per-page": target_limit}
    async with httpx.AsyncClient(timeout=10.0, verify=False) as client:
        for attempt in range(3):
            resp = await client.get(endpoint, params=params, headers=headers)
            if resp.status_code == 429:
                await asyncio.sleep(0.6 * (attempt + 1))
                continue
            break

        raw_works = resp.json().get("results", []) if resp.status_code == 200 else []

        # If known acronym (like 'hed'), also fetch its canonical expansion so the landmark paper is present
        if q_lower in ACRONYM_EXPANSIONS:
            expansion = ACRONYM_EXPANSIONS[q_lower]
            for attempt in range(3):
                exp_resp = await client.get(endpoint, params={"search": expansion, "per-page": 10}, headers=headers)
                if exp_resp.status_code == 429:
                    await asyncio.sleep(0.6 * (attempt + 1))
                    continue
                break

            if exp_resp.status_code == 200:
                existing_ids = {w.get("id") for w in raw_works}
                for w in exp_resp.json().get("results", []):
                    if w.get("id") not in existing_ids:
                        raw_works.append(w)
                        existing_ids.add(w.get("id"))

    # Convert to Paper objects
    papers = []
    for w in raw_works:
        p = Paper(
            id=str(w.get("id", "")).replace("https://openalex.org/", ""),
            title=w.get("title") or "Untitled",
            citation_count=w.get("cited_by_count") or 0,
            year=w.get("publication_year"),
            abstract="",
            topics=[c.get("display_name", "") for c in w.get("concepts", [])[:5] if isinstance(c, dict)]
        )
        papers.append(p)

    if not papers:
        print(f"Warning: No papers found for '{query}', status was {resp.status_code}")
        return []

    # Re-rank using the clean Step 1072 semantic ranker
    corpus = [f"{query} {ACRONYM_EXPANSIONS.get(q_lower, '')}".strip()]
    for p in papers:
        corpus.append(f"{p.title} {p.title}. {' '.join(p.topics)}")

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words='english', sublinear_tf=True)
    tfidf = vectorizer.fit_transform(corpus)
    similarities = cosine_similarity(tfidf[0:1], tfidf[1:])[0]

    q_words = set(re.findall(r'\b[a-zA-Z0-9]{3,}\b', q_lower))
    expansion_words = set(re.findall(r'\b[a-zA-Z0-9]{3,}\b', ACRONYM_EXPANSIONS.get(q_lower, "").lower()))

    for idx, p in enumerate(papers):
        sim = float(similarities[idx])
        title_lower = p.title.lower()
        title_words = set(re.findall(r'\b[a-zA-Z0-9]{3,}\b', title_lower))

        title_overlap = len(q_words & title_words) / max(1, len(q_words)) if q_words else 0.0
        if q_lower in title_lower:
            title_overlap = 1.0
        elif expansion_words and len(expansion_words & title_words) >= len(expansion_words) - 1:
            title_overlap = 1.0

        # Combined score: 60% semantic similarity + 40% title keyword precision
        combined = sim * 0.60 + title_overlap * 0.40
        # Position prior so OpenAlex's top BM25 matches retain baseline weight
        rank_boost = max(0.0, (len(papers) - idx) / len(papers) * 0.15)
        
        # Subtle citation tie-breaker (max 0.10)
        cites = p.citation_count or 0
        cites_boost = min(0.10, math.log10(1 + cites) * 0.025) if (combined > 0.15) else 0.0

        final_score = min(0.99, max(0.40, (combined + rank_boost + cites_boost) * 1.15))
        p.semantic_similarity = round(final_score, 2)

    ranked = sorted(papers, key=lambda x: (x.semantic_similarity, x.citation_count), reverse=True)
    return ranked[:limit]

async def main():
    for q in ["hed", "bone fracture detection system", "Metformin longevity"]:
        print(f"\n=================== '{q}' ===================")
        results = await search_and_rank(q, 8)
        for idx, p in enumerate(results[:5]):
            print(f"{idx+1}. [{p.citation_count} cites] [sim={p.semantic_similarity}] {p.title}")

if __name__ == '__main__':
    asyncio.run(main())
