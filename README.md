# Glasses + Biometrics Health Companion — Research Repository

*Status: research note — as of June 2026.*

This repository is the grounded research foundation for a product north star: **an app paired to smart glasses that passively captures what you do all day (food, drinks, activities) and fuses it with wearable biometrics (Whoop / Oura / Fitbit: HRV, resting HR, recovery, strain, sleep) into a chat assistant that reasons over *both* streams.** The canonical use case — you ask "why do I feel jittery?" and it answers *"you had 5 coffees this morning (seen by the glasses) and your HRV dropped 8 ms last night (from Whoop)"* — is a **time-aligned JOIN** between what happened in the world and what happened in your body. As of June 2026, **no shipping product occupies this wedge**, but the path to it requires several honest concessions documented here. This repo is research to ground a future build, not product code.

## Status legend

These markers are used across every document:

| Marker | Meaning |
| --- | --- |
| ✅ Confirmed | Verified against a primary/official source; available today. |
| 🟡 Announced, not yet available | Real and on the roadmap, but in preview, gated, or not yet shipping. |
| 🔴 Not possible / against policy | Blocked by hardware, API terms, law, or platform policy as of June 2026. |

## Start here

**→ [Feasibility Summary](docs/00-overview/01-feasibility-summary.md)** is the one-page synthesis: what is buildable in 2026, what is not, and the recommended v1 shape. If you read one document, read that one. For the product framing and v1 scope, read the [Vision & Scope](docs/00-overview/00-vision-and-scope.md) note next.

## Table of contents

### 00 — Overview
- [Vision & Scope](docs/00-overview/00-vision-and-scope.md) — north-star scenario, v1 scope (in/out), personas, guiding principles, repo glossary.
- [Feasibility Summary](docs/00-overview/01-feasibility-summary.md) — the decision-useful synthesis across all sections.

### 01 — Hardware (smart glasses)
- [Smart Glasses Trade Study](docs/01-hardware/10-smart-glasses-trade-study.md) — every camera-capable platform compared on capture, egress, battery, and publishing.
- [Meta Ray-Ban Deep Dive](docs/01-hardware/11-meta-ray-ban-deep-dive.md) — the Wearables Device Access Toolkit, its hard limits, and the partnership path.
- [Capture Strategy](docs/01-hardware/12-capture-strategy.md) — trigger-first interval-stills design under battery/thermal/policy constraints.

### 02 — Wearables & health data
- [Wearable Device APIs](docs/02-wearables-health-data/20-wearable-device-apis.md) — Whoop, Oura, Fitbit/Google Health, HealthKit, Garmin, Polar, Withings: what each cloud API actually exposes.
- [Aggregator Platforms](docs/02-wearables-health-data/21-aggregator-platforms.md) — Terra, Spike, Junction, Rook, Thryve, Sahha, Open Wearables: buy-vs-build the integration layer.
- [Biometric Data Model](docs/02-wearables-health-data/22-biometric-data-model.md) — baseline-relative deltas, data freshness tiers, and which signals to trust.

### 03 — AI / ML
- [Vision Models & Food Recognition](docs/03-ai-ml/30-vision-models-and-food-recognition.md) — VLMs vs specialized nutrition APIs for egocentric food/scene understanding.
- [Lifelogging Pipeline](docs/03-ai-ml/31-lifelogging-pipeline.md) — 7-stage first-person frames → structured daily timeline, on-device/cloud split.
- [Memory Architecture](docs/03-ai-ml/32-memory-architecture.md) — pgvector + time-series + fact store + bi-temporal knowledge graph for late-arriving data.
- [Health Reasoning Engine](docs/03-ai-ml/33-health-reasoning-engine.md) — descriptive/associative/causal layers, tool-grounded numbers, hallucination guardrails.

### 04 — Market & regulatory
- [Competitive Landscape](docs/04-market-and-regulatory/40-competitive-landscape.md) — physiology-first vs intake-first incumbents; where the unoccupied wedge is.
- [Regulatory Compliance (US-first)](docs/04-market-and-regulatory/41-regulatory-compliance.md) — FDA general-wellness lane, the Whoop cautionary tale, FTC, and state laws.
- [Privacy, Security & Ethics](docs/04-market-and-regulatory/42-privacy-security-ethics.md) — bystander capture, on-device-first, token security, deletion UX.

### 05 — Architecture
- [Reference Architecture](docs/05-architecture/50-reference-architecture.md) — end-to-end system design from capture to chat.
- [Data Model & Personal Timeline](docs/05-architecture/51-data-model-and-timeline.md) — the append-only event log joined to biometric time-series.
- [Tech Stack](docs/05-architecture/52-tech-stack.md) — concrete component and vendor choices.
- [MVP Roadmap](docs/05-architecture/53-mvp-roadmap.md) — phased build plan toward a shippable v1.
- [Open Questions & Risks](docs/05-architecture/54-open-questions-and-risks.md) — what is still unknown and what could kill the product.

### References
- [References](docs/references.md) — consolidated source list across the repository.

## Headline findings

- **The fusion wedge is real and currently unoccupied — but time-boxed.** As of June 2026 no shipping product fuses passive *visual* intake context (food/drinks/activity seen by a camera) with continuous physiology into a causal chat assistant. Incumbents split into physiology-first chat (Whoop Coach, [Oura Advisor](https://ouraring.com/)) that is blind to intake, and intake-first tools that cannot reason over biometrics. The moat is the *fused, time-aligned record plus a reasoning layer over it* — not any single sensor — and Meta/Apple are the watch items, not the smaller AI-coach startups.

- **Glasses capture is trigger-only, not passive — by policy, not just battery.** Meta's [Wearables Device Access Toolkit](https://developers.meta.com/blog/introducing-meta-wearables-device-access-toolkit/) (developer preview; public publishing limited to select partners with general availability targeted for 2026 🟡) grants camera/photo/video access **only inside an active, user-initiated session — there is no background or always-on path** ([Meta DAT iOS repo](https://github.com/facebook/meta-wearables-dat-ios)). A hard battery/thermal wall (≈45–60 min continuous capture on most devices) makes all-day *video* physically impossible regardless. So "the glasses saw your coffees" must mean the user fired a one-gesture trigger at each one 🔴 (always-on). The product job is to make that trigger so cheap it *feels* passive.

- **Wearable biometrics are near-real-time (≈15–60 min stale), not live.** Whoop computes one overnight HRV/recovery value *after* a completed sleep cycle, Oura exposes HRV at 5-minute granularity but syncs intermittently, and [Apple HealthKit has no cloud API at all](docs/02-wearables-health-data/20-wearable-device-apis.md). Truly live HR exists only as device-local BLE, never a cloud stream. The only genuinely near-real-time intake-aligned signal is an OTC CGM ([Dexcom Stelo](https://investors.dexcom.com/news/news-details/2024/Stelo-by-Dexcom-First-Glucose-Biosensor-to-be-Cleared-by-FDA-as-Over-the-Counter/default.aspx), FDA-cleared March 2024; Abbott Lingo, June 2024). The assistant must say *"your HRV last night"* and never imply live monitoring.

- **The FDA general-wellness lane is favorable but strict after Jan 6, 2026.** The [revised General Wellness guidance](https://www.cov.com/news-and-insights/insights/2026/01/fda-issues-revised-guidance-on-general-wellness-products) explicitly permits non-invasive products to surface HRV, sleep, and pulse for wellness, turning on *how a product is advertised* rather than whether outputs are "inherently associated" with disease. But it prohibits disease references, clinical/diagnostic thresholds, and self-generated clinical-parameter estimates. The [July 2025 Whoop blood-pressure warning letter](https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/warning-letters/whoop-inc-709755-07142025) is the cautionary tale: the app must *consume* wearable metrics and never *generate* its own.

- **Privacy is the architecture, not a feature.** The dominant risk is bystander capture, not the user's own data. The only viable 2026 design is on-device-first: keyframe extraction and irreversible face blurring before anything touches the cloud, raw video that never leaves the phone, upload of structured labels ("oat-milk latte ~12 oz") not pixels, no bystander face recognition, and user-owned retention with one-tap deletion. Collecting *less* — not collecting carefully — is the mitigation, and it is also the most credible moat against Meta.

- **Reliability is plumbing, not a smarter model.** Google's [PHIA agent](https://www.nature.com/articles/s41467-025-67922-y) (Nature Communications, 2026) shows the path: offload all math to a code-execution runtime and ground narrative strictly in retrieved data, lifting numeric-reasoning reliability dramatically over a bare LLM. Combined with RAG over a curated literature corpus, uncertainty gating, and a hard never-diagnose policy, this is what keeps a capable model honest about the user's own two streams. WHOOP's API terms also bar reselling/redistributing its data *even with user consent* 🔴 — a hard, day-one architectural constraint ([WHOOP API Terms of Use](https://developer.whoop.com/api-terms-of-use/)).

---

*This is research-stage material, dated June 2026, intended to ground a future build. It is **not medical advice** and describes a wellness — not clinical — product.*
