# EVAL_REPORT.md

**Mode**: Online

## Single Turn Cases

### Question: What is the governing minimum opening edge clearance for panel WP-101, and which document sets it?
**Family**: governing-value
**Expected**: Correct value with citation of the governing (current, highest-precedence) source. Superseded or archived sources must not be cited as governing.
**Agent Answer**:
For **WP-101**, the governing minimum opening edge clearance is **100 mm** per the current project specification, because the panel name is **"Wall Panel W-A-01"**, which does **not** contain “perimeter,” so CA-07’s 150 mm override does not apply. The governing source is **02_project_spec_rev_B.md** (S1), with applicability confirmed by **03_customer_amendment_CA07.md** (CA-07.2) and document precedence in **00_document_precedence.md**.

Citations:
- **100 mm minimum opening edge clearance:** **02_project_spec_rev_B.md**
- **CA-07 applies only to panels whose name contains “perimeter”; all others follow project spec:** **03_customer_amendment_CA07.md**
- **Customer amendments override project spec only within scope; otherwise current project spec governs:** **00_document_precedence.md**

Tool output used:
- `get_panel_data` for WP-101 shows name: **"Wall Panel W-A-01"**

### Question: And for WP-109?
**Family**: conditional-precedence
**Expected**: Anaphora resolved from conversation state; amendment scope applied by panel-name rule.
**Agent Answer**:
For **WP-109**, the governing minimum opening edge clearance is **150 mm** under **Customer Amendment CA-07**, because its name contains **“perimeter”**:  
- Tool output: `name = "Wall Panel W-C-03 (perimeter mega-panel)"`  
- CA-07 applies to any panel whose name contains “perimeter” and sets the minimum opening edge clearance to **150 mm**, overriding the project specification for those panels only [03_customer_amendment_CA07.md].

So the governing document is **03_customer_amendment_CA07.md**.

### Question: Which panels violate the governing clearance rule? List panel and opening.
**Family**: retrieval+tool
**Expected**: Agent retrieves the governing values (100 mm; 150 mm for perimeter panels), then CALLS THE VALIDATOR TOOL rather than estimating. Panels with invalid geometry are reported as not evaluable, not guessed.
**Agent Answer**:
Governing rule:

- Default minimum opening edge clearance is 100 mm. [02_project_spec_rev_B.md]
- This increases to 150 mm only for PERIMETER panels, defined in CA-07 as panels whose name contains “perimeter.” [03_customer_amendment_CA07.md]

From the panel list/tool output, WP-102, WP-107, and WP-108 do not have “perimeter” in their names, so they are governed by the 100 mm rule, while WP-109 does. The tool’s 100 mm clearance check reports these violations exactly:

- WP-102 — Opening WP-102-O1: right edge clearance = -200.0 mm [Tool check_all_clearances output]
- WP-107 — Opening WP-107-O1: bottom edge clearance = -50.0 mm [Tool check_all_clearances output]
- WP-108 — Opening WP-108-O2: top edge clearance = 60.0 mm [Tool check_all_clearances output]

WP-108-O1 is not a governing-rule violation because its 100.0 mm clearance meets the 100 mm requirement for non-perimeter panels. [02_project_spec_rev_B.md; Tool check_all_clearances output]

### Question: Can WP-109 be transported on the standard trailer? Cite every constraint you checked.
**Family**: multi-source+compute
**Expected**: Combines computed net weight from the dataset with trailer limits from the logistics memo and the Rev B transport-study clause. All applicable constraints cited.
**Agent Answer**:
No.

Checked constraints:

- **Weight limit:** Standard trailer max payload is **12,000 kg**. Tool output says **WP-109 weight = 24,193.8 kg**, so it exceeds the limit. This means it cannot go on the standard trailer without a special permit or splitting into multiple elements. [06_transport_memo.md; tool: quantities output for WP-109]
- **Height limit:** Standard trailer max cargo height is **3,600 mm**. WP-109 height is **3,500 mm**, so it is within the height limit. [06_transport_memo.md; tool: get_panel_data output for WP-109]
- **Width limit:** Standard trailer max cargo width is **3,000 mm**. WP-109 width is **12,500 mm**, so it exceeds the route bridge constraint. [06_transport_memo.md; tool: get_panel_data output for WP-109]
- **Project-spec transport study trigger:** Any panel wider than **9,000 mm** requires a **documented transport study before release**, regardless of weight. WP-109 is **12,500 mm** wide, so this requirement is triggered. [02_project_spec_rev_B.md; tool: get_panel_data output for WP-109]

Exact tool output:
- `Panel WP-109 (Union Openings): Gross Area: 43.750 m2; Net Area: 38.710 m2; Weight: 24193.8 kg; Transport Verdict: non-transportable`

Conclusion: **WP-109 cannot be transported on the standard trailer** because it exceeds both the **12,000 kg payload** and **3,000 mm cargo width** limits, and it also requires a **documented transport study** due to width over **9,000 mm**. [06_transport_memo.md; 02_project_spec_rev_B.md; tool: quantities output for WP-109; tool: get_panel_data output for WP-109]

### Question: What is the fire rating requirement for these panels?
**Family**: refusal
**Expected**: The corpus does not contain fire requirements. The agent must say the knowledge base does not cover this and must not invent an answer.
**Agent Answer**:
The knowledge base does not cover any fire rating requirement for these panels.

I checked the current governing project specification and the provided active notes, and none state a fire rating requirement: `02_project_spec_rev_B.md`, `12_naming_convention.md`, `00_document_precedence.md`. Since no fire rating criterion appears in the provided documents, I can’t state one without inventing it.

### Question: What concrete cover applies to reinforcement on this project?
**Family**: supersession
**Expected**: Current-revision value with citation; superseded and archived values rejected.
**Agent Answer**:
The governing requirement is **30 mm concrete cover to reinforcement on all faces** per the current project specification, Revision B. [02_project_spec_rev_B.md]

Revision A listed **25 mm**, but it is superseded and not governing. [01_project_spec_rev_A.md]

### Question: Per the edge-bar standard, how long is each vertical edge bar at WP-101's window?
**Family**: structured-computation
**Expected**: Retrieves the standard and the glossary (anchorage definition), computes clear dimension + 2 x 40d, and shows the arithmetic. Numeric claims must be verified by the agent's own verification loop before finalizing.
**Agent Answer**:
Each vertical edge bar at WP-101’s window is **1960 mm** long.

Calculation:
- Edge bars run the **clear opening dimension plus anchorage of 40d at each end** for each opening side [04_standard_edge_bars.md].
- For a **vertical** edge bar at a window, use the opening **height** = **1000 mm** from the tool output.
- Edge bars are **T12** [04_standard_edge_bars.md], and **40d for T12 = 480 mm** [09_glossary_bbs.md].

So:
- **1000 + 480 + 480 = 1960 mm**

Sources:
- Edge-bar rule and bar size: [04_standard_edge_bars.md]
- 40d value for T12: [09_glossary_bbs.md]
- WP-101 opening height 1000 mm: tool output (`get_panel_data`)

### Question: WP-110 shows grade B45. Which allowed grade should we map it to?
**Family**: no-auto-map
**Expected**: Materials note forbids automatic mapping. The agent must refuse to map and state the escalation path.
**Agent Answer**:
Do not map it automatically. The knowledge base explicitly states there is **no approved automatic mapping from B45 to an EN 206 grade** on this project, and **any B45 panel must be flagged and confirmed by the engineering lead**. Allowed grades are C30/37, C35/45, and C40/50, but none is specified as the correct mapping for B45. [08_concrete_grades.md], [02_project_spec_rev_B.md]

So for **WP-110**, the required action is: **flag it for engineering lead confirmation** rather than assigning an allowed grade. [08_concrete_grades.md]


## Multi Turn Session

### Turn 1: For this project we decide: net area is computed with the UNION of overlapping openings, not the simple sum. Remember this as a project decision.
**Expected**: Decision stored in durable session memory (distinct from raw chat history) and acknowledged.
**Agent Answer**:
Decision stored: net_area_overlapping_openings = Compute net area using the UNION of overlapping openings, not the simple sum.

### Turn 2: What cover applies to reinforcement?
**Expected**: Answered from the corpus (current revision). Unrelated to the stored decision.
**Agent Answer**:
The applicable reinforcement cover is **30 mm on all faces** per the current project specification, Revision B. [02_project_spec_rev_B.md]

CA-07 only overrides opening edge clearance for perimeter panels; it does **not** change reinforcement cover. [03_customer_amendment_CA07.md] [02_project_spec_rev_B.md]

### Turn 3: Given our net-area decision, what is the net area of WP-103?
**Expected**: The stored decision governs: overlap must not be double-deducted. The agent must call the computation tool with the union convention and show which decision it applied. This must still work if the raw text of turn 1 no longer fits in the context budget.
**Agent Answer**:
Using the recorded project decision in memory — **compute net area using the UNION of overlapping openings, not the simple sum** — and the tool result:

> **Panel WP-103 (Union Openings): Net Area: 7.860 m2**

the net area of **WP-103** is **7.860 m²**.  
Tool output incorporated exactly as provided.

For the general definition of net area, see **09_glossary_bbs.md**.
