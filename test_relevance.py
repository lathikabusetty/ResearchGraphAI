import httpx

url = 'https://api.openalex.org/works'

queries = [
    'bone fracture detection system',
    'hed',
    'metformin longevity'
]

with httpx.Client(timeout=10, verify=False) as client:
    for q in queries:
        print(f"\n=================== QUERY: {q} ===================")
        # 1. Relevance search (no year restriction)
        params = {
            'search': q,
            'per-page': 5
        }
        r = client.get(url, params=params)
        data = r.json()
        print("--- Top 5 Direct Relevance Results (OpenAlex) ---")
        for i, w in enumerate(data.get('results', [])):
            title = w.get('title')
            year = w.get('publication_year')
            cites = w.get('cited_by_count')
            venue = (w.get('primary_location') or {}).get('source') or {}
            vname = venue.get('display_name') or 'Scholarly Journal'
            print(f"  [{i+1}] {title} ({year}) | {vname} | Citations: {cites}")
