---
name: enstructure-data-labeling-e1-user-stories
description: INVEST-aligned user stories for Epic 1 — Annotation Foundation & Pilot Validation
epic: E1 — Annotation Foundation & Pilot Validation
priority: Foundation (prerequisite to all epics)
sprint_estimate: 1
dependency: None
created: 2026-04-17
updated: 2026-04-17
status: Draft
---

# User Stories — Epic 1: Annotation Foundation & Pilot Validation

> **Dependency:** None — this epic gates all subsequent epics (E2–E6)
> **Sprint scope:** 1 sprint
> **Execution pattern:** US-E1-01 gates the pilot; US-E1-02 is the core pilot effort; US-E1-03, US-E1-04, US-E1-05 run in parallel after pilot annotation is complete. All 5 stories must be done before E2 begins.

---

## Story Map

```
US-E1-01  CVAT Environment Access Verification
    └─► US-E1-02  Pilot Annotation — All 5 Types
            ├─► US-E1-03  Schema Gap Report          ─┐
            ├─► US-E1-04  Per-Frame Effort Benchmark  ├─► E2 gate
            └─► US-E1-05  Annotator Calibration      ─┘
```

---

### US-E1-01 — CVAT Environment Access Verification

**As a** SAS annotator,
**I want** CVAT workspace access and RTSP connectivity confirmed before annotation begins,
**So that** the team can start pilot annotation immediately without infrastructure delays blocking the sprint.

**Acceptance Criteria:**
- [ ] CVAT workspace accounts are provisioned and accessible with SAS-authorized credentials
- [ ] RTSP connectivity to Enstructure's on-premise server is confirmed
- [ ] At least one test frame is successfully extracted from the RTSP stream and uploaded to CVAT
- [ ] Access issues are identified and escalated before pilot annotation starts
- [ ] Confirmation record produced: accounts active, connectivity verified

**Output delivered:** Confirmed CVAT access + connectivity verification record
**Size:** S | **Depends on:** E1 kickoff

---

### US-E1-02 — Pilot Annotation on 20 Public Images (All 5 Annotation Types)
Ticket ID: https://kms-jira.atlassian.net/browse/SAS-3

**As a** SAS annotator,
**I want** to apply all 5 annotation types to publicly available forklift and paper roll images,
**So that** the team can practice the full schema safely before touching Enstructure's proprietary footage and discover any schema gaps under realistic conditions.

**Acceptance Criteria:**
- [ ] A pilot set of 20 public images with forklift and paper roll content is sourced and uploaded to CVAT
- [ ] Every visible forklift instance in the pilot set is annotated with a bounding box and class set to either `forklift-with-roll` or `forklift-no-roll`
- [ ] Every visible paper roll in the pilot set has exactly 4 keypoints: `Top_Left`, `Top_Right`, `Bottom_Left`, `Bottom_Right`
- [ ] Every visible clamp in the pilot set has the correct keypoint count for `clamp-2-arm`: exactly 12 keypoints
- [ ] Every visible paper roll in the pilot set has one closed polygon segmentation mask, with no merged masks across touching or adjacent rolls
- [ ] Every visible clamp in the pilot set has one single closed polygon segmentation mask covering the full clamp assembly

**Out of scope:**
- Due to limited resources, three-arm clamps are excluded from this pilot until suitable image data becomes available

**Output delivered:** Completed pilot annotation set in CVAT — all 5 annotation types applied, ready for gap analysis and calibration
**Size:** L | **Depends on:** US-E1-01

---

### US-E1-03 — Schema Gap Report

**As a** SAS PM,
**I want** all annotation ambiguities identified during pilot annotation documented and resolved,
**So that** production annotation begins with a single authoritative interpretation of every edge case and annotators have no unanswered schema questions.

**Acceptance Criteria:**
- [ ] Every ambiguity or gap encountered during pilot annotation documented with the specific scenario and conflicting interpretations
- [ ] Each documented gap has a resolution decision — sourced from CVAT Labeling Manual v1.1 or Enstructure domain expert consultation
- [ ] Resolved rules communicated to all annotators before production annotation begins
- [ ] Schema gap report signed off by SAS PM

**Output delivered:** Schema gap report with all ambiguities resolved and distributed to the annotation team
**Size:** S | **Depends on:** US-E1-02 | **Can parallel:** Yes — with US-E1-04, US-E1-05

---

### US-E1-04 — Per-Frame Effort Benchmark by Annotation Type

**As a** SAS PM,
**I want** time-per-frame benchmarks measured for each of the 5 annotation types during the pilot,
**So that** production sprint planning and annotator throughput targets are based on real effort data rather than estimates.

**Acceptance Criteria:**
- [ ] Annotation time tracked per frame per annotation type across the pilot set
- [ ] Benchmark report produced: median and range per type (forklift bbox, roll keypoints, clamp keypoints, roll segmentation, clamp segmentation)
- [ ] Benchmarks broken down by scenario complexity where relevant (standard vs. edge case frames)
- [ ] Benchmark data used to inform E2–E6 sprint capacity planning

**Output delivered:** Per-frame effort benchmark report — used for E2–E6 sprint planning
**Size:** S | **Depends on:** US-E1-02 | **Can parallel:** Yes — with US-E1-03, US-E1-05

---

### US-E1-05 — Annotator Calibration Sign-off on Edge Cases

**As a** SAS QA Reviewer,
**I want** all annotators calibrated and signed off on critical edge cases before production begins,
**So that** error rates from schema misinterpretation are minimized from the first production batch and QA has a baseline to measure against.

**Acceptance Criteria:**
- [ ] All annotators demonstrate correct handling of: stacked rolls (occluded corners NOT moved to separation line), end-on rolls (all 4 keypoints at ellipse boundary), partial clamps (not skipped), and blurry frames (`blurry_skip` vs. mild blur)
- [ ] QA reviewer signs off each annotator's calibration individually
- [ ] QA baseline benchmarks established from pilot outputs (error rate baseline, common error types)
- [ ] Any annotator who does not meet calibration standard receives additional review before production work is assigned

**Output delivered:** Annotator calibration sign-off + QA baseline benchmark document
**Size:** M | **Depends on:** US-E1-02 | **Can parallel:** Yes — with US-E1-03, US-E1-04

---

## Summary

| Story | Title | Size | Depends On |
|---|---|---|---|
| US-E1-01 | CVAT Environment Access Verification | S | E1 kickoff |
| US-E1-02 | Pilot Annotation — All 5 Types | L | US-E1-01 |
| US-E1-03 | Schema Gap Report | S | US-E1-02 |
| US-E1-04 | Per-Frame Effort Benchmark | S | US-E1-02 |
| US-E1-05 | Annotator Calibration Sign-off | M | US-E1-02 |

**5 stories | US-E1-01 → US-E1-02 sequential; US-E1-03, US-E1-04, US-E1-05 parallel**

> Epic 1 gate: all 5 stories must be complete before Epic 2 begins. US-E1-03 (schema gap resolved) and US-E1-05 (annotators calibrated) are the critical gates.

---

*Document Version 1.1 — Prepared by SAS Team — 2026-04-17*
*Source: EPICS_Enstructure_DataLabeling.md (Epic 1) | PRD_Enstructure_DataLabeling.md*
*Status: Draft*
