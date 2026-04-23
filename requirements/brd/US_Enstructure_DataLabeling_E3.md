---
name: enstructure-data-labeling-e3-user-stories
description: INVEST-aligned user stories for Epic 3 — Paper Roll Keypoints Batch Delivery
epic: E3 — Paper Roll Keypoints Batch Delivery
priority: P2
sprint_estimate: 1
dependency: E2 complete
created: 2026-04-17
updated: 2026-04-17
status: Draft
---

# User Stories — Epic 3: Paper Roll Keypoints Batch Delivery *(Priority 2)*

> **Dependency:** E2 (Forklift Detection Batch Delivery) complete
> **Sprint scope:** 1 sprint
> **Execution pattern:** US-E3-01 and US-E3-02 run in parallel (different annotators/frame subsets); US-E3-03 export closes the epic after both are QA-signed.

---

## Story Map

```
US-E3-01  Keypoint Annotation — Standard Rolls    [QA embedded] ─┐
                                                                   ├─► US-E3-03  Export & Delivery
US-E3-02  Keypoint Annotation — Edge Cases        [QA embedded] ─┘
```

---

### US-E3-01 — Paper Roll Keypoint Annotation — Standard Cases

**As a** CV model trainer at Enstructure,
**I want** every clearly visible paper roll annotated with its 4 corner keypoints in the correct labeled order,
**So that** the keypoint model can infer roll orientation, size, and geometry from standard camera angles with a complete, schema-consistent training signal.

**Acceptance Criteria:**
- [ ] Each in-scope roll has exactly 4 labeled keypoints: `Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right`
- [ ] Keypoints placed at the outermost visible corners of the roll face
- [ ] All in-scope rolls annotated — rolls held in clamp and rolls within ~5 m of forklift; none skipped
- [ ] Distant background rolls (beyond ~5 m from forklift) excluded
- [ ] No two rolls share a keypoint instance
- [ ] Keypoint label ordering consistent across all frames in the batch
- [ ] All geometry/label QA flags resolved in CVAT comments before this story closes

**Output delivered:** Standard paper roll keypoints QA-accepted in CVAT — all in-scope rolls located and labeled, ready for export
**Size:** M | **Depends on:** E2 complete | **Can parallel:** Yes — with US-E3-02

---

### US-E3-02 — Paper Roll Keypoint Annotation — Edge Cases (Occluded, End-On, Stacked)

**As a** CV model trainer at Enstructure,
**I want** occluded corners, end-on rolls, and stacked roll scenarios annotated consistently per schema rules,
**So that** the keypoint model learns correct roll representations in complex multi-roll and heavy-occlusion scenarios that are common in PRH operations.

**Acceptance Criteria:**
- [ ] Occluded corners are marked `Occluded` in CVAT — not skipped or repositioned to the nearest visible point
- [ ] End-on rolls: all 4 keypoints placed at the ellipse boundary (front face perimeter), not behind the face
- [ ] Stacked-roll occluded corners are NOT moved to the visible roll separation line
- [ ] Edge case rules applied consistently across all frames in the batch — no annotator improvisation
- [ ] Schema from E1 calibration strictly followed for all edge case types
- [ ] All edge case QA flags resolved in CVAT comments before this story closes

**Output delivered:** Edge case roll keypoints QA-accepted in CVAT — all complex scenarios annotated per schema, ready for export
**Size:** M | **Depends on:** E2 complete | **Can parallel:** Yes — with US-E3-01

---

### US-E3-03 — COCO + YOLO Export & Delivery of Roll Keypoint Batch

**As an** Enstructure ML engineer,
**I want** the QA-accepted paper roll keypoint batch exported in both COCO and YOLO formats and delivered with the QA sign-off report,
**So that** I can begin training the keypoint detection model for roll orientation and geometry immediately without additional pre-processing.

**Acceptance Criteria:**
- [ ] All QA-accepted frames exported in COCO format from CVAT
- [ ] All QA-accepted frames exported in YOLO format from CVAT
- [ ] Both exports include the 4-point roll skeleton schema: `Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right`
- [ ] Both exports pass COCO and YOLO schema validation before delivery
- [ ] Annotation count in exports matches QA-accepted count in CVAT (zero annotation loss)
- [ ] Train/validation/test split matches Enstructure-specified ratios
- [ ] QA sign-off report (frame count, roll count, edge case count, error rate, exclusion log) attached to delivery package
- [ ] Delivery package handed off to Enstructure

**Output delivered:** COCO + YOLO export package + QA report delivered to Enstructure
**Size:** S | **Depends on:** US-E3-01 and US-E3-02 both complete

---

## Summary

| Story | Title | Size | Depends On |
|---|---|---|---|
| US-E3-01 | Keypoint Annotation — Standard Cases | M | E2 complete |
| US-E3-02 | Keypoint Annotation — Edge Cases | M | E2 complete |
| US-E3-03 | COCO + YOLO Export & Delivery | S | US-E3-01 + US-E3-02 |

**3 stories | US-E3-01 and US-E3-02 parallel; US-E3-03 sequential**

> Completed keypoints from this epic serve as geometric anchors for roll polygon tracing in E5 (Paper Roll Segmentation). E5 must not begin until US-E3-03 is delivered and QA-signed.

---

*Document Version 1.1 — Prepared by SAS Team — 2026-04-17*
*Source: EPICS_Enstructure_DataLabeling.md (Epic 3) | PRD_Enstructure_DataLabeling.md*
*Status: Draft*
