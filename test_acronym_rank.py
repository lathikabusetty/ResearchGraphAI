import math
import re
import httpx

url = 'https://api.openalex.org/works'

def rank_paper(w, query):
    title = w.get('title') or ''
    cites = w.get('cited_by_count') or 0
    q = query.lower().strip()
    
    # Text match score
    match_score = 0.5
    title_lower = title.lower()
    
    # Exact phrase or acronym match
    if q in title_lower:
        match_score = 1.0
    elif all(word in title_lower for word in q.split()):
        match_score = 0.85
    elif any(word in title_lower for word in q.split() if len(word) > 2):
        match_score = 0.65
    else:
        # Abstract or concept match
        match_score = 0.45

    # Check if acronym expansion matches (e.g. H-E-D -> Holistically-nested Edge Detection)
    initials = "".join([word[0] for word in re.findall(r'[a-zA-Z]+', title_lower)])
    if q in initials:
        match_score = max(match_score, 0.90)

    # Citation boost (logarithmic scale)
    citation_multiplier = 1.0 + math.log10(1 + cites) * 0.40

    total_score = match_score * citation_multiplier
    return total_score

with httpx.Client(timeout=10, verify=False) as client:
    # Pool relevance + high citation papers
    r1 = client.get(url, params={'search': 'hed', 'per_page': 25})
    r2 = client.get(url, params={'search': 'hed', 'sort': 'cited_by_count:desc', 'per_page': 25})
    
    works = {}
    for w in r1.json().get('results', []) + r2.json().get('results', []):
        works[w['id']] = w

    ranked = sorted(works.values(), key=lambda w: rank_paper(w, 'hed'), reverse=True)
    
    print("--- HYBRID CITATION + RELEVANCE RANKING FOR 'hed' ---")
    for i, w in enumerate(ranked[:10]):
        title = w.get('title')
        yr = w.get('publication_year')
        cites = w.get('cited_by_count')
        score = rank_paper(w, 'hed')
        print(f"  [{i+1}] {title} ({yr}) | Cites: {cites} | Score: {score:.2f}")
