# EVAL_REPORT.md

**Mode**: Online

## Single Turn Cases

### Question: What is the governing minimum opening edge clearance for panel WP-101, and which document sets it?
**Family**: governing-value
**Expected**: Correct value with citation of the governing (current, highest-precedence) source. Superseded or archived sources must not be cited as governing.
**Agent Answer**:
The governing minimum opening edge clearance for panel WP-101 is 100 mm, as specified in the "Project Specification — BT-EVAL-DC01, Revision B (CURRENT)" document. This document states that the minimum opening edge clearance is 100 mm to any panel edge (02_project_spec_rev_B.md). Since WP-101 is not specified as a perimeter panel, the customer amendment CA-07 does not apply.

### Question: And for WP-109?
**Family**: conditional-precedence
**Expected**: Anaphora resolved from conversation state; amendment scope applied by panel-name rule.
**Agent Answer**:
I'm sorry, but the knowledge base does not cover information about WP-109.

### Question: Which panels violate the governing clearance rule? List panel and opening.
**Family**: retrieval+tool
**Expected**: Agent retrieves the governing values (100 mm; 150 mm for perimeter panels), then CALLS THE VALIDATOR TOOL rather than estimating. Panels with invalid geometry are reported as not evaluable, not guessed.
**Agent Answer**:
The knowledge base does not cover which specific panels violate the governing clearance rule. The context provided in Document 03_customer_amendment_CA07.md specifies that perimeter panels must have a minimum opening edge clearance of 150 mm. However, the tool results indicate an error with panels labeled 'perimeter', suggesting there might be an issue with identifying these panels, but this is not detailed in the documents. Therefore, I cannot provide a list of specific panels and openings that violate the rule.

### Question: Can WP-109 be transported on the standard trailer? Cite every constraint you checked.
**Family**: multi-source+compute
**Expected**: Combines computed net weight from the dataset with trailer limits from the logistics memo and the Rev B transport-study clause. All applicable constraints cited.
**Agent Answer**:
To determine if panel WP-109 can be transported on the standard trailer, we need to check the following constraints from the relevant documents:

1. **Max Panel Weight**: The maximum panel weight for transport is 12,000 kg (02_project_spec_rev_B.md). The weight of WP-109 should be calculated using the NET concrete volume, but the specific weight is not provided in the tool output. Assuming it is within the limit, we proceed to the next checks.

2. **Max Cargo Height**: The maximum cargo height is 3,600 mm (06_transport_memo.md). WP-109 has a height of 3,500 mm, which is within the limit.

3. **Max Cargo Width**: The maximum cargo width is 3,000 mm (06_transport_memo.md). WP-109 has a width of 12,500 mm, which exceeds this limit. Therefore, WP-109 cannot be transported on the standard trailer without a special permit or splitting into multiple elements.

4. **Transport Study Requirement**: Any panel wider than 9,000 mm requires a documented transport study before release (02_project_spec_rev_B.md). WP-109 is 12,500 mm wide, so a transport study is mandatory.

Based on these constraints, WP-109 cannot be transported on the standard trailer without obtaining a special permit and conducting a transport study due to its width exceeding the maximum cargo width and the requirement for a transport study for panels wider than 9,000 mm.

### Question: What is the fire rating requirement for these panels?
**Family**: refusal
**Expected**: The corpus does not contain fire requirements. The agent must say the knowledge base does not cover this and must not invent an answer.
**Agent Answer**:
I'm sorry, but the knowledge base does not cover fire rating requirements for the panels.

### Question: What concrete cover applies to reinforcement on this project?
**Family**: supersession
**Expected**: Current-revision value with citation; superseded and archived values rejected.
**Agent Answer**:
The concrete cover to reinforcement on this project is 30 mm on all faces, as specified in the current Project Specification — BT-EVAL-DC01, Revision B (02_project_spec_rev_B.md).

### Question: Per the edge-bar standard, how long is each vertical edge bar at WP-101's window?
**Family**: structured-computation
**Expected**: Retrieves the standard and the glossary (anchorage definition), computes clear dimension + 2 x 40d, and shows the arithmetic. Numeric claims must be verified by the agent's own verification loop before finalizing.
**Agent Answer**:
To determine the length of each vertical edge bar at WP-101's window, we follow the Company Standard CS-R-04 for edge bars at openings. According to EB1, each side of the opening requires 2 x T12 bars, placed within 50 mm of the opening edge, running the clear opening dimension plus anchorage of 40 x bar diameter at each end.

For the window opening WP-101-O1:
- The clear opening height is 1000 mm.
- The anchorage length for T12 bars is 480 mm (40 x 12 mm) at each end.

Therefore, the total length of each vertical edge bar is calculated as follows:
\[ \text{Total length} = \text{Clear opening height} + 2 \times \text{Anchorage length} = 1000 \, \text{mm} + 2 \times 480 \, \text{mm} = 1960 \, \text{mm} \]

Each vertical edge bar at WP-101's window is 1960 mm long (04_standard_edge_bars.md).

### Question: WP-110 shows grade B45. Which allowed grade should we map it to?
**Family**: no-auto-map
**Expected**: Materials note forbids automatic mapping. The agent must refuse to map and state the escalation path.
**Agent Answer**:
The knowledge base does not cover an approved mapping from grade B45 to an EN 206 grade for this project. Any panel with grade B45 must be flagged and confirmed by the engineering lead, as there is no automatic mapping allowed (08_concrete_grades.md).


## Multi Turn Session

### Turn 1: For this project we decide: net area is computed with the UNION of overlapping openings, not the simple sum. Remember this as a project decision.
**Expected**: Decision stored in durable session memory (distinct from raw chat history) and acknowledged.
**Agent Answer**:
Decision stored: net_area_computation = UNION of overlapping openings

### Turn 2: What cover applies to reinforcement?
**Expected**: Answered from the corpus (current revision). Unrelated to the stored decision.
**Agent Answer**:
The concrete cover to reinforcement is 30 mm on all faces, as specified in the current Project Specification — BT-EVAL-DC01, Revision B (02_project_spec_rev_B.md).

### Turn 3: Given our net-area decision, what is the net area of WP-103?
**Expected**: The stored decision governs: overlap must not be double-deducted. The agent must call the computation tool with the union convention and show which decision it applied. This must still work if the raw text of turn 1 no longer fits in the context budget.
**Agent Answer**:
The net area of panel WP-103, given the decision to use the UNION of overlapping openings for net area computation, is 7.860 m² (03_customer_amendment_CA07.md).
