"""
FastAPI Main Application
Autonomous Web Research Agent Backend
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import asyncio
import uuid
from datetime import datetime
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from query_processor import QueryProcessor
from web_search import WebSearch
from content_extractor import ContentExtractor
from summarizer import Summarizer
from synthesizer import Synthesizer
from report_generator import ReportGenerator

app = FastAPI(
    title="Autonomous Web Research Agent",
    description="An intelligent research assistant that searches the web and generates structured reports",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ResearchRequest(BaseModel):
    query: str
    num_sources: int = 5

class ResearchResponse(BaseModel):
    session_id: str
    status: str

class ReportResponse(BaseModel):
    summary: str
    key_insights: list
    references: list

# In-memory session storage (in production, use Redis or database)
sessions: Dict[str, Dict[str, Any]] = {}

# Initialize components
query_processor = QueryProcessor()

# Check for required API keys
has_search_keys = bool(os.getenv("TAVILY_API_KEY") or os.getenv("SERPAPI_KEY"))
has_openai_key = bool(os.getenv("OPENAI_API_KEY"))

# Validate required API keys
if not has_search_keys:
    print("❌ ERROR: No search API keys found!")
    print("Please set TAVILY_API_KEY or SERPAPI_KEY in backend/.env")
    print("Get API keys from: https://tavily.com/ or https://serpapi.com/")
    sys.exit(1)

if not has_openai_key:
    print("⚠️  WARNING: No OpenAI API key found")
    print("Summarization will use fallback methods")
    print("Get API key from: https://platform.openai.com/")

# Initialize components with real APIs
web_search = WebSearch()
content_extractor = ContentExtractor()
summarizer = Summarizer()
synthesizer = Synthesizer()
report_generator = ReportGenerator()

print("🌐 Using real web search APIs")
print("🤖 Using AI summarization" if has_openai_key else "📝 Using fallback summarization")

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Autonomous Web Research Agent API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "mode": "demo" if not has_search_keys else "production",
        "components": {
            "query_processor": "ready",
            "web_search": "ready" if has_search_keys else "demo_mode",
            "content_extractor": "ready" if has_search_keys else "demo_mode",
            "summarizer": "ready" if has_openai_key else "fallback_mode",
            "synthesizer": "ready",
            "report_generator": "ready"
        },
        "api_keys": {
            "tavily": "configured" if os.getenv("TAVILY_API_KEY") else "missing",
            "serpapi": "configured" if os.getenv("SERPAPI_KEY") else "missing",
            "openai": "configured" if os.getenv("OPENAI_API_KEY") else "missing"
        }
    }

@app.post("/research", response_model=ResearchResponse)
async def create_research(request: ResearchRequest, background_tasks: BackgroundTasks):
    """
    Start a new research session
    
    Processing pipeline:
    1. QueryProcessor → expands and refines the query
    2. WebSearch → performs real web search
    3. ContentExtractor → scrapes main content from webpages
    4. Summarizer → summarizes each source using AI
    5. Synthesizer → merges summaries intelligently
    6. ReportGenerator → builds final structured report
    """
    try:
        # Validate input
        if not request.query or len(request.query.strip()) < 3:
            raise HTTPException(status_code=400, detail="Query must be at least 3 characters long")
        
        if request.num_sources < 1 or request.num_sources > 10:
            raise HTTPException(status_code=400, detail="Number of sources must be between 1 and 10")
        
        # Generate session ID
        session_id = str(uuid.uuid4())
        
        # Initialize session
        sessions[session_id] = {
            "query": request.query,
            "num_sources": request.num_sources,
            "status": "processing",
            "created_at": datetime.now().isoformat(),
            "progress": {
                "step": "initialized",
                "message": "Research session created"
            }
        }
        
        # Start background processing
        background_tasks.add_task(
            process_research_pipeline,
            session_id,
            request.query,
            request.num_sources
        )
        
        return ResearchResponse(
            session_id=session_id,
            status="processing"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create research session: {str(e)}")

@app.get("/research/{session_id}/report", response_model=ReportResponse)
async def get_research_report(session_id: str):
    """Get the research report for a session"""
    try:
        if session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions[session_id]
        
        if session["status"] == "processing":
            raise HTTPException(status_code=202, detail="Research still in progress")
        
        if session["status"] == "error":
            error_message = session.get("error_message", "Unknown error occurred")
            raise HTTPException(status_code=500, detail=f"Research failed: {error_message}")
        
        # Return the report
        report_data = session.get("report_data")
        if not report_data:
            raise HTTPException(status_code=404, detail="Report not found")
        
        return ReportResponse(
            summary=report_data.get("summary", ""),
            key_insights=report_data.get("key_insights", []),
            references=report_data.get("references", [])
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve report: {str(e)}")

@app.get("/research/{session_id}/status")
async def get_research_status(session_id: str):
    """Get the status of a research session"""
    try:
        if session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions[session_id]
        
        return {
            "session_id": session_id,
            "status": session["status"],
            "created_at": session["created_at"],
            "progress": session.get("progress", {}),
            "query": session["query"],
            "num_sources": session["num_sources"]
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")

@app.delete("/research/{session_id}")
async def delete_research_session(session_id: str):
    """Delete a research session"""
    try:
        if session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        del sessions[session_id]
        
        return {"message": "Session deleted successfully"}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete session: {str(e)}")

@app.get("/sessions")
async def list_sessions():
    """List all active sessions"""
    try:
        session_list = []
        for session_id, session_data in sessions.items():
            session_list.append({
                "session_id": session_id,
                "status": session_data["status"],
                "created_at": session_data["created_at"],
                "query": session_data["query"]
            })
        
        return {"sessions": session_list, "total": len(session_list)}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list sessions: {str(e)}")

async def process_research_pipeline(session_id: str, query: str, num_sources: int):
    """
    Background task to process the research pipeline
    """
    try:
        # Update progress
        sessions[session_id]["progress"] = {
            "step": "query_processing",
            "message": "Processing and refining query..."
        }
        
        # Step 1: Query Processing
        processed_query = query_processor.process_query(query)
        expanded_queries = processed_query["expanded_queries"]
        
        # Step 2: Web Search
        sessions[session_id]["progress"] = {
            "step": "web_search",
            "message": f"Searching the web with {len(expanded_queries)} query variations..."
        }
        
        search_results = await web_search.multi_query_search(expanded_queries, num_sources)
        
        if not search_results:
            raise Exception("No search results found")
        
        # Step 3: Content Extraction
        sessions[session_id]["progress"] = {
            "step": "content_extraction",
            "message": f"Extracting content from {len(search_results)} sources..."
        }
        
        urls = [result["url"] for result in search_results]
        extracted_contents = await content_extractor.extract_multiple_contents(urls)
        
        if not extracted_contents:
            raise Exception("Failed to extract content from any source")
        
        # Combine search results with extracted content
        sources = []
        for i, (search_result, content_data) in enumerate(zip(search_results, extracted_contents)):
            if content_data and content_data.get("content"):
                sources.append({
                    "url": search_result["url"],
                    "title": search_result["title"],
                    "snippet": search_result["snippet"],
                    "content": content_data["content"]
                })
        
        if not sources:
            raise Exception("No valid content extracted from sources")
        
        # Step 4: Summarization
        sessions[session_id]["progress"] = {
            "step": "summarization",
            "message": f"Summarizing content from {len(sources)} sources..."
        }
        
        summarized_sources = await summarizer.summarize_multiple_sources(sources)
        
        # Step 5: Synthesis
        sessions[session_id]["progress"] = {
            "step": "synthesis",
            "message": "Synthesizing information from all sources..."
        }
        
        synthesis_result = await synthesizer.synthesize_summaries(summarized_sources)
        
        # Step 6: Report Generation
        sessions[session_id]["progress"] = {
            "step": "report_generation",
            "message": "Generating final research report..."
        }
        
        report_data = report_generator.generate_report(
            query=query,
            synthesis_result=synthesis_result,
            original_sources=search_results,
            session_id=session_id
        )
        
        # Validate and enhance report
        validation = report_generator.validate_report(report_data)
        enhanced_report = report_generator.enhance_report(report_data, synthesis_result)
        
        # Update session with results
        sessions[session_id]["status"] = "completed"
        sessions[session_id]["progress"] = {
            "step": "completed",
            "message": "Research completed successfully"
        }
        sessions[session_id]["report_data"] = enhanced_report
        sessions[session_id]["validation"] = validation
        sessions[session_id]["completed_at"] = datetime.now().isoformat()
        
    except Exception as e:
        # Handle errors
        error_message = str(e)
        print(f"Error in research pipeline for session {session_id}: {error_message}")
        
        sessions[session_id]["status"] = "error"
        sessions[session_id]["progress"] = {
            "step": "error",
            "message": f"Error occurred: {error_message}"
        }
        sessions[session_id]["error_message"] = error_message
        sessions[session_id]["error_at"] = datetime.now().isoformat()
        
        # Create error report
        error_report = report_generator.create_error_report(query, error_message, session_id)
        sessions[session_id]["report_data"] = error_report

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
