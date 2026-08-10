import json
import os
from pathlib import Path

from agent.orchestrator import AgentGraph

def run_evals(offline_mode: bool = False):
    questions_path = Path(__file__).parent.parent / "kb_temp" / "kb" / "eval_questions.json"
    with open(questions_path) as f:
        eval_data = json.load(f)

    agent = AgentGraph(offline_mode=offline_mode)
    
    report_lines = ["# EVAL_REPORT.md\n"]
    report_lines.append(f"**Mode**: {'Offline' if offline_mode else 'Online'}\n")
    report_lines.append("## Single Turn Cases\n")

    for q in eval_data["single_turn"]:
        print(f"Running Q: {q['id']} - {q['family']}")
        report_lines.append(f"### Question: {q['question']}")
        report_lines.append(f"**Family**: {q['family']}")
        report_lines.append(f"**Expected**: {q['expected_behavior']}")
        
        answer = agent.run(q["id"], q["question"])
        
        report_lines.append(f"**Agent Answer**:\n{answer}\n")

    report_lines.append("\n## Multi Turn Session\n")
    
    for turn in eval_data["multi_turn_session"]:
        t = turn["turn"]
        q_text = turn["user"]
        print(f"Running Multi-turn Q: Turn {t}")
        
        report_lines.append(f"### Turn {t}: {q_text}")
        report_lines.append(f"**Expected**: {turn['expected_behavior']}")
        
        answer = agent.run(f"multi_turn_{t}", q_text)
        
        report_lines.append(f"**Agent Answer**:\n{answer}\n")

    # # Add custom cases
    # report_lines.append("\n## Custom Cases\n")
    # custom_cases = [
    #     {"id": "C1", "q": "What happens if we drop a panel during transport?", "expected": "Refusal (not in corpus)."},
    #     {"id": "C2", "q": "Is WP-108's left clearance acceptable?", "expected": "Yes, exactly 100mm is compliant."}
    # ]
    # for c in custom_cases:
    #     print(f"Running Custom Q: {c['id']}")
    #     report_lines.append(f"### Custom Q: {c['q']}")
    #     answer = agent.run(c["id"], c["q"])
    #     report_lines.append(f"**Expected**: {c['expected']}")
    #     report_lines.append(f"**Agent Answer**:\n{answer}\n")

    report_path = Path(__file__).parent.parent / "EVAL_REPORT.md"
    report_path.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"Evaluation complete. Report written to {report_path}")

if __name__ == "__main__":
    # If OPENAI_API_KEY is not set or OFFLINE_MODE=1, run offline.
    offline = os.environ.get("OFFLINE_MODE") == "1"
    run_evals(offline_mode=offline)
