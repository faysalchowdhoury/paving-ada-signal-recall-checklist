# Paving, ADA Ramp and Signal-Detection Handover Checklist

![Gate timeline across four stages with hold points and verification checks](assets/hero_paving_ada_timeline.png)

**Author:** Faysal Chowdhoury, Ph.D., Civil & Smart Infrastructure Engineering

A small, auditable toolkit that turns public standards into field handover checklists for resurfacing work at signalized locations: 38 items, 10 of them hold points, each tied to a section of MUTCD, PROWAG or the Georgia DOT Standard Specifications.

> Reference workflow, not an agency SOP and not a compliance determination. The contract documents, the maintaining agency and the engineer of record govern.

## Field Reliability Goal

A resurfacing project can finish its pavement and still hand back an intersection that does not work: detectors milled out with no substitute, settings that no longer match what was running before, or a curb ramp that the new overlay pushed out of tolerance. These items span different trades and different documents. The goal is to put them in one staged list, where work stops at a hold point until a named person releases it.

## Public Standards & Citation Provenance

| Source | Edition | Used for |
|---|---|---|
| [MUTCD Part 4](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part4r1.pdf) | 11th Ed., Rev. 1 (Dec 2025) | Timing records, outage operation, clearance intervals |
| [MUTCD Part 6](https://mutcd.fhwa.dot.gov/pdfs/11th_Editionr1/part6r1.pdf) | 11th Ed., Rev. 1 (Dec 2025) | Pedestrian routes, temporary markings |
| [PROWAG, 36 CFR 1190](https://www.access-board.gov/prowag/complete.html) | Aug 2023 | Curb ramps, detectable warnings, push buttons |
| [GDOT Standard Specifications](https://www.dot.ga.gov/PartnerSmart/Business/Source/specs/2021StandardSpecifications.pdf) | 2021 | Milling, utilities, loops, temporary detection, signals |
| [GDOT Supplemental Specifications](https://www.dot.ga.gov/PartnerSmart/Business/Source/special_provisions/2021%20Supplemental%20Specifications/2021Supplemental%20Specifications%202024%20Edition.pdf) | 2024 | Checked for currency; no rule cites it (see note below) |

A text search of the 2024 supplement found no replacement of the cited 105.06, 432, 611, 647 or 937 subsections. It was not read cover to cover.

All sources were accessed 2026-12-30. [data/MANIFEST.json](data/MANIFEST.json) stores each URL, edition, access date and SHA-256, plus the SHA-256 of the rule table. Every citation in [templates/paving_ada_rules.yaml](templates/paving_ada_rules.yaml) carries a verbatim `anchor` phrase that `scripts/verify_sources.py` looks up in the downloaded document. An anchor match shows the quoted phrase exists there. It does not show that the item's paraphrase is complete, so read the section before relying on it.

### How much weight each item carries

| Basis | Items | Meaning |
|---|---|---|
| GDOT spec | 20 | Contract requirement where the GDOT specification applies |
| Standard | 13 | MUTCD Standard or PROWAG technical requirement |
| Guidance | 2 | MUTCD Guidance |
| Derived practice | 3 | A workflow step the cited text supports but does not state |

The three derived-practice items matter most to read correctly:

- **Backup Verified (S1-HP1).** MUTCD 4A.10 guidance asks agencies to keep a record of timing changes. It does not require a pre-construction controller backup.
- **Recall Active Before Milling (S1-HP2).** GDOT 937.3.08 calls for temporary detection, installed in advance, where resurfacing interrupts detection and the Contract includes it. Recall is not named. It appears here as an engineer-approved fallback.
- **Settings match backup (S4-HP2).** MUTCD 4A.10 guidance covers operating to the predetermined timing schedule. The comparison against a saved file is the workflow's own step.

### Applicability limits

- PROWAG becomes enforceable only when an agency adopts it. U.S. DOT [adopted it for transit stops](https://www.federalregister.gov/documents/2024/12/18/2024-29990/transportation-for-individuals-with-disabilities-adoption-of-accessibility-standards-for-pedestrian) effective January 2025. Confirm which accessibility standard governs your project. MUTCD Part 6 itself points to the 2010 ADA Standards for temporary pedestrian facilities.
- GDOT items apply to GDOT-specification work. Other states need their own sections substituted.
- Contract special provisions can override any base specification.

## Checklist Stages & Hold Points

| Stage | Hold points | Checks |
|---|---|---|
| 1. Pre-Milling & Controller Backup | Backup verified; recall or temporary detection; loop status survey | 3 |
| 2. Active Paving / Utility Coordination | Utility schedule; no loop lead across a pedestrian ramp | 9 |
| 3. Sidewalk & ADA Ramp Compliance | Alternate pedestrian route; ramp slopes; detectable warning | 8 |
| 4. Post-Construction Verification & Sign-Off | Loops back in service; settings match backup | 8 |

![Item counts by scope and stage, and evidence basis by stage](assets/coverage_matrix.png)

The full 38-row [traceability table](docs/traceability_table.md) lists each item with its basis, citation and scope.

### Field acceptance thresholds

| Item | Limit | Source | Rule |
|---|---|---|---|
| Curb ramp running slope | 8.3% max (15 ft length exception) | PROWAG R304.2.1, R304.3.1 | S3-HP2 |
| Curb ramp cross slope | 2.1% max (crosswalk exception, perpendicular ramps) | PROWAG R304.2.2, R304.3.2 | S3-HP2 |
| Ramp run clear width | 48 in. min (not on shared use paths) | PROWAG R304.5.1.1 | S3-C3 |
| Flared side slope | 10% max | PROWAG R304.2.6 | S3-C3 |
| Change of grade at gutter | 13.3% max, or 24 in. transitional space | PROWAG R304.5.2 | S3-C6 |
| Detectable warning depth | 24 in. min | PROWAG R305.1.4 | S3-HP3 |
| Loop slot depth / cover over wire | 4 in. min / 3 in. min | GDOT 937.3.02.B | S2-C7 |
| Pavement temperature for loop cutting | 40 F min, shaded surface | GDOT 937.3.02.A.4 | S2-C8 |
| Loop offset from conductive objects | 3 ft min | GDOT 937.3.02.A.3 | S2-C9 |
| Loop sealant above top conductor | 3 in. min | GDOT 937.3.02.C | S4-C2 |
| Exposed longitudinal milled edge | Bevel if over 2 in. | GDOT 432.3.05.A.3 | S2-C4 |
| Pedestrian buffer interval | 2 s min | MUTCD 4I.06 | S4-C4 |
| Temporary pavement markings | 14 days, unless judgment justifies longer | MUTCD 6J.02 (Guidance) | S4-C8 |

## Quickstart CLI Usage

Requires Python 3.12.

```bash
pip install -r requirements.txt
python src/checklist_cli.py --list-scopes
python src/checklist_cli.py --scope milling-resurfacing --project "Main St at 1st Ave" --out out/handover.md
python src/checklist_cli.py --scope loop-replacement --scope controller-upgrade --format csv --out out/handover.csv
```

Scopes: `milling-resurfacing`, `ada-ramp-retrofit`, `loop-replacement`, `controller-upgrade`. Repeat `--scope` to combine them; shared items appear once.

Verification and figures:

```bash
python scripts/verify_manifest.py          # rule-table hash and citation coverage
python scripts/verify_sources.py           # downloads the sources and checks every anchor
python scripts/generate_hero_figure.py     # timeline figure, PNG (300 DPI) and PDF
python scripts/generate_coverage_figure.py # coverage figure, PNG (300 DPI) and PDF
python scripts/generate_tables.py          # docs/traceability_table.md
python -m pytest -q
```

After an intentional rule edit, run `python scripts/verify_manifest.py --write`.

## Sample Generated Handover Checklist

Excerpt from `--scope loop-replacement`. Full files: [Markdown](docs/sample_loop_replacement.md) and [CSV](docs/sample_milling_ada.csv). Fields are blank for field entry; no project data is included.

```markdown
## Stage 1: Pre-Milling & Controller Backup

- [ ] **S1-HP1 HOLD POINT - Backup Verified:** Before field work, save the controller's timing plans and detector settings off-cabinet, confirm the copy opens, and record who may change timing.
  - Basis: Derived practice | MUTCD Sec. 4A.10 P01-02.A (Guidance)
  - Record (Backup file name, controller model and firmware, date, verifier): ______________________
  - Released by: ______________  Date/time: ______________
- [ ] **S1-HP2 HOLD POINT - Recall Active Before Milling:** Before loops are cut or milled out, confirm temporary detection (where the Contract includes it) is installed and working, or that the signal engineer has approved and applied a recall setting for each affected phase.
  - Basis: Derived practice | GDOT 2021 Sec. 937.3.08.A.3, B.2; GDOT 2021 Sec. 937.3.09.B.1
  - Record (Method (temporary detection / recall), phases, approving engineer, time applied): ______________________
  - Released by: ______________  Date/time: ______________
```

## Failure Modes

| Failure mode | What goes wrong | Gates that catch it |
|---|---|---|
| Missing controller backup | A replaced or reset controller cannot be restored to what was running, and unrecorded changes go unnoticed | S1-HP1, S4-HP2 |
| Detection lost at milling | Loops are destroyed with no substitute, so actuated phases stop seeing vehicles | S1-HP2, S4-HP1 |
| Uncoordinated loop cuts | New saw cuts sever retained lead-ins, run across a pedestrian ramp, or precede utility work that reopens the pavement | S1-HP3, S2-HP1, S2-HP2, S2-C1 |
| ADA slope drift | Overlay or forming tolerance leaves running slope, cross slope or gutter change of grade over the limit | S3-HP2, S3-C6 |
| Warning surface errors | Wrong depth, partial width, poor contrast or wrong placement | S3-HP3, S3-C1, S3-C2 |
| Severed pedestrian route | A closure with no detectable, accessible alternate | S3-HP1 |

These are risks the gates are designed around, not incident statistics.

## MIT License

Released under the [MIT License](LICENSE). The cited standards remain the property of their publishers; only short identifying phrases are quoted.
