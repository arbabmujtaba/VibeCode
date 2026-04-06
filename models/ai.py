from pydantic import BaseModel

class AnalysisResponse(BaseModel):
    insights: list[str]
    summary: str

class AskRequest(BaseModel):
    query: str

class AskResponse(BaseModel):
    answer: str
