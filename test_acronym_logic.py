import re, math

def test_rank(query, title, abstract, cites):
    q = query.lower().strip()
    title_lower = title.lower()
    
    # 1. Title exact token overlap
    q_words = set(re.findall(r'\b[a-zA-Z]{2,}\b', q))
    title_words = set(re.findall(r'\b[a-zA-Z]{2,}\b', title_lower))
    title_overlap = len(q_words & title_words) / max(1, len(q_words))
    
    # 2. Acronym initialism check: does title have words starting with the acronym letters?
    # e.g. H-E-D -> Holistically, Edge, Detection
    title_initials = "".join([w[0] for w in re.findall(r'[a-zA-Z]+', title_lower)])
    # Also check subsequence match: are all letters of q in title_initials in order?
    it = iter(title_initials)
    is_acronym_match = all(c in it for c in q)
    if is_acronym_match:
        title_overlap = max(title_overlap, 0.95)

    # 3. Check abstract for acronym explicitly in parentheses like (HED)
    if f"({q})" in abstract.lower() or f" {q} " in abstract.lower():
        title_overlap = max(title_overlap, 0.85)

    # 4. Citation impact multiplier
    citation_boost = 1.0 + math.log10(1 + cites) * 0.35
    score = (0.5 + title_overlap * 0.5) * citation_boost
    return score

p1 = ("HED Meteorites and Their Relationship to the Geology of Vesta", "", 254)
p2 = ("Holistically-Nested Edge Detection", "In this paper, we develop a new edge detection algorithm, holistically-nested edge detection (HED)...", 4085)
p3 = ("Ghost edge detection based on HED network", "", 9)

print("Score for HED Meteorites:", test_rank("hed", p1[0], p1[1], p1[2]))
print("Score for Xie & Tu 2015:", test_rank("hed", p2[0], p2[1], p2[2]))
print("Score for Ghost edge detection:", test_rank("hed", p3[0], p3[1], p3[2]))
