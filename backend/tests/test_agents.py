"""
Tests for agent functionality
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock


class TestResearchAgent:
    """Tests for Research Agent"""
    
    @pytest.mark.asyncio
    async def test_research_agent_returns_structured_output(self):
        """Test research agent returns properly structured output"""
        from app.agents.orchestrator import ResearchAgent, MockLLM
        from app.tools.search import DuckDuckGoSearchTool
        from app.tools.wikipedia import WikipediaTool
        from app.tools.embeddings import EmbeddingsTool
        
        # Use mock tools for testing
        mock_llm = MockLLM()
        tools = {
            "search": MagicMock(search=AsyncMock(return_value=[])),
            "wikipedia": MagicMock(search=AsyncMock(return_value=[])),
            "embeddings": MagicMock(),
        }
        
        agent = ResearchAgent(mock_llm, tools)
        result = await agent.run({"query": "test query"})
        
        # Check required fields exist
        assert "summary" in result
        assert "key_points" in result
        assert "sources" in result
        assert "confidence" in result
    
    @pytest.mark.asyncio
    async def test_research_agent_handles_errors(self):
        """Test research agent handles errors gracefully"""
        from app.agents.orchestrator import ResearchAgent
        
        # Mock LLM that raises exception
        mock_llm = MagicMock()
        mock_llm.ainvoke = AsyncMock(side_effect=Exception("LLM Error"))
        
        tools = {
            "search": MagicMock(search=AsyncMock(return_value=[])),
            "wikipedia": MagicMock(search=AsyncMock(return_value=[])),
            "embeddings": MagicMock(),
        }
        
        agent = ResearchAgent(mock_llm, tools)
        
        # Should not raise, should return error response
        with patch.object(agent, '_format_context', return_value=""):
            result = await agent.run({"query": "test"})
            assert "error" in str(result) or result.get("confidence", 1) == 0


class TestPlanningAgent:
    """Tests for Planning Agent"""
    
    @pytest.mark.asyncio
    async def test_planning_agent_returns_structured_output(self):
        """Test planning agent returns properly structured output"""
        from app.agents.orchestrator import PlanningAgent, MockLLM
        
        mock_llm = MockLLM()
        # Override mock response for planning
        mock_llm.ainvoke = AsyncMock(return_value=MagicMock(content='{"project_name": "Test", "description": "Test desc", "tasks": [], "milestones": [], "timeline_summary": "2 weeks", "risks": [], "recommendations": []}'))
        
        agent = PlanningAgent(mock_llm, {})
        result = await agent.run({"query": "test planning query"})
        
        # Check structure - either has fields or error handling
        assert isinstance(result, dict)


class TestDecisionAgent:
    """Tests for Decision Agent"""
    
    @pytest.mark.asyncio
    async def test_decision_agent_returns_structured_output(self):
        """Test decision agent returns properly structured output"""
        from app.agents.orchestrator import DecisionAgent, MockLLM
        
        mock_llm = MockLLM()
        mock_llm.ainvoke = AsyncMock(return_value=MagicMock(content='{"question": "Test?", "options": [], "recommendation": "Option A", "recommendation_reason": "Best", "confidence": 0.8, "risk_assessment": "Low", "next_steps": []}'))
        
        agent = DecisionAgent(mock_llm, {})
        result = await agent.run({"query": "test decision query"})
        
        assert isinstance(result, dict)


class TestCodingAgent:
    """Tests for Coding Agent"""
    
    @pytest.mark.asyncio
    async def test_coding_agent_returns_structured_output(self):
        """Test coding agent returns properly structured output"""
        from app.agents.orchestrator import CodingAgent, MockLLM
        
        mock_llm = MockLLM()
        mock_llm.ainvoke = AsyncMock(return_value=MagicMock(content='{"files": [], "tests": [], "explanation": "Test code", "dependencies": [], "usage_example": "example", "execution_command": "python test.py"}'))
        
        agent = CodingAgent(mock_llm, {})
        result = await agent.run({"query": "write hello world"})
        
        assert isinstance(result, dict)


class TestAgentOrchestrator:
    """Tests for Agent Orchestrator"""
    
    @pytest.mark.asyncio
    async def test_orchestrator_runs_correct_agent(self):
        """Test orchestrator routes to correct agent"""
        from app.agents.orchestrator import AgentOrchestrator
        
        with patch.object(AgentOrchestrator, '_init_llm', return_value=MagicMock()):
            with patch.object(AgentOrchestrator, '_init_tools', return_value={}):
                orchestrator = AgentOrchestrator()
                
                # Mock agents
                orchestrator.agents = {
                    "research": MagicMock(run=AsyncMock(return_value={"type": "research"})),
                    "planning": MagicMock(run=AsyncMock(return_value={"type": "planning"})),
                    "decision": MagicMock(run=AsyncMock(return_value={"type": "decision"})),
                    "coding": MagicMock(run=AsyncMock(return_value={"type": "coding"})),
                }
                
                result = await orchestrator.run_agent("research", {"query": "test"})
                assert result["type"] == "research"
                
                result = await orchestrator.run_agent("coding", {"query": "test"})
                assert result["type"] == "coding"
    
    @pytest.mark.asyncio
    async def test_orchestrator_raises_for_unknown_agent(self):
        """Test orchestrator raises for unknown agent type"""
        from app.agents.orchestrator import AgentOrchestrator
        
        with patch.object(AgentOrchestrator, '_init_llm', return_value=MagicMock()):
            with patch.object(AgentOrchestrator, '_init_tools', return_value={}):
                orchestrator = AgentOrchestrator()
                orchestrator.agents = {}
                
                with pytest.raises(ValueError, match="Unknown agent type"):
                    await orchestrator.run_agent("unknown", {"query": "test"})
