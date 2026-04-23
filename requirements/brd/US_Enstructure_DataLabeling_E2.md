---
name: enstructure-data-labeling-e2-user-stories
description: INVEST-aligned user stories for Epic 2 — Forklift Detection Batch Delivery
epic: E2 — Forklift Detection Batch Delivery
priority: P1
sprint_estimate: 1–2
dependency: E1 complete
created: 2026-04-17
updated: 2026-04-17
status: Draft
---

# User Stories — Epic 2: Forklift Detection Batch Delivery *(Priority 1)*

> **Dependency:** E1 (Annotation Foundation & Pilot Validation) complete
> **Sprint scope:** 1–2 sprints
> **Execution pattern:** US-E2-01 gates annotation start → US-E2-02 (box geometry) → US-E2-03 (attributes) → US-E2-04 export closes the epic.

---

## Story Map

```
US-E2-01  Frame Extraction & Quality Curation
    └─► US-E2-02  Bounding Box Geometry & Classification    [QA embedded]
            └─► US-E2-03  CVAT Attribute Population        [QA embedded]
                    └─► US-E2-04  Export & Delivery
```

---

### US-E2-01 — Frame Extraction & Quality Filtering

**As an** Enstructure ML engineer,
**I want** only annotatable, high-quality frames extracted from RTSP streams and uploaded to CVAT,
**So that** no degraded or unusable frames enter the annotation batch and inflate rework cost downstream.

**Acceptance Criteria:**
- [ ] Frames are extracted from RTSP streams hosted on Enstructure's on-premise server
- [ ] Frames with heavy motion blur (boundary unrecognizable) are tagged `blurry_skip` and excluded from CVAT upload
- [ ] Frames with mild motion blur (shape still identifiable) are included and annotated normally
- [ ] Only frames where forklift and roll boundaries are visually identifiable are uploaded to CVAT
- [ ] Extraction session log records total extracted, uploaded, and `blurry_skip` counts
- [ ] A sample of uploaded frames is spot-checked to confirm no `blurry_skip` frames slipped through

**Output delivered:** CVAT-ready frame set + `blurry_skip` exclusion log
**Size:** S | **Depends on:** E1 complete

---

### US-E2-02 — Forklift Bounding Box Geometry & Classification

**As a** CV model trainer at Enstructure,
**I want** every forklift in the curated frame set annotated with a tight, correctly-classed bounding box,
**So that** the detection model has a spatially accurate, class-labeled training layer it can learn from independent of attribute metadata.

**Acceptance Criteria:**
- [ ] Every forklift visible in each frame has a bounding box — zero missing instances
- [ ] Class is exactly `forklift-with-roll` or `forklift-no-roll` — no blanks, no other values
- [ ] Box padding ≤ 4 px from outermost visible pixel on every box
- [ ] `forklift-with-roll` boxes enclose all held rolls' outermost edges
- [ ] Partial and occluded forklifts are annotated (not skipped)
- [ ] All geometry/class QA flags resolved in CVAT comments before this story closes

**Output delivered:** Geometrically QA-accepted bounding box layer — all forklifts located and classified, ready for attribute population
**Size:** M | **Depends on:** US-E2-01

---

### US-E2-03 — CVAT Attribute Schema Population & Validation

**As a** CV model trainer at Enstructure,
**I want** all seven CVAT attributes fully populated on every forklift bounding box,
**So that** the model captures rich contextual signals — clamp type, occlusion level, roll count, and alignment flags — that enable behavioral inference beyond basic class labels.

**Acceptance Criteria:**
- [ ] All 7 attributes set on every applicable box — zero blank fields
- [ ] `Clamp Type` and `Occlusion Level` set on all forklift instances regardless of class
- [ ] `Roll Count`, `pads-centered-vertically`, `pads-centered-horizontally`, `clamp-roll-v-aligned`, `floor-roll-v-aligned` set on all `forklift-with-roll` instances
- [ ] `Roll Count` value matches the number of roll instances visible in the clamp on every `forklift-with-roll` box
- [ ] All attribute QA flags resolved in CVAT comments before this story closes
- [ ] Attribute coverage rate (% of boxes fully attributed) documented in QA report

**Output delivered:** Fully attributed, QA-accepted annotation batch — all attributes complete, error-free, ready for export
**Size:** S–M | **Depends on:** US-E2-02

---

### US-E2-04 — COCO + YOLO Export & Delivery Package

**As an** Enstructure ML engineer,
**I want** the QA-accepted forklift detection batch exported in both COCO and YOLO formats and delivered with the QA sign-off report,
**So that** I can begin training the object detection model immediately without additional pre-processing or format conversion.

**Acceptance Criteria:**
- [ ] All QA-accepted frames exported in COCO format from CVAT
- [ ] All QA-accepted frames exported in YOLO format from CVAT
- [ ] Both exports include all classes: `forklift-with-roll`, `forklift-no-roll`
- [ ] Both exports pass COCO and YOLO schema validation before delivery
- [ ] Annotation count in exports matches QA-accepted count in CVAT (zero annotation loss)
- [ ] Train/validation/test split matches Enstructure-specified ratios
- [ ] QA sign-off report (frame count, annotation count, attribute coverage, error rate, exclusion log) attached to delivery package
- [ ] Delivery package handed off to Enstructure

**Output delivered:** COCO + YOLO export package + QA report delivered to Enstructure
**Size:** S | **Depends on:** US-E2-03

---

## Summary

| Story | Title | Size | Depends On |
|---|---|---|---|
| US-E2-01 | Frame Extraction & Quality Filtering | S | E1 complete |
| US-E2-02 | Bounding Box Geometry & Classification | M | US-E2-01 |
| US-E2-03 | CVAT Attribute Schema Population & Validation | S–M | US-E2-02 |
| US-E2-04 | COCO + YOLO Export & Delivery Package | S | US-E2-03 |

**4 stories | All sequential**

---

*Document Version 1.3 — Prepared by SAS Team — 2026-04-17*
*Source: EPICS_Enstructure_DataLabeling.md (Epic 2) | PRD_Enstructure_DataLabeling.md*
*Status: Draft*
