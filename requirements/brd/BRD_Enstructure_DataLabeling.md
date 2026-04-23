# Business Requirements Document
## Enstructure Data Labeling — Paper Roll Handling (PRH) AI Pipeline

| Field | Value |
|---|---|
| Document Type | Business Requirements Document (BRD) |
| Project | Enstructure Data Labeling |
| Version | 1.0 |
| Date | 2026-04-17 |
| Status | Draft |
| Prepared By | SAS Team |

---

## Table of Contents

1. [Executive Summary](#1-executive-summary)
2. [Business Context](#2-business-context)
3. [Stakeholders](#3-stakeholders)
4. [Project Scope](#4-project-scope)
5. [Annotation Models & Priority](#5-annotation-models--priority)
6. [Functional Requirements](#6-functional-requirements)
7. [Annotation Schema Specifications](#7-annotation-schema-specifications)
8. [Proposed Solution](#8-proposed-solution)
9. [Quality Assurance Requirements](#9-quality-assurance-requirements)
10. [Non-Functional Requirements](#10-non-functional-requirements)
11. [Constraints & Assumptions](#11-constraints--assumptions)
12. [Open Items (TBD)](#12-open-items-tbd)
13. [Change Management Process](#13-change-management-process)
14. [Glossary](#14-glossary)

---

## 1. Executive Summary

SAS is responsible for annotating video footage provided by Enstructure — recorded at the Port of Wilmington — to produce a verified, high-quality dataset for training site-specific computer vision (CV) models. The footage captures Paper Roll Handling (PRH) operations performed by forklifts equipped with specialized clamp attachments.

The annotation pipeline covers five CV model types (object detection, keypoint estimation, and segmentation) and is executed entirely by the SAS team using CVAT hosted on Enstructure's infrastructure. All data handling is subject to Enstructure's privacy and security requirements. Annotated datasets are delivered in COCO and YOLO formats for immediate use in model development.

---

## 2. Business Context

### 2.1 Problem Statement

The Port of Wilmington faces safety and asset damage risks during Paper Roll Handling (PRH) operations. Current monitoring is largely manual and lacks the structured data needed for proactive, automated safety management.

Existing video footage contains valuable operational information but is not annotated, limiting its use for computer vision model development. Key scenarios — such as forklift load states, roll positioning, and clamp alignment — are not captured in machine-readable form.

### 2.2 Business Objectives

**Primary Objective:** Systematically annotate existing Port of Wilmington video footage to produce a high-quality, structured dataset that captures key PRH scenarios, enabling the development of computer vision models for safety monitoring and operational automation.

**Secondary Objectives:**

| # | Objective | Description |
|---|---|---|
| 1 | Define Annotation Classes & Schemas | Establish clear labeling guidelines and class definitions for all target annotation types |
| 2 | Ensure Annotation Quality & Consistency | Apply quality control measures and review workflows to produce accurate, reliable labels |
| 3 | Achieve Sufficient Dataset Coverage | Annotate footage spanning diverse scenarios, lighting conditions, camera angles, and edge cases |
| 4 | Structure Dataset for Model Readiness | Deliver annotations in COCO and YOLO formats with proper train/validation/test splits |

### 2.3 Business Value

High-quality annotations will enable Enstructure to:
- Develop automated CV models to detect unsafe PRH scenarios (e.g., misaligned clamps, overloaded forklifts)
- Reduce reliance on manual monitoring
- Generate actionable safety alerts based on real operational data
- Build a proprietary labeled dataset as a long-term AI training asset

---

## 3. Stakeholders

| Role | Organization | Responsibilities |
|---|---|---|
| Project Manager | SAS | Overall project delivery, resource planning, communication with Enstructure |
| Project Manager | Enstructure | Requirements ownership, dataset access, final dataset review |
| Annotation Team | SAS | Image annotation using CVAT per defined schemas |
| QA Reviewer | SAS | Quality review and validation of completed annotation batches |
| CVAT Administrator | Enstructure | CVAT platform hosting, access control, user management |

> **Note:** Annotator headcount is TBD and will be confirmed during project planning phase.

---

## 4. Project Scope

### 4.1 In Scope

- Downloading/extracting video frames from RTSP streams on Enstructure's PII-server
- Annotating images in CVAT according to defined schemas (Sections 5–7)
- Internal QA review of all annotation batches prior to delivery
- Exporting annotated datasets in COCO and YOLO formats
- Maintaining annotation schema documentation and versioning
- Reporting annotation progress to Enstructure PM

### 4.2 Out of Scope

- Computer vision model development or training (Enstructure responsibility)
- CVAT platform setup, maintenance, or administration (Enstructure responsibility)
- Annotation of footage not sourced from Enstructure's designated server
- Annotation of the following clamp types (explicitly excluded):
  - **Split Arm Clamp** (4-arm variant with 1 half-connected arm)
  - **Double Triple Clamp** (outdoors-only triple configuration)
- Annotation of background rolls beyond ~5 m from the forklift (distant/blurry)
- Labeling of motion-blurred frames where roll boundaries are unrecognizable (marked `blurry_skip`)

### 4.3 Annotation Environment

| Item | Detail |
|---|---|
| Annotation Tool | CVAT (Computer Vision Annotation Tool) |
| CVAT Hosting | Enstructure's on-premise server |
| Access Control | Managed by Enstructure |
| Data Source | RTSP video streams from Enstructure's PII-server (on-premise) |

---

## 5. Annotation Models & Priority

The following five models will be supported by the labeled dataset. Annotation and delivery are prioritized in the order listed below:

| Priority | Model | Annotation Type |
|---|---|---|
| 1 | Forklift with & without Paper Roll — Object Detection | Bounding Boxes |
| 2 | Paper Roll Keypoints | Skeleton Keypoints |
| 3 | Clamp Keypoints | Skeleton Keypoints |
| 4 | Paper Roll Segmentation | Instance Segmentation Masks |
| 5 | Clamp Segmentation | Instance Segmentation Masks |

> Higher-priority models may be batched and delivered first if phased delivery is agreed upon.

---

## 6. Functional Requirements

### FR-01: Data Ingestion

| ID | Requirement |
|---|---|
| FR-01.1 | SAS team shall access video footage via RTSP streams hosted on Enstructure's on-premise PII-server |
| FR-01.2 | SAS team shall download video streams and extract individual frames/images suitable for annotation |
| FR-01.3 | Only high-quality images shall be selected for annotation; degraded/unusable frames shall be excluded |
| FR-01.4 | Annotation shall follow the sequential order: (1) Forklift Bounding Boxes → (2) Keypoints & Segmentation Masks |

### FR-02: Forklift Bounding Box Annotation

| ID | Requirement |
|---|---|
| FR-02.1 | Annotators shall draw a tight rectangular bounding box around the entire forklift silhouette per image |
| FR-02.2 | Bounding boxes shall use one of two classes: `forklift-with-roll` or `forklift-no-roll` |
| FR-02.3 | Box edges shall align tightly (2–4 px padding maximum) with the outermost visible pixel of the structure |
| FR-02.4 | For `forklift-with-roll`, the bounding box must enclose the outermost edge of all held rolls |
| FR-02.5 | Forklift and held rolls must NOT be annotated as separate bounding boxes |
| FR-02.6 | Every forklift visible in a frame — including partially visible ones — must be annotated |

### FR-03: Paper Roll Keypoint Annotation

| ID | Requirement |
|---|---|
| FR-03.1 | Each paper roll shall be annotated as a separate instance with its own 4-point keypoint skeleton |
| FR-03.2 | Keypoints shall be placed at the four visible outer corners of the cylindrical silhouette |
| FR-03.3 | Occluded corners shall be marked as `Occluded` in CVAT — not skipped or repositioned |
| FR-03.4 | Hidden corners shall only be estimated when geometry makes the position unambiguous |
| FR-03.5 | In stacked-roll scenarios, occluded corners must not be moved to the visible roll separation line |
| FR-03.6 | When a roll is viewed end-on, all 4 keypoints shall be placed at the ellipse boundary |

### FR-04: Paper Roll Segmentation Mask Annotation

| ID | Requirement |
|---|---|
| FR-04.1 | Each roll shall have a separate instance segmentation polygon — no merged masks |
| FR-04.2 | Polygon boundaries shall precisely follow all occlusion edges (clamp arms, adjacent rolls, frame edges) |
| FR-04.3 | Clamp arm pixels shall never be included inside a roll mask |
| FR-04.4 | For rolls partially off-frame, the polygon shall be closed along the frame edge |
| FR-04.5 | For end-face-visible rolls, the elliptical end-face shall be included in the mask (~12 vertices) |
| FR-04.6 | Two touching rolls shall each have a separate closed polygon traced along the contact seam |

### FR-05: Clamp Keypoint Annotation

| ID | Requirement |
|---|---|
| FR-05.1 | Clamp class shall be selected based on the number of physical arms: `clamp-2-arm` or `clamp-3-arm` |
| FR-05.2 | `clamp-2-arm` shall have exactly 12 keypoints (8 arm pts + 4 pad pts) |
| FR-05.3 | `clamp-3-arm` shall have exactly 16 keypoints (12 arm pts + 4 pad pts) |
| FR-05.4 | Keypoints shall follow the naming convention defined in Section 7.3 |
| FR-05.5 | Arms shall be labeled left-to-right as seen in the image (Arm 1 = leftmost) |
| FR-05.6 | Pad keypoints shall be placed on the exterior edges of the pad |
| FR-05.7 | Points hidden by a roll shall be marked `Hidden/Occluded` — not skipped or shifted |
| FR-05.8 | Consistent keypoint ordering across frames is required for skeleton-based model training |

### FR-06: Clamp Segmentation Mask Annotation

| ID | Requirement |
|---|---|
| FR-06.1 | One polygon mask per clamp assembly, assigned class `clamp-mask` |
| FR-06.2 | Mask shall include: all visible arm surfaces, pistons, hydraulic cylinders, mounting body/carriage plate, protective arm covers |
| FR-06.3 | Mask shall exclude: paper roll surfaces, forklift mast/carriage beyond clamp mount, parts fully hidden behind a roll, chains and hoses (unless structurally prominent) |
| FR-06.4 | Polygon density: straight edges = minimum 2 points; curved piston housings = 6–10 points per curve |

### FR-07: CVAT Attribute Tagging

| ID | Requirement |
|---|---|
| FR-07.1 | All forklift bounding boxes shall have the following attributes set without exception |
| FR-07.2 | `forklift-with-roll` instances shall additionally have roll-specific attributes set |

**Attributes — All Forklift Bounding Boxes:**

| Attribute | Type | Values | Notes |
|---|---|---|---|
| Clamp Type | Select | `2-arm`, `3-arm` | Must match the `clamp_N_arm` skeleton class |
| Occlusion Level | Select | `None`, `Partial`, `Heavy` | <25% hidden = Partial; ≥25% = Heavy |

**Attributes — `forklift-with-roll` Only:**

| Attribute | Type | Values | Notes |
|---|---|---|---|
| Roll Count | Integer | 1, 2, 3… | Count only rolls held in clamp; ground rolls = 0 |
| pads-centered-vertically | Select | `True`, `False` | Clamp pads vertically centered on roll |
| pads-centered-horizontally | Select | `True`, `False` | Clamp pads horizontally centered on roll |
| clamp-roll-v-aligned | Select | `True`, `False` | Clamp vertically aligned with roll axis |
| floor-roll-v-aligned | Select | `True`, `False` | Roll on floor vertically aligned |

### FR-08: Annotation Zone Rules (Crop Zone)

| Location | Annotate? | Annotation Depth | Notes |
|---|---|---|---|
| In clamp / being held | YES | Keypoints + Mask | Full individual instance |
| Within ~5 m of forklift | YES | Keypoints + Mask | Includes ground stacks nearby |
| Partially visible at crop edge | YES | Keypoints + Partial Mask | Mark out-of-frame keypoints as occluded |
| Distant background (blurry/far) | NO | — | Do not annotate |

> **Distance Reference:** Use forklift clamp arm length (~1–1.5 m) as a reference unit. Objects beyond ~4 arm lengths can be skipped.

### FR-09: Dataset Export & Delivery

| ID | Requirement |
|---|---|
| FR-09.1 | Completed annotations shall be exported from CVAT in both COCO and YOLO formats |
| FR-09.2 | Exported datasets shall include train/validation/test splits (ratios TBD) |
| FR-09.3 | SAS QA team shall perform final acceptance review before delivering to Enstructure |
| FR-09.4 | Delivery schedule and batch sizes are TBD and will be defined in the project plan |

---

## 7. Annotation Schema Specifications

### 7.1 Forklift Bounding Box Classes

| Class | Definition |
|---|---|
| `forklift-with-roll` | Forklift + clamp + all rolls currently held. Box must include the outermost roll edge. |
| `forklift-no-roll` | Forklift + clamp only. Box excludes nearby ground rolls. |

### 7.2 Paper Roll Keypoint Schema (4 points per roll)

| # | Point Name | Description |
|---|---|---|
| 1 | `Top_Left` | Upper-left corner of visible cylindrical face |
| 2 | `Top_Right` | Upper-right corner |
| 3 | `Bottom_Left` | Lower-left corner |
| 4 | `Bottom_Right` | Lower-right corner |

### 7.3 Clamp Keypoint Schema

**Naming Convention:** `{location}-{side}{level}`

- **Side:** `L` (Left) / `R` (Right) — as seen from the driver's perspective
- **Level:** `L` (Lower) / `M` (Mid, 3-arm only) / `U` (Upper) — ordered from floor up
- **Location:** `base` (arm-to-mount joint) / `arm` (rigid arm section) / `pad` (contact surface)

**clamp-2-arm (12 keypoints):**

| # | Keypoint | Description |
|---|---|---|
| 1 | `base-LL` | Left Lower Base |
| 2 | `arm-LL` | Left Lower Arm |
| 3 | `base-LU` | Left Upper Base |
| 4 | `arm-LU` | Left Upper Arm |
| 5 | `base-RL` | Right Lower Base |
| 6 | `arm-RL` | Right Lower Arm |
| 7 | `base-RU` | Right Upper Base |
| 8 | `arm-RU` | Right Upper Arm |
| 9 | `pad-LL` | Left Lower Pad (exterior edge) |
| 10 | `pad-LU` | Left Upper Pad (exterior edge) |
| 11 | `pad-RL` | Right Lower Pad (exterior edge) |
| 12 | `pad-RU` | Right Upper Pad (exterior edge) |

**clamp-3-arm (16 keypoints — adds Mid level):**

Includes all 12 above plus: `base-LM`, `arm-LM`, `base-RM`, `arm-RM`

### 7.4 Clamp Types: In Scope vs. Out of Scope

| Clamp Variant | Class | Status |
|---|---|---|
| Single Clamp (2-arm) | `clamp-2-arm` | **In scope** |
| Double Clamp (2-arm, 2 pads/side) | `clamp-2-arm` | **In scope** |
| Triple Clamp (3-arm) | `clamp-3-arm` | **In scope** |
| Split Arm Clamp | — | **Out of scope** |
| Double Triple Clamp (outdoors) | — | **Out of scope** |

---

## 8. Proposed Solution

### 8.1 Annotation Approach

SAS follows a three-step approach to ensure annotation quality, schema validity, and model suitability before committing to full-scale labeling of Enstructure's proprietary footage.

---

**Step 1 — Reviewed Paper Roll Handling Footage and Procedure**

SAS reviewed raw video footage streamed from Enstructure's RTSP server alongside the CVAT Labeling Manual (v1.1) and this BRD to develop a working operational understanding of PRH activities before annotation begins.

Key activities:
- Observed forklift movement patterns, clamp engagement/disengagement sequences, and paper roll stacking and placement behaviors across various footage conditions
- Identified variations in camera angles, lighting conditions, and occlusion levels present in the footage
- Studied the labeling manual to align the annotation schema with what is realistically observable in the footage
- Confirmed the definition of the 5 m crop zone, edge case handling rules (motion blur, end-on rolls, stacked rolls), and out-of-scope clamp variants (Split Arm, Double Triple) against actual footage conditions

Outcome: SAS annotators begin with a shared understanding of the operational domain, reducing schema misinterpretation errors during full-scale annotation.

---

**Step 2 — Initial Data Labeling Test with Publicly Available Images**

Prior to annotating Enstructure's proprietary footage, SAS conducted a pilot annotation exercise using publicly available forklift and paper roll images to validate the annotation schema and calibrate the team without exposing sensitive data.

Key activities:
- Applied the full annotation schema (bounding boxes, roll keypoints, clamp keypoints, segmentation masks, CVAT attributes) to publicly sourced images representing comparable PRH scenarios
- Assessed per-frame annotation effort to support workload planning and team sizing
- Identified ambiguities or gaps in the labeling guidelines and resolved them before live data annotation begins
- Used pilot outputs to refine annotator training materials and establish baseline quality benchmarks for QA review

Outcome: The annotation schema is validated and annotators are calibrated before any Enstructure footage is touched, ensuring quality consistency from the first production batch.

---

**Step 3 — Reviewing Viable Model Types for the Use Case**

SAS reviewed computer vision model architectures suitable for each of the five annotation tasks to ensure the annotation schema and export formats are aligned with the models Enstructure intends to train.

Key activities:
- **Object Detection (Priority 1):** Evaluated single-stage detectors (e.g., YOLO variants) and two-stage detectors (e.g., Faster R-CNN) for forklift bounding box detection; assessed trade-offs between inference speed and accuracy in warehouse/industrial imagery
- **Keypoint Estimation (Priority 2 & 3):** Evaluated skeleton-based models (e.g., HRNet, ViTPose) for paper roll and clamp keypoint detection; confirmed that the defined keypoint ordering and occlusion-marking conventions are compatible with skeleton training pipelines
- **Instance Segmentation (Priority 4 & 5):** Evaluated mask-based models (e.g., Mask R-CNN, YOLOv8-seg) for roll and clamp polygon masks; confirmed that per-instance polygon density requirements meet model input expectations
- Validated that COCO and YOLO export formats from CVAT cover all five model types without format conversion gaps

Outcome: Annotation decisions (keypoint count, ordering, polygon density, attribute schema) are confirmed to be model-compatible, avoiding rework after model selection is finalized.

---

### 8.2 End-to-End Process

```
[Enstructure RTSP Server] 
        │
        ▼ (SAS downloads video frames)
[Frame Extraction & Selection]
        │ (filter low-quality / blurry frames)
        ▼
[CVAT Upload] ← hosted on Enstructure's on-premise server
        │
        ▼ (Step 1)
[Forklift Bounding Box Annotation]
        │
        ▼ (Step 2)
[Keypoint & Segmentation Mask Annotation]
        │
        ▼
[SAS Internal QA Review]
        │ (reject → rework; pass → next step)
        ▼
[CVAT Export — COCO & YOLO formats]
        │
        ▼
[Delivery to Enstructure]
```

### 8.2 Annotation Sequence (Per Frame)

1. Annotate all forklift bounding boxes (all forklifts in frame, including partial)
2. Set all CVAT attributes on each bounding box
3. Annotate paper roll keypoints (one skeleton per roll)
4. Annotate paper roll segmentation masks (one polygon per roll)
5. Annotate clamp keypoints (one skeleton per clamp)
6. Annotate clamp segmentation mask (one polygon per clamp)

### 8.3 Frame Skipping Rules

| Condition | Action |
|---|---|
| Mild motion blur (shape still identifiable) | Annotate normally |
| Heavy motion blur (boundary unrecognizable) | Mark as `blurry_skip` — do not annotate |
| Low-quality / unusable image | Exclude at frame extraction stage |

---

## 9. Quality Assurance Requirements

### 9.1 Roles

| Role | Responsibility |
|---|---|
| Annotator | Produce annotations per schema |
| QA Reviewer (SAS) | Review batches, flag errors, approve or reject for rework |

### 9.2 QA Checkpoints

**Per-Frame Checks:**

| Check | Pass Condition |
|---|---|
| Every forklift annotated | No bounding box missing, including partial forklifts |
| All CVAT attributes set | Clamp Type, Roll Count, Occlusion Level — no blanks |
| Roll Count matches instance count | Roll Count attribute = number of roll instances in clamp |
| Clamp class matches arm count | Observed arm count = skeleton class used |

**Per-Roll Checks:**

| Check | Pass Condition |
|---|---|
| Separate instance per roll | No two touching rolls share a mask or keypoint set |
| 4 keypoints present and ordered | Points 1–4 in correct positions; occluded points marked |
| Mask excludes metal | No clamp arm pixels inside roll polygon |
| Mask covers full visible surface | No visible roll pixels outside polygon |
| Crop-edge rolls annotated | Partial mask + occluded keypoints for border rolls |

**Per-Clamp Checks:**

| Check | Pass Condition |
|---|---|
| Correct arm count class | Physical observation matches `clamp_N_arm` skeleton |
| Point count correct | 12 pts for clamp-2-arm; 16 pts for clamp-3-arm |
| Arm ordering left-to-right | Arm 1 keypoints belong to leftmost arm in image |
| Clamp mask excludes rolls | No roll surface pixels inside clamp polygon |

### 9.3 Batch Review Protocol

- Every **500-frame batch** shall be reviewed by a dedicated QA reviewer before export
- Review focus areas: (1) missed crop-edge rolls, (2) incorrect arm counts on partially visible clamps, (3) merged roll masks
- Disagreements shall be flagged in CVAT comments before export
- Acceptance rate thresholds and rework SLAs are **TBD**

---

## 10. Non-Functional Requirements

### 10.1 Security & Privacy

| ID | Requirement |
|---|---|
| NFR-01 | All video footage and derived images are subject to Enstructure's PII and data privacy requirements |
| NFR-02 | Data shall remain on Enstructure's on-premise server; SAS shall not replicate footage to external systems beyond what is required for frame extraction |
| NFR-03 | CVAT access shall be controlled by Enstructure; SAS team members shall only access data through authorized accounts |
| NFR-04 | SAS shall comply with all data handling and security protocols specified by Enstructure |

### 10.2 Annotation Quality

| ID | Requirement |
|---|---|
| NFR-05 | Annotation schemas defined in this document and the CVAT Labeling Manual (v1.1) are the authoritative reference |
| NFR-06 | Bounding box padding shall not exceed 4 px |
| NFR-07 | No two rolls shall share a mask or keypoint instance |
| NFR-08 | Clamp keypoint count must be exact (12 for 2-arm, 16 for 3-arm) — no extras, no missing |

### 10.3 Dataset Readiness

| ID | Requirement |
|---|---|
| NFR-09 | Exported datasets shall be immediately usable for CV model training without additional pre-processing |
| NFR-10 | Train/validation/test split ratios are TBD and shall be confirmed before first batch export |
| NFR-11 | COCO and YOLO formats are both required for all deliveries |

---

## 11. Constraints & Assumptions

### 11.1 Constraints

| # | Constraint |
|---|---|
| C-01 | CVAT is hosted and controlled by Enstructure — SAS has no administrative access to the platform |
| C-02 | All data access requires connectivity to Enstructure's on-premise PII-server via RTSP |
| C-03 | Split Arm Clamp and Double Triple Clamp variants are out of scope and must not be annotated |
| C-04 | Annotation must be performed on high-quality images only |
| C-05 | Heavy motion-blurred frames must not be annotated |

### 11.2 Assumptions

| # | Assumption |
|---|---|
| A-01 | Enstructure will provide stable RTSP stream access to SAS for the duration of the project |
| A-02 | CVAT accounts and project workspaces will be provisioned by Enstructure before annotation begins |
| A-03 | The CVAT Labeling Manual (v1.1) is the authoritative annotation reference unless superseded by a revised version |
| A-04 | Enstructure will provide domain expert availability to clarify ambiguous footage or clamp configurations |
| A-05 | Dataset volume, timeline, and batch delivery schedule will be defined and agreed upon during project kickoff |
| A-06 | Train/validation/test split ratios will be specified by Enstructure before the first export |

---

## 12. Open Items (TBD)

The following items are not yet defined and must be resolved before or during the project planning phase:

| ID | Item | Owner | Target Resolution |
|---|---|---|---|
| TBD-01 | Total number of images/frames to be annotated | Enstructure PM | Project kickoff |
| TBD-02 | Annotation team headcount (annotators) | SAS PM | Project kickoff |
| TBD-03 | Phased delivery plan (batch sizes and delivery dates) | SAS PM & Enstructure PM | Project kickoff |
| TBD-04 | Annotation acceptance error rate threshold and rework SLA | Both PMs | Before first batch |
| TBD-05 | Camera specifications, resolution, indoor/outdoor conditions | Enstructure PM | Before annotation start |
| TBD-06 | Train/validation/test split ratios | Enstructure PM | Before first export |
| TBD-07 | Specific security/data handling protocol documentation | Enstructure PM | Before data access |

---

## 13. Change Management Process

Any changes to annotation schemas, project scope, or requirements shall follow this process:

| Step | Activity | Responsible |
|---|---|---|
| 1 | **Discuss Change** — Raise the proposed change in a meeting or written communication between SAS PM and Enstructure PM | Requester |
| 2 | **Update Document** — Revise the relevant document (this BRD, CVAT Labeling Manual, or both) with the agreed change. Increment the document version number. | SAS PM |
| 3 | **Apply Change** — Communicate the update to the annotation team and QA reviewer. Apply the change to all subsequent annotation work. | SAS PM |

> Changes affecting annotation already completed in prior batches must be explicitly agreed upon — whether to rework historical annotations is a joint decision by both PMs.

---

## 14. Glossary

| Term | Definition |
|---|---|
| BRD | Business Requirements Document |
| CVAT | Computer Vision Annotation Tool — the platform used for all annotation work |
| PRH | Paper Roll Handling — the operational domain being modeled |
| PII | Personally Identifiable Information — governs data security requirements |
| RTSP | Real Time Streaming Protocol — method used to access Enstructure's video footage |
| COCO | Common Objects in Context — a standard CV dataset format |
| YOLO | You Only Look Once — a dataset/model format used in object detection |
| Bounding Box | Rectangular annotation used for object detection tasks |
| Keypoint / Skeleton | A set of labeled coordinate points defining structural landmarks of an object |
| Instance Segmentation | Per-object pixel-level polygon mask annotation |
| Clamp | The mechanical arm attachment on a forklift used to grip paper rolls |
| clamp-2-arm | Clamp class with 2 physical arm pairs (12 keypoints) |
| clamp-3-arm | Clamp class with 3 physical arms (16 keypoints) |
| Occluded | A keypoint or object region that is hidden from the camera's view |
| blurry_skip | CVAT frame tag indicating the frame is too blurred to annotate reliably |
| Crop Zone | The area around a forklift (within ~5 m) within which all objects must be annotated |
| QA | Quality Assurance — the review process applied to annotation batches before delivery |
| SAS | The team responsible for annotation delivery |

---

*Document Version 1.0 — Prepared by SAS Team — 2026-04-17*
*Next review: Upon resolution of open TBD items or upon any change request.*
