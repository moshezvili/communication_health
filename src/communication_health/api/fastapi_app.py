"""FastAPI application for communication health analysis."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from communication_health.config import setup_logging
from communication_health.domain.models import CommunicationHealth, Conversation
from communication_health.workflows import analyze_conversation

setup_logging()

app = FastAPI(
    title="Communication Health Analyzer",
    description="Analyze communication health in digital conversations",
    version="0.1.0",
)


class AnalysisRequest(BaseModel):
    """Request model for analysis endpoint."""

    conversation: Conversation
    thread_id: str | None = Field(
        None,
        description="Thread ID for checkpointing (optional)",
    )


class AnalysisResponse(BaseModel):
    """Response model for analysis endpoint."""

    conversation_id: str
    health: CommunicationHealth


@app.get("/")
def root():
    """Root endpoint."""
    return {
        "name": "Communication Health Analyzer",
        "version": "0.1.0",
        "endpoints": {
            "analyze": "/analyze",
            "health": "/health",
        },
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.post("/analyze", response_model=AnalysisResponse)
def analyze(request: AnalysisRequest):
    """
    Analyze a conversation and return communication health assessment.
    
    Args:
        request: Analysis request with conversation data
        
    Returns:
        Communication health assessment
    """
    try:
        thread_id = request.thread_id or f"api-{request.conversation.id}"
        result = analyze_conversation(request.conversation, thread_id=thread_id)
        
        if not result.health:
            raise HTTPException(
                status_code=500,
                detail="Analysis did not produce health assessment",
            )
        
        return AnalysisResponse(
            conversation_id=request.conversation.id,
            health=result.health,
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Analysis failed: {str(e)}",
        ) from e


if __name__ == "__main__":
    import uvicorn

    from communication_health.config import settings
    
    uvicorn.run(
        app,
        host=settings.API_HOST,
        port=settings.API_PORT,
    )
