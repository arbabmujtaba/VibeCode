from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database import get_db
from models.ai import AnalysisResponse, AskRequest, AskResponse
from services.geo_service import get_geo_data
from services.ai_service import detect_patterns, generate_summary, ask_assistant

router = APIRouter()

@router.get("/analysis", response_model=AnalysisResponse)
def get_analysis(db: Session = Depends(get_db)):
    """
    Analyzes recent datapoints, detects patterns, and generates an AI summary.
    """
    # 1. Fetch recent data context
    datapoints = get_geo_data(db, limit=100)
    
    # 2. Run rule-based detection (Fast, deterministic)
    insights = detect_patterns(datapoints)
    
    # 3. Generate AI Summary (Intelligent, human-readable)
    summary = generate_summary(insights)
    
    return AnalysisResponse(insights=insights, summary=summary)

@router.post("/ask", response_model=AskResponse)
def ask_question(request: AskRequest, db: Session = Depends(get_db)):
    """
    Allows users to ask natural language questions about the current geospatial data.
    """
    # 1. Fetch recent data context
    datapoints = get_geo_data(db, limit=100)
    
    # 2. Ask the AI assistant
    answer = ask_assistant(request.query, datapoints)
    
    return AskResponse(answer=answer)
