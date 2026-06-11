# Reference Architecture

*Status: research note — as of June 2026.*

This is the opinionated end-to-end system design that ties together the seven sibling research notes into one buildable system: passive-ish glasses capture + wearable biometrics → a chat assistant that reasons over both streams ("5 coffees seen by glasses + HRV down 8 ms → that's your jitter"). It is honest about the two load-bearing gaps — **no always-on passive capture on Meta** (and only marginal passive capture on open hardware), and **near-real-time, not true-real-time, wearable data** — and it draws the on-device/cloud boundary exactly where privacy and physics force it.

---

## System block diagram

```
        ════════════ ON-DEVICE (glasses + phone companion) ════════════ │ ═══════════════ CLOUD ═══════════════
                                                                         │
  ┌──────────┐  BLE frames   ┌─────────────────────────────────────┐    │   ┌────────────────────────────────┐
  │ GLASSES  │ ────────────► │ (1) CAPTURE LAYER (phone companion) │    │   │ (2) INGESTION                  │
  │ Frame /  │  trigger:     │  • cadence: trigger-burst + low-FPS │    │   │  • event-upload API (keyframes │
  │ AugmentOS│  voice/button │  • keyframe gate: blur/dark → pHash │────┼──►│    + structured labels)        │
  │ camera + │  /IMU/gaze    │    dedup → CLIP-cluster → relevance │    │   │  • wearable webhooks (Spike/   │
  │ mic+IMU  │               │  • FACE DETECT + BLUR (never recog) │    │   │    Terra) → biometric queue    │
  └──────────┘               │  • drops >90% of frames             │    │   └───────────┬────────────────┬───┘
                             └─────────────────────────────────────┘    │               │                │
  ┌──────────┐  OAuth        ┌─────────────────────────────────────┐    │   ┌───────────▼──────┐  ┌──────▼────────────┐
  │ WEARABLE │ ◄───────────► │ aggregator widget (Spike/Terra)     │    │   │ (3) VISION PROC. │  │ (5) BIOMETRIC     │
  │ Whoop/   │  (no raw      │  → user consents, tokens in Keychain│────┼──►│  async workers:  │  │  INGEST + NORM.   │
  │ Oura/Fit │   stream to   └─────────────────────────────────────┘    │   │  Haiku caption,  │  │  TimescaleDB rows │
  └──────────┘   our device)                                            │   │  OCR, Passio nut.│  │  + baselines      │
                                                                         │   └───────┬──────────┘  └──────┬────────────┘
  selected keyframes + structured labels ──────────────────────────────►│           │                     │
  (raw video NEVER leaves device)                                        │   ┌───────▼─────────────────────▼────────┐
                                                                         │   │ (4) LIFELOG TIMELINE BUILDER          │
  ┌──────────┐                                                           │   │  boundary detect (CLIP sim + ADWIN/   │
  │ (8)CLIENT│ ◄──── chat / answers / "delete today" ────────────────────┼──►│  GEBD) + biometric-fused cut → events │
  │   APP    │                                                           │   └───────────────┬───────────────────────┘
  │ (phone)  │                                                           │                   ▼
  └────┬─────┘                                                           │   ┌───────────────────────────────────────┐
       │  "why am I jittery?"                                            │   │ (6) MEMORY STORE                      │
       │                                                                 │   │  Postgres: pgvector (L1 event/chat    │
       └──────────────────────────────────────────────────────────────► │   │  vectors) + TimescaleDB (biometrics)  │
                                                                         │   │  + Graphiti temporal KG (L2)          │
  ┌───────────────────────────────────────────────────────────────────┐ │   │  + Mem0 durable facts (L3)            │
  │ (9) PRIVACY/SECURITY CROSS-CUTS                                    │ │   └───────────────┬───────────────────────┘
  │  on-device filter+blur · TLS 1.3 · AES-256/per-user keys ·        │ │                   ▼
  │  PKCE+rotating tokens · user retention windows · 1-tap delete     │ │   ┌───────────────────────────────────────┐
  └───────────────────────────────────────────────────────────────────┘ │   │ (7) REASONING / CHAT SERVICE          │
                                                                         │   │  PHIA-style ReAct: Thought→Act(Pandas │
                                                                         │   │  code / RAG retrieve)→Observe ·       │
                                                                         │   │  guardrails · verifier · disclaimer   │
                                                                         │   └───────────────────────────────────────┘
```

**The boundary, stated plainly:** everything left of the `│` runs on the glasses or the paired phone. **Raw video never crosses it** — only selected, face-blurred keyframes and structured labels do. Vision *quantification*, timeline building, memory, and reasoning live in the cloud. (Passio can also run fully on-device; see component 3.)

---

## Component-by-component rationale

### (1) Capture layer — glasses app + phone companion

The glasses are a thin sensor; the **phone companion does the on-device work**. Per the [capture strategy](../01-hardware/12-capture-strategy.md), all-day continuous video is dead on 2026 hardware — battery (Frame's 210 mAh, ~6 hr camera-heavy) and thermal shutdown (~41–42 °C skin-contact ceiling) make it 🔴 Not possible. The recommended profile is a **trigger-first hybrid**: voice/button (and IMU/gaze where available) fires a 1–3 s burst for meals/drinks/activities, with an **opt-in low-FPS "context" mode** (one frame / 45–60 s, camera power-gated between shots). On Meta the profile is **trigger-only** — Meta exposes no continuous-capture API and its LED + tamper detection make covert passive lifelogging 🔴 against policy. On-device **keyframe selection is non-negotiable**: blur/dark gate → perceptual-hash dedup → CLIP-cluster → a lightweight "food/drink/activity relevant?" gate, dropping >90% of frames before anything leaves the device. **Face detection + irreversible blur** runs here too (never recognition — see component 9).

### (2) Ingestion

Two inbound paths. **Event uploads:** the phone POSTs selected keyframes + their on-device structured labels to an event-upload API (small payloads, since raw video never ships). **Wearable webhooks:** biometrics arrive via an aggregator, not 5–15 direct vendor integrations. Per [aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md), pick **Spike** (first-party MCP server — shortest path from a Whoop/Oura feed to LLM fusion) or **Terra** (broadest device coverage, clean credit pricing) for the MVP; either yields a real biometric feed in days. ✅ Real-time webhooks are confirmed (Terra even streams beat-by-beat HR), but practically the loop is **near-real-time** — wearable sync cadence and webhook delivery mean minutes, not seconds. The aggregator widget handles OAuth; tokens land in the phone's Keychain/Keystore, never our servers in plaintext.

### (3) Vision processing — model choice + async pipeline

This runs as **async cloud workers** on the tiny gated keyframe set (not the live stream). Per [vision models & food recognition](../03-ai-ml/30-vision-models-and-food-recognition.md), recognition is solved-enough but **quantification is not**. The tiered stack: on-device gate (component 1) → **Claude Haiku 4.5** captioning (~$0.0016/image, fast, no refusal issues — ✅ the best frontier pick for scene/food captioning) → structured nutrition via **Passio** (on-device, privacy-preserving, 3.5M foods) with **Nutritionix** natural-language logging as a fusion-friendly fallback that consumes the caption text directly. OCR (Apple Vision / ML Kit / PaddleOCR) extracts label/menu/logo text as confidence-raising evidence. **Claude Opus 4.8 is reserved for the reasoning turn** (component 7), not per-frame captioning. Be honest in-product: calorie/macro numbers are 🟡 estimates, never lab-grade.

### (4) Lifelog timeline builder

Converts the sparse caption/OCR/detection stream into a **structured event log** that joins on time with biometrics. Per the [lifelogging pipeline](../03-ai-ml/31-lifelogging-pipeline.md), the hard stage is **event-boundary detection** (🟡 active research): a cosine-distance signal over the CLIP keyframe-embedding sequence, smoothed and thresholded with an **ADWIN-style change detector** (borrowing the SR-/R-Clustering skeleton) or a streaming GEBD model. The product's differentiator lives here: **fuse biometric change-points into boundary detection** — a Whoop strain spike or HRV drop is a strong prior for cutting a workout or stress event the camera alone would miss. Output is append-only, local-tz-timestamped events carrying `type`, `items`, `evidence` (frame IDs, OCR strings), and a `confidence`.

### (5) Biometric ingestion & normalization

Webhook payloads from the aggregator are normalized into **TimescaleDB hypertables** inside the same Postgres. Per [memory architecture](../03-ai-ml/32-memory-architecture.md), biometrics are the trap: a number like HRV=34 carries no semantic content worth vectorizing — it belongs in a **time-series table you `JOIN` and aggregate**, not an ANN index. This stage also maintains **personal baselines** (30-day rolling RHR, HRV, recovery), since population thresholds mislead. **Whoop's resale ban survives the aggregator** ([aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md)): architect for per-user, user-consented reasoning only — never redistribute or resell Whoop-derived data.

### (6) Memory store

One transactional spine, three primitives, per [memory architecture](../03-ai-ml/32-memory-architecture.md):
- **L1 — pgvector**: embeds NL **event summaries** + chat history for semantic + time-filtered RAG (pgvector 0.8.0's iterative index scans fix the `WHERE user_id AND ts >` overfiltering we run constantly). ✅
- **Time-series — TimescaleDB**: raw biometrics, in the *same* Postgres, so the signature fusion query (join a latte event to the HRV reading 90 min later) is a **SQL `JOIN`, not a cross-service orchestration**. ✅
- **L2 — Graphiti temporal KG**: bi-temporal edges separating *valid time* (when a fact was true) from *ingestion time* (when we recorded it) — load-bearing because **glasses process footage late** and baselines drift; superseded facts are closed, not deleted. 🟡 Add when trend/causality becomes a headline feature, not on day one.
- **L3 — Mem0 durable facts** (on the same pgvector): intolerances, baselines, goals that must be in every turn's context.

MVP ships **L1 + L3**; L2 earns its complexity later. A nightly "sleep-time" job summarizes the day's events → embeds (L1) → updates facts (L3) → writes bi-temporal edges (L2).

### (7) Reasoning / chat service

Per the [health reasoning engine](../03-ai-ml/33-health-reasoning-engine.md), this is a **layered** system, not a monolithic LLM. **Never let the LLM do the math** — PHIA's text-only numeric agent scored 22% vs **84% when allowed to write and run Python**. So: **Layer 1** is a Pandas stats engine (correlations, baselines, deltas — deterministic); **Layer 3** is a **PHIA-style ReAct agent** (Thought → Act: run code / RAG-retrieve → Observe) on **Claude Opus 4.8** that narrates *only* from retrieved values; **Layer 2** (optional, offline) is DoWhy on a small curated relationship set for cautious effect *estimates*. The guardrail stack is non-negotiable: RAG over a **curated, versioned** physiology corpus (forbid the model from minting numbers or citations), tool-grounded numbers, an uncertainty/confidence gate, a cross-model verifier, and a **persistent never-diagnose disclaimer** (🔴 diagnosis is against policy — surface associations, never causation-as-fact).

### (8) Client app

The phone app is both the **capture host** (it runs the on-device pipeline of component 1) and the **chat surface**. It owns the consent UX (layered: capture / cloud-processing-off-by-default / wearable-connect / AI-training-opt-in), the in-app capture indicator, and **granular deletion** ("delete this moment / today / everything") propagated to all backends within a stated SLA — explicitly better than Meta's one-by-one, year-long retention.

### (9) Privacy & security cross-cuts

Per [privacy, security & ethics](../04-market-and-regulatory/42-privacy-security-ethics.md), the architecture *is* the privacy posture. **Raw video never leaves the device** (🔴 don't upload raw); **on-device face detection + blur** before any upload (face **recognition** of bystanders is 🔴 never performed — BIPA/EU AI Act); **extract-then-drop** (upload the label "oat-milk latte ~12oz," not the pixels). Transport is TLS 1.3; at rest is AES-256 with per-user keys; OAuth uses PKCE + rotating refresh tokens + short-lived (5–15 min) access tokens per RFC 9700. User-set retention windows + one-tap deletion, no broker/ad-network sharing, and an EU mode (recognition disabled, blurring mandatory). The >90% on-device drop rate is both efficiency *and* compliance.

---

## End-to-end data flow: "5 coffees → jittery"

User, 4 p.m.: *"Why do I feel jittery?"*

1. **Capture (on-device).** Across the morning, five coffee moments triggered bursts (voice/button or relevance gate). For each, the phone ran blur/dedup/CLIP gating, **blurred bystander faces**, and ran Passio + OCR on-device → it kept ~5 keyframes and a label per drink, dropping the rest. *(Boundary: raw frames never left the phone.)*
2. **Ingestion (→ cloud).** The phone POSTed those keyframes + labels to the event-upload API. Independently, Whoop synced and the aggregator webhook pushed this morning's HRV/RHR samples (near-real-time) into the biometric queue.
3. **Vision processing (cloud).** Async workers confirmed/captioned each keyframe with **Claude Haiku 4.5** ("a to-go espresso cup, Blue Bottle"), OCR added the logo, Passio resolved the drink. Five coffee events, each ~confidence 0.86.
4. **Timeline build (cloud).** The builder merged them into five `type: coffee` events with local-tz timestamps and evidence — joinable to biometrics on time.
5. **Biometric normalization (cloud).** HRV samples landed in TimescaleDB; the baseline service flagged HRV ~8 ms below the user's 30-day baseline and RHR up ~6 bpm.
6. **Memory (cloud).** Events embedded into pgvector (L1); biometrics in TimescaleDB; "caffeine-sensitive" / RHR baseline available from Mem0 (L3).
7. **Reasoning (cloud).** The query hits the **ReAct agent**. *Thought:* "Get today's caffeine load + HRV/RHR deltas vs baseline." *Act:* runs **Pandas** — sums ~400 mg caffeine, computes the HRV z-score (the model does **not** do this arithmetic itself). *Act:* RAG-retrieves curated literature on caffeine's sympathetic HRV depression. *Observe → answer:* "You've had ~400 mg of caffeine (glasses saw 5 coffees, last ~90 min ago) and your HRV is down 8 ms with RHR up 6 bpm vs your normal — a pattern consistent with caffeine's stimulant effect. **This is an association from your own data, not a diagnosis.**" The verifier checks claims against retrieved evidence; the disclaimer is non-dismissible.
8. **Client.** The phone renders the answer with the underlying numbers and a one-tap "delete today."

**Where the gap shows:** the glasses didn't *passively* see all five coffees by themselves — they were trigger-captured (or relevance-gated from a low-FPS floor), because true always-on passive capture is 🔴 not available on Meta and only marginal on open hardware. And the HRV drop was **near-real-time**, not instantaneous. The honest product still wins on the *fusion + counting-over-time* it does deliver.
