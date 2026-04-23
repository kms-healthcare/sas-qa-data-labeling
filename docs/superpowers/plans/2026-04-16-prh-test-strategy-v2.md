# PRH Test Strategy V2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Create a new PRH test strategy document that aligns only to the new CVAT labeling manual and includes the approved traceability, marker, and CI-gate updates.

**Architecture:** The implementation is documentation-first and should not mutate the existing baseline strategy. Work in a dedicated worktree, create a new versioned markdown document, and build it section-by-section from the approved spec and the manual. Validate each section with focused `rg` checks so the document lands with the expected structure, terminology, and governance language.

**Tech Stack:** Markdown, ripgrep (`rg`), git, existing repository docs under `docs/` and tests under `tests/prh/`

---

## File Structure

- Create: `docs/prh/test-strategy-prh-keypoints-v2.md`
  Responsibility: the new operational PRH strategy aligned to the CVAT manual.
- Reference: `docs/prh/test-strategy-prh-keypoints.md`
  Responsibility: historical baseline only; do not edit.
- Reference: `requirements/CVAT_Labeling_Manual .docx.md`
  Responsibility: authoritative source for PRH labeling rules.
- Reference: `docs/superpowers/specs/2026-04-16-prh-test-strategy-v2-design.md`
  Responsibility: approved design and scope guardrails.
- Reference: `tests/pytest.ini`
  Responsibility: current marker baseline.
- Reference: `tests/prh/test_annotation_export.py`
  Responsibility: current export-validation touchpoint to cite in the traceability matrix.
- Reference: `tests/prh/test_prelabeling.py`
  Responsibility: current pre-labeling touchpoint to cite in the traceability matrix.
- Reference: `tests/prh/test_training_pipeline.py`
  Responsibility: current split/training touchpoint to cite in the traceability matrix.
- Reference: `tests/prh/test_model_evaluation.py`
  Responsibility: current metric-gate touchpoint to cite in the traceability matrix.
- Reference: `tests/prh/test_frame_extraction.py`
  Responsibility: current frame-readiness touchpoint to cite in the traceability matrix.
- Reference: `tests/prh/test_e2e_pipeline.py`
  Responsibility: current end-to-end touchpoint to cite in the traceability matrix.

## Scope Guard

This plan covers one subsystem only: the PRH strategy-document update. It does not implement test-code changes. The new strategy may describe follow-on test alignment work, but this plan stops at producing the new v2 strategy artifact.

### Task 1: Create the V2 Strategy Skeleton

**Files:**
- Create: `docs/prh/test-strategy-prh-keypoints-v2.md`
- Reference: `docs/prh/test-strategy-prh-keypoints.md`
- Reference: `docs/superpowers/specs/2026-04-16-prh-test-strategy-v2-design.md`

- [ ] **Step 1: Verify the new file does not already contain the required sections**

Run: `rg -n "Version Delta|Requirement-to-Test Traceability Matrix|Temporary Threshold Governance" docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: `rg` exits with no matches, or reports that the file does not exist yet.

- [ ] **Step 2: Write the initial document frame**

```md
# PRH Test Strategy V2: CVAT Manual-Aligned QA Strategy

**Product area:** Paper Roll Handling (PRH) - Annotation and Model Pipeline  
**Date:** 2026-04-16  
**Author:** QA  
**Status:** Draft  
**Source of truth:** `requirements/CVAT_Labeling_Manual .docx.md`  
**Supersedes:** `docs/prh/test-strategy-prh-keypoints.md` as the operational strategy, while preserving it as historical reference.

---

## Table of Contents

1. Purpose and Scope
2. Source of Truth and Document Precedence
3. Version Delta
4. In Scope and Out of Scope
5. PRH Annotation Model from the CVAT Manual
6. Pipeline QA Touchpoints
7. Blocking vs Advisory Validation Rules
8. Requirement-to-Test Traceability Matrix
9. Marker Proposal and CI Gate Proposal
10. Temporary Threshold Governance
11. Deliverables and Definition of Done

---

## 1. Purpose and Scope

This document defines the v2 QA strategy for the Paper Roll Handling annotation and model-validation pipeline. It aligns the PRH strategy to the new CVAT labeling manual and replaces legacy assumptions that no longer match the required annotation model.

## 2. Source of Truth and Document Precedence

The only normative source for this strategy is `requirements/CVAT_Labeling_Manual .docx.md`.

This document takes precedence over `docs/prh/test-strategy-prh-keypoints.md` for operational QA planning. The earlier strategy remains in the repository as a historical baseline and comparison point only.

## 3. Version Delta

Compared with v1, this strategy introduces four material changes:

1. Manual-only authority for taxonomy, annotation rules, and validation expectations.
2. Manual-aligned forklift, roll, clamp, mask, and attribute requirements.
3. A requirement-to-test traceability matrix tied to the current PRH test suite.
4. Explicit temporary-threshold governance for model-quality gates pending QA sign-off.
```

- [ ] **Step 3: Run structure validation**

Run: `rg -n "^## 1\. Purpose and Scope$|^## 3\. Version Delta$|^## 8\. Requirement-to-Test Traceability Matrix$" docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: matches for all three headings.

- [ ] **Step 4: Commit the scaffold**

```bash
git add docs/prh/test-strategy-prh-keypoints-v2.md
git commit -m "docs: scaffold PRH test strategy v2"
```

### Task 2: Write the Manual-Aligned Annotation Model

**Files:**
- Modify: `docs/prh/test-strategy-prh-keypoints-v2.md`
- Reference: `requirements/CVAT_Labeling_Manual .docx.md`

- [ ] **Step 1: Confirm the new class names are not fully documented yet**

Run: `rg -n "forklift-with-roll|forklift-no-roll|clamp-2-arm|clamp-3-arm|Roll Count|Clamp Type" docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: either no matches or only partial matches from the scaffold.

- [ ] **Step 2: Add the manual-aligned scope, class model, keypoint model, mask rules, and attributes**

```md
## 4. In Scope and Out of Scope

### In Scope

This v2 strategy covers:

1. Frame-readiness checks for annotation intake.
2. Forklift bounding-box validation.
3. Paper-roll keypoints and segmentation validation.
4. Clamp keypoints and clamp-mask validation.
5. CVAT attribute completeness and consistency validation.
6. Edge-case handling required by the manual.
7. Downstream training and model-gate policy where those gates depend on annotation correctness.

### Out of Scope

This strategy does not cover generic CVAT UI testing, platform security testing, non-PRH integration testing, or operational annotator workflow management beyond what can be validated through exported artifacts.

## 5. PRH Annotation Model from the CVAT Manual

### 5.1 Forklift Bounding Boxes

| Class | Definition | Required QA Checks |
| --- | --- | --- |
| `forklift-with-roll` | Forklift, clamp, and all rolls currently held | Tight box, held rolls included, conditional attributes present |
| `forklift-no-roll` | Forklift and clamp only, no held rolls | Tight box, nearby ground rolls excluded, required base attributes present |

### 5.2 Paper Roll Annotations

Paper-roll validation in v2 is instance-based:

1. Every roll stack gets one 4-point keypoint skeleton.
2. Every physical roll gets its own polygon instance.
3. Touching rolls must remain separate instances.
4. Off-frame rolls remain annotated when visible in the crop and out-of-frame keypoints are treated as occluded.

#### Paper Roll Keypoints

| Index | Name | Rule |
| --- | --- | --- |
| 1 | `Top_Left` | Upper-left visible corner of the roll face |
| 2 | `Top_Right` | Upper-right visible corner of the roll face |
| 3 | `Bottom_Left` | Lower-left visible corner of the roll face |
| 4 | `Bottom_Right` | Lower-right visible corner of the roll face |

Occlusion policy:

1. Mark hidden corners as occluded.
2. Estimate hidden corners only when geometry is unambiguous.
3. Do not guess hidden corners for angled, heavily occluded, or ambiguous rolls.

#### Paper Roll Segmentation

Roll-mask validation must enforce these manual rules:

1. Stop masks at clamp-metal boundaries.
2. Split touching rolls along the visible or estimated seam.
3. Close partial roll masks along frame edges when the roll is cut by the crop.
4. Exclude clamp, mast, and other metal pixels from roll masks.

### 5.3 Clamp Keypoints and Clamp Mask

| Class | Arm Count | Total Keypoints | Manual Notes |
| --- | --- | --- | --- |
| `clamp-2-arm` | 2 | 12 | Includes single-pad-per-side and double-pad-on-single-side variants |
| `clamp-3-arm` | 3 | 16 | Includes middle-arm keypoints and the four pad points |

Clamp validation must enforce:

1. Class selection based on observed physical arm count.
2. Exterior-edge placement for pad keypoints.
3. Occluded clamp points remain present as hidden or occluded, not skipped.
4. Clamp masks include clamp metal structure and exclude roll surface.

### 5.4 Required CVAT Attributes

Every forklift box must have:

| Attribute | Type | Allowed Values |
| --- | --- | --- |
| `Clamp Type` | Select | `2-arm`, `3-arm` |
| `Occlusion Level` | Select | `None`, `Partial`, `Heavy` |

Every `forklift-with-roll` instance must also have:

| Attribute | Type | Allowed Values |
| --- | --- | --- |
| `Roll Count` | Integer | `1`, `2`, `3`, ... |
| `pads-centered-vertically` | Select | `True`, `False` |
| `pads-centered-horizontally` | Select | `True`, `False` |
| `clamp-roll-v-aligned` | Select | `True`, `False` |
| `floor-roll-v-aligned` | Select | `True`, `False` |

### 5.5 Manual Edge Cases

The strategy must explicitly preserve these cases from the manual:

1. Crop-zone inclusion within approximately 5 meters of the forklift.
2. Overlapping or touching rolls remain separate instances.
3. Severely foreshortened rolls still receive keypoints and masks.
4. Heavy blur may justify frame skip, while mild blur remains valid training data.
5. Multiple forklifts in frame are annotated independently.
6. Damaged or partial rolls are still annotated as roll instances.
```

- [ ] **Step 3: Validate terminology and attribute coverage**

Run: `rg -n "forklift-with-roll|forklift-no-roll|clamp-2-arm|clamp-3-arm|Clamp Type|Occlusion Level|Roll Count|pads-centered-vertically|floor-roll-v-aligned" docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: matches for every manual-aligned class and attribute name.

- [ ] **Step 4: Commit the annotation-model section**

```bash
git add docs/prh/test-strategy-prh-keypoints-v2.md
git commit -m "docs: add PRH manual-aligned annotation model"
```

### Task 3: Write QA Touchpoints and Validation Policy

**Files:**
- Modify: `docs/prh/test-strategy-prh-keypoints-v2.md`
- Reference: `tests/prh/test_frame_extraction.py`
- Reference: `tests/prh/test_prelabeling.py`
- Reference: `tests/prh/test_annotation_export.py`
- Reference: `tests/prh/test_training_pipeline.py`
- Reference: `tests/prh/test_model_evaluation.py`
- Reference: `tests/prh/test_e2e_pipeline.py`

- [ ] **Step 1: Confirm the blocking and advisory sections are still missing detailed rules**

Run: `rg -n "Blocking vs Advisory Validation Rules|Rule identifier|annotation export validation" docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: only the top-level heading may exist; the detailed rule set should still be absent.

- [ ] **Step 2: Add the pipeline touchpoints and the blocking-versus-advisory policy**

```md
## 6. Pipeline QA Touchpoints

| Stage | Input | Output | Primary QA Focus | Current Test Anchor |
| --- | --- | --- | --- | --- |
| Frame intake | Raw video or extracted crop set | Usable image frames | Resolution, decodeability, duplicate suppression | `tests/prh/test_frame_extraction.py` |
| Pre-labeling | Frames | Preliminary masks and object coverage | Coverage, polygon sanity, presence of PRH-relevant objects | `tests/prh/test_prelabeling.py` |
| COCO export | CVAT project | Exported annotations | Schema, instances, attributes, keypoints, mask boundaries | `tests/prh/test_annotation_export.py` |
| Training prep | COCO-to-training conversion | Train, val, and test splits | Split ratios, leakage, class presence | `tests/prh/test_training_pipeline.py` |
| Model evaluation | Weights and validation data | Metrics and latency data | Temporary metric reporting and per-class visibility | `tests/prh/test_model_evaluation.py` |
| End-to-end validation | Video through inference | Stage handoff evidence | Filename continuity, golden-set coverage, inference output presence | `tests/prh/test_e2e_pipeline.py` |

## 7. Blocking vs Advisory Validation Rules

### 7.1 Blocking Rules

The following findings block progression to training unless resolved:

1. Wrong class taxonomy relative to the manual.
2. Missing required annotation payloads for in-scope objects.
3. Wrong keypoint count for roll or clamp annotations.
4. Missing required forklift attributes.
5. Missing conditional attributes for `forklift-with-roll`.
6. Merged roll instances that violate instance separation.
7. Invalid polygon geometry or out-of-bounds geometry.
8. Export references to missing images or categories.
9. Clamp class and observed arm-count inconsistency.

### 7.2 Advisory Rules

The following findings remain report-only unless later promoted by policy:

1. Class-distribution imbalance.
2. Edge-case frequency drift.
3. Heavy-occlusion prevalence spikes.
4. Temporary model metric threshold misses before QA sign-off.

### 7.3 Failure Artifact Requirements

Every blocking failure should report at least:

1. Rule identifier.
2. Frame or image identifier.
3. Annotation or object identifier.
4. Actual violation.
5. Expected correction.

### 7.4 Validation Emphasis

Annotation export validation is the primary gate in v2 because that is where manual-rule violations can silently contaminate downstream training data.
```

- [ ] **Step 3: Validate the policy language landed correctly**

Run: `rg -n "block progression to training|Rule identifier|Missing conditional attributes for `forklift-with-roll`|Annotation export validation is the primary gate" docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: matches for the blocker language, artifact requirements, and primary-gate statement.

- [ ] **Step 4: Commit the QA-policy section**

```bash
git add docs/prh/test-strategy-prh-keypoints-v2.md
git commit -m "docs: add PRH v2 QA touchpoints and validation policy"
```

### Task 4: Add the Traceability Matrix, Marker Proposal, and CI Gates

**Files:**
- Modify: `docs/prh/test-strategy-prh-keypoints-v2.md`
- Reference: `tests/pytest.ini`
- Reference: `tests/prh/test_annotation_export.py`
- Reference: `tests/prh/test_prelabeling.py`
- Reference: `tests/prh/test_training_pipeline.py`
- Reference: `tests/prh/test_model_evaluation.py`
- Reference: `tests/prh/test_frame_extraction.py`
- Reference: `tests/prh/test_e2e_pipeline.py`

- [ ] **Step 1: Confirm the matrix and marker proposal are not populated yet**

Run: `rg -n "annotation_critical|quality_temp_gate|Current Marker Baseline|PR Gate|Main Branch Gate|Nightly and Pre-release Gate" docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: no matches or only section-title placeholders from the scaffold.

- [ ] **Step 2: Add the traceability matrix and operational proposals**

```md
## 8. Requirement-to-Test Traceability Matrix

| Rule ID | Manual Section | Rule Summary | Level | Pipeline Stage | Target Test File | Proposed Focus | Marker | CI Stage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PRH-R1 | Scope, Crop Zone | Annotate all in-crop relevant objects near the forklift and handle crop-edge partial objects | Blocking | Frame intake and export | `tests/prh/test_frame_extraction.py` and `tests/prh/test_annotation_export.py` | Frame readiness and partial-object coverage assumptions | `annotation_critical`, `edgecase` | PR, main |
| PRH-R2 | Forklift Bounding Boxes | Distinguish `forklift-with-roll` from `forklift-no-roll` and enforce box semantics | Blocking | COCO export | `tests/prh/test_annotation_export.py` | Class taxonomy and bbox-rule validation | `annotation_critical`, `schema` | PR, main |
| PRH-R3 | Roll Keypoints | Enforce four roll keypoints with manual occlusion handling | Blocking | Pre-labeling and export | `tests/prh/test_prelabeling.py` and `tests/prh/test_annotation_export.py` | Keypoint-count and visibility validation | `annotation_critical`, `geometry` | PR, main |
| PRH-R4 | Roll Segmentation | Keep roll masks separate and exclude clamp metal from roll masks | Blocking | Pre-labeling and export | `tests/prh/test_prelabeling.py` and `tests/prh/test_annotation_export.py` | Polygon quality and instance separation | `annotation_critical`, `geometry` | PR, main |
| PRH-R5 | Clamp Keypoints | Enforce `clamp-2-arm` and `clamp-3-arm` schemas with correct keypoint totals | Blocking | COCO export | `tests/prh/test_annotation_export.py` | Clamp-class schema checks | `annotation_critical`, `schema` | PR, main |
| PRH-R6 | CVAT Attributes | Require all forklift attributes and `forklift-with-roll` conditional attributes | Blocking | COCO export | `tests/prh/test_annotation_export.py` | Attribute completeness and consistency | `annotation_critical`, `attributes` | PR, main |
| PRH-R7 | Edge Cases | Preserve handling for blur, foreshortening, multi-forklift frames, and damaged rolls | Advisory unless export-invalid | Export and E2E | `tests/prh/test_annotation_export.py` and `tests/prh/test_e2e_pipeline.py` | Explicit edge-case coverage tracking | `annotation_advisory`, `edgecase` | main, nightly |
| PRH-R8 | Split and Metric Governance | Keep split integrity mandatory and metrics temporary until sign-off | Mixed | Training and evaluation | `tests/prh/test_training_pipeline.py` and `tests/prh/test_model_evaluation.py` | Split blockers plus temporary metric reporting | `critical`, `quality_temp_gate` | main, nightly |

## 9. Marker Proposal and CI Gate Proposal

### 9.1 Current Marker Baseline

The repository currently defines only four markers in `tests/pytest.ini`:

1. `smoke`
2. `critical`
3. `slow`
4. `prh`

### 9.2 Proposed Marker Extensions

| Marker | Purpose |
| --- | --- |
| `annotation_critical` | Hard blockers before training |
| `annotation_advisory` | Report-only annotation observations |
| `schema` | Category, keypoint-schema, and export-structure checks |
| `geometry` | Polygon, bbox, and keypoint-geometry checks |
| `attributes` | Attribute completeness and consistency checks |
| `edgecase` | Manual-defined difficult scenarios |
| `quality_temp_gate` | Temporary metric checks pending QA sign-off |

These markers are proposed additions to the current marker set, not assumed current behavior.

### 9.3 CI Gate Proposal

#### PR Gate

Run only fast blocking checks that protect annotation integrity:

1. `smoke`
2. `critical` checks tied to export correctness
3. `annotation_critical` when implemented

#### Main Branch Gate

Run the full blocking annotation suite plus integration checks:

1. export schema and geometry checks
2. attribute and class-schema checks
3. training split-integrity checks
4. stage handoff checks

#### Nightly and Pre-release Gate

Run the broadest PRH suite, including temporary metric reporting:

1. full `prh` coverage
2. `slow` training and evaluation checks
3. `quality_temp_gate` reporting without automatic release blocking until sign-off
```

- [ ] **Step 3: Validate the matrix and CI language**

Run: `rg -n "PRH-R1|annotation_critical|quality_temp_gate|Current Marker Baseline|Nightly and Pre-release Gate" docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: matches for rule IDs, proposed markers, and all three CI sections.

- [ ] **Step 4: Commit the traceability and CI section**

```bash
git add docs/prh/test-strategy-prh-keypoints-v2.md
git commit -m "docs: add PRH v2 traceability and CI proposals"
```

### Task 5: Add Temporary-Threshold Governance and Run Final Self-Review

**Files:**
- Modify: `docs/prh/test-strategy-prh-keypoints-v2.md`
- Reference: `requirements/CVAT_Labeling_Manual .docx.md`
- Reference: `docs/superpowers/specs/2026-04-16-prh-test-strategy-v2-design.md`

- [ ] **Step 1: Add the governance and definition-of-done closeout**

```md
## 10. Temporary Threshold Governance

Numeric quality thresholds may remain in the PRH strategy for planning and visibility, but they are temporary until QA sign-off is explicitly recorded.

This means:

1. Thresholds may be reported immediately.
2. Thresholds do not become release-blocking merely because they appear in this document.
3. A separate QA sign-off decision is required before CI treats them as hard release gates.
4. Once sign-off occurs, the strategy should record the sign-off date, owner, and changed CI behavior.

## 11. Deliverables and Definition of Done

This v2 strategy is complete when:

1. The document reflects only manual-aligned terminology and rules.
2. The previous strategy remains preserved as a historical baseline.
3. The requirement-to-test traceability matrix covers the current PRH test suite.
4. Proposed markers and CI gates are documented without pretending they already exist in code.
5. Temporary-threshold governance is explicit.
6. The strategy is ready for follow-on implementation of test-suite alignment work.
```

- [ ] **Step 2: Run the placeholder scan from the writing-plans self-review**

Run: `rg -n "T[B]D|T[O]DO|implement[ ]later|fill[ ]in[ ]details|Similar[ ]to[ ]Task|add[ ]appropriate[ ]error[ ]handling|write[ ]tests[ ]for[ ]the[ ]above" docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: no matches.

- [ ] **Step 3: Run the terminology coverage scan**

Run: `rg -n "forklift-with-roll|forklift-no-roll|clamp-2-arm|clamp-3-arm|annotation_critical|annotation_advisory|quality_temp_gate|Rule identifier" docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: matches for all required manual and governance terms.

- [ ] **Step 4: Run the final diff review**

Run: `git diff -- docs/prh/test-strategy-prh-keypoints-v2.md`
Expected: the diff shows a new document only, with no edits to `docs/prh/test-strategy-prh-keypoints.md`.

- [ ] **Step 5: Commit the final document**

```bash
git add docs/prh/test-strategy-prh-keypoints-v2.md
git commit -m "docs: add PRH test strategy v2"
```