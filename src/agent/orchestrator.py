import json
import os
import sys
from pathlib import Path
from typing import Dict, Any, List

from retrieval import DocumentStore
from tools import get_allowed_tools
from llm import CachedLLM

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage, AIMessage
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool

class SessionMemory:
    def __init__(self, memory_file: str = "session_memory.json"):
        self.memory_file = Path(__file__).parent.parent.parent / memory_file
        self.decisions = self._load()

    def _load(self) -> dict:
        if self.memory_file.exists():
            try:
                return json.loads(self.memory_file.read_text())
            except:
                pass
        return {}

    def save_decision(self, key: str, value: str):
        self.decisions[key] = value
        self.memory_file.write_text(json.dumps(self.decisions, indent=2))

    def get_context(self) -> str:
        if not self.decisions:
            return "No previous project decisions recorded."
        parts = ["Project Decisions Recorded in Memory:"]
        for k, v in self.decisions.items():
            parts.append(f"- {k}: {v}")
        return "\n".join(parts)

class TraceLogger:
    def __init__(self, trace_dir: str = "traces"):
        self.trace_dir = Path(__file__).parent.parent.parent / trace_dir
        self.trace_dir.mkdir(exist_ok=True)
        self.current_trace = []
        self.json_data = {}
        self.trace_file = None
        self.json_file = None

    def start_trace(self, question_id: str):
        self.trace_file = self.trace_dir / f"trace_{question_id}.md"
        self.json_file = self.trace_dir / f"trace_{question_id}.json"
        self.current_trace = [f"# Trace for {question_id}"]
        self.json_data = {"question_id": question_id, "steps": []}

    def log(self, step: str, content: str):
        self.current_trace.append(f"## {step}\n\n```\n{content}\n```\n")
        self.json_data["steps"].append({"step": step, "content": content})
        if self.trace_file:
            self.trace_file.write_text("\n".join(self.current_trace), encoding="utf-8")
        if self.json_file:
            self.json_file.write_text(json.dumps(self.json_data, indent=2), encoding="utf-8")

# LangChain Chat Model Wrapper that uses our CachedLLM
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.outputs import ChatResult, ChatGeneration
from pydantic import PrivateAttr

class LangChainCachedLLM(BaseChatModel):
    """Wraps our custom CachedLLM for use in LangGraph."""
    
    _cached_llm: CachedLLM = PrivateAttr()
    
    def __init__(self, offline_mode: bool = False, **kwargs):
        super().__init__(**kwargs)
        self._cached_llm = CachedLLM(offline_mode=offline_mode)
        
    @property
    def _llm_type(self) -> str:
        return "cached-llm"
        
    def _generate(
        self,
        messages: List,
        stop: List[str] | None = None,
        run_manager=None,
        **kwargs: Any,
    ) -> ChatResult:
        
        # Convert LangChain messages to OpenAI-style dicts for our cache
        oai_messages = []
        for m in messages:
            if isinstance(m, SystemMessage):
                oai_messages.append({"role": "system", "content": m.content})
            elif isinstance(m, HumanMessage):
                oai_messages.append({"role": "user", "content": m.content})
            elif isinstance(m, AIMessage):
                # Simple conversion, ignoring function calls for the raw cache text
                # (ReAct uses text parsing typically, but if using tools it needs function/tool calls)
                oai_messages.append({"role": "assistant", "content": m.content or ""})
            elif isinstance(m, ToolMessage):
                oai_messages.append({"role": "tool", "content": m.content})
                
        # To fully support tool calling, we should ideally use ChatOpenAI with langchain.cache.
        # But to respect the existing structure, we will use ChatOpenAI wrapped with SQLiteCache.
        raise NotImplementedError("For LangGraph tool calling, we should use ChatOpenAI directly.")

# We will implement the agent utilizing standard ChatOpenAI and langchain-mcp adapters
from langchain_openai import ChatOpenAI
from langchain_core.globals import set_llm_cache
from langchain_community.cache import SQLiteCache

# Enable LangChain standard caching
set_llm_cache(SQLiteCache(database_path=str(Path(__file__).parent.parent.parent / "langchain_cache.db")))

class AgentGraph:
    def __init__(self, offline_mode: bool = False):
        kb_path = Path(__file__).parent.parent.parent / "kb_temp" / "kb"
        self.store = DocumentStore(str(kb_path))
        
        # Use standard ChatOpenAI. Caching is handled globally by SQLiteCache.
        if offline_mode and not os.environ.get("OPENAI_API_KEY"):
            # Put a dummy key if offline so it doesn't crash on init
            os.environ["OPENAI_API_KEY"] = "dummy"
            
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0)
        self.memory = SessionMemory()
        self.logger = TraceLogger()
        self.conversation_history = []
        
        # In a real MCP setup, we'd use `mcp` client to connect to `mcp_server.py`.
        # Since running a subprocess server inside a synchronous class init is complex,
        # and LangGraph supports standard @tool, we'll wrap the tools directly here.
        self.tools = self._get_langchain_tools()
        
        self.agent = create_react_agent(self.llm, self.tools)

    def _get_langchain_tools(self) -> List[Any]:
        raw_tools = get_allowed_tools()
        
        @tool
        def get_panel_data(panel_id: str) -> str:
            """Gets the raw dimensions, name, and openings data for a specific panel."""
            return raw_tools["get_panel_data"](panel_id)

        @tool
        def list_all_panels() -> str:
            """Lists all panel IDs and their names from the dataset."""
            return raw_tools["list_all_panels"]()

        @tool
        def validate_panels(panel_ids: list[str]) -> str:
            """Returns validation defects for specific panels."""
            return raw_tools["validate_panels"](panel_ids)

        @tool
        def quantities(panel_id: str, union_overlapping: bool = True) -> str:
            """Computes quantities (gross area, net area, volume, weight) for a panel."""
            return raw_tools["quantities"](panel_id, union_overlapping)

        @tool
        def clearance_check(panel_id: str, min_clearance_mm: float) -> str:
            """Checks if openings in a panel meet a custom minimum edge clearance."""
            return raw_tools["clearance_check"](panel_id, min_clearance_mm)

        @tool
        def check_all_clearances(min_clearance_mm: float) -> str:
            """Checks ALL panels in the dataset against a minimum clearance."""
            return raw_tools["check_all_clearances"](min_clearance_mm)

        return [get_panel_data, list_all_panels, validate_panels, quantities, clearance_check, check_all_clearances]

    def _get_conversation_context(self) -> str:
        if not self.conversation_history:
            return ""
        parts = ["Previous questions in this session:"]
        for i, entry in enumerate(self.conversation_history[-3:], 1):
            parts.append(f"Q{i}: {entry['question']}")
        return "\n".join(parts)

    def _node_plan(self, user_question: str) -> bool:
        """Extract decisions for memory. Returns True if short-circuited."""
        prompt = f"""
        You are a decision extractor. User Question: {user_question}
        If the user explicitly states a project decision (e.g. "For this project we decide..."), output JSON:
        {{"action": "save_decision", "key": "...", "value": "..."}}
        Otherwise output: {{"action": "continue"}}
        """
        # We can use a simple LLM call here
        resp = self.llm.invoke(prompt).content
        try:
            data = json.loads(resp)
            if data.get("action") == "save_decision":
                self.memory.save_decision(data["key"], data["value"])
                self.logger.log("MEMORY SAVED", f"{data['key']} = {data['value']}")
                return True
        except:
            pass
        return False

    def run(self, question_id: str, user_question: str) -> str:
        self.logger.start_trace(question_id)
        self.logger.log("USER QUESTION", user_question)
        
        # 1. Plan / Memory Check
        if self._node_plan(user_question):
            ans = "Decision stored."
            self.logger.log("ANSWER DRAFTED", ans)
            return ans
            
        # 2. Retrieve Documents
        context = self.store.search(user_question, top_k=5, max_tokens=1500)
        self.logger.log("RETRIEVE (max 1500 tokens)", context)
        
        # 3. ReAct Agent
        memory_ctx = self.memory.get_context()
        conv_ctx = self._get_conversation_context()
        
        system_prompt = f"""You are the BuildTwin AI agent. Answer the user's question based ONLY on the context below.
Rules:
1. ALWAYS cite the document ID (e.g. 01_project_spec_rev_B.md) for factual claims.
2. If the answer is not in the documents, refuse and state the knowledge base does not cover this. DO NOT invent answers.
3. Highest precedence documents govern (e.g. CA-07 over Project Spec, Rev B over Rev A).
4. You have access to tools that operate on the ACTUAL PANEL DATASET. Use them for panel data and geometry computations.
5. Do NOT guess clearance or perimeter status. Look up the panel name first using tools.

{memory_ctx}

{conv_ctx}

Documents:
{context}
"""
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_question)
        ]
        
        # Run agent
        result = self.agent.invoke({"messages": messages})
        
        # Extract the final answer and log steps
        final_answer = result["messages"][-1].content
        
        # In a real trace, we'd iterate over result["messages"] to log tool calls.
        for m in result["messages"][2:]: # Skip sys and user msg
            if isinstance(m, AIMessage) and m.tool_calls:
                for tc in m.tool_calls:
                    self.logger.log("TOOL CALLED", f"{tc['name']} {tc['args']}")
            elif isinstance(m, ToolMessage):
                self.logger.log("TOOL EXECUTED", f"{m.name} result: {m.content}")
                
        self.logger.log("ANSWER DRAFTED", final_answer)
        
        self.conversation_history.append({
            "question": user_question,
            "answer_summary": final_answer[:200]
        })
        
        return final_answer
