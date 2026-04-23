---
name: enstructure-data-labeling-e6-user-stories
description: INVEST-aligned user stories for Epic 6 — Clamp Segmentation Batch Delivery
epic: E6 — Clamp Segmentation Batch Delivery
priority: P5
sprint_estimate: 1
dependency: E4 complete (can run in parallel with E5)
created: 2026-04-17
updated: 2026-04-17
status: Draft
---

# User Stories — Epic 6: Clamp Segmentation Batch Delivery *(Priority 5)*

> **Dependency:** E4 (Clamp Keypoints) complete. Can run in parallel with E5.
> **Sprint scope:** 1 sprint
> **Execution pattern:** US-E6-01 annotation closes before US-E6-02 final export and consolidated delivery.

---

## Story Map

```
US-E6-01  Clamp Assembly Segmentation Mask    [QA embedded]
    └─► US-E6-02  Final Export & Consolidated Dataset Delivery
```

---

### US-E6-01 — Clamp Assembly Segmentation Mask (Inclusion, Exclusion & Polygon Density)

**As a** CV model trainer at Enstructure,
**I want** the full clamp mechanical assembly covered by a single closed polygon per clamp instance with correct inclusion boundaries and appropriate vertex density,
**So that** the segmentation model can isolate the mechanical clamp from rolls and forklift structure at pixel level for coverage and arm extension reasoning.

**Acceptance Criteria:**
- [ ] One polygon per clamp assembly, assigned class `clamp-mask` — no merged or split instances
- [ ] Mask includes: arm surfaces, pistons, hydraulic cylinders, mounting body/carriage plate, protective arm covers
- [ ] Mask excludes: paper roll surfaces, forklift mast/carriage beyond the clamp mount point, parts fully hidden behind rolls
- [ ] Chains and hoses excluded unless structurally prominent (visible and load-bearing in the frame)
- [ ] Straight edges: minimum 2 points per segment — no unnecessary intermediate vertices on flat surfaces
- [ ] Curved piston housings: 6–10 points per curve to represent the arc accurately
- [ ] Polygon density rules applied consistently across all clamp instances and frames
- [ ] No two clamp assemblies share a mask instance
- [ ] All inclusion boundary, exclusion, and polygon density QA flags resolved in CVAT comments before this story closes

**Output delivered:** QA-accepted `clamp-mask` polygons — correct boundaries and vertex density verified, ready for export
**Size:** L | **Depends on:** E4 complete

---

### US-E6-02 — Final COCO + YOLO Export & Consolidated Dataset Delivery (All 5 Model Types)

**As an** Enstructure ML engineer,
**I want** QA-accepted clamp segmentation masks exported and a final consolidated dataset package delivered covering all 5 CV model types,
**So that** I receive the complete, production-ready annotation dataset in a single handoff and can begin training all models without further coordination.

**Acceptance Criteria:**
- [ ] Clamp segmentation batch exported in COCO format from CVAT
- [ ] Clamp segmentation batch exported in YOLO format from CVAT
- [ ] Both exports pass COCO and YOLO schema validation before delivery
- [ ] Annotation count in exports matches QA-accepted count in CVAT (zero annotation loss)
- [ ] Final consolidated dataset package assembled from all prior deliveries:
  - Forklift detection (E2): bounding boxes + attributes — COCO + YOLO
  - Paper roll keypoints (E3): 4-point skeleton — COCO + YOLO
  - Clamp keypoints (E4): 12-pt / 16-pt skeletons — COCO + YOLO
  - Paper roll segmentation (E5): instance masks — COCO + YOLO
  - Clamp segmentation (E6): instance masks — COCO + YOLO
- [ ] Train/validation/test split matches Enstructure-specified ratios across all model types
- [ ] Final QA sign-off report covering all 5 model types included in the consolidated package
- [ ] Consolidated dataset package handed off to Enstructure as the project final delivery

**Output delivered:** Complete 5-model dataset package + final QA sign-off report delivered to Enstructure
**Size:** M | **Depends on:** US-E6-01 complete + E5 complete (for consolidated package)

---

## Summary

| Story | Title | Size | Depends On |
|---|---|---|---|
| US-E6-01 | Clamp Assembly Segmentation Mask | L | E4 complete |
| US-E6-02 | Final Export & Consolidated Dataset Delivery | M | US-E6-01 + E5 complete |

**2 stories | Sequential**

> US-E6-02 is the final deliverable of the entire PRH AI Pipeline annotation project. It requires consolidation of all 5 model type exports from E2–E6 into a single validated package. Plan buffer time for package assembly and final QA sign-off coordination across all epics.

---

*Document Version 1.1 — Prepared by SAS Team — 2026-04-17*
*Source: EPICS_Enstructure_DataLabeling.md (Epic 6) | PRD_Enstructure_DataLabeling.md*
*Status: Draft*
