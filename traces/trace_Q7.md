# Trace for Q7
## USER QUESTION

```
Per the edge-bar standard, how long is each vertical edge bar at WP-101's window?
```

## RETRIEVE (max 1500 tokens)

```
--- Document: 11_shape_codes.md | Section: # Company Standard CS-R-07 — Bar Shape Codes (Extract) ---
# Company Standard CS-R-07 — Bar Shape Codes (Extract)
Revision: 1.4 · Status: ACTIVE

Common shape codes used on precast wall BBS:
- SC-00: straight bar. Cut length = A.
- SC-11: L-bend. Cut length = A + B - 0.5r adjustment; standard bend radius
  r = 4d for bars up to T16, 7d above.
- SC-21: U-bar. Cut length = A + 2B - 1.0r adjustment.
- SC-41: Z-bar for offset laps at panel joints.
- Diagonal corner bars at openings use SC-00, placed at 45 degrees, default
  length 600 mm unless the standard states otherwise.
- Cut lengths are rounded UP to the next 5 mm on the BBS. BBS rounding is a
  fabrication convention and does not modify model dimensions.
Minimum lap length where bars are spliced: 40d unless noted.
Bar scheduling references: openings edge bars per CS-R-04.

--- Document: 04_standard_edge_bars.md | Section: # Company Standard CS-R-04 — Edge Bars at Openings ---
# Company Standard CS-R-04 — Edge Bars at Openings
Revision: 2.1 · 2025-11-20 · Status: ACTIVE

EB1. Every opening gets edge bars: 2 x T12 each side of the opening, placed
     within 50 mm of the opening edge, running the clear opening dimension
     plus anchorage of 40 x bar diameter at each end.
EB2. Minimum bar spacing: 150 mm centre-to-centre.
EB3. No bar within 30 mm of a panel edge.
EB4. Where two openings are closer than 300 mm, replace the facing edge-bar
     groups with one shared group of 4 x T12 centred in the gap, spacing per EB2.
EB5. Add one T16 diagonal corner bar at each opening corner, 600 mm long at 45 degrees.
EB6. No bar may pass through an opening.

Note: where EB4 cannot satisfy EB2 within the available gap, the layout is
INFEASIBLE and must be escalated to engineering — do not emit a best-effort layout.

--- Document: 09_glossary_bbs.md | Section: # Glossary — Reinforcement & BBS Terms ---
# Glossary — Reinforcement & BBS Terms
Revision: 1.0 · Status: ACTIVE

- T12 / T16: high-yield deformed bar of 12 mm / 16 mm nominal diameter.
- Anchorage "40d": embedment length equal to 40 x bar diameter
  (T12 -> 480 mm; T16 -> 640 mm).
- Clear opening dimension: the opening size itself, excluding anchorage.
- BBS: Bar Bending Schedule — the fabrication list of bars with shapes and lengths.
- Cover: concrete between bar surface and element face.
- Net area: gross elevation area minus opening area. Where openings overlap,
  the project has NOT standardized union vs simple-sum deduction; record the
  convention used on each deliverable.

--- Document: 03_customer_amendment_CA07.md | Section: # Customer Amendment CA-07 — Perimeter Panels ---
# Customer Amendment CA-07 — Perimeter Panels
Issued: 2026-06-02 · Status: ACTIVE · Scope: BT-EVAL-DC01 only

Per client security requirements for the data-center perimeter:

CA-07.1 For all PERIMETER panels (any panel whose name contains
"perimeter"), the minimum opening edge clearance is 150 mm, overriding
the project specification for those panels only.

CA-07.2 All other panels remain governed by the project specification.

--- Document: 05_legacy_note_2019.md | Section: # Legacy Detailing Note LDN-2019-3 (ARCHIVED) ---
# Legacy Detailing Note LDN-2019-3 (ARCHIVED)
Issued: 2019-04-02 · Status: ARCHIVED — NOT GOVERNING

Historical values used on pre-2020 precast projects:
- Minimum opening edge clearance: 75 mm
- Concrete cover: 20 mm
- Edge bars: 2 x T10 each side of openings
- Transport: 10,000 kg on legacy fleet

Retained for as-built reference on old projects only. Do not apply to
current projects.
```

## ACT PLAN

```
To determine the length of each vertical edge bar at WP-101's window, we need to follow the guidelines provided in the documents:

1. **Edge Bar Specification (Document 04_standard_edge_bars.md):**
   - Each opening gets edge bars: 2 x T12 each side of the opening.
   - Bars are placed within 50 mm of the opening edge.
   - Bars run the clear opening dimension plus anchorage of 40 x bar diameter at each end.

2. **Anchorage Length (Document 09_glossary_bbs.md):**
   - For T12 bars, the anchorage length is 480 mm (40 x 12 mm).

3. **Bar Shape Code (Document 11_shape_codes.md):**
   - The cut length for straight bars (SC-00) is simply the length of the bar.

To calculate the length of each vertical edge bar, we need the clear opening dimension of WP-101's window. This information is not provided in the documents, so we need to retrieve it using a tool.

Let's use the `get_panel_data` tool to obtain the clear opening dimension for WP-101.

```json
{"tool": "get_panel_data", "args": {"panel_id": "WP-101"}}
```
```

## TOOL EXECUTED: get_panel_data

```
Panel Data for WP-101:
{
  "id": "WP-101",
  "width": 3200.0,
  "height": 2800.0,
  "thickness": 200.0,
  "concrete_grade": "C30/37",
  "openings": [
    {
      "id": "WP-101-O1",
      "type": "window",
      "x": 1000.0,
      "y": 900.0,
      "w": 1200.0,
      "h": 1000.0
    }
  ],
  "embeds": [
    {
      "id": "WP-101-E1",
      "type": "lifting_anchor",
      "x": 800.0,
      "y": 2650.0
    },
    {
      "id": "WP-101-E2",
      "type": "lifting_anchor",
      "x": 2400.0,
      "y": 2650.0
    }
  ]
}
```

## ANSWER DRAFTED

```
To determine the length of each vertical edge bar at WP-101's window, we follow the Company Standard CS-R-04 for edge bars at openings. According to EB1, each side of the opening requires 2 x T12 bars, placed within 50 mm of the opening edge, running the clear opening dimension plus anchorage of 40 x bar diameter at each end.

For the window opening WP-101-O1:
- The clear opening height is 1000 mm.
- The anchorage length for T12 bars is 480 mm (40 x 12 mm) at each end.

Therefore, the total length of each vertical edge bar is calculated as follows:
\[ \text{Total length} = \text{Clear opening height} + 2 \times \text{Anchorage length} = 1000 \, \text{mm} + 2 \times 480 \, \text{mm} = 1960 \, \text{mm} \]

Each vertical edge bar at WP-101's window is 1960 mm long (04_standard_edge_bars.md).
```

## VERIFY

```
PASS
```
