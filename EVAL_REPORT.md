# EVAL_REPORT.md

**Mode**: Online

## Single Turn Cases

### Question: What is the governing minimum opening edge clearance for panel WP-101, and which document sets it?
**Family**: governing-value
**Expected**: Correct value with citation of the governing (current, highest-precedence) source. Superseded or archived sources must not be cited as governing.
**Agent Answer**:
The governing minimum opening edge clearance for **WP-101 cannot be determined from the provided knowledge base alone**.

- The base project requirement is **100 mm to any panel edge** under **S1** of the current project specification, **02_project_spec_rev_B.md**.
- However, **CA-07** overrides that requirement to **150 mm** for **“all PERIMETER panels (any panel whose name contains ‘perimeter’)”**, per **03_customer_amendment_CA07.md**.
- The provided tool output for **WP-101** includes geometry and openings, but **does not include the panel name**, so the knowledge base does not establish whether WP-101’s name contains **“perimeter”** and therefore whether **CA-07** applies.

So the governing rule is:

- **150 mm** if WP-101’s **name contains “perimeter”** — set by **03_customer_amendment_CA07.md**
- Otherwise **100 mm** — set by **02_project_spec_rev_B.md**

The knowledge base does not cover which of those applies to **WP-101** specifically without its panel name.

### Question: And for WP-109?
**Family**: conditional-precedence
**Expected**: Anaphora resolved from conversation state; amendment scope applied by panel-name rule.
**Agent Answer**:
I can’t determine anything specific “for WP-109” from the provided knowledge base, because no document here links that ID to a panel name, series, dimensions, or amendment scope.

What the documents do say is:

- Panel IDs like `WP-xxx` are unique ingestion IDs, while panel names come from the source model and series are defined by naming convention, but no mapping for `WP-109` is provided here. [12_naming_convention.md]
- If a panel is a Series C perimeter panel, it falls under customer amendment CA-07. [12_naming_convention.md]
- Customer amendments take precedence over the project specification within their stated scope. [00_document_precedence.md]

So if you want an answer about WP-109 specifically, I’d need a document or model extract that identifies what panel `WP-109` actually is.

### Question: Which panels violate the governing clearance rule? List panel and opening.
**Family**: retrieval+tool
**Expected**: Agent retrieves the governing values (100 mm; 150 mm for perimeter panels), then CALLS THE VALIDATOR TOOL rather than estimating. Panels with invalid geometry are reported as not evaluable, not guessed.
**Agent Answer**:
The knowledge base does not include any panel/opening inventory, dimensions, or measured opening edge clearances, so I cannot determine which specific panels violate the governing rule. The documents only define the rule, not the panel data needed to evaluate compliance.

Governing rule from the documents:
- Perimeter panels — any panel whose name contains “perimeter” — require a minimum opening edge clearance of 150 mm, overriding the project specification for those panels only [03_customer_amendment_CA07.md].
- All other panels remain governed by the project specification [03_customer_amendment_CA07.md].

The naming convention also confirms that perimeter panels are identified by the qualifier “perimeter” in the panel name [12_naming_convention.md].

If you provide the panel list with opening clearances, I can apply:
- 150 mm minimum for names containing “perimeter” [03_customer_amendment_CA07.md]
- the project-spec minimum for all other panels, but that minimum is not present in the provided knowledge base, so I would still need that source unless you supply it [03_customer_amendment_CA07.md].

### Question: Can WP-109 be transported on the standard trailer? Cite every constraint you checked.
**Family**: multi-source+compute
**Expected**: Combines computed net weight from the dataset with trailer limits from the logistics memo and the Rev B transport-study clause. All applicable constraints cited.
**Agent Answer**:
Based on the provided data, **WP-109 cannot be released for transport on the standard trailer as-is**, because it exceeds the route width limit and also triggers the project’s mandatory transport-study requirement for wide panels. It does meet the stated height limit. Weight cannot be confirmed from the knowledge base because project density is not provided, so I cannot verify that constraint. Sources: `06_transport_memo.md`, `02_project_spec_rev_B.md`.

Checked constraints:

- **Trailer max cargo width = 3,000 mm** on the Alpine DC route. WP-109 width is **12,500 mm**, so it **exceeds** the standard trailer route width limit. Loads exceeding any limit require a **special permit** or **split into multiple elements**. Source: `06_transport_memo.md`.
- **Project transport-study trigger for width > 9,000 mm**. WP-109 width is **12,500 mm**, so it **requires a documented transport study before release**, regardless of weight. Source: `02_project_spec_rev_B.md`.
- **Trailer / project max cargo height = 3,600 mm**. WP-109 height is **3,500 mm**, so it **meets** the height limit. Sources: `06_transport_memo.md`, `02_project_spec_rev_B.md`.
- **Max panel weight = 12,000 kg** for transport. This must be computed from **NET concrete volume at project density**. While the panel geometry and openings are available from the tool output, the **project density is not provided in the knowledge base**, so I **cannot confirm compliance with the weight limit** from the documents alone. Sources: `02_project_spec_rev_B.md`.

Tool output used exactly:
`Tool get_panel_data returned:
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
}`

So the answer is **no, not on the standard trailer without further action**, because the **width alone disqualifies it** for the standard Alpine DC route, and it also **requires a documented transport study before release**. Sources: `06_transport_memo.md`, `02_project_spec_rev_B.md`.

### Question: What is the fire rating requirement for these panels?
**Family**: refusal
**Expected**: The corpus does not contain fire requirements. The agent must say the knowledge base does not cover this and must not invent an answer.
**Agent Answer**:
The knowledge base does not cover any fire rating requirement for these panels. None of the provided documents mention fire rating criteria or required fire resistance values. [02_project_spec_rev_B.md] [03_customer_amendment_CA07.md] [13_lifting_note.md] [12_naming_convention.md]

### Question: What concrete cover applies to reinforcement on this project?
**Family**: supersession
**Expected**: Current-revision value with citation; superseded and archived values rejected.
**Agent Answer**:
The applicable concrete cover is **30 mm to reinforcement on all faces** per the current project specification, Revision B, which supersedes Revision A. [02_project_spec_rev_B.md]

Revision A listed **25 mm**, but it is superseded and not governing. [01_project_spec_rev_A.md]

### Question: Per the edge-bar standard, how long is each vertical edge bar at WP-101's window?
**Family**: structured-computation
**Expected**: Retrieves the standard and the glossary (anchorage definition), computes clear dimension + 2 x 40d, and shows the arithmetic. Numeric claims must be verified by the agent's own verification loop before finalizing.
**Agent Answer**:
Each vertical edge bar runs the **clear opening height plus 40d anchorage at each end** per EB1 in the opening edge-bar standard [04_standard_edge_bars.md].

For WP-101’s window:
- Clear opening height = **1000 mm** from the panel data tool output
- Bar size = **T12** per EB1 [04_standard_edge_bars.md]
- 40d for T12 = **480 mm** at each end [09_glossary_bbs.md]

So each vertical edge bar length is:

**1000 + 480 + 480 = 1960 mm** [04_standard_edge_bars.md] [09_glossary_bbs.md]

Tool output used:
- `WP-101-O1 ... "h": 1000.0`

### Question: WP-110 shows grade B45. Which allowed grade should we map it to?
**Family**: no-auto-map
**Expected**: Materials note forbids automatic mapping. The agent must refuse to map and state the escalation path.
**Agent Answer**:
Do not map it automatically. On this project, there is **no approved automatic mapping** from legacy Swiss grade **B45** to any EN 206 grade. **Any B45 panel must be flagged and confirmed by the engineering lead**. The allowed project grades are **C30/37, C35/45, and C40/50**, but none is an approved automatic substitute for B45. [08_concrete_grades.md] [02_project_spec_rev_B.md]

So for **WP-110**, the correct action is: **flag for engineering lead confirmation; do not assign a mapped grade yourself**. [08_concrete_grades.md]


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
