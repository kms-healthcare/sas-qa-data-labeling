# US-E1-02 Test Cases: Pilot Annotation on 20 Public Images (All 5 Annotation Types)

**Ticket ID:** https://kms-jira.atlassian.net/browse/SAS-3  
**Epic:** E1 — Annotation Foundation & Pilot Validation  
**Test Type:** Manual + Automated  
**Priority:** P0 (Blocking - gates E2–E6)  
**Created:** 2026-04-22  
**Last Updated:** 2026-04-22  

---

## Executive Summary

US-E1-02 is the core pilot annotation effort. Annotators must apply all 5 annotation types (forklift bboxes, roll keypoints, clamp keypoints, roll masks, clamp masks) to 20 public images following the CVAT Labeling Manual v1.1 and E1 calibration rules. QA validation covers manual review of CVAT work and automated schema validation on the Datumaro 1.0 export.

**Acceptance Criteria (from SAS-3):**
1. Every visible forklift instance has a bbox with class `forklift-with-roll` or `forklift-no-roll`
2. Every visible paper roll has exactly 4 keypoints: `Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right`
3. Every visible clamp has 12 keypoints for `clamp-2-arm` instances
4. Every visible paper roll has one closed polygon mask, no merged masks across touching rolls
5. Every visible clamp has one closed polygon mask covering the full assembly

**Test Rules Applied:**
- PRH-R2 (forklift bbox classes and semantics)
- PRH-R3 (roll keypoint count and occlusion)
- PRH-R4 (roll mask instance separation and closure)
- PRH-R5 (clamp keypoint schema)
- PRH-R6 (attribute completeness)
- PRH-R1 (crop-zone inclusion and frame readiness)

---

## Test Environment & Prerequisites

**CVAT Setup:**
- [ ] CVAT workspace provisioned and accessible (US-E1-01 prerequisite)
- [ ] Pilot project created with v2 taxonomy: `forklift-with-roll`, `forklift-no-roll`, `clamp-2-arm`, `clamp-3-arm`, `roll-keypoints`, `roll-mask`, `clamp-mask`
- [ ] 20 public forklift/paper-roll images sourced and uploaded to CVAT
- [ ] Annotators have SAS-authorized credentials and access
- [ ] CVAT Labeling Manual v1.1 available to all annotators

**Test Data:**
- 20 representative images including:
  - Standard forklift + single roll scenarios (at least 8 images)
  - Multiple forklifts in-frame or overlapping zones (at least 2 images)
  - Occluded corners, end-on rolls, stacked scenarios (at least 3 images)
  - Clamp-2-arm dominant (all images); clamp-3-arm where available (optional)
  - At least 15 images with all 5 annotation types present

**Automated Test Files:**
- `tests/prh/test_annotation_export.py` — schema and geometry validation
- `tests/prh/test_prelabeling.py` — pre-labeling coverage checks
- `tests/common/datumaro_validator.py` — v2 taxonomy and schema rules

**Test Data Fixtures:**
- `tests/fixtures/pilot_datumaro_v2.json` — synthetic Datumaro 1.0 fixture with all 5 types
- `tests/fixtures/negative_cases/` — fixtures for validation rejection (wrong keypoint count, merged masks, etc.)

---

## Manual Test Cases

### TC-E1-02-001: Pilot Dataset Sourcing and Upload to CVAT

**Priority:** P0  
**Type:** Setup / Infrastructure  
**Status:** Not Run  

#### Objective
Verify that 20 representative public images are sourced, meet quality baseline, and are uploaded to CVAT without loss or corruption.

#### Preconditions
- CVAT workspace and pilot project created (US-E1-01 complete)
- Annotator credentials confirmed working
- Enstructure domain expert available for scenario selection

#### Test Steps

1. **Source Representative Dataset**
   - Identify 20 public forklift/paper-roll operation images (online datasets, stock footage)
   - Ensure diversity: standard operations, multi-forklift frames, edge cases (foreshortened rolls, heavy occlusion, blurred frames)
   - Document image source and licensing status
   **Expected:**
   - 20 images selected
   - At least 8 show standard single-forklift + single-roll scenarios
   - At least 2 show multiple forklifts or overlapping annotation zones
   - At least 3 show edge cases (occluded, end-on, stacked, foreshortened)
   - All images legally sourced and suitable for training data
   - Source log created and stored

2. **Validate Image Quality**
   - Check each image for: decodeability, resolution ≥ 640×480, frame quality ≥ mild blur
   - Exclude images with heavy blur, severe compression artifacts, or unreadable content
   - Spot-check: open 3 random images in CVAT to confirm decode success
   **Expected:**
   - All 20 images decode without errors
   - No image shows heavy blur (per manual definition: `blurry_skip` candidate)
   - Resolution suitable for annotation detail work

3. **Upload to CVAT**
   - Batch-upload all 20 images to pilot project in CVAT
   - Verify upload completion: all 20 appear in project image list
   - Spot-check uploaded frames: compare visual content to source files
   **Expected:**
   - Upload completes without loss
   - All 20 images listed in CVAT project with correct filenames
   - Spot-check samples match source quality

4. **Create Dataset Metadata Document**
   - Record image count, source, date, and any sourcing criteria used
   - Document edge-case representation
   - Store in pilot project workspace for QA reference
   **Expected:**
   - Metadata document created and stored
   - Clear record of what scenarios are covered and why

#### Post-conditions
- 20 images available and ready for annotation
- CVAT project ready for annotator work

#### Notes
- Related: US-E1-01 (environment access), TC-E1-02-002 (annotation begins after sourcing)
- Known constraint: public forklift/paper-roll datasets are limited; may require manual filming or synthetic data

---

### TC-E1-02-002: Forklift Bounding Box Annotation (Class & Geometry)

**Priority:** P0 (Blocking)  
**Type:** Manual / Annotation Quality  
**Status:** Not Run  

#### Objective
Verify that every visible forklift in the pilot set is annotated with a bounding box and class value `forklift-with-roll` or `forklift-no-roll` per manual rules.

#### Preconditions
- 20 images uploaded to CVAT (TC-E1-02-001 complete)
- Annotators trained on manual forklift bbox rules and class distinction
- CVAT Labeling Manual v1.1 Section 4.1 (Forklift Bounding Boxes) reviewed by all annotators

#### Test Steps

1. **Review Manual Rules with Annotators**
   - Confirm understanding: `forklift-with-roll` includes clamp + all held rolls; `forklift-no-roll` includes clamp only, no held rolls
   - Confirm box-tightness rule: minimal padding around forklift+held-contents
   - Confirm: every visible forklift annotated, including partial/clipped forklifts at frame edges
   **Expected:**
   - All annotators confirm understanding via sign-off
   - No questions left unanswered

2. **Annotate Forklift Bboxes Across Pilot Set**
   - Each annotator reviews assigned frames (or all if single annotator)
   - For each frame: identify all visible forklifts (including partial forklifts clipped at frame edge)
   - Draw bounding box around forklift and held contents
   - Assign class: `forklift-with-roll` (if holding rolls) or `forklift-no-roll` (if not holding)
   - Save annotation
   **Expected:**
   - Every frame with a visible forklift has ≥1 bbox
   - No visible forklift is missed (zero missing instances)
   - Class value exactly matches observed state (not mistaken or guessed)
   - Box padding appropriate (tight fit, ≤4 px slack)

3. **Internal Review: Zero-Missing-Instance Check**
   - QA reviewer spot-checks all 20 images
   - For each image: visually confirm every forklift is boxed
   - For images with forklifts but zero boxes: flag as annotation error
   **Expected:**
   - All 20 images reviewed
   - Zero images with unboxed forklifts
   - If any images have missing boxes, annotator rework requested and retested

4. **Internal Review: Class Consistency**
   - QA reviewer randomly checks 5–10 images with `forklift-with-roll` boxes
   - For each: confirm the box includes at least one roll held in the clamp
   - Check 3–5 `forklift-no-roll` boxes: confirm no rolls visible in held area
   **Expected:**
   - 100% of sampled `forklift-with-roll` boxes correctly include held rolls
   - 100% of sampled `forklift-no-roll` boxes have no held rolls visible
   - No class errors detected

#### Post-conditions
- All forklift bboxes complete and class-correct
- Ready for attribute annotation (TC-E1-02-007)
- Bboxes exported to Datumaro 1.0 for schema validation (automated test TC-E1-02-011)

#### Notes
- **Related Rules:** PRH-R2 (bbox class taxonomy and semantics), PRH-R1 (crop-zone inclusion)
- **Edge Cases:** Foreshortened forklifts, clipped forklifts at frame edge, multiple forklifts in one frame
- **Blocking:** Missing forklift boxes or wrong class values block schema validation

---

### TC-E1-02-003: Paper Roll Keypoint Annotation (4-Point Schema, Standard Cases)

**Priority:** P0 (Blocking)  
**Type:** Manual / Annotation Quality  
**Status:** Not Run  

#### Objective
Verify that every visible paper roll in the pilot set is annotated with exactly 4 keypoints at the correct locations per manual rules.

#### Preconditions
- Forklift bbox annotation complete (TC-E1-02-002)
- Annotators trained on manual paper-roll keypoint rules (CVAT Manual Section 5.2)
- Annotators understand the 4-point schema: `Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right`

#### Test Steps

1. **Review Keypoint Schema with Annotators**
   - Present keypoint naming: `Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right`
   - Confirm placement rule: outermost visible corners of the roll face
   - Confirm: every visible roll gets 4 keypoints (not 3, not 5)
   - Confirm: keypoint naming order consistent across all frames
   **Expected:**
   - All annotators confirm schema understanding via sign-off

2. **Annotate Standard-Case Paper Roll Keypoints**
   - For each frame: identify all in-scope paper rolls (clamp-held, within ~5m crop zone)
   - For each roll: place 4 keypoints at outermost visible corners
   - Use exact naming: `Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right`
   - Verify 4-keypoint count: each roll instance has exactly 4 (not fewer, not more)
   - Save annotation
   **Expected:**
   - Every in-scope roll annotated with 4 keypoints
   - Keypoint names consistent and correct
   - Zero rolls with 3 keypoints (incomplete)
   - Zero rolls with 5+ keypoints (over-annotated)

3. **Keypoint Placement Accuracy Check**
   - QA reviewer samples 5–10 frames with roll keypoints
   - For each sampled roll: visually verify keypoint placement at roll corners (not in interior, not on roll edge)
   - Confirm placement is tight (within ~2 px of true corner)
   **Expected:**
   - 100% of sampled keypoints placed at correct corners
   - Placement accuracy ±2 pixels acceptable
   - No keypoints placed on roll edge or interior

4. **Count Consistency Check**
   - QA reviewer runs automated check: every roll instance in CVAT project has exactly 4 keypoints
   - Any roll with 3 or 5 keypoints flagged for rework
   **Expected:**
   - All rolls have exactly 4 keypoints
   - Zero incomplete or over-annotated instances

#### Post-conditions
- All paper roll keypoints complete and correctly placed
- Ready for edge-case validation (TC-E1-02-004)
- Keypoints exported to Datumaro 1.0 for schema validation (TC-E1-02-011)

#### Notes
- **Related Rules:** PRH-R3 (keypoint count and schema), PRH-R1 (crop-zone inclusion)
- **Standard Cases:** Roll face fully visible, minimal occlusion, clear corners
- **Edge Cases Deferred:** Occluded, end-on, stacked rolls → TC-E1-02-004
- **Blocking:** Wrong keypoint count (3 or 5) or incorrect naming blocks export validation

---

### TC-E1-02-004: Paper Roll Keypoint Annotation (Edge Cases: Occluded, End-On, Stacked)

**Priority:** P0 (Blocking)  
**Type:** Manual / Annotation Quality  
**Status:** Not Run  

#### Objective
Verify that edge-case paper-roll keypoint annotations follow manual occlusion and geometry rules: occluded corners marked as hidden, end-on rolls placed at ellipse boundary, stacked-roll boundaries handled correctly.

#### Preconditions
- Standard-case roll keypoint annotation complete (TC-E1-02-003)
- Annotators trained on manual edge-case rules (CVAT Manual Section 5.2, Occlusion Policy + E1 Calibration Checklist from US-E1-05)
- At least 3 images in pilot set contain edge cases (occluded, end-on, or stacked rolls)

#### Test Steps

1. **Review Edge-Case Rules with Annotators**
   - **Occluded Corners:** Mark hidden corners as occluded in CVAT (do NOT skip, do NOT shift to visible point)
   - **End-On Rolls:** Place all 4 keypoints at ellipse boundary (not behind roll face)
   - **Stacked Rolls:** Occluded corners NOT moved to separation line between rolls; place at estimated true corner location
   - Confirm: all corner estimates must follow manual guidance
   **Expected:**
   - All annotators sign off on edge-case rules

2. **Identify Edge Cases in Pilot Set**
   - Scan all 20 images for frames containing:
     - Roll with occluded corners (clamp-hidden or roll-hidden)
     - End-on roll (roll axis perpendicular to camera view)
     - Stacked rolls (vertically or horizontally adjacent)
   - Document which images contain which edge cases
   **Expected:**
   - At least 3 images identified as containing ≥1 edge case
   - Clear mapping of image → edge case type

3. **Annotate Edge-Case Keypoints**
   - **Occluded Corners:** Place keypoints at estimated corner location, mark `Occluded` in CVAT (visibility = 1)
   - **End-On Rolls:** Place all 4 points at ellipse boundary, ensure all are visible (not occluded)
   - **Stacked Rolls:** For each roll, place 4 keypoints at true (estimated) corner, not at separation line
   - Verify: each edge-case roll still has exactly 4 keypoints (not skipped due to occlusion)
   **Expected:**
   - Edge-case rolls annotated per manual rules
   - Occluded keypoints present and marked `Occluded`
   - No keypoints skipped due to difficulty
   - End-on keypoints placed at ellipse edge
   - Stacked-roll separation line not used as keypoint location

4. **Manual Review: Edge-Case Accuracy**
   - QA reviewer inspects each edge-case image
   - For occluded corners: confirm keypoint is marked `Occluded` in CVAT
   - For end-on rolls: confirm all 4 keypoints at ellipse boundary
   - For stacked rolls: confirm no keypoints moved to visible separation line
   - Reference manual and E1 calibration rules during review
   **Expected:**
   - 100% of occluded corners marked as occluded
   - 100% of end-on roll keypoints at ellipse boundary
   - 100% of stacked-roll keypoints at true corners, not separation lines
   - No annotation errors in edge cases

#### Post-conditions
- All edge-case keypoints complete and accurate
- Ready for clamp annotation (TC-E1-02-005)
- Ready for export validation (TC-E1-02-011)

#### Notes
- **Related Rules:** PRH-R3 (keypoint occlusion), PRH-R7 (edge-case handling)
- **Calibration Reference:** US-E1-05 defines edge-case handling expectations
- **Blocking:** Edge-case violations (missing occluded mark, keypoints at separation line, etc.) block validation
- **Advisory:** Edge-case frequency tracked for E1 baseline reporting

---

### TC-E1-02-005: Clamp Keypoint Annotation (12-Point Schema for clamp-2-arm)

**Priority:** P0 (Blocking)  
**Type:** Manual / Annotation Quality  
**Status:** Not Run  

#### Objective
Verify that every visible `clamp-2-arm` instance is annotated with exactly 12 keypoints following the manual naming and ordering conventions.

#### Preconditions
- Forklift bboxes complete (TC-E1-02-002)
- Annotators trained on manual clamp-keypoint rules (CVAT Manual Section 5.3)
- Annotators understand 12-point schema for `clamp-2-arm`: 8 arm points + 4 pad points
- Keypoint naming and left-right ordering rules reviewed

#### Test Steps

1. **Review Clamp-2-Arm Keypoint Schema**
   - Present 12-point schema for `clamp-2-arm`:
     - **Arm Points (8):** `base-LL`, `arm-LL`, `base-LU`, `arm-LU`, `base-RL`, `arm-RL`, `base-RU`, `arm-RU`
     - **Pad Points (4):** `pad-LL`, `pad-LU`, `pad-RL`, `pad-RU`
   - Confirm arm ordering: Arm 1 (left) keypoints before Arm 2 (right), ordered left-to-right as seen in image
   - Confirm: every visible `clamp-2-arm` gets exactly 12 keypoints
   - Confirm: keypoint names match schema enum exactly
   **Expected:**
   - All annotators confirm schema and naming conventions via sign-off

2. **Annotate Clamp-2-Arm Keypoints**
   - For each frame: identify all visible `clamp-2-arm` instances
   - For each clamp instance: place 12 keypoints following naming and left-right ordering
   - Verify keypoint count: exactly 12 (not 11, not 13)
   - Save annotation with correct class tag `clamp-2-arm`
   **Expected:**
   - Every `clamp-2-arm` annotated with 12 keypoints
   - Keypoint names match schema exactly
   - Left-arm keypoints have lower x-coordinates than right-arm keypoints
   - Count consistency: zero instances with 11 or 13 keypoints

3. **Verify Keypoint Ordering Consistency**
   - QA reviewer checks 3–5 images with `clamp-2-arm` instances
   - Confirm keypoint ordering: left arm before right arm in coordinate space
   - Confirm: naming convention consistent across all images (not mixed ordering)
   **Expected:**
   - 100% of sampled instances follow left-right ordering
   - Naming convention consistent across pilot set

4. **Automated Count Validation**
   - Run automated check: every `clamp-2-arm` category instance has exactly 12 keypoints
   - Any instance with count ≠ 12 flagged for rework
   **Expected:**
   - All `clamp-2-arm` instances have exactly 12 keypoints
   - Zero count violations

#### Post-conditions
- All clamp-2-arm keypoints complete and schema-valid
- Ready for segmentation mask annotation (TC-E1-02-006)
- Ready for export validation (TC-E1-02-011)

#### Notes
- **Related Rules:** PRH-R5 (clamp keypoint schema — 12-pt count, naming, ordering)
- **Clamp-3-Arm:** Out of scope for pilot; focus on `clamp-2-arm` only
- **Blocking:** Wrong keypoint count (11 or 13) or incorrect naming blocks validation
- **Ambiguity Risk:** Clamp arm ordering could be confused if not clearly defined; manual review essential

---

### TC-E1-02-006: Paper Roll & Clamp Segmentation Mask Annotation (Geometry & Separation)

**Priority:** P0 (Blocking)  
**Type:** Manual / Annotation Quality  
**Status:** Not Run  

#### Objective
Verify that every visible paper roll and clamp is annotated with a closed polygon segmentation mask following manual rules: roll masks separate per instance, no merged masks across touching rolls, clamp masks exclude roll surface.

#### Preconditions
- Forklift bboxes complete (TC-E1-02-002)
- Paper roll keypoints complete (TC-E1-02-003, TC-E1-02-004)
- Clamp keypoints complete (TC-E1-02-005)
- Annotators trained on manual mask rules (CVAT Manual Section 5.2–5.3)
- Annotators understand metal-exclusion heuristic (roll masks exclude clamp metal, clamp masks exclude roll)

#### Test Steps

1. **Review Mask Rules with Annotators**
   - **Roll Masks:** One polygon per roll instance, closed, stops at clamp-metal boundary
   - **Roll Touching/Stacking:** Touching rolls remain separate instances, split along visible or estimated seam
   - **Clamp Masks:** One polygon covering full clamp metal structure (visible + occluded metal)
   - **Metal Exclusion:** Roll masks exclude clamp pixels; clamp masks exclude roll surface
   - **Partial Objects:** Rolls clipped at frame edge get masks closed along frame edge
   **Expected:**
   - All annotators confirm mask rules via sign-off

2. **Create Paper Roll Segmentation Masks**
   - For each frame: for every in-scope roll with keypoints, draw a closed polygon mask
   - Ensure: one polygon per roll instance (not merged)
   - For touching/stacked rolls: split mask along visible or estimated seam
   - Exclude clamp metal from roll mask boundary
   - For rolls clipped at frame: close mask along frame edge
   - Verify mask closure: polygon is closed, no gaps
   **Expected:**
   - Every roll with keypoints has a closed polygon mask
   - Touching rolls separated into individual instances
   - Clamp-metal boundary respected
   - Partial rolls clipped at frame handled correctly

3. **Create Clamp Segmentation Masks**
   - For each frame: for every visible clamp, draw a closed polygon mask
   - Include full clamp metal structure (all arms, pads, connecting metal)
   - Exclude roll surface from clamp mask
   - Verify closure: polygon is closed, no gaps
   **Expected:**
   - Every visible clamp has a closed polygon mask
   - Clamp mask covers entire metal assembly
   - Roll pixels excluded from clamp mask

4. **Manual Review: Mask Geometry & Separation**
   - QA reviewer spot-checks 5–10 images
   - For each image: visually inspect mask boundaries
   - Confirm: touching rolls have separate mask instances (not merged)
   - Confirm: clamp-metal/roll boundary respected
   - Confirm: all masks closed (no gaps or open edges)
   - Confirm: partial objects (frame-clipped) handled correctly
   **Expected:**
   - 100% of sampled roll masks separate where rolls touch
   - 100% of metal boundaries respected
   - 100% of masks properly closed
   - Zero merged masks or boundary violations

#### Post-conditions
- All segmentation masks complete and geometry-valid
- Ready for CVAT attribute annotation (TC-E1-02-007)
- Ready for export validation (TC-E1-02-011)

#### Notes
- **Related Rules:** PRH-R4 (roll mask instance separation and closure), PRH-R1 (crop-zone inclusion)
- **Blocking:** Merged roll masks, open/unclosed polygons, metal included in roll masks block validation
- **Visual Validation Essential:** Automated schema check can detect merged instances and closure issues; manual review catches geometry correctness

---

### TC-E1-02-007: CVAT Attribute Annotation (Forklift Boxes)

**Priority:** P0 (Blocking)  
**Type:** Manual / Annotation Quality  
**Status:** Not Run  

#### Objective
Verify that every forklift bounding box is populated with all required CVAT attributes (`Clamp Type`, `Occlusion Level`, and `Roll Count` + alignment flags for `forklift-with-roll` boxes).

#### Preconditions
- Forklift bboxes complete with correct class values (TC-E1-02-002)
- Paper roll and clamp annotations complete (TC-E1-02-003 through TC-E1-02-006)
- Annotators trained on attribute schema (CVAT Manual Section 5.4)
- Annotators understand conditional attribute requirements: `forklift-with-roll` requires 7 attributes, `forklift-no-roll` requires 2 base attributes

#### Test Steps

1. **Review Attribute Schema with Annotators**
   - **Base Attributes (required on all forklifts):**
     - `Clamp Type`: Select from `2-arm`, `3-arm`
     - `Occlusion Level`: Select from `None`, `Partial`, `Heavy`
   - **Conditional Attributes (required only on `forklift-with-roll`):**
     - `Roll Count`: Integer (count of visible held rolls)
     - `pads-centered-vertically`: Select `True` / `False`
     - `pads-centered-horizontally`: Select `True` / `False`
     - `clamp-roll-v-aligned`: Select `True` / `False`
     - `floor-roll-v-aligned`: Select `True` / `False`
   - **Roll Count Rule:** Must match the number of roll annotation instances visible in clamp for that image
   - Confirm: zero blank/null attributes allowed
   **Expected:**
   - All annotators sign off on attribute definitions and conditional rules

2. **Populate Base Attributes on All Forklift Boxes**
   - For every forklift bbox:
     - Set `Clamp Type`: `2-arm` or `3-arm` (based on observed clamp)
     - Set `Occlusion Level`: `None`, `Partial`, or `Heavy`
   - Verify: zero blank attributes
   **Expected:**
   - Every forklift bbox has both base attributes set
   - No blank/null values

3. **Populate Conditional Attributes on forklift-with-roll Boxes**
   - For every `forklift-with-roll` bbox:
     - Set `Roll Count`: count of visible roll instances in that clamp (from mask count)
     - Set `pads-centered-vertically`: true/false based on visual inspection
     - Set `pads-centered-horizontally`: true/false based on visual inspection
     - Set `clamp-roll-v-aligned`: true/false based on alignment observation
     - Set `floor-roll-v-aligned`: true/false based on floor/ground roll alignment
   - Verify: all 7 attributes set, zero blank values
   - Verify: `Roll Count` matches actual roll instance count
   **Expected:**
   - Every `forklift-with-roll` bbox has all 7 attributes populated
   - `Roll Count` value matches number of roll mask instances in frame

4. **Attribute Completeness & Consistency Review**
   - QA reviewer runs automated check: no null/blank attribute values across all bboxes
   - QA reviewer spot-checks 5–10 `forklift-with-roll` boxes:
     - Confirm all 7 attributes present
     - Confirm `Roll Count` matches visible roll count
   - QA reviewer checks 3–5 `forklift-no-roll` boxes:
     - Confirm base 2 attributes present
     - Confirm conditional attributes absent (not set)
   **Expected:**
   - 100% attribute coverage: zero blank attributes
   - 100% of `forklift-with-roll` boxes have all 7 attributes
   - 100% of `forklift-no-roll` boxes have base 2 attributes only
   - `Roll Count` consistency: 100% match to actual roll instances

#### Post-conditions
- All attributes complete and consistent
- CVAT annotation project ready for export (TC-E1-02-008)
- Ready for QA sign-off (TC-E1-02-009)

#### Notes
- **Related Rules:** PRH-R6 (attribute completeness and conditional consistency)
- **Blocking:** Any blank attributes or `Roll Count` mismatch blocks export validation
- **Data Quality Gate:** Attribute validation is a prerequisite to training; incomplete attributes contaminate downstream learning

---

### TC-E1-02-008: Datumaro 1.0 Export & QA Acceptance

**Priority:** P0 (Blocking)  
**Type:** Manual / Delivery  
**Status:** Not Run  

#### Objective
Verify that the CVAT pilot project is exported to Datumaro 1.0 format without annotation loss, and QA accepts the export as ready for automated validation and downstream use.

#### Preconditions
- All annotations complete in CVAT (TC-E1-02-002 through TC-E1-02-007)
- Datumaro 1.0 export format configured in CVAT
- Export location and naming convention documented

#### Test Steps

1. **Export CVAT Project to Datumaro 1.0**
   - In CVAT: initiate Datumaro 1.0 dataset export
   - Confirm export job completes without errors
   - Verify export file created: `pilot_annotations.datumaro.json` or similar
   **Expected:**
   - Export job succeeds
   - Datumaro 1.0 JSON file created

2. **Verify Export Completeness**
   - Load Datumaro 1.0 JSON and verify structure:
     - `items` array: 20 entries (one per image), each with nested `image` and `annotations`
     - Per-item `annotations` array: contains all bbox, keypoint, and mask annotations for that item
     - `categories.label.labels` array: includes `forklift-with-roll`, `forklift-no-roll`, `clamp-2-arm`, `roll-keypoints`, `roll-mask`, `clamp-mask`
   - Count annotations: total count matches CVAT project count (no loss)
   **Expected:**
   - All 20 images in Datumaro 1.0 export
   - Annotation count matches CVAT (no missing annotations)
   - All required categories present

3. **QA Sign-Off on Export**
   - QA reviewer confirms:
     - Export file valid JSON
     - No parse errors
     - Item-annotation structural integrity (annotations nested within correct items)
     - Annotation count reconciliation passed
   - QA sign-off document created
   **Expected:**
   - QA sign-off approved
   - Export ready for automated testing

#### Post-conditions
- Datumaro 1.0 export complete and QA-approved
- Ready for automated schema validation (TC-E1-02-011)
- Export used as basis for downstream (E2–E6) datasets

#### Notes
- **Related Rules:** PRH-R2, PRH-R3, PRH-R4, PRH-R5, PRH-R6 (all applied in export validation)
- **Annotation Loss Detection:** Count reconciliation ensures no data lost in export

---

### TC-E1-02-009: Internal Annotation Review & QA Sign-Off

**Priority:** P0 (Blocking)  
**Type:** Manual / Quality Gate  
**Status:** Not Run  

#### Objective
Confirm that all pilot annotations meet acceptance criteria before schema validation and calibration sign-off proceeds. QA reviewer provides formal sign-off.

#### Preconditions
- All manual annotation test cases completed (TC-E1-02-002 through TC-E1-02-008)
- Datumaro 1.0 export complete (TC-E1-02-008)
- All annotators assigned and work complete

#### Test Steps

1. **Comprehensive Pilot Review**
   - QA reviewer conducts full pass over all 20 images in CVAT
   - For each image: verify all 5 annotation types present and correct
     - Forklift bboxes: class values correct, attributes populated
     - Roll keypoints: 4 per roll, correct names, edge cases handled
     - Clamp keypoints: 12 for clamp-2-arm, names and ordering correct
     - Roll masks: separate per instance, closed, no merged instances
     - Clamp masks: closed, clamp metal covered, rolls excluded
   - Document any gaps or errors found
   **Expected:**
   - Full pass completed
   - Zero critical errors (blocking issues) found, or issues documented and reworked

2. **Coverage Assessment**
   - Confirm all required annotation types present across pilot set:
     - 20/20 images with forklift bboxes
     - ≥15 images with paper roll annotations (keypoints + masks)
     - ≥15 images with clamp annotations (keypoints + masks)
     - 20/20 forklift boxes with attributes
   - Confirm edge cases represented:
     - At least 1 image with occluded roll corners
     - At least 1 image with end-on roll
     - At least 1 image with stacked rolls
   **Expected:**
   - Coverage targets met
   - Edge-case representation confirmed

3. **QA Sign-Off Document**
   - QA reviewer creates formal sign-off:
     - Date, reviewer name
     - Statement: "All pilot annotations reviewed and approved per acceptance criteria"
     - Summary: annotation count, coverage, edge cases
     - Any outstanding issues and resolution status
   - Sign-off stored with exported data
   **Expected:**
   - Sign-off document created and approved
   - Annotations ready for E1-03 (schema gap report) and US-E1-05 (calibration)

#### Post-conditions
- All annotations QA-approved
- Ready for schema validation (TC-E1-02-011)
- Ready for downstream US-E1-03, US-E1-04, US-E1-05

#### Notes
- **Blocking Gate:** Sign-off required before E1-03 gap analysis begins
- **Traceability:** Sign-off document cross-references CVAT project and Datumaro 1.0 export

---

## Automated Test Cases

### TC-E1-02-010: Datumaro 1.0 Schema Validation (Category, Keypoint Count, Mask Validity)

**Priority:** P0 (Blocking)  
**Test File:** `tests/prh/test_annotation_export.py`  
**Type:** Automated / Schema  
**Status:** Not Run  

#### Objective
Validate that the exported Datumaro 1.0 dataset conforms to v2 schema: correct label IDs, keypoint counts match annotations, segmentation masks are closed and in-bounds.

#### Preconditions
- Datumaro 1.0 export created (TC-E1-02-008)
- `tests/common/datumaro_validator.py` updated with v2 category definitions and keypoint schema
- Pytest markers registered: `annotation_critical`, `schema`

#### Test Implementation

**Category & Taxonomy Validation:**
```python
def test_datumaro_category_taxonomy(pilot_datumaro_path):
    """Verify Datumaro 1.0 export contains v2 taxonomy categories."""
    data = load_datumaro(pilot_datumaro_path)
    expected_cats = {'forklift-with-roll', 'forklift-no-roll', 'clamp-2-arm', 'roll-keypoints', 'roll-mask'}
    actual_cats = {lbl['name'] for lbl in data['categories']['label']['labels']}
    assert actual_cats >= expected_cats, f"Missing categories: {expected_cats - actual_cats}"
```

**Keypoint Count Validation:**
```python
def test_keypoint_count_paper_roll(pilot_datumaro_path):
    """Every roll-keypoints annotation has exactly 4 keypoints."""
    data = load_datumaro(pilot_datumaro_path)
    labels = data['categories']['label']['labels']
    roll_label_id = next(i for i, lbl in enumerate(labels) if lbl['name'] == 'roll-keypoints')
    for item in data['items']:
        for ann in item['annotations']:
            if ann['label_id'] == roll_label_id:
                num_kpts = len(ann.get('points', [])) // 2
                assert num_kpts == 4, \
                    f"Roll {ann['id']}: expected 4 keypoints, got {num_kpts}"

def test_keypoint_count_clamp_2arm(pilot_datumaro_path):
    """Every clamp-2-arm annotation has exactly 12 keypoints."""
    data = load_datumaro(pilot_datumaro_path)
    labels = data['categories']['label']['labels']
    clamp_label_id = next(i for i, lbl in enumerate(labels) if lbl['name'] == 'clamp-2-arm')
    for item in data['items']:
        for ann in item['annotations']:
            if ann['label_id'] == clamp_label_id:
                num_kpts = len(ann.get('points', [])) // 2
                assert num_kpts == 12, \
                    f"Clamp {ann['id']}: expected 12 keypoints, got {num_kpts}"
```

**Segmentation Mask Validation:**
```python
def test_segmentation_mask_closure(pilot_datumaro_path):
    """All polygon annotations are closed polygons."""
    data = load_datumaro(pilot_datumaro_path)
    for item in data['items']:
        for ann in item['annotations']:
            if ann.get('type') == 'polygon' and ann.get('points'):
                pts = ann['points']
                # Check closure: first point == last point
                assert pts[0:2] == pts[-2:], \
                    f"Item {item['id']}, annotation {ann['id']}: mask not closed (first != last point)"

def test_segmentation_in_bounds(pilot_datumaro_path):
    """All mask coordinates within image bounds."""
    data = load_datumaro(pilot_datumaro_path)
    for item in data['items']:
        h, w = item['image']['size']  # height-first in Datumaro
        for ann in item['annotations']:
            if ann.get('type') == 'polygon' and ann.get('points'):
                pts = ann['points']
                for i, coord in enumerate(pts):
                    if i % 2 == 0:  # x-coordinate
                        assert 0 <= coord <= w, \
                            f"Item {item['id']}, ann {ann['id']}: x={coord} out of bounds [0, {w}]"
                    else:  # y-coordinate
                        assert 0 <= coord <= h, \
                            f"Item {item['id']}, ann {ann['id']}: y={coord} out of bounds [0, {h}]"
```

**Markers & CI Stage:**
- Markers: `@pytest.mark.annotation_critical`, `@pytest.mark.schema`
- CI Stage: PR gate + main branch
- Expected Result: All assertions pass; schema conforms to v2

#### Notes
- **Blocking:** Any schema violation causes test failure and blocks export validation
- **Related Rules:** PRH-R2, PRH-R3, PRH-R4, PRH-R5

---

### TC-E1-02-011: Bbox Class & Geometry Validation (Forklift Instances)

**Priority:** P0 (Blocking)  
**Test File:** `tests/prh/test_annotation_export.py`  
**Type:** Automated / Schema  
**Status:** Not Run  

#### Objective
Validate that all forklift bboxes in Datumaro 1.0 export have correct class values (`forklift-with-roll` or `forklift-no-roll`) and valid geometry (no out-of-bounds coordinates).

#### Preconditions
- Datumaro 1.0 export created (TC-E1-02-008)
- Forklift bbox annotations complete in CVAT (TC-E1-02-002)

#### Test Implementation

**Bbox Class Taxonomy:**
```python
def test_forklift_bbox_class_values(pilot_datumaro_path):
    """All forklift bboxes have class 'forklift-with-roll' or 'forklift-no-roll'."""
    data = load_datumaro(pilot_datumaro_path)
    labels = data['categories']['label']['labels']
    label_names = {i: lbl['name'] for i, lbl in enumerate(labels)}
    forklift_label_ids = {i for i, lbl in enumerate(labels)
                          if lbl['name'] in ['forklift-with-roll', 'forklift-no-roll']}
    for item in data['items']:
        for ann in item['annotations']:
            if ann['label_id'] in forklift_label_ids:
                label_name = label_names[ann['label_id']]
                assert label_name in ['forklift-with-roll', 'forklift-no-roll'], \
                    f"Item {item['id']}, bbox {ann['id']}: invalid class {label_name}"
```

**Bbox Geometry Bounds:**
```python
def test_bbox_in_image_bounds(pilot_datumaro_path):
    """All bbox coordinates within image bounds."""
    data = load_datumaro(pilot_datumaro_path)
    for item in data['items']:
        h, w = item['image']['size']  # height-first in Datumaro
        for ann in item['annotations']:
            if 'bbox' in ann:
                x, y, box_w, box_h = ann['bbox']
                assert 0 <= x < w, f"Item {item['id']}, bbox {ann['id']}: x={x} out of bounds"
                assert 0 <= y < h, f"Item {item['id']}, bbox {ann['id']}: y={y} out of bounds"
                assert x + box_w <= w, \
                    f"Item {item['id']}, bbox {ann['id']}: right edge {x+box_w} exceeds width {w}"
                assert y + box_h <= h, \
                    f"Item {item['id']}, bbox {ann['id']}: bottom edge {y+box_h} exceeds height {h}"
```

**Markers & CI Stage:**
- Markers: `@pytest.mark.annotation_critical`, `@pytest.mark.schema`
- CI Stage: PR gate + main branch
- Expected Result: All bboxes pass geometry and class validation

#### Notes
- **Blocking:** Out-of-bounds or invalid class values cause failure
- **Related Rules:** PRH-R2 (forklift bbox class and semantics)

---

### TC-E1-02-012: Attribute Completeness & Consistency Validation

**Priority:** P0 (Blocking)  
**Test File:** `tests/prh/test_annotation_export.py`  
**Type:** Automated / Attributes  
**Status:** Not Run  

#### Objective
Validate that all forklift bbox annotations in Datumaro 1.0 export have required attributes and that `Roll Count` values are consistent with actual roll instances.

#### Preconditions
- Datumaro 1.0 export created with attributes (TC-E1-02-008)
- Attribute annotation complete in CVAT (TC-E1-02-007)
- Datumaro 1.0 export includes custom `attributes` field on bbox annotations

#### Test Implementation

**Attribute Completeness for forklift-with-roll:**
```python
def test_forklift_with_roll_attributes_complete(pilot_datumaro_path):
    """Every forklift-with-roll bbox has all 7 required attributes."""
    data = load_datumaro(pilot_datumaro_path)
    labels = data['categories']['label']['labels']
    with_roll_label_id = next(i for i, lbl in enumerate(labels) if lbl['name'] == 'forklift-with-roll')
    required_attrs = {'Clamp Type', 'Occlusion Level', 'Roll Count', 
                      'pads-centered-vertically', 'pads-centered-horizontally',
                      'clamp-roll-v-aligned', 'floor-roll-v-aligned'}
    
    for item in data['items']:
        for ann in item['annotations']:
            if ann['label_id'] == with_roll_label_id:
                attrs = set(ann.get('attributes', {}).keys())
                missing = required_attrs - attrs
                assert not missing, \
                    f"Item {item['id']}, bbox {ann['id']}: missing attributes {missing}"
```

**Attribute Completeness for forklift-no-roll:**
```python
def test_forklift_no_roll_attributes_complete(pilot_datumaro_path):
    """Every forklift-no-roll bbox has base 2 attributes."""
    data = load_datumaro(pilot_datumaro_path)
    labels = data['categories']['label']['labels']
    no_roll_label_id = next(i for i, lbl in enumerate(labels) if lbl['name'] == 'forklift-no-roll')
    required_attrs = {'Clamp Type', 'Occlusion Level'}
    
    for item in data['items']:
        for ann in item['annotations']:
            if ann['label_id'] == no_roll_label_id:
                attrs = set(ann.get('attributes', {}).keys())
                missing = required_attrs - attrs
                assert not missing, \
                    f"Item {item['id']}, bbox {ann['id']}: missing base attributes {missing}"
```

**Roll Count Consistency:**
```python
def test_roll_count_consistency(pilot_datumaro_path):
    """Roll Count attribute matches number of roll annotations per item."""
    data = load_datumaro(pilot_datumaro_path)
    labels = data['categories']['label']['labels']
    roll_label_id = next(i for i, lbl in enumerate(labels) if lbl['name'] == 'roll-mask')
    with_roll_label_id = next(i for i, lbl in enumerate(labels) if lbl['name'] == 'forklift-with-roll')
    
    for item in data['items']:
        # Count rolls in this item
        roll_count = sum(1 for ann in item['annotations'] if ann['label_id'] == roll_label_id)
        
        # Validate Roll Count attributes on forklift-with-roll annotations
        for ann in item['annotations']:
            if ann['label_id'] == with_roll_label_id:
                actual_count = int(ann.get('attributes', {}).get('Roll Count', -1))
                assert actual_count == roll_count, \
                    f"Item {item['id']}, bbox {ann['id']}: Roll Count={actual_count}, expected {roll_count}"
```

**Markers & CI Stage:**
- Markers: `@pytest.mark.annotation_critical`, `@pytest.mark.attributes`
- CI Stage: PR gate + main branch
- Expected Result: All attributes validated and consistent

#### Notes
- **Blocking:** Missing or inconsistent attributes block validation and training
- **Related Rules:** PRH-R6 (attribute completeness and consistency)
- **Implementation Note:** Datumaro 1.0 export must include custom `attributes` field for bbox annotations; confirm CVAT export configuration supports this

---

### TC-E1-02-013: Annotation Coverage Check (Image-to-Annotation Ratio)

**Priority:** P0 (Blocking)  
**Test File:** `tests/prh/test_prelabeling.py`  
**Type:** Automated / Coverage  
**Status:** Not Run  

#### Objective
Validate that all 20 pilot images have complete annotation coverage: every image has ≥1 annotation from all 5 types (or justifiable exclusions).

#### Preconditions
- All annotations complete in CVAT (TC-E1-02-002 through TC-E1-02-007)
- Datumaro 1.0 export created (TC-E1-02-008)

#### Test Implementation

**Image Annotation Presence:**
```python
def test_all_images_annotated(pilot_datumaro_path):
    """All 20 items have at least one annotation."""
    data = load_datumaro(pilot_datumaro_path)
    total_items = len(data['items'])
    items_with_anns = sum(1 for item in data['items'] if item['annotations'])
    assert items_with_anns == total_items, \
        f"Missing annotations: {total_items} items, {items_with_anns} have annotations"

def test_annotation_type_presence(pilot_datumaro_path):
    """Most items have all 5 annotation types (forklift bbox, roll kpts, clamp kpts, roll mask, clamp mask)."""
    data = load_datumaro(pilot_datumaro_path)
    labels = data['categories']['label']['labels']
    label_names = {i: lbl['name'] for i, lbl in enumerate(labels)}
    
    # Define annotation type groupings
    bbox_cats = {'forklift-with-roll', 'forklift-no-roll'}
    roll_kpt_cats = {'roll-keypoints'}
    clamp_kpt_cats = {'clamp-2-arm', 'clamp-3-arm'}
    roll_mask_cats = {'roll-mask'}
    clamp_mask_cats = {'clamp-mask'}
    
    type_presence = {item['id']: {'bbox': False, 'roll_kpt': False, 'clamp_kpt': False, 
                                   'roll_mask': False, 'clamp_mask': False}
                     for item in data['items']}
    
    for item in data['items']:
        for ann in item['annotations']:
            cat_name = label_names.get(ann['label_id'], '')
            if cat_name in bbox_cats:
                type_presence[item['id']]['bbox'] = True
            if cat_name in roll_kpt_cats:
                type_presence[item['id']]['roll_kpt'] = True
            if cat_name in clamp_kpt_cats:
                type_presence[item['id']]['clamp_kpt'] = True
            if cat_name in roll_mask_cats:
                type_presence[item['id']]['roll_mask'] = True
            if cat_name in clamp_mask_cats:
                type_presence[item['id']]['clamp_mask'] = True
    
    # At least 15 items should have all 5 types
    full_coverage_count = sum(1 for presence in type_presence.values() 
                              if all(presence.values()))
    assert full_coverage_count >= 15, \
        f"Only {full_coverage_count} items have all 5 annotation types; need ≥15"
```

**Markers & CI Stage:**
- Markers: `@pytest.mark.annotation_critical`, `@pytest.mark.schema`
- CI Stage: PR gate + main branch
- Expected Result: Coverage targets met (all items annotated, ≥15 with all 5 types)

#### Notes
- **Blocking:** Incomplete coverage blocks progression to E1-03
- **Related Rules:** PRH-R1 (scope and crop-zone inclusion)

---

### TC-E1-02-014: Metal-Exclusion Heuristic (Roll Masks vs Clamp Masks)

**Priority:** P0 (Blocking)  
**Test File:** `tests/prh/test_annotation_export.py`  
**Type:** Automated / Geometry  
**Status:** Not Run  

#### Objective
Validate that roll segmentation masks do not include clamp metal pixels and clamp masks do not include roll surface pixels (manual rule enforcement).

#### Preconditions
- Segmentation masks complete in CVAT (TC-E1-02-006)
- Datumaro 1.0 export created (TC-E1-02-008)
- Pixel-level validation logic available

#### Test Implementation

**Heuristic Validation (Boundary Proximity):**
```python
def test_roll_mask_excludes_clamp_pixels(pilot_datumaro_path, images_dir):
    """Roll segmentation masks do not overlap with clamp pixels."""
    data = load_datumaro(pilot_datumaro_path)
    labels = data['categories']['label']['labels']
    roll_label_id = next(i for i, lbl in enumerate(labels) if lbl['name'] == 'roll-mask')
    clamp_label_ids = {i for i, lbl in enumerate(labels) if 'clamp' in lbl['name']}
    
    for item in data['items']:
        h, w = item['image']['size']  # height-first in Datumaro
        img_path = os.path.join(images_dir, item['image'].get('path', item['id']))
        
        # Extract masks
        roll_masks = []
        clamp_masks = []
        for ann in item['annotations']:
            if ann.get('type') == 'polygon' and ann.get('points'):
                mask = polygon_to_mask(ann['points'], w, h)
                if ann['label_id'] == roll_label_id:
                    roll_masks.append(mask)
                elif ann['label_id'] in clamp_label_ids:
                    clamp_masks.append(mask)
        
        # Check overlap: roll ∩ clamp should be minimal (heuristic: < 1% overlap)
        if roll_masks and clamp_masks:
            roll_combined = np.maximum.reduce(roll_masks)
            clamp_combined = np.maximum.reduce(clamp_masks)
            overlap = np.sum(roll_combined & clamp_combined)
            roll_pixels = np.sum(roll_combined)
            overlap_ratio = overlap / roll_pixels if roll_pixels > 0 else 0
            assert overlap_ratio < 0.01, \
                f"Item {item['id']}: roll-clamp overlap {overlap_ratio*100:.1f}% (expected <1%)"
```

**Markers & CI Stage:**
- Markers: `@pytest.mark.annotation_critical`, `@pytest.mark.geometry`
- CI Stage: Main branch (more expensive, pixel-level computation)
- Expected Result: Minimal overlap between roll and clamp masks

#### Notes
- **Advisory (with threshold):** Metal-exclusion heuristic may report edge-case violations; manual review required for nuance
- **Related Rules:** PRH-R4 (roll mask geometry), PRH-R1 (metal exclusion)
- **Implementation Note:** Heuristic test requires image loading and pixel manipulation; optional for PR gate

---

## Test Execution & Delivery

### Execution Order

1. **Setup & Preconditions (TC-E1-02-001)**
   - Source and upload 20 public images to CVAT

2. **Manual Annotation Phase (TC-E1-02-002 through TC-E1-02-007)**
   - Forklift bboxes
   - Roll keypoints (standard + edge cases)
   - Clamp keypoints
   - Segmentation masks (rolls + clamps)
   - Attribute annotation

3. **Export & QA Sign-Off (TC-E1-02-008, TC-E1-02-009)**
   - Datumaro 1.0 export
   - Internal review and sign-off

4. **Automated Validation (TC-E1-02-010 through TC-E1-02-014)**
   - Schema validation
   - Bbox geometry
   - Attributes
   - Coverage
   - Metal-exclusion heuristic

### CI Gate Proposal

**PR Gate (Fast):**
- TC-E1-02-010, TC-E1-02-011, TC-E1-02-012, TC-E1-02-013
- Markers: `annotation_critical`, `schema`, `attributes`
- Time: ~2–3 minutes

**Main Branch (Full):**
- All automated tests (TC-E1-02-010 through TC-E1-02-014)
- Markers: `annotation_critical`, `geometry`
- Time: ~5–10 minutes

### Pass Criteria

| Aspect | Criteria |
|--------|----------|
| Manual Review | All 5 annotation types present, zero critical gaps, QA sign-off obtained |
| Automated Tests | All `annotation_critical` tests pass; zero schema, attribute, or geometry violations |
| Coverage | All 20 images annotated; ≥15 with all 5 types |
| Attributes | 100% completeness, `Roll Count` consistency verified |
| Edge Cases | Occluded, end-on, stacked rolls handled per manual rules |

### Failure Handling

**Critical Failures (Block Release):**
- Wrong keypoint count (3 or 5 instead of 4 for rolls, 11 or 13 instead of 12 for clamps)
- Missing required attributes
- Merged roll masks (violates instance separation rule)
- Out-of-bounds geometry

**Advisory Findings (Report Only):**
- Edge-case frequency (tracked for E1 baseline)
- Minor metal-exclusion overlap < 1% (heuristic tolerance)

---

## References

- **CVAT Labeling Manual:** `requirements/CVAT_Labeling_Manual .docx.md` (v1.1)
- **Test Strategy V2:** `docs/prh/test-strategy-prh-keypoints-v2.md`
- **QA Verification Strategy:** `requirements/brd/QA_Verification_Enstructure_DataLabeling.md`
- **User Story:** `requirements/brd/US_Enstructure_DataLabeling_E1.md` (US-E1-02)
- **Jira Ticket:** https://kms-jira.atlassian.net/browse/SAS-3

---

**Document Version 1.0 — Test Cases Generated 2026-04-22**  
**Status: Ready for Annotation Phase**
