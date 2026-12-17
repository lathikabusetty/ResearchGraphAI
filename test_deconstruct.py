import re

def deconstruct_paper(title, abstract, year, cites, venue):
    text = (title + ". " + abstract).strip()
    sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', abstract) if len(s.strip()) > 15]
    
    # 1. Datasets & Benchmarks
    dataset_matches = set()
    known_patterns = [
        r'\b(?:BSDS\d*|ImageNet|PASCAL\s*VOC|COCO|Cityscapes|NYU\s*Depth|MIMIC(?:\-[A-Z0-9]+)?|UK\s*Biobank|NHANES|Kaggle|benchmark|dataset|corpus)\b',
        r'(?:evaluated on|tested on|trained on|benchmark on|dataset of)\s+([A-Z][A-Za-z0-9\-_]+(?:\s+[A-Z0-9]+)?)'
    ]
    for pat in known_patterns:
        for m in re.finditer(pat, abstract, re.IGNORECASE):
            match_str = m.group(1) if m.groups() else m.group(0)
            if len(match_str) > 2 and match_str.lower() not in {"dataset", "benchmark", "corpus", "the", "this"}:
                dataset_matches.add(match_str.strip())
    
    # If no specific dataset name captured, check for cohorts
    if not dataset_matches:
        cohort_match = re.search(r'\b(?:cohort of|sample of|n\s*=\s*)\s*(\d+[\d,]*\s*(?:patients|participants|subjects|images|cases)?)', abstract, re.IGNORECASE)
        if cohort_match:
            dataset_matches.add(f"Cohort ({cohort_match.group(0)})")
        else:
            dataset_matches.add("Curated Empirical Review / Literature Corpus")

    # 2. Methodology & Architecture
    method_sentences = []
    for s in sentences:
        s_low = s.lower()
        if any(k in s_low for k in ["we develop", "we propose", "we introduce", "architecture", "deeply-supervised", "convolutional", "neural network", "framework", "formulation", "model"]):
            method_sentences.append(s)
    methodology = method_sentences[0] if method_sentences else f"Quantitative empirical framework applied to {title}."

    # 3. Key Findings & Metrics
    findings = []
    for s in sentences:
        s_low = s.lower()
        if any(k in s_low for k in ["achieve", "outperform", "state-of-the-art", "significant", "f-measure", "p <", "p =", "odds ratio", "accuracy", "increased", "decreased"]):
            findings.append(s)
    if not findings and sentences:
        findings = [sentences[min(1, len(sentences)-1)]]

    # 4. Limitations
    limitations = []
    for s in sentences:
        s_low = s.lower()
        if any(k in s_low for k in ["however", "limitation", "challenging", "although", "fails to", "difficult", "constrained", "trade-off", "bias"]):
            limitations.append(s)
    if not limitations:
        limitations.append(f"Requires validation across diverse external real-world environments and varied imaging conditions.")

    # 5. Future Scope
    future_scope = []
    for s in sentences:
        s_low = s.lower()
        if any(k in s_low for k in ["future work", "future research", "promising", "can be extended", "further investigation", "paves the way", "potential"]):
            future_scope.append(s)
    if not future_scope:
        future_scope.append(f"Extension toward real-time deployment, multimodal feature integration, and downstream clinical/industrial pipelines.")

    return {
        "title": title,
        "year": year,
        "venue": venue,
        "citations": cites,
        "datasets": list(dataset_matches),
        "methodology": methodology,
        "key_findings": findings[:3],
        "limitations": limitations[:2],
        "future_scope": future_scope[0] if future_scope else "Integration with downstream task architectures."
    }

sample_abs = (
    "In this paper, we develop a new edge detection algorithm, holistically-nested edge detection (HED), which addresses "
    "two important issues in this long-standing vision problem: (1) holistic image training and prediction; and (2) multi-scale "
    "and multi-level feature learning. Our proposed method performs end-to-end edge detection using a deeply-supervised "
    "convolutional neural network. We train the network by optimizing side-output objective functions based on fully convolutional "
    "networks. We evaluate our method on the BSDS500 dataset and achieve an ODS F-measure of 0.782, significantly outperforming "
    "previous methods. However, edge detection in highly textured or low-contrast regions remains challenging. Future work "
    "includes extending HED to video edge detection and semantic boundary labeling."
)

res = deconstruct_paper("Holistically-Nested Edge Detection", sample_abs, 2015, 4085, "IEEE ICCV")
import pprint
pprint.pprint(res)
