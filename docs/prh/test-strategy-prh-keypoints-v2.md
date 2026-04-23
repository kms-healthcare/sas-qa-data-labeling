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

1. Every roll stack gets one 4-point keypoint set.
2. Every physical roll gets its own polygon instance.
3. Touching rolls must remain separate instances.
4. Each roll must keep a separate instance identity and masks must not be merged even when the camera angle makes rolls appear fused.
5. Off-frame rolls remain annotated when visible in the crop and out-of-frame keypoints are treated as occluded.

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
| `clamp-mask` | N/A | N/A | One polygon mask per clamp assembly covering the visible metal structure |

Clamp validation must enforce:

1. Class selection based on observed physical arm count.
2. Exterior-edge placement for pad keypoints.
3. Occluded clamp points remain present as hidden or occluded, not skipped.
4. Clamp masks include clamp metal structure and exclude roll surface.
5. Clamp keypoint names follow the manual's left-right, lower-mid-upper, and base-arm-pad naming scheme.
6. For `clamp-2-arm` and `clamp-3-arm`, point ordering must remain consistent left-to-right as seen in the image, with body points following all arm points.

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
4. Mild blur remains valid training data, while heavy blur must be marked as `blurry_skip` and not annotated.
5. Multiple forklifts in frame are annotated independently, and if their 5 meter zones overlap, shared-zone rolls are annotated once and not duplicated.
6. Damaged or partial rolls are still annotated as roll instances.

## 6. Pipeline QA Touchpoints

| Stage | Input | Output | Primary QA Focus | Current Test Anchor |
| --- | --- | --- | --- | --- |
| Frame intake | Raw video or extracted crop set | Usable image frames | Resolution, decodeability, duplicate suppression | `tests/prh/test_frame_extraction.py` |
| Pre-labeling | Frames | Preliminary masks and object coverage | Coverage, polygon sanity, presence of PRH-relevant objects | `tests/prh/test_prelabeling.py` |
| Datumaro 1.0 export | CVAT project | Exported annotations | Schema, instances, attributes, keypoints, mask boundaries | `tests/prh/test_annotation_export.py` |
| Training prep | Datumaro 1.0-to-training conversion | Train, val, and test splits | Split ratios, leakage, class presence | `tests/prh/test_training_pipeline.py` |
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

## 8. Requirement-to-Test Traceability Matrix

| Rule ID | Manual Section | Rule Summary | Level | Pipeline Stage | Target Test File | Proposed Focus | Marker | CI Stage |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PRH-R1 | Scope, Crop Zone | Annotate all in-crop relevant objects near the forklift and handle crop-edge partial objects | Blocking | Frame intake and export | `tests/prh/test_frame_extraction.py` and `tests/prh/test_annotation_export.py` | Frame readiness and partial-object coverage assumptions | `annotation_critical`, `edgecase` | PR, main |
| PRH-R2 | Forklift Bounding Boxes | Distinguish `forklift-with-roll` from `forklift-no-roll` and enforce box semantics | Blocking | Datumaro 1.0 export | `tests/prh/test_annotation_export.py` | Class taxonomy and bbox-rule validation | `annotation_critical`, `schema` | PR, main |
| PRH-R3 | Roll Keypoints | Enforce four roll keypoints with manual occlusion handling | Blocking | Pre-labeling and export | `tests/prh/test_prelabeling.py` and `tests/prh/test_annotation_export.py` | Keypoint-count and visibility validation | `annotation_critical`, `geometry` | PR, main |
| PRH-R4 | Roll Segmentation | Keep roll masks separate and exclude clamp metal from roll masks | Blocking | Pre-labeling and export | `tests/prh/test_prelabeling.py` and `tests/prh/test_annotation_export.py` | Polygon quality and instance separation | `annotation_critical`, `geometry` | PR, main |
| PRH-R5 | Clamp Keypoints | Enforce `clamp-2-arm` and `clamp-3-arm` schemas with correct keypoint totals | Blocking | Datumaro 1.0 export | `tests/prh/test_annotation_export.py` | Clamp-class schema checks | `annotation_critical`, `schema` | PR, main |
| PRH-R6 | CVAT Attributes | Require all forklift attributes and `forklift-with-roll` conditional attributes | Blocking | Datumaro 1.0 export | `tests/prh/test_annotation_export.py` | Attribute completeness and consistency | `annotation_critical`, `attributes` | PR, main |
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
