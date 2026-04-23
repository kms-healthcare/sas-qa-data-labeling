---
name: enstructure-data-labeling-e5-user-stories
description: INVEST-aligned user stories for Epic 5 — Paper Roll Segmentation Batch Delivery
epic: E5 — Paper Roll Segmentation Batch Delivery
priority: P4
sprint_estimate: 1–2
dependency: E3 complete (can run in parallel with E4)
created: 2026-04-17
updated: 2026-04-17
status: Draft
---

# User Stories — Epic 5: Paper Roll Segmentation Batch Delivery *(Priority 4)*

> **Dependency:** E3 (Paper Roll Keypoints) complete. Can run in parallel with E4.
> **Sprint scope:** 1–2 sprints (most time-intensive annotation type in the project)
> **Execution pattern:** US-E5-01 and US-E5-02 run in parallel (different frame subsets/annotators); US-E5-03 export closes the epic after both are QA-signed.
> **Note:** E3 keypoints serve as geometric anchors for polygon tracing — annotators must reference completed keypoints when tracing roll boundaries.

---

## Story Map

```
US-E5-01  Roll Segmentation — Standard Cases    [QA embedded] ─┐
                                                                 ├─► US-E5-03  Export & Delivery
US-E5-02  Roll Segmentation — Edge Cases        [QA embedded] ─┘
```

---

### US-E5-01 — Paper Roll Instance Segmentation Mask — Standard Cases

**As a** CV model trainer at Enstructure,
**I want** every clearly visible paper roll covered by a precise, closed instance segmentation polygon with no merged masks,
**So that** the segmentation model can isolate individual rolls from the background, adjacent rolls, and clamp at pixel level.

**Acceptance Criteria:**
- [ ] One closed polygon per roll — no merged masks between touching or stacked rolls
- [ ] Polygon boundary follows the visible roll boundary precisely
- [ ] No clamp arm pixels included inside any roll mask
- [ ] All in-scope rolls masked: rolls held in clamp and rolls within ~5 m of the forklift
- [ ] Distant background rolls (beyond ~5 m) excluded
- [ ] No two rolls share a mask instance
- [ ] E3 keypoints used as spatial anchors to verify polygon coverage at each corner
- [ ] All mask separation and boundary precision QA flags resolved in CVAT comments before this story closes

**Output delivered:** Standard paper roll instance segmentation masks QA-accepted in CVAT — all in-scope rolls isolated, ready for export
**Size:** L | **Depends on:** E3 complete | **Can parallel:** Yes — with US-E5-02

---

### US-E5-02 — Paper Roll Instance Segmentation Mask — Edge Cases (End-Face, Frame-Edge, Occlusion Boundaries)

**As a** CV model trainer at Enstructure,
**I want** rolls at frame edges, end-on orientations, and under heavy occlusion masked correctly per schema rules,
**So that** the segmentation model handles the most difficult real-world PRH scenarios without learning from incorrectly closed or imprecise masks.

**Acceptance Criteria:**
- [ ] Frame-edge rolls: polygon closed along the frame boundary — not estimated past the visible frame edge
- [ ] End-face-visible rolls: elliptical face included in the polygon with approximately 12 vertices to represent the curve accurately
- [ ] Occlusion boundaries (clamp arms, adjacent rolls): polygon follows the visible occlusion edge precisely — no pixels from the occluding object included inside the mask
- [ ] No clamp arm pixels inside any roll mask even at tight occlusion boundaries
- [ ] Partially off-frame rolls are annotated — not skipped
- [ ] All edge case QA flags resolved in CVAT comments before this story closes

**Output delivered:** Edge case roll segmentation masks QA-accepted in CVAT — all complex scenarios correctly closed and isolated, ready for export
**Size:** L | **Depends on:** E3 complete | **Can parallel:** Yes — with US-E5-01

---

### US-E5-03 — COCO + YOLO Export & Delivery of Roll Segmentation Batch

**As an** Enstructure ML engineer,
**I want** QA-accepted paper roll segmentation masks exported in both COCO and YOLO formats and delivered with the QA sign-off report,
**So that** I can begin training the instance segmentation model for roll isolation immediately without additional pre-processing.

**Acceptance Criteria:**
- [ ] All QA-accepted frames exported in COCO format from CVAT
- [ ] All QA-accepted frames exported in YOLO format from CVAT
- [ ] Both exports include per-instance roll polygons with no merged instances
- [ ] Both exports pass COCO and YOLO schema validation before delivery
- [ ] Annotation count in exports matches QA-accepted count in CVAT (zero annotation loss)
- [ ] Train/validation/test split matches Enstructure-specified ratios
- [ ] QA sign-off report (frame count, roll instance count, edge case count, error rate, exclusion log) attached to delivery package
- [ ] Delivery package handed off to Enstructure

**Output delivered:** COCO + YOLO export package + QA report delivered to Enstructure
**Size:** S | **Depends on:** US-E5-01 and US-E5-02 both complete

---

## Summary

| Story | Title | Size | Depends On |
|---|---|---|---|
| US-E5-01 | Roll Segmentation — Standard Cases | L | E3 complete |
| US-E5-02 | Roll Segmentation — Edge Cases | L | E3 complete |
| US-E5-03 | COCO + YOLO Export & Delivery | S | US-E5-01 + US-E5-02 |

**3 stories | US-E5-01 and US-E5-02 parallel; US-E5-03 sequential**

> Segmentation is the most time-intensive annotation type in the project. Sprint planning should account for the higher per-frame effort identified in E1 benchmarks. E3 keypoints must be referenced during polygon tracing to anchor corner positions.

---

*Document Version 1.1 — Prepared by SAS Team — 2026-04-17*
*Source: EPICS_Enstructure_DataLabeling.md (Epic 5) | PRD_Enstructure_DataLabeling.md*
*Status: Draft*
