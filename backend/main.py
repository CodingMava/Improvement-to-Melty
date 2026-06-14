from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import git
import time
import os
from datetime import datetime

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class RepoRequest(BaseModel):
    path: str

# In-memory store for the MVP to guarantee speed
metrics_db = []

def ai_heuristic(lines_added: int, time_since_last_commit_sec: float) -> tuple[bool, float]:
    """
    The secret sauce. Humans type ~10-15 lines of code per minute max.
    If velocity exceeds 40 lines per minute, it's likely AI.
    """
    if time_since_last_commit_sec <= 0:
        return False, 0.0
    
    lines_per_minute = lines_added / (time_since_last_commit_sec / 60)
    
    if lines_per_minute > 40:
        # High probability AI
        return True, min(0.95, lines_per_minute / 100)
    return False, 0.1

@app.post("/api/scan")
def scan_repo(req: RepoRequest):
    if not os.path.exists(req.path):
        raise HTTPException(status_code=404, detail="Path not found")
    
    try:
        repo = git.Repo(req.path)
        commits = list(repo.iter_commits(max_count=100))
        commits.reverse() # Process oldest to newest for velocity
        
        global metrics_db
        metrics_db = []
        last_time = None
        
        for commit in commits:
            stats = commit.stats.total
            current_time = commit.committed_datetime.timestamp()
            time_diff = current_time - last_time if last_time else 3600
            is_ai, confidence = ai_heuristic(stats['insertions'], time_diff)
            
            # Grab the first line of the commit message and cut it off at 20 characters
            raw_msg = commit.message.split('\n')[0]
            short_msg = raw_msg[:20] + "..." if len(raw_msg) > 20 else raw_msg

            metrics_db.append({
                "hash": commit.hexsha[:7],
                "message": short_msg, # <-- Add this line
                "date": commit.committed_datetime.strftime("%Y-%m-%d %H:%M"),
                "lines_added": stats['insertions'],
                "is_ai": is_ai,
                "confidence": round(confidence, 2)
            })
            last_time = current_time
            
        return {"status": "success", "commits_processed": len(metrics_db)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/metrics")
def get_metrics():
    total_added = sum(c['lines_added'] for c in metrics_db)
    ai_added = sum(c['lines_added'] for c in metrics_db if c['is_ai'])
    
    return {
        "total_commits": len(metrics_db),
        "total_loc": total_added,
        "ai_loc": ai_added,
        "ai_percentage": round((ai_added / total_added * 100) if total_added > 0 else 0, 1),
        "estimated_hours_saved": round((ai_added / 40) / 60, 1), # Assuming 40 lines/hr human speed
        "timeline": metrics_db[-10:] # Last 10 for chart
    }