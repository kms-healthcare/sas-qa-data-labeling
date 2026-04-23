# Epics — Enstructure Data Labeling (PRH AI Pipeline)

| Field | Value |
|---|---|
| Document Type | Epic List |
| Project | Enstructure Data Labeling |
| Version | 1.0 |
| Date | 2026-04-17 |
| Status | Draft |
| Prepared By | SAS Team |
| Source BRD | BRD_Enstructure_DataLabeling.md |
| Source PRD | PRD_Enstructure_DataLabeling.md |

---

## Summary Table

| # | Epic | Priority | Sprint Est. | Dependency | Can Parallel? |
|---|---|---|---|---|---|
| E1 | Foundation & Pilot | — | 1 | None | — |
| E2 | Forklift Detection | P1 | 1–2 | E1 | — |
| E3 | Paper Roll Keypoints | P2 | 1 | E2 | — |
| E4 | Clamp Keypoints | P3 | 1 | E2 | With E3 |
| E5 | Paper Roll Segmentation | P4 | 1–2 | E3 | With E4 |
| E6 | Clamp Segmentation | P5 | 1 | E4 | With E5 |

**Total estimated duration:** 6–8 sprints, with E3/E4 and E5/E6 overlapping to reduce wall-clock time.

---

## Epic 1: Annotation Foundation & Pilot Validation

**Sprint scope:** 1 sprint
**Dependency:** None

### Background & Purpose

Validates the annotation schema and calibrates the team on public images before any Enstructure footage is touched. Without this gate, schema misinterpretation errors compound across thousands of frames and become expensive to rework.

### Delivers

- CVAT environment access confirmed (RTSP connectivity + workspace accounts)
- Pilot annotation set on 50–100 public images — all 5 annotation types applied
- Schema gap report: ambiguities documented and resolved
- Per-frame effort benchmark by annotation type
- Annotator calibration sign-off (edge cases: stacked rolls, end-on rolls, partial clamps, blurry frames)
- QA baseline benchmarks established

---

## Epic 2: Forklift Detection Batch Delivery *(Priority 1)*

**Sprint scope:** 1–2 sprints
**Dependency:** E1 complete

### Background & Purpose

Establishes the end-to-end delivery pipeline (RTSP extraction → CVAT → QA → export) using the least complex annotation type first. Also captures the CVAT attribute schema (Clamp Type, Occlusion Level, alignment flags) that feeds downstream model training signals beyond bounding boxes.

### Delivers

- Frame extraction from Enstructure RTSP streams (`blurry_skip` tagged, unusable frames excluded)
- Forklift bounding box annotations — classes: `forklift-with-roll`, `forklift-no-roll`
- All CVAT attributes set: Clamp Type, Occlusion Level, Roll Count, pads-centered-vertically, pads-centered-horizontally, clamp-roll-v-aligned, floor-roll-v-aligned
- QA-reviewed batch (per-frame checks per BRD Section 9.2)
- COCO + YOLO export delivered to Enstructure
- QA report

---

## Epic 3: Paper Roll Keypoints Batch Delivery *(Priority 2)*

**Sprint scope:** 1 sprint
**Dependency:** E2 complete

### Background & Purpose

Captures the geometric skeleton of each roll so the CV model can infer orientation, size, and alignment from any camera angle. Keypoints are decoupled from segmentation because they are faster to annotate, deliver independent model value, and serve as spatial anchors for mask tracing in E5.

### Delivers

- Paper roll keypoint annotations on Batch 1 frames:
  - 4-pt skeleton per roll: `Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right`
  - Occluded corners marked `Occluded` (not skipped or repositioned)
  - End-on rolls: all 4 keypoints placed at ellipse boundary
  - Stacked-roll occluded corners NOT moved to visible separation line
- QA-reviewed batch (per-roll keypoint checks)
- COCO + YOLO export delivered to Enstructure
- QA report

---

## Epic 4: Clamp Keypoints Batch Delivery *(Priority 3)*

**Sprint scope:** 1 sprint
**Dependency:** E2 complete. Can run in parallel with E3.

### Background & Purpose

Captures arm positions, base joints, and pad contact points so the CV model can assess clamp alignment in real time. The 12/16-point ordered schema is the most structurally complex annotation in the project — isolating it gives QA focused ownership of arm-count and ordering consistency.

### Delivers

- Clamp keypoint annotations on Batch 1 frames:
  - `clamp-2-arm`: exactly 12 keypoints (8 arm + 4 pad)
  - `clamp-3-arm`: exactly 16 keypoints (12 arm + 4 pad)
  - Arms labeled left-to-right in image (Arm 1 = leftmost)
  - Points hidden by rolls marked `Hidden/Occluded` (not skipped or shifted)
  - Consistent keypoint ordering across all frames
- QA-reviewed batch (per-clamp keypoint checks)
- COCO + YOLO export delivered to Enstructure
- QA report

---

## Epic 5: Paper Roll Segmentation Batch Delivery *(Priority 4)*

**Sprint scope:** 1–2 sprints
**Dependency:** E3 complete. Can run in parallel with E4.

### Background & Purpose

Provides pixel-level roll boundaries critical for multi-roll and occlusion scenarios where bounding boxes cannot distinguish individual instances. Scheduled after E3 so completed keypoints serve as geometric anchors for polygon tracing — the most time-intensive annotation type in the project.

### Delivers

- Paper roll instance segmentation masks on Batch 1 frames:
  - One closed polygon per roll — no merged masks
  - Polygon follows all occlusion edges (clamp arms, adjacent rolls, frame edges)
  - No clamp arm pixels inside roll mask
  - Frame-edge rolls closed along frame boundary
  - End-face-visible rolls include elliptical face (~12 vertices)
- QA-reviewed batch (per-roll mask checks)
- COCO + YOLO export delivered to Enstructure
- QA report

---

## Epic 6: Clamp Segmentation Batch Delivery *(Priority 5)*

**Sprint scope:** 1 sprint
**Dependency:** E4 complete. Can run in parallel with E5.

### Background & Purpose

Completes the full dataset for all five CV model targets. Isolates the clamp assembly from rolls and forklift structure at pixel level — required for models reasoning about clamp coverage and arm extension. Closes the project with a consolidated final delivery to Enstructure.

### Delivers

- Clamp instance segmentation masks on Batch 1 frames:
  - One polygon per clamp assembly, class `clamp-mask`
  - Includes: arm surfaces, pistons, hydraulic cylinders, mounting body/carriage plate, protective covers
  - Excludes: roll surfaces, forklift mast beyond clamp mount, parts fully hidden behind rolls, chains/hoses unless structurally prominent
  - Polygon density: straight edges ≥ 2 pts; curved piston housings = 6–10 pts per curve
- QA-reviewed batch (per-clamp mask checks)
- COCO + YOLO export delivered to Enstructure
- Final consolidated dataset package (all 5 model types) delivered
- Final QA sign-off report

---

*Document Version 1.0 — Prepared by SAS Team — 2026-04-17*
*Source: BRD_Enstructure_DataLabeling.md | PRD_Enstructure_DataLabeling.md*
*Status: Draft*
