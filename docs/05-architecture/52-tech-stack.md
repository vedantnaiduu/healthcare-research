# Tech Stack

*Status: research note — as of June 2026.*

This note pins concrete technology choices for the product — native iOS + glasses companion on the client, Python/FastAPI on the backend, Postgres (pgvector + TimescaleDB) as the system of record, Claude for vision and reasoning, and Terra/Spike as the wearable aggregator — and attaches a rough monthly cost model at 100 / 1,000 / 10,000 users. The throughline from the sibling research docs is consistent: **buy the commoditized plumbing (wearable integrations, vision captioning, food lookup) and spend the engineering budget on the differentiating fusion layer** ([memory](../03-ai-ml/32-memory-architecture.md), [reasoning](../03-ai-ml/33-health-reasoning-engine.md)). Everything below is a default to start from, not a lock-in.

---

## Stack summary

| Layer | Recommendation | Status | Why (vs. alternatives) |
|---|---|---|---|
| **Mobile — primary** | Native **iOS (Swift/SwiftUI)** | ✅ Required | HealthKit is **on-device only, no server API** ([wearable APIs](../02-wearables-health-data/20-wearable-device-apis.md)); reaching the Apple Watch base *requires* a native HealthKit bridge. Non-negotiable. |
| **Mobile — glasses companion** | Thin **iOS module wrapping the glasses vendor SDK** (BLE/Wi-Fi sync) | ✅ | Glasses SDKs are vendor-native; embed in the iOS app to share auth/session and run on-device keyframe gating ([vision](../03-ai-ml/30-vision-models-and-food-recognition.md)). |
| **Mobile — Android (later)** | Defer; revisit with **KMP** (Kotlin Multiplatform) for shared business logic | 🟡 | Android lacks the HealthKit forcing function; Samsung Health/Health Connect are separate work. Don't pay cross-platform tax day one. |
| **Backend** | **Python 3.12 + FastAPI** (async), Pydantic, Celery/RQ workers | ✅ | The reasoning engine is Pandas + ReAct + DoWhy ([reasoning](../03-ai-ml/33-health-reasoning-engine.md)) — all Python. FastAPI gives async I/O for webhooks/LLM streaming and first-class Anthropic + Mem0/Graphiti SDKs. |
| **Database** | **Postgres 16** + **pgvector** + **TimescaleDB** | ✅ | One transactional store: a glasses event JOINs to the HRV reading 90 min later as plain SQL ([memory](../03-ai-ml/32-memory-architecture.md)). |
| **Time-series** | **TimescaleDB hypertables** for raw biometrics | ✅ | Range-scan/aggregate numbers, not vectors. Partitioning + compression in the same Postgres. |
| **Vectors / RAG** | **pgvector** (event summaries + chat) | ✅ | Lowest friction; ~5–30 ms p95 to 10M vectors, cheapest under ~50M — years of runway for a per-user app. |
| **Durable facts** | **Mem0** on pgvector | ✅ MVP | Always-in-context intolerances/baselines/goals with ADD/UPDATE/DELETE consolidation; reuses existing infra. |
| **Temporal KG** | **Graphiti** (Neo4j/FalkorDB) | 🟡 Phase 2 | Bi-temporal edges for late-arriving glasses data + drifting baselines. Earns its ops cost only once trend/causality is a headline feature. |
| **Vision captioning** | **Claude Haiku 4.5** (`claude-haiku-4-5`) | ✅ | ~$0.0016/image, fast, no refusal issues, NL output the assistant reasons over. Gated behind on-device keyframe detection. |
| **Structured nutrition** | **Passio** (on-device SDK), Nutritionix fallback | ✅ | On-device path matches passive/privacy-sensitive capture; resolve Haiku caption → grams/macros. |
| **LLM — chat/reasoning** | **Claude Opus 4.8** (`claude-opus-4-8`) primary; **Sonnet 4.6** (`claude-sonnet-4-6`) for cheaper turns | ✅ | Opus for the fused "why am I jittery?" reasoning turn; Sonnet to trim cost on routine chat. |
| **Wearable aggregator** | **Spike** (AI/MCP-first) or **Terra** (breadth/pricing) | ✅ | Removes months of OAuth plumbing for ~$400–500/mo at MVP ([aggregators](../02-wearables-health-data/21-aggregator-platforms.md)). |
| **Hosting / infra** | Managed container platform (Fly.io / Render / AWS ECS) + **managed Postgres** (Neon/Timescale Cloud/RDS) | ✅ | Don't self-run Postgres for HRV-grade PII early; managed backups/PITR. |
| **Auth — users** | Sign in with Apple + JWT sessions | ✅ | Native iOS expectation; minimal friction. |
| **Auth — wearables** | OAuth2 handled by the **aggregator widget**; we store refresh tokens encrypted (KMS) | ✅ | Terra/Spike own per-vendor OAuth; we keep `offline`-scope refresh tokens for direct hybrid later. |
| **Observability** | **Langfuse** (LLM traces/cost) + OpenTelemetry + Sentry | ✅ | Per-turn token attribution is the cost lever; trace the ReAct loop and verifier. |

---

## Client: native iOS first, glasses companion, cross-platform later

Apple HealthKit has **no cloud endpoint** — every read happens on-device ([wearable APIs](../02-wearables-health-data/20-wearable-device-apis.md)). Since Apple Watch is the largest installed base, a native iOS app that reads HealthKit and syncs chosen types to the backend is **architecturally mandatory**, not a preference. We build the glasses experience as a companion module *inside* that same iOS app, wrapping the vendor's BLE/Wi-Fi SDK so it shares the auth session and can run the on-device keyframe gate that drops 95%+ of frames before any cloud cost or photo egress ([vision](../03-ai-ml/30-vision-models-and-food-recognition.md)). **Buy-vs-build:** buy the glasses SDK and Passio's on-device recognizer; build the capture orchestration and privacy controls. Android is deferred — there's no HealthKit-style forcing function, and Health Connect/Samsung Health is a separate integration. When it lands, Kotlin Multiplatform can share the API client and business logic while keeping native health bridges per platform.

## Backend: Python/FastAPI

The defensible work — the [reasoning engine](../03-ai-ml/33-health-reasoning-engine.md) — is a layered Python system: Pandas for deterministic stats (the 22%→84% reliability jump comes from executing code, not generating numbers), a ReAct agent for narrative, and DoWhy for the rationed causal layer. That alone settles the language: keep the orchestrator in the same runtime as the math. **FastAPI** adds async I/O (essential for fan-in webhook bursts from the aggregator and streaming Claude responses), Pydantic validation that pairs with Claude structured outputs, and mature Anthropic / Mem0 / Graphiti SDKs. Node would force a polyglot split (JS API ↔ Python data science) with no upside here. Background work (nightly "sleep-time" memory consolidation, batch captioning) runs on Celery/RQ workers.

## Database: one Postgres, three shapes

Per the [memory doc](../03-ai-ml/32-memory-architecture.md), the data has three shapes — event log, time-series biometrics, durable facts — and the biggest architectural win is keeping them in **one transactional store** so the signature fusion query is a SQL `JOIN`, not cross-service orchestration. We anchor on **Postgres 16** with **pgvector** for event-summary/chat embeddings and **TimescaleDB hypertables** for raw HRV/HR/sleep series (numbers get range-scanned and aggregated, never vectorized). pgvector 0.8's iterative index scans handle the constant `WHERE user_id=… AND ts>…` pattern without overfiltering. **Time-series strategy:** Timescale hypertables (auto-partitioned by time) over hand-rolled partitioned tables — we get compression and continuous aggregates for free. **Buy-vs-build:** use **managed Postgres** (Neon, Timescale Cloud, or RDS) — running HRV-grade PII storage yourself with PITR/backups is not where early effort belongs.

## Memory / KG layer

Following the doc's "start lean" guidance: ship **Layers 1 + 3** for the MVP — pgvector for RAG over event summaries, **Mem0** (on the same pgvector) for the handful of always-in-context facts (intolerances, baselines, goals) with its ADD/UPDATE/DELETE consolidation. Defer **Graphiti's bi-temporal KG** to Phase 2; it's the right answer for late-arriving glasses footage and "your baseline drifted from 58 to 63 over six months," but it adds Neo4j/FalkorDB ops cost that only pays off once time-aware causality is a headline feature. We explicitly avoid adopting Letta wholesale — its agent-OS would take the fusion loop out of our hands — while borrowing its sleep-time pattern as the nightly consolidation job.

## Vision + LLM

The [vision doc](../03-ai-ml/30-vision-models-and-food-recognition.md) lands on a tiered pipeline: on-device keyframe gate → **Claude Haiku 4.5** (`claude-haiku-4-5`, ~$0.0016/1.15MP image) for captioning → **Passio** (on-device, 3.5M foods, privacy-preserving) for grams/macros, with **Nutritionix** natural-language logging as a fusion-friendly fallback that takes the caption text directly. Haiku is preferred for high-volume captioning: cheaper than most specialized food APIs, no refusals, flexible NL output. For the **chat/reasoning turn that fuses** the caption stream with biometrics ("5 coffees + HRV −8 ms"), we default to **Claude Opus 4.8** (`claude-opus-4-8`, $5/$25 per Mtok) and route routine/cheap turns to **Claude Sonnet 4.6** (`claude-sonnet-4-6`, $3/$15) to control cost. The reasoning turn uses tool-grounded numbers + a cross-model verifier (a Haiku/Sonnet check of Opus's claims) per the [reasoning doc](../03-ai-ml/33-health-reasoning-engine.md). All Claude pricing verified against the repo's Claude API skill (cached 2026-05-26).

## Aggregator, infra, auth, observability

**Aggregator (buy):** start with **Spike** if we commit to the LLM-fusion thesis (first-party MCP server is the shortest path from a Whoop/Oura feed to the assistant) or **Terra** for device breadth + predictable credit pricing ([aggregators](../02-wearables-health-data/21-aggregator-platforms.md)). Plan a Phase-2 hybrid: direct Whoop/Garmin integration once usage justifies it. **Hard constraint:** Whoop's ToS forbids reselling/relicensing its data even with consent — architect for per-user, user-consented reasoning only. **Auth:** Sign in with Apple for users; wearable OAuth2 is handled by the aggregator widget, and we store `offline`-scope refresh tokens encrypted via KMS so a future direct integration doesn't re-prompt. **Observability:** **Langfuse** for per-turn LLM token/cost attribution (the main cost lever), OpenTelemetry traces across the ReAct loop, Sentry for app errors.

---

## Rough monthly cost model

**Assumptions** (deliberately conservative): each active user has the glasses gate forward **~20 captioned frames/day** after dedup (95%+ of frames dropped on-device); each captioned image ≈ 1568 tokens in + ~150 out on **Haiku 4.5**; users send **~8 chat msgs/day**, of which ~6 are routed to **Sonnet 4.6** and ~2 to **Opus 4.8**; each chat turn ≈ 4,000 input tokens (fused context: facts + retrieved summaries + biometric slice) + 600 output; **prompt caching** assumed on the stable system/context prefix, so we discount chat input ~60%. Aggregator modeled at **~$0.40/active user/mo** (Terra/Spike effective blended rate) with a **~$450 floor**. Infra = managed Postgres + containers + Langfuse. Figures are order-of-magnitude planning numbers, not quotes; 30 active days/mo.

| Cost line | 100 users | 1,000 users | 10,000 users |
|---|---:|---:|---:|
| **Aggregator** (floor → per-user) | $450 (floor) | $450 (floor) | $4,000 |
| **Vision captioning** — Haiku 4.5 (20 img/day) | ~$110 | ~$1,100 | ~$11,000 |
| **Chat — Sonnet 4.6** (6 msg/day, cached) | ~$45 | ~$450 | ~$4,500 |
| **Chat — Opus 4.8** (2 msg/day, cached) | ~$40 | ~$400 | ~$4,000 |
| **Infra** (managed PG + containers + Langfuse + Sentry) | ~$300 | ~$700 | ~$3,500 |
| **Total / month** | **~$945** | **~$3,100** | **~$27,000** |
| **Per active user / month** | ~$9.45 | ~$3.10 | ~$2.70 |

**Reading the model.** At 100 users the **aggregator floor + infra baseline dominate** (~80%) — LLM spend is noise, so use Opus liberally while iterating. By 10k users the cost flips: **vision captioning (~$11k) is the single largest line**, which validates the keyframe-gate design (drop the dedup ratio and this line explodes) and the choice of Haiku over a mid-tier model for captioning. **Levers if economics tighten:** (1) tighten on-device gating from 20→10 frames/day roughly halves the vision line; (2) batch non-urgent captions through the **Batches API at 50% off**; (3) push more chat to Sonnet, reserving Opus for genuinely hard fusion turns; (4) go **hybrid-direct** on Whoop/Garmin past ~a few thousand users to shed per-user aggregator fees. Per-user cost falling from ~$9.45 → ~$2.70 as the fixed floors amortize is the headline: the model is floor-bound early and marginal-cost-bound at scale, and the marginal cost (~$2.70/user, mostly vision + a few cents of chat) is comfortably inside any plausible subscription price.
