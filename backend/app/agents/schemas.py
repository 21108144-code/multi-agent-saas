"""
Pydantic schemas for agent inputs and outputs
Provides structured JSON output for frontend consumption
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from enum import Enum
from datetime import datetime


# ============================================
# Research Agent Schemas
# ============================================

class SourceType(str, Enum):
    WEB = "web"
    WIKIPEDIA = "wikipedia"
    PDF = "pdf"
    CSV = "csv"
    HTML = "html"


class Source(BaseModel):
    """A source of information"""
    title: str = Field(..., description="Title of the source")
    url: Optional[str] = Field(None, description="URL if web source")
    type: SourceType = Field(..., description="Type of source")
    snippet: str = Field(..., description="Relevant snippet from the source")


class ResearchInput(BaseModel):
    """Input for research agent"""
    query: str = Field(..., description="Research query or topic")
    sources: Optional[List[str]] = Field(None, description="Specific sources to search")
    max_sources: int = Field(5, description="Maximum number of sources to include")
    include_wikipedia: bool = Field(True, description="Include Wikipedia search")
    include_web: bool = Field(True, description="Include web search")


class ResearchOutput(BaseModel):
    """Output from research agent"""
    summary: str = Field(..., description="Synthesized summary of findings")
    key_points: List[str] = Field(..., description="Key points extracted")
    sources: List[Source] = Field(..., description="Sources used")
    confidence: float = Field(..., ge=0, le=1, description="Confidence score")
    follow_up_questions: List[str] = Field(..., description="Suggested follow-up questions")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


# ============================================
# Planning Agent Schemas
# ============================================

class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TaskItem(BaseModel):
    """A single task in a checklist"""
    id: str = Field(..., description="Unique task identifier")
    title: str = Field(..., description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    priority: Priority = Field(Priority.MEDIUM, description="Task priority")
    estimated_hours: Optional[float] = Field(None, description="Estimated hours to complete")
    dependencies: List[str] = Field(default_factory=list, description="IDs of dependent tasks")
    completed: bool = Field(False, description="Completion status")


class Milestone(BaseModel):
    """A project milestone"""
    id: str = Field(..., description="Unique milestone identifier")
    title: str = Field(..., description="Milestone title")
    target_date: Optional[str] = Field(None, description="Target completion date")
    tasks: List[str] = Field(..., description="Task IDs in this milestone")


class PlanningInput(BaseModel):
    """Input for planning agent"""
    query: str = Field(..., description="Planning request or project description")
    deadline: Optional[str] = Field(None, description="Overall deadline")
    constraints: Optional[List[str]] = Field(None, description="Constraints to consider")
    team_size: int = Field(1, description="Team size for planning")


class PlanningOutput(BaseModel):
    """Output from planning agent"""
    project_name: str = Field(..., description="Generated project name")
    description: str = Field(..., description="Project description")
    tasks: List[TaskItem] = Field(..., description="List of tasks")
    milestones: List[Milestone] = Field(..., description="Project milestones")
    timeline_summary: str = Field(..., description="Human-readable timeline")
    risks: List[str] = Field(..., description="Identified risks")
    recommendations: List[str] = Field(..., description="Planning recommendations")


# ============================================
# Decision Agent Schemas
# ============================================

class ProCon(BaseModel):
    """A pro or con for an option"""
    point: str = Field(..., description="The pro/con point")
    weight: float = Field(1.0, ge=0, le=5, description="Weight/importance of this point")


class Option(BaseModel):
    """An option in a decision"""
    id: str = Field(..., description="Unique option identifier")
    name: str = Field(..., description="Option name")
    description: str = Field(..., description="Option description")
    pros: List[ProCon] = Field(..., description="List of pros")
    cons: List[ProCon] = Field(..., description="List of cons")
    score: float = Field(..., ge=0, le=100, description="Overall score")
    cost: Optional[str] = Field(None, description="Cost estimate")
    effort: Optional[str] = Field(None, description="Effort estimate")


class DecisionInput(BaseModel):
    """Input for decision agent"""
    query: str = Field(..., description="Decision question or scenario")
    options: Optional[List[str]] = Field(None, description="Pre-defined options to compare")
    criteria: Optional[List[str]] = Field(None, description="Decision criteria")
    context: Optional[str] = Field(None, description="Additional context")


class DecisionOutput(BaseModel):
    """Output from decision agent"""
    question: str = Field(..., description="The decision question")
    options: List[Option] = Field(..., description="Analyzed options")
    recommendation: str = Field(..., description="Recommended option")
    recommendation_reason: str = Field(..., description="Reason for recommendation")
    confidence: float = Field(..., ge=0, le=1, description="Confidence in recommendation")
    risk_assessment: str = Field(..., description="Risk assessment summary")
    next_steps: List[str] = Field(..., description="Recommended next steps")


# ============================================
# Coding Agent Schemas
# ============================================

class CodeLanguage(str, Enum):
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    GO = "go"
    RUST = "rust"
    SQL = "sql"
    BASH = "bash"


class CodeFile(BaseModel):
    """A generated code file"""
    filename: str = Field(..., description="File name with extension")
    language: CodeLanguage = Field(..., description="Programming language")
    content: str = Field(..., description="File content")
    description: str = Field(..., description="What this file does")


class TestCase(BaseModel):
    """A test case for generated code"""
    name: str = Field(..., description="Test name")
    description: str = Field(..., description="What the test verifies")
    code: str = Field(..., description="Test code")


class CodingInput(BaseModel):
    """Input for coding agent"""
    query: str = Field(..., description="Code generation request")
    language: CodeLanguage = Field(CodeLanguage.PYTHON, description="Target language")
    include_tests: bool = Field(True, description="Generate tests")
    include_docs: bool = Field(True, description="Include documentation")
    style_guide: Optional[str] = Field(None, description="Coding style preferences")


class CodingOutput(BaseModel):
    """Output from coding agent"""
    files: List[CodeFile] = Field(..., description="Generated code files")
    tests: List[TestCase] = Field(default_factory=list, description="Test cases")
    explanation: str = Field(..., description="Explanation of the code")
    dependencies: List[str] = Field(default_factory=list, description="Required dependencies")
    usage_example: str = Field(..., description="Example usage")
    execution_command: Optional[str] = Field(None, description="Command to run the code")
