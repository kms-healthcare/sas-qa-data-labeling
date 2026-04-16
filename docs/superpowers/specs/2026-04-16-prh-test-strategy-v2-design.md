# PRH Test Strategy V2 Design

## Metadata

- Date: 2026-04-16
- Topic: PRH test strategy update based on the new CVAT labeling manual
- Status: Approved design
- Source of truth: `requirements/CVAT_Labeling_Manual .docx.md`
- Existing reference document: `docs/prh/test-strategy-prh-keypoints.md`
- Planned output document: `docs/prh/test-strategy-prh-keypoints-v2.md`

## Objective

Create a new version of the PRH test strategy that aligns strictly to the new CVAT labeling manual, without editing the current strategy document in place. The new version should do three things:

1. Replace outdated taxonomy, annotation assumptions, and QA rules with manual-driven requirements.
2. Add explicit traceability from manual requirements to impacted PRH test files.
3. Propose finer-grained pytest markers and CI gates while preserving current repo conventions.

## Constraints and Decisions

1. The new CVAT labeling manual is the only normative source.
2. The current strategy document is retained as historical reference only.
3. The updated strategy must be published as a new file rather than an in-place rewrite.
4. Numeric quality thresholds may remain in the strategy, but each must be labeled temporary and require QA sign-off before becoming release-blocking.
5. The design should follow the current repo structure and existing test suite layout under `tests/prh/`.

## Proposed Document Architecture

### Versioning Model

1. Preserve the current strategy unchanged at `docs/prh/test-strategy-prh-keypoints.md`.
2. Create a new operational strategy document at `docs/prh/test-strategy-prh-keypoints-v2.md`.
3. Add a short version delta section near the top of v2 summarizing:
	- authority change to the new manual,
	- key taxonomy and schema changes,
	- new traceability and CI sections,
	- temporary-threshold governance.

### Top-Level Section Outline for V2

1. Purpose and scope.
2. Source-of-truth and document precedence.
3. Version delta from v1.
4. In-scope and out-of-scope QA ownership.
5. PRH annotation model from the manual.
6. Pipeline QA touchpoints.
7. Blocking vs advisory validation rules.
8. Requirement-to-test traceability matrix.
9. Marker proposal and CI gate proposal.
10. Temporary metric threshold governance.
11. Deliverables and definition of done.

## Scope and System Model

### In Scope

The v2 strategy covers QA policy for the PRH annotation and model-validation pipeline:

1. Frame intake quality for annotation readiness.
2. Forklift bounding-box validation.
3. Paper-roll keypoint and mask validation.
4. Clamp keypoint and mask validation.
5. CVAT attribute validation.
6. Edge-case policy validation from the manual.
7. COCO export integrity and downstream test-gate policy.
8. Training and evaluation gate proposals where those gates depend on annotation requirements.

### Out of Scope

The v2 strategy should continue to exclude platform areas that are not governed by the manual or not owned by PRH QA, such as generic CVAT UI behavior, security testing, and non-PRH platform integration. The v2 text should keep these exclusions concise and consistent with the current repo QA boundaries.

### Core Annotation Model from the Manual

The strategy should be rewritten to reflect these manual-driven entities and rules:

1. Forklift classes:
	- `forklift-with-roll`
	- `forklift-no-roll`
2. Paper roll annotations:
	- one four-point keypoint skeleton per roll stack,
	- one polygon instance per physical roll,
	- strict instance separation even for touching rolls.
3. Clamp classes:
	- `clamp-2-arm` with 12 keypoints,
	- `clamp-3-arm` with 16 keypoints.
4. Clamp pad and occlusion handling rules.
5. Mandatory CVAT attributes on forklift boxes, plus conditional attributes for forklift-with-roll.
6. Edge-case handling for crop-zone proximity, occlusion, blur, multi-forklift scenes, foreshortened rolls, and damaged or partial rolls.

## Data Flow and QA Touchpoints

The v2 strategy should describe the following flow:

1. Frame intake and image-quality filtering.
2. Annotation in CVAT.
3. COCO export.
4. Automated export validation.
5. Training data preparation and split checks.
6. Model evaluation and release readiness reporting.

The design intentionally keeps annotation export validation as the primary blocking gate because the manual introduces stricter semantic requirements that can silently poison training data if not enforced early.

## Blocking and Advisory Validation Model

### Blocking Rules

The following categories should be defined as hard-fail conditions in v2:

1. Wrong class taxonomy relative to the manual.
2. Missing required annotations for in-scope objects.
3. Wrong keypoint count for a given class.
4. Wrong or inconsistent keypoint ordering relative to the class schema.
5. Invalid visibility or occlusion handling where represented in export.
6. Invalid segmentation geometry.
7. Merged roll instances where the manual requires separation.
8. Missing mandatory attributes.
9. Missing conditional attributes for forklift-with-roll.
10. Inconsistency between clamp class, observed arm count, and related metadata.

### Advisory Rules

The following should remain non-blocking unless policy changes later:

1. Class balance drift.
2. Edge-case frequency spikes.
3. Heavy-occlusion prevalence reporting.
4. Temporary model metric thresholds pending QA sign-off.

### Failure Reporting Requirements

The strategy should require that any blocking validation failure report at least:

1. Rule identifier.
2. Frame or image identifier.
3. Annotation or object identifier.
4. Reason for failure.
5. Expected correction.

This reporting format is important because the current tests generally report assertion failures but do not yet define a common failure-artifact standard.

## Existing Repo Context That V2 Must Respect

### Current Marker Baseline

The repo currently defines only these markers in `tests/pytest.ini`:

- `smoke`
- `critical`
- `slow`
- `prh`

The v2 strategy should therefore present new markers as a proposal layered on top of the current scheme, not as an assumption that they already exist.

### Current PRH Test Surface

The existing PRH test files are:

- `tests/prh/test_frame_extraction.py`
- `tests/prh/test_prelabeling.py`
- `tests/prh/test_annotation_export.py`
- `tests/prh/test_training_pipeline.py`
- `tests/prh/test_model_evaluation.py`
- `tests/prh/test_e2e_pipeline.py`

The spec should note that these files currently encode the older taxonomy and broader quality gates. The v2 strategy must explicitly call out that test logic and fixtures will need follow-on alignment after the new strategy is published.

## Requirement-to-Test Traceability Design

V2 should introduce a first-class traceability matrix. Each row should map one manual rule or rule cluster to a test target.

### Required Matrix Columns

1. Manual rule ID.
2. Manual section reference.
3. Rule summary.
4. Validation level: blocking or advisory.
5. Pipeline stage.
6. Target test file.
7. Proposed test focus.
8. Marker.
9. CI stage.
10. Notes or dependencies.

### Initial Mapping Direction

The strategy should propose mappings similar to the following:

1. Frame quality and extraction readiness -> `tests/prh/test_frame_extraction.py`
2. Pre-label format and geometry sanity -> `tests/prh/test_prelabeling.py`
3. Manual-aligned taxonomy, keypoints, masks, attributes, and instance separation -> `tests/prh/test_annotation_export.py`
4. Split integrity and downstream class presence -> `tests/prh/test_training_pipeline.py`
5. Temporary metric gates and model artifact checks -> `tests/prh/test_model_evaluation.py`
6. Stage handoffs and golden-set coverage -> `tests/prh/test_e2e_pipeline.py`

The strategy should make clear that annotation-export validation becomes the most heavily expanded area because the manual introduces the densest set of new correctness rules there.

## Marker Proposal

V2 should recommend extending the current marker scheme with the following markers:

1. `annotation_critical`
2. `annotation_advisory`
3. `schema`
4. `geometry`
5. `attributes`
6. `edgecase`
7. `quality_temp_gate`

### Intended Semantics

1. `annotation_critical`: must-pass checks before training.
2. `annotation_advisory`: report-only annotation observations.
3. `schema`: class and export-structure checks.
4. `geometry`: mask, bbox, and keypoint geometry checks.
5. `attributes`: CVAT attribute completeness and consistency checks.
6. `edgecase`: explicit verification of manual-defined difficult scenarios.
7. `quality_temp_gate`: temporary numeric model thresholds that remain visible in CI reports but are not release-blocking until QA sign-off.

The strategy should also state that these markers augment existing markers instead of replacing them immediately.

## CI Gate Proposal

### PR Gate

Run fast blocking checks only:

1. `smoke`
2. `critical` tests relevant to annotation integrity
3. proposed `annotation_critical` subset once implemented

Primary objective: catch schema, attribute, keypoint, and mask regressions early.

### Main Branch Gate

Run the full blocking annotation suite plus integration checks:

1. all critical PRH tests,
2. expanded export validation,
3. split integrity and handoff checks.

Primary objective: ensure annotation correctness before model training or promotion.

### Nightly and Pre-release Gate

Run the broadest suite, including temporary metric thresholds:

1. full PRH suite,
2. slow training and evaluation checks,
3. `quality_temp_gate` reporting.

Primary objective: provide visibility into model-health trends without prematurely hard-blocking on thresholds that have not been formally approved.

## Temporary Threshold Governance

The v2 strategy should keep numeric quality thresholds where they already add planning value, but every such threshold must be labeled temporary until QA sign-off.

The document should state clearly:

1. Thresholds are provisional and may be used for reporting immediately.
2. Thresholds do not become release-blocking solely by being documented.
3. A separate QA sign-off decision is required before CI treats them as hard gates.
4. Once sign-off occurs, the strategy should record the sign-off date, owner, and the CI behavior change.

## Deliverables

This design produces two deliverable types:

1. The approved design spec in `docs/superpowers/specs/2026-04-16-prh-test-strategy-v2-design.md`
2. A future strategy document at `docs/prh/test-strategy-prh-keypoints-v2.md`

The strategy document should be written as an operational QA artifact, while this design spec records the rationale and structure decisions that precede implementation.

## Implementation Boundary

This design intentionally stops short of changing tests or strategy files other than writing this spec. After user review of the spec, the next workflow step is to create a writing plan for implementing the new v2 strategy document and the related follow-on test-alignment work.
# PRH Test Strategy V2 Design

## Metadata

- Date: 2026-04-16
- Topic: PRH test strategy update based on the new CVAT labeling manual
- Status: Approved design
- Source of truth: [requirements/CVAT_Labeling_Manual .docx.md](../../requirements/CVAT_Labeling_Manual%20.docx.md)
- Existing reference document: [docs/prh/test-strategy-prh-keypoints.md](../../prh/test-strategy-prh-keypoints.md)
- Planned output document: [docs/prh/test-strategy-prh-keypoints-v2.md](../../prh/test-strategy-prh-keypoints-v2.md)

## Objective

Create a new version of the PRH test strategy that aligns strictly to the new CVAT labeling manual, without editing the current strategy document in place. The new version should do three things:

1. Replace outdated taxonomy, annotation assumptions, and QA rules with manual-driven requirements.
2. Add explicit traceability from manual requirements to impacted PRH test files.
3. Propose finer-grained pytest markers and CI gates while preserving current repo conventions.

## Constraints and Decisions

1. The new CVAT labeling manual is the only normative source.
4. Clamp pad and occlusion handling rules.
5. Mandatory CVAT attributes on forklift boxes, plus conditional attributes for forklift-with-roll.
6. Edge-case handling for crop-zone proximity, occlusion, blur, multi-forklift scenes, foreshortened rolls, and damaged or partial rolls.

## Data Flow and QA Touchpoints

The v2 strategy should describe the following flow:

1. Frame intake and image-quality filtering.
2. Annotation in CVAT.
3. COCO export.
4. Automated export validation.
5. Training data preparation and split checks.
6. Model evaluation and release readiness reporting.

The design intentionally keeps annotation export validation as the primary blocking gate because the manual introduces stricter semantic requirements that can silently poison training data if not enforced early.

## Blocking and Advisory Validation Model

### Blocking Rules

The following categories should be defined as hard-fail conditions in v2:

1. Wrong class taxonomy relative to the manual.
2. Missing required annotations for in-scope objects.
3. Wrong keypoint count for a given class.
4. Wrong or inconsistent keypoint ordering relative to the class schema.
5. Invalid visibility or occlusion handling where represented in export.
6. Invalid segmentation geometry.
7. Merged roll instances where the manual requires separation.
8. Missing mandatory attributes.
9. Missing conditional attributes for forklift-with-roll.
10. Inconsistency between clamp class, observed arm count, and related metadata.

### Advisory Rules

The following should remain non-blocking unless policy changes later:

1. Class balance drift.
2. Edge-case frequency spikes.
3. Heavy-occlusion prevalence reporting.
4. Temporary model metric thresholds pending QA sign-off.

### Failure Reporting Requirements

The strategy should require that any blocking validation failure report at least:

1. rule identifier,
2. frame or image identifier,
3. annotation or object identifier,
4. reason for failure,
5. expected correction.

This reporting format is important because the current tests generally report assertion failures but do not yet define a common failure-artifact standard.

## Existing Repo Context That V2 Must Respect

### Current Marker Baseline

The repo currently defines only these markers in [tests/pytest.ini](../../tests/pytest.ini):

- smoke
- critical
- slow
- prh

The v2 strategy should therefore present new markers as a proposal layered on top of the current scheme, not as an assumption that they already exist.

### Current PRH Test Surface

The existing PRH test files are:

- [tests/prh/test_frame_extraction.py](../../tests/prh/test_frame_extraction.py)
- [tests/prh/test_prelabeling.py](../../tests/prh/test_prelabeling.py)
- [tests/prh/test_annotation_export.py](../../tests/prh/test_annotation_export.py)
- [tests/prh/test_training_pipeline.py](../../tests/prh/test_training_pipeline.py)
- [tests/prh/test_model_evaluation.py](../../tests/prh/test_model_evaluation.py)
- [tests/prh/test_e2e_pipeline.py](../../tests/prh/test_e2e_pipeline.py)

The spec should note that these files currently encode the older taxonomy and broader quality gates. The v2 strategy must explicitly call out that test logic and fixtures will need follow-on alignment after the new strategy is published.

## Requirement-to-Test Traceability Design

V2 should introduce a first-class traceability matrix. Each row should map one manual rule or rule cluster to a test target.

### Required Matrix Columns

1. Manual rule ID
2. Manual section reference
3. Rule summary
4. Validation level: blocking or advisory
5. Pipeline stage
6. Target test file
7. Proposed test focus
8. Marker
9. CI stage
10. Notes or dependencies

### Initial Mapping Direction

The strategy should propose mappings similar to the following:

1. Frame quality and extraction readiness -> [tests/prh/test_frame_extraction.py](../../tests/prh/test_frame_extraction.py)
2. Pre-label format and geometry sanity -> [tests/prh/test_prelabeling.py](../../tests/prh/test_prelabeling.py)
3. Manual-aligned taxonomy, keypoints, masks, attributes, and instance separation -> [tests/prh/test_annotation_export.py](../../tests/prh/test_annotation_export.py)
4. Split integrity and downstream class presence -> [tests/prh/test_training_pipeline.py](../../tests/prh/test_training_pipeline.py)
5. Temporary metric gates and model artifact checks -> [tests/prh/test_model_evaluation.py](../../tests/prh/test_model_evaluation.py)
6. Stage handoffs and golden-set coverage -> [tests/prh/test_e2e_pipeline.py](../../tests/prh/test_e2e_pipeline.py)

The strategy should make clear that annotation-export validation becomes the most heavily expanded area because the manual introduces the densest set of new correctness rules there.

## Marker Proposal

V2 should recommend extending the current marker scheme with the following markers:

1. annotation_critical
2. annotation_advisory
3. schema
4. geometry
5. attributes
6. edgecase
7. quality_temp_gate

### Intended Semantics

1. annotation_critical: must-pass checks before training.
2. annotation_advisory: report-only annotation observations.
3. schema: class and export-structure checks.
4. geometry: mask, bbox, and keypoint geometry checks.
5. attributes: CVAT attribute completeness and consistency checks.
6. edgecase: explicit verification of manual-defined difficult scenarios.
7. quality_temp_gate: temporary numeric model thresholds that remain visible in CI reports but are not release-blocking until QA sign-off.

The strategy should also state that these markers augment existing markers instead of replacing them immediately.

## CI Gate Proposal

### PR Gate

Run fast blocking checks only:

1. smoke
2. critical tests relevant to annotation integrity
3. proposed annotation_critical subset once implemented

Primary objective: catch schema, attribute, keypoint, and mask regressions early.

### Main Branch Gate

Run the full blocking annotation suite plus integration checks:

1. all critical PRH tests,
2. expanded export validation,
3. split integrity and handoff checks.

Primary objective: ensure annotation correctness before model training or promotion.

### Nightly and Pre-release Gate

Run the broadest suite, including temporary metric thresholds:

1. full PRH suite,
2. slow training/evaluation checks,
3. quality_temp_gate reporting.

Primary objective: provide visibility into model-health trends without prematurely hard-blocking on thresholds that have not been formally approved.

## Temporary Threshold Governance

The v2 strategy should keep numeric quality thresholds where they already add planning value, but every such threshold must be labeled temporary until QA sign-off.

The document should state clearly:

1. Thresholds are provisional and may be used for reporting immediately.
2. Thresholds do not become release-blocking solely by being documented.
3. A separate QA sign-off decision is required before CI treats them as hard gates.
4. Once sign-off occurs, the strategy should record the sign-off date, owner, and the CI behavior change.

## Deliverables

This design produces two deliverable types:

1. The approved design spec in [docs/superpowers/specs/2026-04-16-prh-test-strategy-v2-design.md](2026-04-16-prh-test-strategy-v2-design.md)
2. A future strategy document at [docs/prh/test-strategy-prh-keypoints-v2.md](../../prh/test-strategy-prh-keypoints-v2.md)

The strategy document should be written as an operational QA artifact, while this design spec records the rationale and structure decisions that precede implementation.

## Implementation Boundary

This design intentionally stops short of changing tests or strategy files other than writing this spec. After user review of the spec, the next workflow step is to create a writing plan for implementing the new v2 strategy document and the related follow-on test-alignment work.# PRH Test Strategy V2 Design

## Metadata

- Date: 2026-04-16
- Topic: PRH test strategy update based on new CVAT labeling manual
- Status: Approved design
- Source of truth: `requirements/CVAT_Labeling_Manual .docx.md`
- Strategy output mode: New versioned strategy document, not in-place overwrite

## Goal

Create a new version of the PRH test strategy that aligns only to the new CVAT labeling manual, keeps the existing strategy as historical reference, and expands the strategy to include requirement-to-test traceability, proposed pytest marker refinement, and CI gate behavior.

## Scope

The new strategy version covers the PRH annotation and model-validation pipeline for:

1. Frame intake quality gates relevant to annotation readiness.
2. Forklift bounding box labeling rules.
3. Paper roll keypoint and instance segmentation rules.
4. Clamp keypoint and clamp mask rules.
5. Mandatory CVAT attribute coverage and consistency rules.
6. Manual-defined edge cases that need explicit QA handling.
7. Proposed downstream training, evaluation, and CI quality-gate behavior.

The new strategy version does not treat the prior strategy as authoritative. The prior strategy remains a comparison baseline only.

## Deliverables

### Primary deliverable

A new versioned strategy document:

- `docs/prh/test-strategy-prh-keypoints-v2.md`

### Supporting design deliverable

This design specification:

- `docs/superpowers/specs/2026-04-16-prh-test-strategy-v2-design.md`

## Document Architecture

### Versioning model

1. Keep `docs/prh/test-strategy-prh-keypoints.md` unchanged as the previous baseline.
2. Create `docs/prh/test-strategy-prh-keypoints-v2.md` as the new operational strategy.
3. Include a version delta section near the top of the v2 document.

### Required v2 sections

The v2 strategy should preserve enough of the existing structure to remain familiar, but rewrite any content that conflicts with the manual. It should contain at minimum:

1. Scope and source-of-truth statement.
2. Version delta from v1.
3. Updated annotation taxonomy and schemas.
4. Pipeline QA touchpoints.
5. Blocking versus advisory validation policy.
6. Manual-driven test coverage model.
7. Requirement-to-test traceability matrix.
8. Proposed pytest marker model.
9. CI gate proposal.
10. Temporary metric-threshold governance.

## Source of Truth and Authority Rules

The design assumes the following authority rules:

1. The new CVAT labeling manual is the only normative source.
2. Existing strategy content should be kept only if it does not conflict with the manual.
3. Numeric evaluation thresholds that already exist may remain in the strategy, but they must be labeled temporary until QA sign-off is recorded.

## System Model

### Covered pipeline stages

1. Frame extraction and frame readiness.
2. Annotation work in CVAT.
3. COCO export validation.
4. Training data preparation.
5. Model evaluation.
6. End-to-end handoff validation.

### Operational flow

1. Frames are extracted from source video.
2. Annotators label forklift, roll, clamp, mask, and attributes in CVAT.
3. CVAT exports COCO data.
4. Annotation validation checks schema, geometry, attributes, and consistency.
5. Training and evaluation checks run after annotation integrity passes.

## Component Boundaries

### 1. Frame readiness validation

Purpose:
Ensure frames are suitable for annotation and downstream traceability.

Responsibilities:

1. Confirm extracted frames exist and are decodable.
2. Confirm minimum resolution and consistent dimensions.
3. Detect excessive near-duplicate frame output.
4. Support crop-zone traceability assumptions used by annotation QA.

Primary existing test anchor:

- `tests/prh/test_frame_extraction.py`

### 2. Forklift annotation validation

Purpose:
Validate manual-defined forklift box classes and required attributes.

Responsibilities:

1. Validate class split between `forklift-with-roll` and `forklift-no-roll`.
2. Validate box semantics for inclusion of held rolls.
3. Validate mandatory attributes on every forklift box.
4. Validate additional conditional attributes for `forklift-with-roll` instances.

Primary existing test anchor:

- `tests/prh/test_annotation_export.py`

### 3. Paper roll annotation validation

Purpose:
Validate per-instance paper roll keypoints and segmentation behavior.

Responsibilities:

1. Enforce one roll instance at a time for keypoints and masks.
2. Enforce 4 keypoints per roll.
3. Validate occlusion handling rules.
4. Validate separation of touching or overlapping roll masks.
5. Validate partial and off-frame handling according to the manual.

Primary existing test anchors:

- `tests/prh/test_annotation_export.py`
- `tests/prh/test_prelabeling.py`

### 4. Clamp annotation validation

Purpose:
Validate clamp class selection, keypoint schemas, and clamp mask behavior.

Responsibilities:

1. Enforce `clamp-2-arm` versus `clamp-3-arm` class selection.
2. Enforce 12-keypoint schema for `clamp-2-arm`.
3. Enforce 16-keypoint schema for `clamp-3-arm`.
4. Validate ordering and naming assumptions required for consistent training.
5. Validate occluded clamp point handling.
6. Validate clamp mask inclusion and exclusion rules.

Primary existing test anchors:

- `tests/prh/test_annotation_export.py`
- `tests/prh/test_prelabeling.py`

### 5. Attribute validation

Purpose:
Ensure attribute completeness and consistency on exported annotations.

Responsibilities:

1. Require `Clamp Type` and `Occlusion Level` on every forklift box.
2. Require `Roll Count`, `pads-centered-vertically`, `pads-centered-horizontally`, `clamp-roll-v-aligned`, and `floor-roll-v-aligned` on every `forklift-with-roll` instance.
3. Ensure attribute values stay within the manual-defined enumerations or expected types.
4. Ensure attribute values do not contradict class or annotation structure.

Primary existing test anchor:

- `tests/prh/test_annotation_export.py`

### 6. Downstream model-quality validation

Purpose:
Retain model-evaluation governance while making clear that current numeric thresholds are temporary.

Responsibilities:

1. Preserve current quantitative gates as provisional policy.
2. Separate annotation integrity blockers from temporary model-threshold reporting.
3. Require QA sign-off before metric thresholds become hard release blockers.

Primary existing test anchors:

- `tests/prh/test_training_pipeline.py`
- `tests/prh/test_model_evaluation.py`
- `tests/prh/test_e2e_pipeline.py`

## Error Handling Model

### Blocking findings

The v2 strategy should define the following as blocking failures before training:

1. Missing or invalid required classes.
2. Missing required annotation payloads for objects that must carry them.
3. Wrong keypoint counts for roll or clamp annotations.
4. Invalid visibility or occlusion semantics where the manual requires them.
5. Invalid polygon geometry.
6. Merged roll instances that violate per-instance labeling rules.
7. Missing mandatory attributes.
8. Attribute/class/schema inconsistencies.
9. Export referential-integrity failures.

### Advisory findings

The v2 strategy should define the following as advisory unless promoted later:

1. Distribution imbalance.
2. Edge-case prevalence drift.
3. Heavy blur prevalence spikes.
4. Temporary metric-threshold misses before QA sign-off.

### Minimum failure artifact content

Each blocking failure should report at minimum:

1. Rule ID.
2. Image or frame identifier.
3. Annotation or object identifier.
4. Expected condition.
5. Actual violation.
6. Recommended correction.

## Requirement-to-Test Traceability Design

The v2 strategy should include a first-class matrix that maps manual requirements to impacted tests.

### Matrix columns

1. Rule ID.
2. Manual section.
3. Rule summary.
4. Blocking or advisory level.
5. Current or proposed test file.
6. Current or proposed test scope.
7. Marker.
8. CI stage.

### Initial mapping targets

The matrix should explicitly cover these repository files:

1. `tests/prh/test_annotation_export.py`
2. `tests/prh/test_prelabeling.py`
3. `tests/prh/test_training_pipeline.py`
4. `tests/prh/test_model_evaluation.py`
5. `tests/prh/test_frame_extraction.py`
6. `tests/prh/test_e2e_pipeline.py`

### Expected mapping direction

The design assumes most manual rules will map to annotation export validation first, with selective spillover into pre-label, training, evaluation, and end-to-end tests.

## Existing Repository Constraints

Current marker configuration in `tests/pytest.ini` defines only:

1. `smoke`
2. `critical`
3. `slow`
4. `prh`

The current PRH tests still reflect older taxonomy assumptions such as:

1. `paper_roll`
2. `clamp_single`
3. `clamp_multi`
4. `clamp_aligned`
5. `clamp_misaligned`

The v2 strategy therefore needs to do two things clearly:

1. Define the manual-aligned target state.
2. Show how the current test suite maps forward to that target state.

## Proposed Marker Model

The v2 strategy should propose fine-grained markers as an extension to the current marker set, not as a breaking replacement.

### Proposed new markers

1. `annotation_critical`
2. `annotation_advisory`
3. `schema`
4. `geometry`
5. `attributes`
6. `edgecase`
7. `quality_temp_gate`

### Marker intent

1. `annotation_critical`: hard blockers before training.
2. `annotation_advisory`: useful reporting checks that do not block progression.
3. `schema`: COCO structure, category, keypoint, and reference checks.
4. `geometry`: polygon, bbox, and spatial checks.
5. `attributes`: attribute completeness and consistency checks.
6. `edgecase`: manual-defined difficult scenario coverage.
7. `quality_temp_gate`: temporary numeric model-quality checks pending QA sign-off.

## CI Gate Proposal

### Pull request gate

Run only fast blocking checks, primarily annotation integrity checks.

Expected emphasis:

1. Schema validity.
2. Keypoint-count and class-schema validity.
3. Polygon and mask integrity.
4. Mandatory attribute completeness.

### Main branch gate

Run the full blocking annotation suite plus integration checks.

Expected emphasis:

1. Export integrity.
2. Handoff integrity.
3. Split integrity.
4. Broader dataset consistency.

### Nightly and pre-release gate

Run the full PRH suite, including temporary model-threshold checks.

Policy:

1. Temporary metric thresholds are reported.
2. Temporary metric thresholds do not become mandatory release blockers until QA sign-off is recorded in policy.

## Testing Strategy Content Expectations for V2

The v2 document should explicitly encode manual-driven validation for:

1. Forklift bounding box class semantics.
2. Per-roll instance separation.
3. Four roll keypoints and occlusion handling.
4. Roll polygon boundary rules.
5. Multi-roll load behavior.
6. Clamp class and arm-count mapping.
7. Clamp keypoint ordering and occlusion rules.
8. Clamp mask inclusion and exclusion rules.
9. Mandatory and conditional CVAT attributes.
10. Edge cases: overlapping rolls, foreshortened rolls, motion blur, multiple forklifts, damaged or half-rolls.

## Risks and Tradeoffs

### Benefits of the chosen approach

1. Lower review risk than a full document restructure.
2. Clear audit trail between v1 and v2.
3. Preserves familiar navigation while correcting outdated logic.
4. Makes current test-suite gaps visible without requiring immediate code implementation.

### Risks

1. Some manual rules may not be directly inferable from exported COCO alone and may need strategy notes that distinguish exporter validation from visual annotation review.
2. Some current tests assume class names and metrics from the old strategy, so the v2 strategy must make the migration path explicit.
3. Numeric model thresholds may appear more final than intended unless the temporary-governance language is very explicit.

### Mitigations

1. Mark export-checkable versus process-checked rules separately in the strategy.
2. Use a version delta section to highlight taxonomy and rule migrations.
3. Repeat the temporary-threshold sign-off rule in both the quality-gate and CI sections.

## Acceptance Criteria for This Design

This design is considered complete when:

1. A new versioned PRH strategy file is defined.
2. The new manual is established as the only authority.
3. Traceability to existing PRH tests is part of the strategy design.
4. Marker and CI proposals are included.
5. Temporary numeric-threshold governance is explicit.
6. The existing strategy remains preserved as a historical baseline.

## Next Step After User Review

After the user reviews and approves this spec, the next skill to invoke is the writing-plans skill to produce the implementation plan for creating the v2 strategy document and related updates.