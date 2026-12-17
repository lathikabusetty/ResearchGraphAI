# ResearchGraph AI
## Intelligent Research Discovery & Evidence Verification Platform with Emergent Multi-Agent Reasoning

### Overview
ResearchGraph AI is a dialectical multi-agent literature platform that autonomously discovers academic papers via the OpenAlex API, extracts structured claim outcomes with sentence-level citations, and tests hypotheses using an adversarial Skeptic agent to uncover conflicting evidence and scientific controversies.

### Features
1. **Consensus.app-style Evidence Distribution**:
   - Transparent counting: `% Support`, `% Refuted / Disputed`, `% Inconclusive / Neutral`.
   - Categorical badges: `[STRONG CONSENSUS]`, `[MIXED EVIDENCE]`, `[INSUFFICIENT EVIDENCE]`.
2. **Emergent Dialectical Multi-Agent Loop**:
   - **Scout Agent**: Retrieves high-impact papers and traverses citation paths using OpenAlex.
   - **Extractor Agent**: Mines findings, effect directions, and $p$-value statistical markers.
   - **Skeptic Agent**: Formulates autonomous counter-queries to detect dissenting trials and counteract publication bias.
   - **Arbiter Agent**: Links papers in an interactive knowledge graph and flags direct contradictions.
3. **Interactive Knowledge Graph & Evidence Diff**:
   - Interactive Canvas node-link visualization (Citation edges in slate, Contradiction edges in bright rose).
   - Side-by-side Evidence Diff modal showing the exact supporting vs. refuting passages in context.

### Quick Start

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Start the server:
```bash
python main.py
```

3. Open your browser:
Navigate to `http://127.0.0.1:8000` to interact with the search dashboard and live knowledge graph.

### Evaluation & Capstone Defense
- **Evaluated Against**: SciFact Benchmark Dataset (EMNLP 2020).
- **Core ML Metrics**: Precision, Recall, Macro F1-Score, and Confusion Matrix across `SUPPORT`, `REFUTE`, and `NEUTRAL` classes.
