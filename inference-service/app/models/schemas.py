from pydantic import BaseModel, Field
from typing import List, Optional


class IngestRequest(BaseModel):
    repo_url: str = Field(..., description="GitHub repository URL")
    branch: Optional[str] = "main"


class IngestResponse(BaseModel):
    repo_id: str
    files_processed: int
    chunks_created: int
    status: str


class QueryRequest(BaseModel):
    repo_id: str
    question: str
    top_k: int = 6


class SourceReference(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    relevance_score: float
    snippet: str


class QueryResponse(BaseModel):
    answer: str
    sources: List[SourceReference]


class HealthResponse(BaseModel):
    status: str
    llm_connected: bool