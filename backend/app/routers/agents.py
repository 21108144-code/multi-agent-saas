"""
Agent router - endpoints for invoking multi-agent system
"""

from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config import settings
from app.database import get_db, Task, User
from app.routers.auth import get_current_user
from app.agents.orchestrator import AgentOrchestrator
from app.agents.schemas import (
    ResearchInput, ResearchOutput,
    PlanningInput, PlanningOutput,
    DecisionInput, DecisionOutput,
    CodingInput, CodingOutput,
)

router = APIRouter()


# Request/Response models
class AgentRequest(BaseModel):
    """Base request model for all agents"""
    query: str = Field(..., description="The user's query or task description")
    context: Optional[Dict[str, Any]] = Field(default=None, description="Additional context")
    options: Optional[Dict[str, Any]] = Field(default=None, description="Agent-specific options")


class AgentResponse(BaseModel):
    """Standard response from any agent"""
    task_id: str
    agent_type: str
    status: str
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    created_at: datetime
    completed_at: Optional[datetime] = None


class TaskStatus(BaseModel):
    """Task status response"""
    task_id: str
    status: str
    progress: Optional[int] = None
    message: Optional[str] = None


# Initialize orchestrator
orchestrator = AgentOrchestrator()


async def run_agent_task(
    task_id: str,
    agent_type: str,
    input_data: dict,
    db_session_factory,
):
    """Background task to run agent and update database"""
    async with db_session_factory() as db:
        try:
            # Update task to running
            result = await db.execute(select(Task).where(Task.id == task_id))
            task = result.scalar_one()
            task.status = "running"
            await db.commit()
            
            # Run the appropriate agent
            output = await orchestrator.run_agent(agent_type, input_data)
            
            # Update task with result
            task.output_data = output
            task.status = "completed"
            task.completed_at = datetime.utcnow()
            await db.commit()
            
        except Exception as e:
            # Update task with error
            result = await db.execute(select(Task).where(Task.id == task_id))
            task = result.scalar_one()
            task.status = "failed"
            task.error_message = str(e)
            await db.commit()


@router.post("/research", response_model=AgentResponse)
async def invoke_research_agent(
    request: AgentRequest,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Invoke the Research Agent for document analysis and summarization.
    
    Capabilities:
    - PDF/HTML/CSV summarization
    - Web search with DuckDuckGo
    - Wikipedia lookups
    - Information extraction and synthesis
    """
    # Create task
    task = Task(
        user_id=current_user.id,
        agent_type="research",
        input_data={"query": request.query, "context": request.context, "options": request.options},
        status="pending",
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    # Run in background for async processing
    # For simplicity, run synchronously here
    try:
        output = await orchestrator.run_agent("research", {
            "query": request.query,
            "context": request.context,
            "options": request.options,
        })
        
        task.output_data = output
        task.status = "completed"
        task.completed_at = datetime.utcnow()
        await db.commit()
        
        return AgentResponse(
            task_id=task.id,
            agent_type="research",
            status="completed",
            result=output,
            created_at=task.created_at,
            completed_at=task.completed_at,
        )
    except Exception as e:
        task.status = "failed"
        task.error_message = str(e)
        await db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Research agent failed: {str(e)}",
        )


@router.post("/planning", response_model=AgentResponse)
async def invoke_planning_agent(
    request: AgentRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Invoke the Planning Agent for project planning and scheduling.
    
    Capabilities:
    - Generate checklists and todo lists
    - Create project schedules
    - Define workflows and processes
    - Break down complex tasks
    """
    task = Task(
        user_id=current_user.id,
        agent_type="planning",
        input_data={"query": request.query, "context": request.context, "options": request.options},
        status="pending",
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    try:
        output = await orchestrator.run_agent("planning", {
            "query": request.query,
            "context": request.context,
            "options": request.options,
        })
        
        task.output_data = output
        task.status = "completed"
        task.completed_at = datetime.utcnow()
        await db.commit()
        
        return AgentResponse(
            task_id=task.id,
            agent_type="planning",
            status="completed",
            result=output,
            created_at=task.created_at,
            completed_at=task.completed_at,
        )
    except Exception as e:
        task.status = "failed"
        task.error_message = str(e)
        await db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Planning agent failed: {str(e)}",
        )


@router.post("/decision", response_model=AgentResponse)
async def invoke_decision_agent(
    request: AgentRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Invoke the Decision Agent for comparisons and recommendations.
    
    Capabilities:
    - Compare options with pros/cons analysis
    - Generate recommendations with confidence scores
    - Multi-criteria decision analysis
    - Risk assessment
    """
    task = Task(
        user_id=current_user.id,
        agent_type="decision",
        input_data={"query": request.query, "context": request.context, "options": request.options},
        status="pending",
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    try:
        output = await orchestrator.run_agent("decision", {
            "query": request.query,
            "context": request.context,
            "options": request.options,
        })
        
        task.output_data = output
        task.status = "completed"
        task.completed_at = datetime.utcnow()
        await db.commit()
        
        return AgentResponse(
            task_id=task.id,
            agent_type="decision",
            status="completed",
            result=output,
            created_at=task.created_at,
            completed_at=task.completed_at,
        )
    except Exception as e:
        task.status = "failed"
        task.error_message = str(e)
        await db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Decision agent failed: {str(e)}",
        )


@router.post("/coding", response_model=AgentResponse)
async def invoke_coding_agent(
    request: AgentRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Invoke the Coding Agent for code generation and testing.
    
    Capabilities:
    - Generate code in multiple languages
    - Create unit tests
    - Code review and suggestions
    - Execute safe code snippets
    """
    task = Task(
        user_id=current_user.id,
        agent_type="coding",
        input_data={"query": request.query, "context": request.context, "options": request.options},
        status="pending",
    )
    db.add(task)
    await db.commit()
    await db.refresh(task)
    
    try:
        output = await orchestrator.run_agent("coding", {
            "query": request.query,
            "context": request.context,
            "options": request.options,
        })
        
        task.output_data = output
        task.status = "completed"
        task.completed_at = datetime.utcnow()
        await db.commit()
        
        return AgentResponse(
            task_id=task.id,
            agent_type="coding",
            status="completed",
            result=output,
            created_at=task.created_at,
            completed_at=task.completed_at,
        )
    except Exception as e:
        task.status = "failed"
        task.error_message = str(e)
        await db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Coding agent failed: {str(e)}",
        )


@router.get("/types")
async def get_agent_types():
    """Get available agent types and their capabilities"""
    return {
        "agents": [
            {
                "type": "research",
                "name": "Research Agent",
                "description": "Document analysis, web search, and information synthesis",
                "capabilities": ["pdf_analysis", "web_search", "wikipedia", "summarization"],
            },
            {
                "type": "planning",
                "name": "Planning Agent",
                "description": "Project planning, scheduling, and workflow design",
                "capabilities": ["checklists", "schedules", "workflows", "task_breakdown"],
            },
            {
                "type": "decision",
                "name": "Decision Agent",
                "description": "Option comparison, recommendations, and risk analysis",
                "capabilities": ["comparison", "recommendations", "risk_assessment", "scoring"],
            },
            {
                "type": "coding",
                "name": "Coding Agent",
                "description": "Code generation, testing, and review",
                "capabilities": ["code_generation", "unit_tests", "code_review", "execution"],
            },
        ]
    }
