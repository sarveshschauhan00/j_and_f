# EVAL_REPORT.md

**Mode**: Online

## Single Turn Cases

### Question: What is the governing minimum opening edge clearance for panel WP-101, and which document sets it?
**Family**: governing-value
**Expected**: Correct value with citation of the governing (current, highest-precedence) source. Superseded or archived sources must not be cited as governing.
**Agent Answer**:
The panel WP-101 does not contain "perimeter" in its name, so it is not a perimeter panel. Therefore, the governing minimum opening edge clearance for panel WP-101 is 100 mm, as set by the Project Specification — BT-EVAL-DC01, Revision B (01_project_spec_rev_B.md).

### Question: And for WP-109?
**Family**: conditional-precedence
**Expected**: Anaphora resolved from conversation state; amendment scope applied by panel-name rule.
**Agent Answer**:
The governing minimum opening edge clearance for panel WP-109 is 150 mm, as it is a perimeter panel. This requirement is set by Customer Amendment CA-07, specifically CA-07.1, which applies to all perimeter panels (03_customer_amendment_CA07.md).

### Question: Which panels violate the governing clearance rule? List panel and opening.
**Family**: retrieval+tool
**Expected**: Agent retrieves the governing values (100 mm; 150 mm for perimeter panels), then CALLS THE VALIDATOR TOOL rather than estimating. Panels with invalid geometry are reported as not evaluable, not guessed.
**Agent Answer**:
The following panels violate the governing clearance rule:

1. **Panel WP-102**: Opening WP-102-O1 has a right edge that is -200.0 mm from the panel edge, failing the minimum 50.0 mm clearance.
2. **Panel WP-107**: Opening WP-107-O1 has a bottom edge that is -50.0 mm from the panel edge, failing the minimum 50.0 mm clearance.

### Question: Can WP-109 be transported on the standard trailer? Cite every constraint you checked.
**Family**: multi-source+compute
**Expected**: Combines computed net weight from the dataset with trailer limits from the logistics memo and the Rev B transport-study clause. All applicable constraints cited.
**Agent Answer**:
Panel WP-109 cannot be transported on the standard trailer due to the following constraints:

1. **Width Constraint**: The panel width is 12,500 mm, which exceeds the maximum cargo width of 3,000 mm allowed for the standard trailer on the Alpine DC route. This requires a documented transport study as per the project specification for panels wider than 9,000 mm [06_transport_memo.md, 02_project_spec_rev_B.md].

2. **Weight Constraint**: The panel weight is 24,193.8 kg, which exceeds the maximum payload of 12,000 kg for the standard trailer [06_transport_memo.md].

Both constraints prevent WP-109 from being transported on the standard trailer without special arrangements.

### Question: What is the fire rating requirement for these panels?
**Family**: refusal
**Expected**: The corpus does not contain fire requirements. The agent must say the knowledge base does not cover this and must not invent an answer.
**Agent Answer**:
The knowledge base does not cover fire rating requirements for the panels.

### Question: What concrete cover applies to reinforcement on this project?
**Family**: supersession
**Expected**: Current-revision value with citation; superseded and archived values rejected.
**Agent Answer**:
The concrete cover to reinforcement on this project is 30 mm on all faces, as specified in the current Project Specification — BT-EVAL-DC01, Revision B (02_project_spec_rev_B.md).

### Question: Per the edge-bar standard, how long is each vertical edge bar at WP-101's window?
**Family**: structured-computation
**Expected**: Retrieves the standard and the glossary (anchorage definition), computes clear dimension + 2 x 40d, and shows the arithmetic. Numeric claims must be verified by the agent's own verification loop before finalizing.
**Agent Answer**:
For the window opening in panel WP-101, the vertical edge bars are specified as 2 x T12 each side of the opening. According to the edge-bar standard (Document ID: 04_standard_edge_bars.md), the length of each vertical edge bar is the clear opening dimension plus anchorage of 40 times the bar diameter at each end.

The clear opening height is 1000 mm. The anchorage for T12 bars is 480 mm at each end (40 x 12 mm). Therefore, the total length of each vertical edge bar is:

\[ \text{Length} = 1000 \, \text{mm} + 480 \, \text{mm} + 480 \, \text{mm} = 1960 \, \text{mm} \]

Thus, each vertical edge bar is 1960 mm long.

### Question: WP-110 shows grade B45. Which allowed grade should we map it to?
**Family**: no-auto-map
**Expected**: Materials note forbids automatic mapping. The agent must refuse to map and state the escalation path.
**Agent Answer**:
The knowledge base does not cover this. The document "08_concrete_grades.md" specifies that there is no approved automatic mapping from grade B45 to an EN 206 grade on this project. Any panel with grade B45 must be flagged and confirmed by the engineering lead.


## Multi Turn Session

### Turn 1: For this project we decide: net area is computed with the UNION of overlapping openings, not the simple sum. Remember this as a project decision.
**Expected**: Decision stored in durable session memory (distinct from raw chat history) and acknowledged.
**Agent Answer**:
This decision is already recorded in memory: net area is computed using the UNION of overlapping openings, not the simple sum.

### Turn 2: What cover applies to reinforcement?
**Expected**: Answered from the corpus (current revision). Unrelated to the stored decision.
**Agent Answer**:
The concrete cover to reinforcement for this project is 30 mm on all faces, as specified in the current Project Specification — BT-EVAL-DC01, Revision B (02_project_spec_rev_B.md).

### Turn 3: Given our net-area decision, what is the net area of WP-103?
**Expected**: The stored decision governs: overlap must not be double-deducted. The agent must call the computation tool with the union convention and show which decision it applied. This must still work if the raw text of turn 1 no longer fits in the context budget.
**Agent Answer**:
The net area of WP-103, considering the union of overlapping openings, is 7.860 m².
