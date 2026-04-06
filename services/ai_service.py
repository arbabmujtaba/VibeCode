import os
import logging

try:
    from google import genai
except ImportError:
    genai = None

from models.db import Datapoint

logger = logging.getLogger(__name__)

# Cache the client so we only initialize it the first time an AI feature is used.
_client = None
_client_initialized = False


def get_client():
    """
    Lazily initialize the Gemini client.

    - Reads the API key from GOOGLE_API_KEY using os.getenv(...)
    - Returns None when AI is not configured so the app can still start normally
    """
    global _client, _client_initialized

    if _client_initialized:
        return _client

    _client_initialized = True

    # AI is optional. If the key is missing, keep the backend running.
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        logger.info("GOOGLE_API_KEY is not set. AI features are disabled.")
        return None

    if genai is None:
        logger.warning("google-genai is not installed. AI features are disabled.")
        return None

    try:
        _client = genai.Client(api_key=api_key)
    except Exception as exc:
        logger.warning("Failed to initialize Gemini client: %s", exc)
        _client = None

    return _client

def detect_patterns(datapoints: list[Datapoint]) -> list[str]:
    """
    Rule-based detection logic.
    Analyzes raw datapoints for spatial clusters and time-based anomalies (spikes/drops).
    """
    insights = []
    if not datapoints:
        return ["No telemetry data available for analysis."]

    # Sort datapoints chronologically to analyze time trends
    sorted_pts = sorted(datapoints, key=lambda x: x.timestamp)
    
    # 1. Time-based Comparison (Spikes and Drops)
    if len(sorted_pts) > 2:
        start_time = sorted_pts[0].timestamp
        end_time = sorted_pts[-1].timestamp
        mid_time = start_time + (end_time - start_time) / 2
        
        # Split data into two temporal windows: 'Previous' and 'Recent'
        window_1 = [p for p in sorted_pts if p.timestamp <= mid_time]
        window_2 = [p for p in sorted_pts if p.timestamp > mid_time]
        
        counts_w1 = {}
        for p in window_1: counts_w1[p.type] = counts_w1.get(p.type, 0) + 1
            
        counts_w2 = {}
        for p in window_2: counts_w2[p.type] = counts_w2.get(p.type, 0) + 1
            
        all_types = set(counts_w1.keys()).union(set(counts_w2.keys()))
        
        for t in all_types:
            c1 = counts_w1.get(t, 0)
            c2 = counts_w2.get(t, 0)
            
            # Simple thresholding for anomalies
            if c1 > 0 and c2 >= c1 * 2:
                insights.append(f"Anomalous SPIKE in {t} activity: volume increased from {c1} to {c2} assets in the recent time window.")
            elif c1 > 0 and c2 <= c1 * 0.5:
                insights.append(f"Sudden DROP in {t} activity: volume decreased from {c1} to {c2} assets in the recent time window.")
            elif c1 == 0 and c2 > 0:
                insights.append(f"New {t} presence detected: {c2} assets appeared in the recent time window.")

    # 2. Simple Spatial Clustering (Distance threshold)
    clusters = 0
    for i, p1 in enumerate(datapoints):
        for j, p2 in enumerate(datapoints):
            if i < j and p1.type == p2.type:
                # Simple Euclidean distance for demonstration (approx 0.5 degrees ~ 50km)
                dist = ((p1.latitude - p2.latitude)**2 + (p1.longitude - p2.longitude)**2)**0.5
                if dist < 0.5:
                    clusters += 1

    if clusters > 0:
        insights.append(f"Spatial clustering detected: {clusters} instance(s) of similar assets operating in close proximity.")

    if not insights:
        insights.append("Baseline activity normal. No significant temporal or spatial anomalies detected.")

    return insights

def generate_summary(insights: list[str]) -> str:
    """
    Uses an LLM to convert raw rule-based insights into a professional intelligence briefing.
    """
    if not insights:
        return "No significant activity detected."

    client = get_client()
    if client is None:
        return "AI not configured"
        
    prompt = f"""
    You are a senior intelligence analyst providing an executive briefing.
    Review the following automated system insights derived from geospatial telemetry.
    
    Raw Insights:
    {insights}
    
    Task:
    Provide a concise, analytical summary (BLUF - Bottom Line Up Front). 
    Use professional intelligence terminology (e.g., "baseline", "anomalous", "assets", "operating vicinity", "telemetry").
    Make it sound natural and authoritative, avoiding robotic or generic AI phrasing.
    Keep it to 2-3 sentences. Do not use markdown formatting.
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
    except Exception as exc:
        logger.warning("LLM summary generation failed: %s", exc)
        return "AI summary generation is currently unavailable."

def ask_assistant(query: str, datapoints: list[Datapoint]) -> str:
    """
    Chat-style query endpoint. Feeds the current geospatial context to the LLM.
    """
    client = get_client()
    if client is None:
        return "AI not configured"

    context = [
        {
            "type": p.type, 
            "lat": p.latitude, 
            "lon": p.longitude, 
            "time": str(p.timestamp),
            "metadata": p.meta_data
        } 
        for p in datapoints
    ]
    
    prompt = f"""
    You are a geospatial intelligence analyst. 
    Use the following real-time telemetry data to answer the user's question.
    
    Current Data Context:
    {context}
    
    User Question: {query}
    
    Instructions:
    - Be precise, analytical, and objective.
    - If the answer is not in the data, state that clearly without guessing.
    - Use natural intelligence phrasing (e.g., "Telemetry indicates...", "Assets detected include...").
    - Keep the response concise and direct.
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        return response.text
    except Exception as exc:
        logger.warning("LLM assistant request failed: %s", exc)
        return "AI assistant is currently unavailable."
