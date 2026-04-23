---
name: enstructure-data-labeling-e4-user-stories
description: INVEST-aligned user stories for Epic 4 — Clamp Keypoints Batch Delivery
epic: E4 — Clamp Keypoints Batch Delivery
priority: P3
sprint_estimate: 1
dependency: E2 complete (can run in parallel with E3)
created: 2026-04-17
updated: 2026-04-17
status: Draft
---

# User Stories — Epic 4: Clamp Keypoints Batch Delivery *(Priority 3)*

> **Dependency:** E2 (Forklift Detection Batch Delivery) complete. Can run in parallel with E3.
> **Sprint scope:** 1 sprint
> **Execution pattern:** US-E4-01 and US-E4-02 run in parallel (different clamp type instances); US-E4-03 export closes the epic after both are QA-signed.

---

## Story Map

```
US-E4-01  2-Arm Clamp Keypoints (12-pt)    [QA embedded] ─┐
                                                            ├─► US-E4-03  Export & Delivery
US-E4-02  3-Arm Clamp Keypoints (16-pt)    [QA embedded] ─┘
```

---

### US-E4-01 — 2-Arm Clamp Keypoint Annotation (12-Point Schema)

**As a** CV model trainer at Enstructure,
**I want** every 2-arm clamp instance annotated with exactly 12 keypoints in the correct left-to-right arm order, with points hidden by rolls marked rather than shifted,
**So that** the keypoint model can assess arm positions and pad contact points for 2-arm clamp configurations in real time.

**Acceptance Criteria:**
- [ ] Each `clamp-2-arm` instance has exactly 12 keypoints: 8 arm keypoints + 4 pad keypoints — no more, no fewer
- [ ] Arms labeled left-to-right as seen in the image (Arm 1 = leftmost)
- [ ] Keypoint ordering consistent across all frames in the batch
- [ ] Applies to both Single Clamp (2-arm) and Double Clamp (2-arm, 2 pads/side) variants
- [ ] Points hidden by rolls marked `Hidden/Occluded` in CVAT — not skipped or shifted to the nearest visible surface
- [ ] Visible points are placed precisely — not approximated
- [ ] Split Arm Clamp and Double Triple Clamp variants NOT annotated (out of scope)
- [ ] All keypoint count, ordering, and occlusion QA flags resolved in CVAT comments before this story closes

**Output delivered:** QA-accepted 12-point `clamp-2-arm` keypoint instances — exact count and ordering verified, ready for export
**Size:** M | **Depends on:** E2 complete | **Can parallel:** Yes — with US-E4-02

---

### US-E4-02 — 3-Arm Clamp Keypoint Annotation (16-Point Schema)

**As a** CV model trainer at Enstructure,
**I want** every 3-arm clamp instance annotated with exactly 16 keypoints in the correct left-to-right arm order, with points hidden by rolls marked rather than shifted,
**So that** the keypoint model can assess arm positions and pad contact points for the more complex Triple Clamp configuration.

**Acceptance Criteria:**
- [ ] Each `clamp-3-arm` instance has exactly 16 keypoints: 12 arm keypoints + 4 pad keypoints — no more, no fewer
- [ ] Arms labeled left-to-right as seen in the image (Arm 1 = leftmost)
- [ ] Keypoint ordering consistent across all frames in the batch
- [ ] Points hidden by rolls marked `Hidden/Occluded` in CVAT — not skipped or shifted to the nearest visible surface
- [ ] Visible points are placed precisely — not approximated
- [ ] Split Arm Clamp and Double Triple Clamp variants NOT annotated (out of scope)
- [ ] All keypoint count, ordering, and occlusion QA flags resolved in CVAT comments before this story closes

**Output delivered:** QA-accepted 16-point `clamp-3-arm` keypoint instances — exact count and ordering verified, ready for export
**Size:** M | **Depends on:** E2 complete | **Can parallel:** Yes — with US-E4-01

---

### US-E4-03 — COCO + YOLO Export & Delivery of Clamp Keypoint Batch

**As an** Enstructure ML engineer,
**I want** QA-accepted clamp keypoint annotations exported in both COCO and YOLO formats and delivered with the QA sign-off report,
**So that** I can begin training the clamp alignment keypoint model immediately without additional pre-processing.

**Acceptance Criteria:**
- [ ] All QA-accepted frames exported in COCO format from CVAT
- [ ] All QA-accepted frames exported in YOLO format from CVAT
- [ ] Both exports include both skeleton schemas: 12-point `clamp-2-arm` and 16-point `clamp-3-arm`
- [ ] Both exports pass COCO and YOLO schema validation before delivery
- [ ] Annotation count in exports matches QA-accepted count in CVAT (zero annotation loss)
- [ ] Train/validation/test split matches Enstructure-specified ratios
- [ ] QA sign-off report (frame count, clamp instance count by type, error rate, exclusion log) attached to delivery package
- [ ] Delivery package handed off to Enstructure

**Output delivered:** COCO + YOLO export package + QA report delivered to Enstructure
**Size:** S | **Depends on:** US-E4-01 and US-E4-02 both complete

---

## Summary

| Story | Title | Size | Depends On |
|---|---|---|---|
| US-E4-01 | 2-Arm Clamp Keypoints (12-Point Schema) | M | E2 complete |
| US-E4-02 | 3-Arm Clamp Keypoints (16-Point Schema) | M | E2 complete |
| US-E4-03 | COCO + YOLO Export & Delivery | S | US-E4-01 + US-E4-02 |

**3 stories | US-E4-01 and US-E4-02 parallel; US-E4-03 sequential**

> QA focus for this epic: keypoint count exactness (12 vs. 16) and left-to-right arm ordering consistency are the highest-risk quality issues — embedded QA in each annotation story must prioritize these checks before sign-off.

---

*Document Version 1.1 — Prepared by SAS Team — 2026-04-17*
*Source: EPICS_Enstructure_DataLabeling.md (Epic 4) | PRD_Enstructure_DataLabeling.md*
*Status: Draft*
