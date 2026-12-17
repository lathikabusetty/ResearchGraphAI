import os
from typing import Optional
from fastapi import FastAPI, Query, HTTPException, Body
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from schemas import ResearchAnalysisResponse, Paper
from agent_orchestrator import EmergentResearchAgents
from ai_copilot import AICopilotEngine

app = FastAPI(
    title="ResearchGraph AI Engine",
    description="Intelligent Research Discovery & Evidence Verification Platform with Emergent Multi-Agent Reasoning",
    version="2.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

orchestrator = EmergentResearchAgents()
copilot = AICopilotEngine()

# In-memory saved library for the local workspace session
saved_library = {}

class SavePaperRequest(BaseModel):
    paper: dict

class CopilotRequest(BaseModel):
    question: str
    topic: str
    papers: list = []
    api_key: Optional[str] = None
    provider: str = "builtin"

class SummarizePaperRequest(BaseModel):
    paper: dict
    api_key: Optional[str] = None
    provider: str = "builtin"

@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "service": "ResearchGraph AI", "version": "2.1.0"}

@app.post("/api/copilot/ask")
async def ask_ai_copilot(req: CopilotRequest):
    try:
        res = await copilot.ask_copilot(
            question=req.question,
            topic=req.topic,
            papers=req.papers,
            api_key=req.api_key,
            provider=req.provider
        )
        return res
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/research/summarize")
async def summarize_paper(req: SummarizePaperRequest):
    try:
        summary = await copilot.summarize_paper(
            paper=req.paper,
            api_key=req.api_key,
            provider=req.provider
        )
        return summary
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/research/saved")
async def get_saved_papers():
    return list(saved_library.values())

@app.post("/api/research/saved")
async def save_paper(req: SavePaperRequest):
    p = req.paper
    pid = p.get("id") or str(len(saved_library) + 1)
    saved_library[pid] = p
    return p

@app.delete("/api/research/saved/{paper_id}")
async def delete_saved_paper(paper_id: str):
    if paper_id in saved_library:
        del saved_library[paper_id]
    return {"status": "removed", "id": paper_id}

@app.get("/api/analyze", response_model=ResearchAnalysisResponse)
async def analyze_topic(
    topic: str = Query(..., description="Research query or topic"),
    max_papers: int = Query(25, ge=5, le=100),
    publisher: str = Query("ALL", description="Publisher filter: ALL, IEEE, ACM, Nature, arXiv"),
    year_from: Optional[int] = Query(None, description="Start year filter (None = All Years)"),
    year_to: Optional[int] = Query(None, description="End year filter"),
    paper_type: str = Query("ALL", description="Paper type filter: ALL, article, conference, preprint, review"),
    mode: str = Query("semantic")
):
    try:
        response = await orchestrator.run_discovery_loop(
            topic=topic, 
            max_papers=max_papers,
            publisher_filter=publisher,
            year_from=year_from,
            year_to=year_to,
            paper_type=paper_type,
            mode=mode
        )
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    HTML_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "index.html")
    with open(HTML_PATH, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
