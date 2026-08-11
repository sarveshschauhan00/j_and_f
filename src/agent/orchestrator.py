import json
import re
from pathlib import Path
from typing import Dict, Any, List

from retrieval import DocumentStore
from tools import get_allowed_tools
from llm import CachedLLM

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


class AgentGraph:
    def __init__(self, offline_mode: bool = False):
        kb_path = Path(__file__).parent.parent.parent / "kb_temp" / "kb"
        self.store = DocumentStore(str(kb_path))
        self.tools = get_allowed_tools()
        self.llm = CachedLLM(offline_mode=offline_mode)
        self.memory = SessionMemory()
        self.logger = TraceLogger()
        
        self.state = {}

    def run(self, question_id: str, user_question: str) -> str:
        self.logger.start_trace(question_id)
        self.logger.log("USER QUESTION", user_question)
        
        self.state = {
            "question": user_question,
            "retrieved_context": "",
            "tool_results": [],
            "draft_answer": "",
            "verify_errors": [],
            "verify_loops": 0
        }

        # Node: Plan (and implicit memory check)
        self._node_plan()
        
        # We loop until verification passes or max loops hit
        while self.state["verify_loops"] < 3:
            # Node: Retrieve
            self._node_retrieve()
            
            # Node: Act
            self._node_act()
            
            # Node: Answer
            self._node_answer()
            
            # Node: Verify
            passed = self._node_verify()
            if passed:
                break
            
            self.state["verify_loops"] += 1
            self.logger.log("VERIFY FAILED", f"Loop {self.state['verify_loops']} errors:\n" + "\n".join(self.state["verify_errors"]))

        if self.state["verify_loops"] >= 3:
            self.logger.log("WARN", "Max verification loops reached. Outputting draft answer anyway.")
            
        return self.state["draft_answer"]

    def _node_plan(self):
        """Extract decisions for memory and decide if we need tools/docs."""
        prompt = f"""
You are planning the execution of a request for a precast concrete pipeline.
User Question: {self.state['question']}

If the user explicitly states a project decision (e.g. "For this project we decide..."), output a JSON like:
{{"action": "save_decision", "key": "...", "value": "..."}}

Otherwise, output exactly:
{{"action": "continue"}}
"""
        response = self.llm.generate([{"role": "user", "content": prompt}])
        try:
            data = json.loads(response)
            if data.get("action") == "save_decision":
                self.memory.save_decision(data["key"], data["value"])
                self.logger.log("MEMORY SAVED", f"{data['key']} = {data['value']}")
                # Short-circuit response
                self.state["draft_answer"] = f"Decision stored: {data['key']} = {data['value']}"
        except:
            pass

    def _node_retrieve(self):
        """Retrieve context if not already done, appending verification errors if retrying."""
        if self.state.get("draft_answer") and "Decision stored:" in self.state["draft_answer"]:
            return

        query = self.state["question"]
        if self.state["verify_errors"]:
            query += " " + " ".join(self.state["verify_errors"])
        
        context = self.store.search(query, top_k=5, max_tokens=1500)
        self.state["retrieved_context"] = context
        self.logger.log("RETRIEVE (max 1500 tokens)", context)

    def _node_act(self):
        """Decide which tools to call, if any, and call them."""
        if self.state.get("draft_answer") and "Decision stored:" in self.state["draft_answer"]:
            return

        memory_ctx = self.memory.get_context()
        
        prompt = f"""
Given the question and documents, do you need to run tools?
Available Tools:
1. get_panel_data(panel_id: str)
2. validate_panels(panel_ids: list of str)
3. quantities(panel_id: str, union_overlapping: bool)
4. clearance_check(panel_id: str, min_clearance_mm: float)

{memory_ctx}

Question: {self.state['question']}
Documents:
{self.state['retrieved_context']}

If you need a tool, output valid JSON:
{{"tool": "tool_name", "args": {{"arg1": "val1"}}}}

If no tool needed, output:
{{"tool": "none"}}
"""
        response = self.llm.generate([{"role": "user", "content": prompt}])
        self.logger.log("ACT PLAN", response)
        
        try:
            calls = re.findall(r'\{.*\}', response, re.DOTALL)
            if calls:
                data = json.loads(calls[0])
                if data.get("tool") in self.tools:
                    tool_func = self.tools[data["tool"]]
                    result = tool_func(**data["args"])
                    self.state["tool_results"].append(f"Tool {data['tool']} returned:\n{result}")
                    self.logger.log(f"TOOL EXECUTED: {data['tool']}", result)
        except Exception as e:
            self.logger.log("TOOL ERROR", str(e))

    def _node_answer(self):
        """Draft the final answer with citations."""
        if self.state.get("draft_answer") and "Decision stored:" in self.state["draft_answer"]:
            return

        memory_ctx = self.memory.get_context()
        tool_ctx = "\n\n".join(self.state["tool_results"])
        
        prompt = f"""
You are the BuildTwin AI agent. Answer the user's question based ONLY on the context below.
Rules:
1. ALWAYS cite the document ID (e.g. 01_project_spec_rev_B.md) for factual claims.
2. If the answer is not in the documents, refuse and state the knowledge base does not cover this. DO NOT invent answers.
3. Highest precedence documents govern (e.g. CA-07 over Project Spec, Rev B over Rev A).
4. If a tool was used, incorporate its exact output.

{memory_ctx}

Documents:
{self.state['retrieved_context']}

Tool Results:
{tool_ctx}

Question: {self.state['question']}
"""
        # Inject verification errors into prompt so the model corrects itself
        if self.state["verify_errors"]:
            prompt += "\n\nPREVIOUS VERIFICATION FAILED. Correct these errors:\n" + "\n".join(self.state["verify_errors"])

        response = self.llm.generate([{"role": "system", "content": prompt}])
        self.state["draft_answer"] = response
        self.logger.log("ANSWER DRAFTED", response)

    def _node_verify(self) -> bool:
        """Loop Engineering: Re-checks claims."""
        if self.state.get("draft_answer") and "Decision stored:" in self.state["draft_answer"]:
            return True

        prompt = f"""
Verify the following draft answer against the user question and context.
Ensure:
1. Every numeric claim is grounded in the context or tool results.
2. Proper citations are included (document names).
3. Rev A or superseded docs are NOT cited as the governing source if Rev B exists.
4. Refusals are handled gracefully if info is missing.

Question: {self.state['question']}
Draft Answer: {self.state['draft_answer']}
Context: {self.state['retrieved_context']}
Tool Results: {self.state['tool_results']}

If the answer is completely correct and compliant, output exactly:
PASS

If there are errors (e.g. cited superseded doc, invented numbers), output exactly:
FAIL
Reason: [explain the error here]
"""
        response = self.llm.generate([{"role": "user", "content": prompt}])
        self.logger.log("VERIFY", response)
        
        if "PASS" in response:
            return True
        else:
            self.state["verify_errors"] = [response.replace("FAIL", "").strip()]
            return False
