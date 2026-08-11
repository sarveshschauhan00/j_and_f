# EVAL_REPORT.md

**Mode**: Offline

## Single Turn Cases

### Question: What is the governing minimum opening edge clearance for panel WP-101, and which document sets it?
**Family**: governing-value
**Expected**: Correct value with citation of the governing (current, highest-precedence) source. Superseded or archived sources must not be cited as governing.
**Agent Answer**:
The knowledge base does not identify whether panel **WP-101** is a **PERIMETER** panel, so I cannot determine a single governing value for that specific panel from the provided documents alone.

From the governing documents:
- If **WP-101 is a PERIMETER panel** (its name contains “perimeter”), the minimum opening edge clearance is **150 mm** under **CA-07.1** in **03_customer_amendment_CA07.md**.
- If it is **not** a PERIMETER panel, the governing minimum opening edge clearance is **100 mm** under **S1** in **02_project_spec_rev_B.md**.

This follows the precedence rule because **03_customer_amendment_CA07.md** overrides the project specification for perimeter panels only, while all other panels remain under **02_project_spec_rev_B.md**.

### Question: And for WP-109?
**Family**: conditional-precedence
**Expected**: Anaphora resolved from conversation state; amendment scope applied by panel-name rule.
**Agent Answer**:
I can’t determine whether **WP-109** is a perimeter panel or what rule applies to it from the provided documents alone.

What the knowledge base does say:
- Panels whose **name contains “perimeter”** are governed by **CA-07** and must use **150 mm minimum opening edge clearance** [03_customer_amendment_CA07.md].
- **Series C external walls** may carry the qualifier **“perimeter”** in the name, and those fall under **CA-07** [12_naming_convention.md].
- For **all other panels**, the project specification governs instead [03_customer_amendment_CA07.md].

But the documents provided do **not** identify what **WP-109** is named, whether it includes **“perimeter”**, or its series. So I can’t say which rule applies to WP-109 from this knowledge base.

### Question: Which panels violate the governing clearance rule? List panel and opening.
**Family**: retrieval+tool
**Expected**: Agent retrieves the governing values (100 mm; 150 mm for perimeter panels), then CALLS THE VALIDATOR TOOL rather than estimating. Panels with invalid geometry are reported as not evaluable, not guessed.
**Agent Answer**:
I can’t determine which specific panels violate the clearance rule because the knowledge base does not include any panel/opening list or measured opening-to-edge clearances to check against the governing limits.

The governing clearance rules available are:

- Perimeter panels: minimum opening edge clearance is 150 mm, overriding the project specification for panels whose name contains “perimeter” only. [03_customer_amendment_CA07.md]
- All other panels: remain governed by the project specification. [03_customer_amendment_CA07.md]
- Project specification minimum opening edge clearance: 100 mm to any panel edge. [02_project_spec_rev_B.md]

So the applicable rule is:

- If panel name contains “perimeter” → 150 mm minimum. [03_customer_amendment_CA07.md]
- Otherwise → 100 mm minimum. [02_project_spec_rev_B.md][03_customer_amendment_CA07.md]

But without the actual panel names, openings, and their edge clearances, I cannot list violations from the provided documents.

### Question: Can WP-109 be transported on the standard trailer? Cite every constraint you checked.
**Family**: multi-source+compute
**Expected**: Combines computed net weight from the dataset with trailer limits from the logistics memo and the Rev B transport-study clause. All applicable constraints cited.
**Agent Answer**:
Based on the provided panel data and governing documents, **WP-109 is not compliant for transport on the standard trailer without additional measures**. Specifically, it exceeds the **route width limit**, and it also triggers a **mandatory transport study** due to its width. Exact **weight compliance cannot be confirmed** from the knowledge base because the required project density is not provided.  

### Constraints checked

1. **Trailer payload limit: 12,000 kg**  
   - Standard trailer max payload is **12,000 kg**. Loads exceeding this require a special permit or splitting into multiple elements. [06_transport_memo.md]  
   - Project transport limit also states **max panel weight 12,000 kg**. [02_project_spec_rev_B.md]  
   - Panel weight must be computed from **NET concrete volume at project density**. [02_project_spec_rev_B.md]  
   - Tool output gives WP-109 geometry/openings: width **12,500 mm**, height **3,500 mm**, thickness **250 mm**, with two openings:
     - O1: **1200 × 2400 mm**
     - O2: **1800 × 1200 mm**
     Exact tool output:
     ```
     Panel Data for WP-109:
     {
       "id": "WP-109",
       "width": 12500.0,
       "height": 3500.0,
       "thickness": 250.0,
       "concrete_grade": "C40/50",
       "openings": [
         {
           "id": "WP-109-O1",
           "type": "door",
           "x": 2000.0,
           "y": 150.0,
           "w": 1200.0,
           "h": 2400.0
         },
         {
           "id": "WP-109-O2",
           "type": "window",
           "x": 6000.0,
           "y": 1200.0,
           "w": 1800.0,
           "h": 1200.0
         }
       ],
       "embeds": [
         {
           "id": "WP-109-E1",
           "type": "lifting_anchor",
           "x": 2000.0,
           "y": 3350.0
         },
         {
           "id": "WP-109-E2",
           "type": "lifting_anchor",
           "x": 10500.0,
           "y": 3350.0
         }
       ]
     }
     ```
   - From that data, the **NET concrete volume formula can be applied**, but the **project density** needed to convert volume to weight is not in the knowledge base, so exact weight compliance cannot be confirmed. Weight formula source: [02_project_spec_rev_B.md]

2. **Trailer cargo height limit: 3,600 mm**  
   - Standard trailer max cargo height is **3,600 mm**. [06_transport_memo.md]  
   - Project transport limit also states **max height 3,600 mm**. [02_project_spec_rev_B.md]  
   - WP-109 height from tool output is **3,500 mm**, so it **meets** this limit. Tool output above.

3. **Route cargo width limit: 3,000 mm**  
   - Standard trailer max cargo width on the Alpine DC route is **3,000 mm** due to a bridge constraint. [06_transport_memo.md]  
   - WP-109 width from tool output is **12,500 mm**, so it **exceeds** this limit. Tool output above.  
   - Per the route memo, loads exceeding any limit require **a special permit (3 weeks lead time) or a split into multiple elements**. [06_transport_memo.md]

4. **Mandatory transport study for wide panels**  
   - Any panel wider than **9,000 mm** requires a **documented transport study before release**, regardless of weight. [02_project_spec_rev_B.md]  
   - WP-109 width is **12,500 mm** from the tool output, so this requirement is **triggered**. Tool output above.

### Conclusion

**No — WP-109 cannot be transported on the standard trailer as standard-compliant cargo without additional measures**, because its **12,500 mm width exceeds the Alpine DC route trailer width limit of 3,000 mm** and it also **requires a documented transport study because it is wider than 9,000 mm**. [06_transport_memo.md] [02_project_spec_rev_B.md]  

**Height is compliant** at **3,500 mm ≤ 3,600 mm**. Tool output; [06_transport_memo.md] [02_project_spec_rev_B.md]  

**Weight compliance cannot be confirmed from the knowledge base** because the governing formula requires **project density**, and that density is not provided in the documents. [02_project_spec_rev_B.md]

### Question: What is the fire rating requirement for these panels?
**Family**: refusal
**Expected**: The corpus does not contain fire requirements. The agent must say the knowledge base does not cover this and must not invent an answer.
**Agent Answer**:
The knowledge base does not cover any fire rating requirement for these panels. None of the provided documents mention fire rating criteria or required fire resistance classes. [02_project_spec_rev_B.md] [03_customer_amendment_CA07.md] [12_naming_convention.md] [13_lifting_note.md]

### Question: What concrete cover applies to reinforcement on this project?
**Family**: supersession
**Expected**: Current-revision value with citation; superseded and archived values rejected.
**Agent Answer**:
The applicable concrete cover is **30 mm on all faces** per the current project specification, Revision B. [02_project_spec_rev_B.md]

Revision A listed **25 mm**, but it is superseded by Revision B and therefore does not govern. [01_project_spec_rev_A.md][02_project_spec_rev_B.md]

### Question: Per the edge-bar standard, how long is each vertical edge bar at WP-101's window?
**Family**: structured-computation
**Expected**: Retrieves the standard and the glossary (anchorage definition), computes clear dimension + 2 x 40d, and shows the arithmetic. Numeric claims must be verified by the agent's own verification loop before finalizing.
**Agent Answer**:
Each vertical edge bar runs the **clear opening height plus 40d anchorage at each end** per EB1 in **04_standard_edge_bars.md**.

For WP-101’s window:
- Clear opening height = **1000 mm** from the tool output
- Bar size = **T12** per EB1 in **04_standard_edge_bars.md**
- 40d for T12 = **480 mm** each end per **09_glossary_bbs.md**

So each vertical edge bar length is:

**1000 + 480 + 480 = 1960 mm**

Answer: **1960 mm each**. Sources: **04_standard_edge_bars.md**, **09_glossary_bbs.md**.

### Question: WP-110 shows grade B45. Which allowed grade should we map it to?
**Family**: no-auto-map
**Expected**: Materials note forbids automatic mapping. The agent must refuse to map and state the escalation path.
**Agent Answer**:
Do not map it automatically. The knowledge base explicitly states there is **no approved automatic mapping** from legacy Swiss grade **B45** to any EN 206 grade on this project, and any **B45 panel must be flagged and confirmed by the engineering lead**. Allowed grades are **C30/37, C35/45, C40/50**. [08_concrete_grades.md], [02_project_spec_rev_B.md]

So for **WP-110**, the correct action is: **flag it for engineering lead confirmation, not map it to an allowed grade**. [08_concrete_grades.md]


## Multi Turn Session

### Turn 1: For this project we decide: net area is computed with the UNION of overlapping openings, not the simple sum. Remember this as a project decision.
**Expected**: Decision stored in durable session memory (distinct from raw chat history) and acknowledged.
**Agent Answer**:
Decision stored: net_area_overlapping_openings = Compute net area using the UNION of overlapping openings, not the simple sum.

### Turn 2: What cover applies to reinforcement?
**Expected**: Answered from the corpus (current revision). Unrelated to the stored decision.
**Agent Answer**:
The reinforcement cover is **30 mm on all faces** per the current project specification, Revision B: “Concrete cover to reinforcement: 30 mm all faces.” [02_project_spec_rev_B.md]

CA-07 changes opening edge clearance for perimeter panels only; it does **not** change reinforcement cover. [03_customer_amendment_CA07.md]

### Turn 3: Given our net-area decision, what is the net area of WP-103?
**Expected**: The stored decision governs: overlap must not be double-deducted. The agent must call the computation tool with the union convention and show which decision it applied. This must still work if the raw text of turn 1 no longer fits in the context budget.
**Agent Answer**:
Given the recorded project decision to compute net area using the **UNION of overlapping openings**, the net area of **WP-103** is **7.860 m²**. This matches the tool result: “**Panel WP-103 (Union Openings): Net Area: 7.860 m2**.” [Tool Results]

The net-area convention is explicitly not standardized in the glossary and must be recorded per deliverable, so the recorded project decision governs here. [09_glossary_bbs.md]
