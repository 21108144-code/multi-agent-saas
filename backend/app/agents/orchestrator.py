"""
Agent Orchestrator - LangChain-based multi-agent coordination
Manages Research, Planning, Decision, and Coding agents
"""

from typing import Dict, Any, Optional
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_groq import ChatGroq
import json
import re

from app.config import settings
from app.agents.schemas import (
    ResearchOutput, PlanningOutput, DecisionOutput, CodingOutput
)
from app.tools.tavily_search import TavilySearchTool
from app.tools.wikipedia import WikipediaTool
from app.tools.embeddings import EmbeddingsTool


def parse_json_response(text: str) -> Dict[str, Any]:
    """
    Parse JSON from LLM response, handling markdown code blocks, truncated JSON, and other formatting.
    """
    if not text:
        raise ValueError("Empty response")
    
    # If it's already a dict, return it
    if isinstance(text, dict):
        return text
    
    # Clean up the text
    text = text.strip()
    
    # Try direct JSON parse first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # Remove markdown code blocks (```json ... ``` or ``` ... ```)
    code_block_pattern = r'```(?:json)?\s*([\s\S]*?)\s*```'
    matches = re.findall(code_block_pattern, text)
    if matches:
        for match in matches:
            try:
                return json.loads(match)
            except json.JSONDecodeError:
                # Try to fix truncated JSON
                fixed = try_fix_truncated_json(match)
                if fixed:
                    return fixed
    
    # Try to find JSON object in the text
    json_pattern = r'\{[\s\S]*\}'
    matches = re.findall(json_pattern, text)
    if matches:
        # Try the largest match first (most likely to be complete JSON)
        for match in sorted(matches, key=len, reverse=True):
            try:
                return json.loads(match)
            except json.JSONDecodeError:
                # Try to fix truncated JSON
                fixed = try_fix_truncated_json(match)
                if fixed:
                    return fixed
    
    # Last resort: try to fix the entire text as truncated JSON
    if text.startswith('{'):
        fixed = try_fix_truncated_json(text)
        if fixed:
            return fixed
    
    raise ValueError(f"Could not parse JSON from response: {text[:200]}...")


def try_fix_truncated_json(text: str) -> Optional[Dict[str, Any]]:
    """
    Attempt to fix truncated JSON by closing unclosed brackets and quotes.
    """
    if not text:
        return None
    
    text = text.strip()
    
    # Count brackets and quotes
    open_braces = text.count('{') - text.count('}')
    open_brackets = text.count('[') - text.count(']')
    
    # Check for unclosed strings (rough heuristic)
    in_string = False
    escaped = False
    for char in text:
        if escaped:
            escaped = False
            continue
        if char == '\\':
            escaped = True
            continue
        if char == '"':
            in_string = not in_string
    
    # Try to close the JSON
    fixed = text
    
    # Close unclosed string
    if in_string:
        fixed += '"'
    
    # Close unclosed arrays
    for _ in range(open_brackets):
        fixed += ']'
    
    # Close unclosed objects
    for _ in range(open_braces):
        fixed += '}'
    
    try:
        return json.loads(fixed)
    except json.JSONDecodeError:
        pass
    
    # Try adding a closing quote before brackets if it looks like a truncated value
    if open_braces > 0 or open_brackets > 0:
        # Try various fixes
        attempts = [
            fixed,
            text + '"}' * open_braces,
            text + '"]' * open_brackets + '}' * open_braces,
            text + '"]}' if open_brackets > 0 and open_braces > 0 else fixed,
        ]
        for attempt in attempts:
            try:
                return json.loads(attempt)
            except json.JSONDecodeError:
                continue
    
    return None


class AgentOrchestrator:
    """
    Orchestrates multiple AI agents for different tasks.
    Uses Groq API for free LLM access.
    """
    
    def __init__(self):
        """Initialize the orchestrator with LLM and tools"""
        self.llm = self._init_llm()
        self.tools = self._init_tools()
        self.agents = self._init_agents()
    
    def _init_llm(self):
        """Initialize the LLM (Groq - free tier)"""
        if settings.groq_api_key:
            return ChatGroq(
                api_key=settings.groq_api_key,
                model_name="llama-3.3-70b-versatile",  # Free, powerful model
                temperature=0.5,  # Lower temperature for more consistent JSON
                max_tokens=8192,  # Increased for longer responses
            )
        else:
            # Fallback to a mock LLM for testing without API key
            return MockLLM()
    
    def _init_tools(self) -> Dict[str, Any]:
        """Initialize available tools"""
        return {
            "search": TavilySearchTool(api_key=settings.tavily_api_key),
            "wikipedia": WikipediaTool(),
            "embeddings": EmbeddingsTool(),
        }
    
    def _init_agents(self) -> Dict[str, Any]:
        """Initialize agent configurations"""
        return {
            "research": ResearchAgent(self.llm, self.tools),
            "planning": PlanningAgent(self.llm, self.tools),
            "decision": DecisionAgent(self.llm, self.tools),
            "coding": CodingAgent(self.llm, self.tools),
        }
    
    async def run_agent(self, agent_type: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Run a specific agent with the given input"""
        if agent_type not in self.agents:
            raise ValueError(f"Unknown agent type: {agent_type}")
        
        agent = self.agents[agent_type]
        result = await agent.run(input_data)
        return result


class MockLLM:
    """Mock LLM for testing without API key"""
    
    async def ainvoke(self, prompt):
        return type('obj', (object,), {'content': json.dumps({
            "summary": "Mock response - please set GROQ_API_KEY for real responses",
            "key_points": ["Configure API key"],
            "sources": [],
            "confidence": 0.0,
            "follow_up_questions": ["How to get API key?"]
        })})()


class BaseAgent:
    """Base class for all agents"""
    
    def __init__(self, llm, tools: Dict[str, Any]):
        self.llm = llm
        self.tools = tools
    
    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError


class ResearchAgent(BaseAgent):
    """
    Research Agent for document analysis and information synthesis.
    Capabilities: PDF/HTML/CSV summarization, web search, Wikipedia.
    """
    
    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        query = input_data.get("query", "")
        options = input_data.get("options", {}) or {}
        
        # Gather information from tools
        search_response = {"answer": None, "results": []}
        wiki_results = []
        search_error = None
        wiki_error = None
        
        if options.get("include_web", True):
            try:
                # Use Tavily search - it returns answer + results
                search_response = await self.tools["search"].search(
                    query, 
                    max_results=8,
                    search_depth="advanced" if options.get("deep_search") else "basic",
                    include_answer=True
                )
                if search_response.get("error"):
                    search_error = search_response["error"]
            except Exception as e:
                search_error = str(e)
        
        if options.get("include_wikipedia", True):
            try:
                wiki_results = await self.tools["wikipedia"].search(query, max_results=5)
                # Filter out error results
                wiki_results = [r for r in wiki_results if r.get("title") != "Wikipedia Error"]
            except Exception as e:
                wiki_error = str(e)
        
        # Format context for LLM
        context = self._format_context(search_response, wiki_results)
        
        # Determine if we have good context
        search_results = search_response.get("results", [])
        has_good_context = len(search_results) > 0 or len(wiki_results) > 0
        
        # Generate research synthesis
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert research assistant. Provide helpful, detailed information.

Respond with ONLY a valid JSON object (no markdown, no code blocks, no extra text):
{{
    "summary": "A detailed 2-3 paragraph summary answering the query",
    "key_points": ["5-8 specific actionable points"],
    "sources": [{{"title": "source name", "url": null, "type": "knowledge", "snippet": "brief note"}}],
    "confidence": 0.85,
    "follow_up_questions": ["3 related questions"],
    "metadata": {{}}
}}

Use your knowledge to provide thorough answers. Output ONLY valid JSON."""),
            ("user", """Query: {query}

Search context:
{context}

Respond with a JSON object containing your research findings.""")
        ])
        
        chain = prompt | self.llm | StrOutputParser()
        
        try:
            raw_result = await chain.ainvoke({"query": query, "context": context})
            result = parse_json_response(raw_result)
            
            # Add metadata about search status
            if "metadata" not in result:
                result["metadata"] = {}
            if search_error:
                result["metadata"]["search_error"] = search_error
            if wiki_error:
                result["metadata"]["wiki_error"] = wiki_error
            result["metadata"]["sources_found"] = {
                "web": len(search_results),
                "wikipedia": len(wiki_results)
            }
            
            return result
        except Exception as e:
            # Return structured error response
            return {
                "summary": f"Research could not be completed: {str(e)}",
                "key_points": [],
                "sources": [],
                "confidence": 0.0,
                "follow_up_questions": [],
                "metadata": {"error": str(e)}
            }
    
    def _format_context(self, search_response: dict, wiki_results: list) -> str:
        """Format Tavily search and wiki results into context string"""
        context_parts = []
        
        # Include Tavily's AI-generated answer if available
        if search_response.get("answer"):
            context_parts.append("=== AI Search Summary ===")
            context_parts.append(search_response["answer"])
            context_parts.append("")
        
        # Include individual search results
        search_results = search_response.get("results", [])
        if search_results:
            context_parts.append("=== Web Search Results ===")
            for i, result in enumerate(search_results, 1):
                context_parts.append(f"{i}. {result.get('title', 'No title')}")
                context_parts.append(f"   URL: {result.get('url', 'N/A')}")
                context_parts.append(f"   {result.get('snippet', '')}\n")
        
        if wiki_results:
            context_parts.append("=== Wikipedia Results ===")
            for result in wiki_results:
                context_parts.append(f"- {result.get('title', 'No title')}")
                context_parts.append(f"  {result.get('summary', '')}\n")
        
        return "\n".join(context_parts) if context_parts else "No additional context available."


class PlanningAgent(BaseAgent):
    """
    Planning Agent for project planning and task management.
    Capabilities: Checklists, schedules, workflows, task breakdown.
    """
    
    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        query = input_data.get("query", "")
        options = input_data.get("options", {}) or {}
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a project planning agent that creates detailed project plans.
Create realistic, actionable plans with tasks, milestones, and timelines.

IMPORTANT: Respond with ONLY valid JSON, no markdown code blocks, no extra text.
The JSON must match this exact schema:
{{
    "project_name": "string",
    "description": "string",
    "tasks": [
        {{
            "id": "task-1",
            "title": "string",
            "description": "string",
            "priority": "low|medium|high|critical",
            "estimated_hours": number,
            "dependencies": ["task-ids"],
            "completed": false
        }}
    ],
    "milestones": [
        {{
            "id": "milestone-1",
            "title": "string",
            "target_date": "YYYY-MM-DD or null",
            "tasks": ["task-ids"]
        }}
    ],
    "timeline_summary": "string",
    "risks": ["list of risks"],
    "recommendations": ["list of recommendations"]
}}

Remember: Output ONLY the JSON object, nothing else."""),
            ("user", """Planning request: {query}

Deadline: {deadline}
Team size: {team_size}
Constraints: {constraints}

Create a comprehensive project plan as a JSON object.""")
        ])
        
        chain = prompt | self.llm | StrOutputParser()
        
        try:
            raw_result = await chain.ainvoke({
                "query": query,
                "deadline": options.get("deadline", "Not specified"),
                "team_size": options.get("team_size", 1),
                "constraints": ", ".join(options.get("constraints", [])) or "None specified"
            })
            result = parse_json_response(raw_result)
            return result
        except Exception as e:
            return {
                "project_name": "Error",
                "description": f"Planning could not be completed: {str(e)}",
                "tasks": [],
                "milestones": [],
                "timeline_summary": "N/A",
                "risks": [str(e)],
                "recommendations": ["Please try again with a clearer request"]
            }


class DecisionAgent(BaseAgent):
    """
    Decision Agent for comparisons and recommendations.
    Capabilities: Option analysis, pros/cons, scoring, risk assessment.
    """
    
    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        query = input_data.get("query", "")
        options = input_data.get("options", {}) or {}
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a decision analysis agent that helps make informed decisions.
Analyze options, weigh pros and cons, and provide clear recommendations.

IMPORTANT: Respond with ONLY valid JSON, no markdown code blocks, no extra text.
The JSON must match this exact schema:
{{
    "question": "string - the decision question",
    "options": [
        {{
            "id": "option-1",
            "name": "string",
            "description": "string",
            "pros": [{{"point": "string", "weight": 1.0-5.0}}],
            "cons": [{{"point": "string", "weight": 1.0-5.0}}],
            "score": 0-100,
            "cost": "string or null",
            "effort": "string or null"
        }}
    ],
    "recommendation": "string - recommended option",
    "recommendation_reason": "string",
    "confidence": 0.0-1.0,
    "risk_assessment": "string",
    "next_steps": ["list of next steps"]
}}

Remember: Output ONLY the JSON object, nothing else."""),
            ("user", """Decision question: {query}

Pre-defined options to consider: {predefined_options}
Decision criteria: {criteria}
Additional context: {context}

Provide a comprehensive decision analysis as a JSON object.""")
        ])
        
        chain = prompt | self.llm | StrOutputParser()
        
        try:
            raw_result = await chain.ainvoke({
                "query": query,
                "predefined_options": ", ".join(options.get("options", [])) or "Generate options",
                "criteria": ", ".join(options.get("criteria", [])) or "Not specified",
                "context": options.get("context", "None provided")
            })
            result = parse_json_response(raw_result)
            return result
        except Exception as e:
            return {
                "question": query,
                "options": [],
                "recommendation": "Unable to analyze",
                "recommendation_reason": str(e),
                "confidence": 0.0,
                "risk_assessment": "Analysis failed",
                "next_steps": ["Please try again"]
            }


class CodingAgent(BaseAgent):
    """
    Coding Agent for code generation and testing.
    Capabilities: Multi-language code gen, tests, documentation.
    """
    
    async def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        query = input_data.get("query", "")
        options = input_data.get("options", {}) or {}
        
        language = options.get("language", "python")
        include_tests = options.get("include_tests", True)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert coding agent that generates clean, production-ready code.
Generate well-documented, tested code following best practices.

IMPORTANT: Respond with ONLY valid JSON, no markdown code blocks, no extra text.
The JSON must match this exact schema:
{{
    "files": [
        {{
            "filename": "string",
            "language": "python|javascript|typescript|java|go|rust|sql|bash",
            "content": "string - the actual code (use \\n for newlines)",
            "description": "string"
        }}
    ],
    "tests": [
        {{
            "name": "string",
            "description": "string",
            "code": "string"
        }}
    ],
    "explanation": "string - what the code does",
    "dependencies": ["list of required packages"],
    "usage_example": "string - how to use the code",
    "execution_command": "string - command to run"
}}

Remember: Output ONLY the JSON object, nothing else."""),
            ("user", """Code request: {query}

Target language: {language}
Include tests: {include_tests}
Style preferences: {style_guide}

Generate the code as a JSON object.""")
        ])
        
        # Use StrOutputParser and manual JSON parsing for more robust handling
        chain = prompt | self.llm | StrOutputParser()
        
        try:
            raw_result = await chain.ainvoke({
                "query": query,
                "language": language,
                "include_tests": "Yes" if include_tests else "No",
                "style_guide": options.get("style_guide", "Standard best practices")
            })
            
            # Parse the JSON response with our robust parser
            result = parse_json_response(raw_result)
            return result
        except Exception as e:
            return {
                "files": [],
                "tests": [],
                "explanation": f"Code generation failed: {str(e)}",
                "dependencies": [],
                "usage_example": "N/A",
                "execution_command": None
            }
