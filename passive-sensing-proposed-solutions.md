# Passive Sensing on Smart Glasses: Proposed Solution Architectures

> **Research Date**: June 10, 2026
> **Companion to**: [`behavioral-context-wearables-research.md`](./behavioral-context-wearables-research.md) (the problem-space research). That document established *what* the Behavioral Context Gap is and *why* it matters. This document proposes *how to build* the solution: concrete architectures for passive sensing on smart glasses (Meta Ray-Ban first), AI-triggered "life clipping," and linkage of captured behavioral context to medical data.
> **Grounding inputs**: 269 scraped Reddit posts across 9 communities (real human sentiment — see [`scrape/reddit-sentiment-synthesis.md`](./scrape/reddit-sentiment-synthesis.md)), Microsoft Scout's Autopilot architecture, Dimenso's ambient-science pattern, and the June-2026 open-source smart-glasses ecosystem.

---

## Table of Contents

1. [The Vision, Restated as an Engineering Problem](#1-the-vision-restated-as-an-engineering-problem)
2. [What Changed Since the Foundation Research](#2-what-changed-since-the-foundation-research)
3. [The Demand Evidence (Real Human Sentiment)](#3-the-demand-evidence)
4. [Two Architectural Patterns to Steal: Scout and Dimenso](#4-two-architectural-patterns-to-steal)
5. [Proposed Solution Architectures (A–E)](#5-proposed-solution-architectures)
6. [The Common Core: Trigger Pipeline Design](#6-the-common-core-trigger-pipeline-design)
7. [Linking Context to Medical Data](#7-linking-context-to-medical-data)
8. [The Leverage Map: Open-Source Repos to Build On](#8-the-leverage-map)
9. [Phased Build Plan](#9-phased-build-plan)
10. [Privacy Architecture (Non-Negotiables)](#10-privacy-architecture)
11. [Open Questions & Risks](#11-open-questions--risks)
12. [Sources](#12-sources)

---

## 1. The Vision, Restated as an Engineering Problem

**Vision**: Glasses passively sense your life, AI clips the moments that matter, and those clips — with their physiological and situational metadata — become a *behavioral context record* that links to your medical data. Your doctor sees "HRV collapsed Tuesday 10:14 PM"; you (and, with consent, your clinician) also see *the argument that caused it*.

Decomposed, this is five engineering problems:

| # | Problem | State of the art (June 2026) |
|---|---|---|
| P1 | **Sense passively all day** without killing battery or social acceptability | EgoTrigger (audio-gated camera, −54% frames), MemoMind One (16h, camera-free), Silero VAD (1.8MB, ~1ms/30ms chunk) |
| P2 | **Decide what matters** (the trigger) | HRV deviation (HeartbeatCam: 1.5 SD below 1-week baseline), audio event classes (YAMNet, 521 classes), conversational/affect cues |
| P3 | **Clip and structure the moment** | Ring buffer + retroactive save (ShadowPlay pattern); Dimenso (egocentric capture → structured records); Omi (audio → transcript → memory objects) |
| P4 | **Interpret across streams** ("why did my body do that?") | GLOSS multi-agent sensemaking (87.93%); LLM-on-FHIR; MindScape RCT |
| P5 | **Link to medical data** with consent and standards | SMART on FHIR / FHIR R4, Apple HealthKit + Health Records, Fasten Health (open-source PHR), Open mHealth schemas |

Every solution below is a different packaging of P1–P5 under different hardware constraints.

---

## 2. What Changed Since the Foundation Research

Four developments materially de-risk the build relative to the foundation doc:

1. **Meta opened Ray-Ban to developers.** The **Meta Wearables Device Access Toolkit (DAT)** entered public developer preview December 2025: official iOS/Android SDKs ([facebook/meta-wearables-dat-ios](https://github.com/facebook/meta-wearables-dat-ios), [facebook/meta-wearables-dat-android](https://github.com/facebook/meta-wearables-dat-android)) exposing the 12MP camera, 5-mic array, and speakers of Ray-Ban Meta Gen 1/2, Ray-Ban Display, and Oakley Meta to *your own phone app*. Broader publishing opens through 2026. **The Meta Ray-Ban vision is now literally buildable without jailbreaks** — within constraints (phone-anchored streaming sessions; not unrestricted background capture).
2. **MentraOS went fully open source (MIT) in April 2026** ([Mentra-Community/MentraOS](https://github.com/Mentra-Community/MentraOS)), with a TypeScript SDK, app store (May 2026), and cross-device support (Mentra Live, Even Realities G1, Vuzix Z100). An "Android of smart glasses" now exists for the unconstrained-prototype path.
3. **The "memory glasses" category got consumer validation.** XGIMI's MemoMind One (CES 2026, $599, camera-free, 16h battery, AI long memory + transcription) proves all-day memory capture sells — and it has **no physiological or medical linkage**, confirming the white space.
4. **The agent pattern matured.** Microsoft Scout (Build 2026) defines the "Autopilot" category — always-on agents with their own governed identity, an Observe→Suggest→Act autonomy ladder, and a context layer (Work IQ) that accumulates understanding of the user. This is the right interpretive architecture for the health context layer (Section 4).

---

## 3. The Demand Evidence

Full synthesis in [`scrape/reddit-sentiment-synthesis.md`](./scrape/reddit-sentiment-synthesis.md). The four findings that shape the architectures:

1. **Users already do this job manually.** r/ouraring is a stream of stress graphs hand-captioned with the causal life event ("Spent the day with my MIL", 702 pts; "found out my husband is cheating", 393 pts). A 451-pt post asks for a tag that doesn't exist. The product automates an existing, visible behavior — the safest kind of product thesis.
2. **ADHD users are the beachhead.** Manual photo-clipping as memory prosthetic (5,874 pts), external time/memory scaffolding (1,656 pts), and the first organic adopters of memory glasses are neurodivergent reviewers. Frame V1 as assistive context memory.
3. **Privacy is the engagement magnet.** The single most-discussed glasses topic in the sample (126 comments) is the ethics of recording people. Architecture must default to *derived signals, not stored footage* (Section 10).
4. **Battery/wearability gates everything.** 16h camera-free beats 4h with camera. Audio-first sensing is the only all-day-viable default — consistent with EgoTrigger's finding (audio is cheap, video is expensive).

---

## 4. Two Architectural Patterns to Steal

### 4.1 Microsoft Scout → the "Health Autopilot" pattern

Scout ([Microsoft 365 Blog, June 2 2026](https://www.microsoft.com/en-us/microsoft-365/blog/2026/06/02/introducing-microsoft-scout-your-always-on-personal-agent/)) is an **always-on agent** that: (a) runs continuously in the background with **its own governed identity** (an Entra identity with credentials "scoped to the task at hand, redacted from logs"); (b) builds context through **Work IQ** — "learning how you work, what you care about, and what needs to happen next"; (c) operates on an autonomy ladder — observing → suggesting → acting — under explicit user/IT policy.

Translation to health:

| Scout concept | Health analog |
|---|---|
| Work IQ context layer | **Life IQ**: rolling model of your routines, relationships, stressors, sleep/recovery patterns, built from glasses-derived events + wearable physiology |
| Observing mode | Passive sensing + clipping only; weekly "here's what correlated" digest |
| Suggesting mode | JITAI-lite: "Your last 3 calls with X preceded HRV drops — schedule recovery time after the next one?" |
| Acting mode | With consent: pre-populate therapy prep notes, file EMA micro-surveys, write FHIR Observations to your PHR, book the follow-up |
| Governed agent identity | The agent holds **scoped OAuth grants** (SMART on FHIR scopes, HealthKit entitlements) — never raw credentials; every data access auditable by the user |

The autonomy ladder is also the **trust-onboarding strategy**: everyone starts in Observe; Suggest and Act are earned, per-domain, per-user.

### 4.2 Dimenso → the "structured extraction" pattern

Dimenso ([app.dimenso.ai](https://app.dimenso.ai/) — "Ambient AI for Scientific Discovery") puts AI safety glasses on scientists and converts passive egocentric capture of lab work into **structured, analysis-ready experimental records** — protocols, observations, timestamps — without the scientist stopping to write anything.

The generalization: **your life is the experiment; the lab notebook is your health record.** The pipeline shape is identical:

```
egocentric capture → segment into events → extract structured fields →
validate against schema → append to longitudinal record → make queryable
```

For Dimenso the schema is an experiment protocol. For us it is a **Behavioral Context Event** (Section 7.2): `{when, where-category, who-category, activity, affect-cues, transcript-summary, physiological-trace, user-annotation}` — which maps onto FHIR `Observation` resources. The key Dimenso lesson: **the clip is raw material, not the product. The structured record is the product.** This also collapses the privacy problem: once fields are extracted, the raw footage can be discarded by default.

---

## 5. Proposed Solution Architectures

Five architectures, ordered by increasing ambition. They share one trigger pipeline (Section 6) and one data model (Section 7). **A and C are buildable this quarter; D is the product; B is the research vehicle; E is the clinical wedge.**

---

### Solution A — "Clip" : Meta Ray-Ban companion app (the pragmatic consumer path)

**Thesis**: Build directly on the hardware people already wear (1M+ Ray-Ban Meta units) using Meta's official DAT. Accept the constraint that DAT is phone-anchored and session-based — and design *around* it with a wrist-triggered session model.

**Architecture**:
```
 Oura/Whoop/Apple Watch ──HealthKit/API──┐
 (continuous HRV/EDA/HR, always-on)      │
                                         ▼
                              ┌────────────────────┐
 Ray-Ban Meta ◄──BLE/WiFi────►│  PHONE COMPANION    │
 (camera, 5-mic, speakers,    │  APP (the brain)    │
  via Meta DAT sessions)      │                     │
                              │ • baseline model    │
                              │   (per-user HRV)    │
                              │ • trigger engine    │
                              │ • audio feature     │
                              │   extraction (local)│
                              │ • ring buffer (phone│
                              │   mic fallback)     │
                              │ • event store       │
                              └─────────┬───────────┘
                                        ▼
                          encrypted local store → opt-in cloud LLM
```

**How the clipping works under DAT constraints**: DAT gives your app camera/mic *streaming sessions* initiated through your phone app — not invisible 24/7 background recording (by design: capture LED stays on). So:
1. The **always-on layer lives on the wrist + phone**, not the glasses: HRV/EDA stream via HealthKit (Apple Watch live) or vendor APIs (Oura/Whoop, minutes-latency).
2. On a physiological trigger (HeartbeatCam threshold: stress score > 1.5 SD from personal baseline, rate-limited to 1/5min), the app **opens a short DAT capture session**: 10s of audio + 1–3 frames from the glasses, plus a retroactive grab of the phone-side audio ring buffer (the phone mic *can* run a rolling buffer continuously, on-device).
3. If glasses are unreachable, degrade gracefully to phone-only context (mic snippet + location category + calendar + screen state).
4. Locally extract features (transcript via whisper.cpp; affect cues; speaker count), build the Behavioral Context Event, then **discard raw media by default**.
5. Evening "Why" review: 60-second card stack — each physiological anomaly paired with its captured context; one-tap confirm/correct (this *is* the EMA, with near-zero burden).

- **Strengths**: real hardware install base; official SDK; App-Store distributable; fastest path to consumer feedback.
- **Limits**: no IMU access; session-based capture misses pre-trigger glasses context (mitigated by phone ring buffer); Meta platform risk (they acquired Limitless; assume they fast-follow).
- **Verdict**: **the V1 consumer product.**

---

### Solution B — "Open Rig" : MentraOS / Halo / Omi stack (the research vehicle)

**Thesis**: For true always-on sensing with no platform constraints — and for the clinical-grade dataset that defends the company later — assemble an open-hardware rig where *you* own the firmware.

**Three interchangeable bases**:
1. **MentraOS on Mentra Live** ([MIT-licensed OS](https://github.com/Mentra-Community/MentraOS), TypeScript SDK; handles pairing, streaming, hardware access, cross-device support).
2. **Brilliant Labs Halo** — fully open hardware + code, Lua on ZephyrOS, Flutter SDK; Noa agent already does long-term memory; HeartbeatCam was built on its predecessor (Frame).
3. **Omi pendant** ([BasedHardware/omi](https://github.com/BasedHardware/omi)) — not glasses, but the **most complete open always-on audio stack in existence**: flashable firmware, 24h+ capture, and a production backend (Silero VAD → Deepgram/Soniox ASR → memory objects → LangChain actions, 300k+ users). **Steal the backend wholesale**; swap the pendant for glasses later.

**Architecture difference from A**: the ring buffer and Tier-1 audio classifier run **on the glasses/device itself** (EgoTrigger pattern: YAMNet-class classifier gates everything else), giving true pre-trigger context capture and lower phone battery drain. Pair with a Polar H10 / Verity or EmotiBit for research-grade EDA/HRV at high sample rates.

- **Strengths**: no constraint on capture model; full data provenance for IRB studies; firmware-level power engineering possible.
- **Limits**: niche hardware nobody wears yet; you carry the wearability problem yourself.
- **Verdict**: **the lab rig that produces the validation dataset and the published study** (HeartbeatCam-style, n=50–200), which becomes the clinical moat.

---

### Solution C — "Wrist-to-Face" : multi-device trigger fabric (the integration play)

**Thesis**: Productize HeartbeatCam's insight as a *protocol*, not a device: **the trigger lives on the wrist, the context lives on the face, the brain lives on the phone.** Be the glue layer across whatever hardware the user already owns.

**Trigger fabric** (all sources normalized to a common event bus on the phone):

| Trigger source | Signal | Latency | Quality |
|---|---|---|---|
| Apple Watch (HealthKit) | HR, HRV (SDNN), wrist temp | seconds–minutes | High, real-time-ish |
| Oura / WHOOP APIs | HRV, stress score, sleep debt | minutes–hours | High, delayed → good for *daily* sensemaking, weak for live triggers |
| Phone mic (on-device) | VAD, loudness, voice-stress prosody | real-time | Medium |
| Phone context | calendar, location category, screen/app state | real-time | High |
| Glasses (when worn) | audio events, optional frame | real-time | High |

A **Bayesian fusion trigger** (per Section 6.3) fires capture at the *cheapest available* context source. Crucially, this works **even on days the user doesn't wear glasses** — phone-only context is degraded but nonzero, which solves the "wearable abandonment" failure mode (median wearable abandonment ~6 months).

- **Verdict**: not a separate product — **the ingestion architecture of A and D.** Build it as a clean module (`context-fabric`) from day one.

---

### Solution D — "Health Scout" : the agentic interpretation layer (the actual product)

**Thesis**: Sensing + clipping produce a corpus. The durable product is the **always-on personal health agent** operating over that corpus — Scout's Autopilot pattern applied to your life instead of your Office tenant.

**Agent stack**:

```
┌─────────────────────────────────────────────────────┐
│  HEALTH SCOUT (always-on agent, own scoped identity) │
│                                                       │
│  Autonomy ladder (per-domain, user-set):              │
│   OBSERVE  → weekly "Why" report; pattern cards       │
│   SUGGEST  → JITAI nudges at detected receptive       │
│              moments; therapy-prep drafts             │
│   ACT      → write FHIR Observations to PHR; schedule │
│              follow-ups; share digest with clinician  │
│                                                       │
│  Life IQ (context layer):                             │
│   • event memory: Behavioral Context Events (7.2)     │
│   • entity memory: people/places/recurring stressors  │
│     (categories, not identities, by default)          │
│   • physiological baselines & circadian models        │
│   • medical record context (via SMART on FHIR, read   │
│     scopes user-granted)                               │
│                                                       │
│  Sensemaking: GLOSS-style multi-agent triangulation   │
│   (physio agent + context agent + history agent +     │
│    skeptic agent) → answers "why did X happen?"       │
└─────────────────────────────────────────────────────┘
```

**Signature interactions**:
- **The "Why" answer**: "Why was my recovery 31% today?" → "Your HRV dropped at 10:14 PM during a 22-minute elevated-voice conversation at home; you then slept 90 minutes late. Similar pattern on May 28 and June 3 — all three followed calls with the same contact category." (GLOSS showed 87.93% accuracy on this query class.)
- **Earned autonomy**: like Scout, every capability starts in Observe. The agent *proposes* its own promotion ("I've correctly predicted 8/9 stress events this month — want me to start suggesting pre-emptive breaks?").
- **Clinician handoff**: a consented, time-boxed FHIR export — the therapy-augmentation use case mental-health professionals already validated on HeartbeatCam.

- **Verdict**: **this is the company.** A is its sensor; C is its ingestion; B is its evidence base; E is its go-to-market wedge.

---

### Solution E — "Life Notebook" : the Dimenso generalization (the clinical wedge)

**Thesis**: Sell the structured-extraction pipeline into contexts where consent is already solved and value is immediate — then expand outward to consumer.

**Wedge deployments** (in order):
1. **Therapy augmentation**: patient opts in for 2 weeks pre-session; system produces a *session prep sheet* of stress events with context (validated demand, HeartbeatCam). Buyer: therapist/clinic. Bystander consent: patient reviews and redacts before sharing — human-in-the-loop consent.
2. **Clinical research EMA instrument**: sell passive-triggered EMA (prompt only on detected events) to research groups as a RADAR-base/AWARE-compatible instrument — directly fixes the 71.94% compliance ceiling. Buyer: academic labs, pharma decentralized trials.
3. **Specialty clinics** (ADHD coaching, cardiac rehab, eating-disorder programs): structured daily-life records against treatment plans.

- **Verdict**: revenue + IRB-grade validation + regulatory moat (FDA SaMD pathway optionality) while the consumer product matures. This is the "go clinical before Meta goes consumer-health" strategy from the foundation doc, made concrete.

---

## 6. The Common Core: Trigger Pipeline Design

All five architectures share one pipeline. This is the heart of the system.

### 6.1 The three-tier sensing hierarchy (power-ordered)

```
TIER 0 (always-on, μW–mW)      TIER 1 (event-gated, mW)        TIER 2 (rare, expensive)
─────────────────────────      ────────────────────────        ────────────────────────
wrist PPG/EDA stream        →  audio feature extraction     →  camera frame(s)
phone/glasses VAD              (prosody, affect, speaker        short video clip
 (Silero: 1.8MB, ~1ms/chunk)    count — features only)          full ASR transcript
IMU activity class             audio event classes              cloud LLM sensemaking
location/calendar context      (YAMNet TFLite, 521 classes)     EMA micro-prompt (3 Qs)
```

Rules: each tier can only be woken by the tier below it. EgoTrigger evidence: audio-gated camera = 54% fewer frames, comparable downstream utility. MemoMind evidence: dropping continuous camera buys 16h battery at 46.6g.

### 6.2 The ring buffer

- **Audio**: rolling 60–120s, on-device (phone always; glasses where firmware allows), encrypted in memory, never persisted unless a trigger fires. On trigger, the *preceding* buffer is attached to the event — this is the ShadowPlay retroactivity that makes capture feel clairvoyant.
- **Physiology**: rolling 24h at full resolution (trivially small).
- **Video**: none by default. Tier-2 captures are single frames or ≤10s clips, explicit-threshold-only.

### 6.3 The trigger function

```
P(capture | evidence) ∝  P(physio anomaly)            # z-score vs personal circadian baseline
                       × P(meaningful context | audio) # speech present, >1 speaker, affect cues
                       × availability(t)               # not driving, not in body-detected sleep
                       × novelty(t)                    # suppress habituated recurring events
                       × rate_limit(t)                 # ≥5min spacing; daily cap
```

- Personal baseline: 7-day rolling per-hour HRV/EDA distribution (HeartbeatCam used 1.5 SD; make it adaptive).
- Cold start: first week is baseline-learning; the app says so explicitly (sets expectations, builds trust).
- Every saved event gets a one-tap **"this mattered / this didn't"** — which is simultaneously the trigger's training signal and the lowest-burden EMA ever fielded.

### 6.4 On-device model shopping list (all open source, all shippable today)

| Job | Model/Tool | Footprint |
|---|---|---|
| Voice activity detection | Silero VAD ([snakers4/silero-vad](https://github.com/snakers4/silero-vad)); [gkonovalov/android-vad](https://github.com/gkonovalov/android-vad) wraps WebRTC+Silero+YAMNet for Android | 1.8MB, ~1ms per 30ms chunk |
| Audio event classes | YAMNet (TFLite, MobileNet-v1 backbone) | ~4MB, 521 classes |
| ASR (local) | whisper.cpp ([ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp)), tiny/base quantized; Apple Neural Engine & Android NNAPI supported | 39–142MB |
| Prosodic affect features | openSMILE eGeMAPS feature set, or DeepSpectrumLite-style transfer models | small |
| Face/pose (Tier 2 only) | MediaPipe | on-device |
| Sensemaking LLM | Claude via API (cloud, opt-in) over *extracted features*, never raw media | — |

---

## 7. Linking Context to Medical Data

This is the differentiator nobody else is building (MemoMind has memory without health; Oura has health without context).

### 7.1 The interoperability stack

1. **Patient-mediated EHR access — SMART on FHIR (FHIR R4)**: the user authorizes read access to their hospital record exactly the way Apple Health Records does (OAuth2; 800+ US health systems support it). Our agent becomes a SMART standalone app with user-granted scopes.
2. **HealthKit as the consumer hub**: read physiological streams (HR/HRV/sleep/workouts) and *write back* our derived observations (mindfulness/state-of-mind entries, custom metadata) so the user's data outlives our app.
3. **Self-hosted/aggregated PHR — Fasten Health** ([fastenhealth/fasten-onprem](https://github.com/fastenhealth/fasten-onprem)): open-source, self-hosted personal medical record aggregator using SMART-on-FHIR against tens of thousands of providers. Two uses: (a) the privacy-maximalist deployment target ("your context vault runs in your house"); (b) a reference implementation of multi-provider FHIR aggregation to learn from or embed.
4. **Schemas**: FHIR R4 `Observation` + Open mHealth schemas for wearable-native quantities.

### 7.2 The Behavioral Context Event → FHIR mapping

```jsonc
// Internal event (what the pipeline emits)
{
  "ts": "2026-06-09T22:14:03-07:00",
  "trigger": {"type": "hrv_anomaly", "z": -2.1, "baseline_window_d": 7},
  "context": {
    "audio": {"speech": true, "speakers": 2, "affect": "elevated_negative_arousal",
               "transcript_summary": "extended disagreement re: finances"},  // summary, not transcript, by default
    "place_category": "home", "activity": "sedentary",
    "social_category": "partner"   // category, never identity, unless user names it
  },
  "physiology": {"hrv_sdnn_ms": 31, "hr": 96, "eda_scl": "elevated"},
  "media": {"audio_clip": "discarded_after_extraction", "frames": 0},
  "user_label": {"mattered": true, "note": "argument"}
}
```

Maps to FHIR as: an `Observation` (category `social-history`/`survey`, custom code `behavioral-context-event`) with `hasMember` links to component Observations (HRV value, affect assessment) and an optional `DocumentReference` if the user chose to retain media. The clinician-facing export is a FHIR `Bundle` the patient assembles and approves item-by-item (Dimenso's lesson: ship the structured record; LLM-on-FHIR work shows records in FHIR form are directly LLM-explainable to patients).

### 7.3 Research-grade backend (for Solutions B/E)

**RADAR-base** (open source; Kafka-based; passive + active apps; deployed across MS, depression, epilepsy, ADHD cohorts) is the proven open platform for longitudinal multi-device studies — register our glasses pipeline as a RADAR-base passive source and inherit study management, consent flows, and analysis tooling. **AWARE** is the lighter-weight alternative for phone-context instrumentation.

---

## 8. The Leverage Map

What to build on instead of building (★ = load-bearing):

| Repo / Platform | What it gives us | License/Status |
|---|---|---|
| ★ [facebook/meta-wearables-dat-ios](https://github.com/facebook/meta-wearables-dat-ios) / [-android](https://github.com/facebook/meta-wearables-dat-android) | Official Ray-Ban Meta camera/mic/speaker access from our companion app | Dev preview; publishing expands 2026 |
| ★ [Mentra-Community/MentraOS](https://github.com/Mentra-Community/MentraOS) | Full open smart-glasses OS + TS SDK + app store; cross-device (Mentra Live, Even G1, Vuzix Z100) | MIT, April 2026 |
| ★ [BasedHardware/omi](https://github.com/BasedHardware/omi) | Complete always-on capture stack: firmware, mobile app, backend (Silero VAD→ASR→memory→actions), 300k users | Open source |
| ★ [fastenhealth/fasten-onprem](https://github.com/fastenhealth/fasten-onprem) | Self-hosted PHR with SMART-on-FHIR connectors to 100k+ providers | Open source |
| [Brilliant Labs Halo](https://brilliant.xyz/products/halo) | Fully open glasses hardware (Lua/ZephyrOS, Flutter SDK); Noa memory agent | Open hardware+code |
| [projectaria_tools (Gen 2)](https://facebookresearch.github.io/projectaria_tools/gen2/) + Aria Research Kit | Research-grade egocentric sensing (eye gaze, PPG-in-frame on Gen 2!), Machine Perception Services, open datasets; **apply for Gen 2 access (rollout Q2 2026 — now)** | Research program |
| [RADAR-base](https://radar-base.org) | Kafka-based study platform for passive+active longitudinal collection | Apache-2.0 |
| AWARE framework | Phone-context instrumentation (Android/iOS) | Open source |
| [ggml-org/whisper.cpp](https://github.com/ggml-org/whisper.cpp) | Local ASR on phone NPU | MIT |
| [snakers4/silero-vad](https://github.com/snakers4/silero-vad), [gkonovalov/android-vad](https://github.com/gkonovalov/android-vad) | Tier-0 voice gating | MIT |
| YAMNet (TFLite) | Tier-1 audio event classes | Apache-2.0 |
| [d4vinci/Scrapling](https://github.com/d4vinci/Scrapling) | Ongoing community-sentiment monitoring (already wired: `scrape/`) | Open source |
| GLOSS (IMWUT 2025) / MindScape (IMWUT 2024) | Multi-agent sensor sensemaking + LLM-journaling RCT designs to replicate | Papers (open access) |

(Note: every key paper needed so far — EgoTrigger, HeartbeatCam, GLOSS, MindScape, AUGlasses — is open-access on arXiv/PMC; no paywall retrieval was required.)

---

## 9. Phased Build Plan

**Phase 0 — Prove the loop end-to-end on borrowed parts (2–4 weeks)**
Omi backend (or fork) + phone ring buffer + Oura/HealthKit trigger + Claude sensemaking over extracted features. No custom hardware. Deliverable: *the evening "Why" card stack working on your own life* — the demo that makes the vision legible to anyone in 90 seconds. (Dogfood n=1–5.)

**Phase 1 — Ray-Ban Meta companion app (Solution A) (4–10 weeks, parallel)**
Join Meta DAT developer preview; implement trigger-opened capture sessions + `context-fabric` ingestion module (Solution C); ship TestFlight to 20–50 ADHD/QS early adopters recruited from the exact subreddits scraped here. Metric: % of physiological anomalies that get a confirmed "this mattered" context attached (target >40%).

**Phase 2 — Evidence engine (Solution B/E) (parallel, weeks 6–20)**
Apply for **Aria Gen 2** research access (applications open now, rollout Q2 2026 — the Gen 2 has on-frame PPG, eliminating the wristband for research builds). Stand up RADAR-base; run a HeartbeatCam-replication+extension study (n=50, 4 weeks) with a therapy-prep endpoint. Publish.

**Phase 3 — Health Scout agent (Solution D) (months 4–9)**
Life IQ memory + GLOSS-style multi-agent "Why" engine + Observe→Suggest ladder + SMART-on-FHIR read + patient-approved clinician Bundle export. Begin therapy-clinic pilots (Solution E wedge).

**Phase 4 — Act mode + regulatory decision (months 9+)**
JITAI delivery with receptivity modeling (the gap every JITAI review flags); decide wellness vs SaMD path on the basis of Phase 2 data.

---

## 10. Privacy Architecture (Non-Negotiables)

Carried from the foundation doc, hardened by the sentiment data and the EU AI Act:

1. **Features over footage**: raw audio/video is processed on-device and discarded after structured extraction *by default*; retention is per-event opt-in. (Kills most BIPA/two-party-consent exposure: prosody features and summaries, not voiceprints and recordings.)
2. **Categories over identities**: people are `partner / coworker / stranger` unless the user explicitly names them. No face recognition. Ever. (EU AI Act prohibition-adjacent; also the only socially survivable choice per r/SmartGlasses.)
3. **The agent has an identity, not your credentials** (Scout's model): scoped OAuth grants, full user-visible audit log of every data access.
4. **Local-first deployment tier**: Fasten-style self-hosted vault for the privacy-maximalist segment — which, per the scrape, is loud, influential, and an early-adopter population ("100% offline" glasses posts).
5. **Hardware capture indicator always honored** (DAT enforces the LED; never circumvent on open hardware either).
6. **Medical positioning** (EU AI Act Art. 5 emotion-recognition prohibition has an explicit medical/safety exemption — the clinical wedge is also the regulatory shelter).

---

## 11. Open Questions & Risks

| Question | Current best answer | Resolve by |
|---|---|---|
| Does Meta DAT permit trigger-initiated programmatic capture sessions without user tap? | Unclear from public docs — *the* gating question for Solution A's UX | Build in dev preview, week 1 of Phase 1 |
| Is delayed Oura/WHOOP data good enough for live triggers? | No (minutes–hours lag) — use Apple Watch/Polar for live, Oura/WHOOP for daily sensemaking | Phase 0 measurement |
| Will "this mattered" labels actually train the trigger? (cold-start trust) | MindScape RCT suggests engagement holds when prompts are contextual; unproven for our trigger | Phase 1 metric |
| Meta fast-follow risk | Unchanged from foundation doc; clinical wedge + evidence base is the moat; 18–24mo window | Phase 2 publication |
| Audio-only context: how often is the "why" recoverable without video? | Sentiment + EgoTrigger suggest usually; HeartbeatCam used photo+3s audio successfully | Phase 0 dogfood |
| Bystander legal exposure in two-party states even for discarded-after-extraction audio | Features-not-footage + on-device processing is the strongest available posture; needs counsel review before public beta | Pre-Phase-1 legal review |

---

## 12. Sources

**Agent & ambient patterns**: [Introducing Microsoft Scout (Microsoft 365 Blog)](https://www.microsoft.com/en-us/microsoft-365/blog/2026/06/02/introducing-microsoft-scout-your-always-on-personal-agent/) · [Scout at Build 2026 (RCP)](https://rcpmag.com/articles/2026/06/02/microsoft-puts-scout-at-the-center.aspx) · [Scout governance deep-dive (Windows Forum)](https://windowsforum.com/threads/microsoft-scout-the-always-on-ai-agent-for-microsoft-365-and-copilots-next-step.423166/) · [Dimenso — Ambient AI for Scientific Discovery](https://app.dimenso.ai/) · [Dimenso BOSTechWeek demo (Partiful)](https://partiful.com/e/lyDniNKXlxsjaaBY74aS)

**Platforms & SDKs**: [Meta Wearables Device Access Toolkit announcement](https://developers.meta.com/blog/introducing-meta-wearables-device-access-toolkit/) · [DAT iOS](https://github.com/facebook/meta-wearables-dat-ios) / [DAT Android](https://github.com/facebook/meta-wearables-dat-android) · [DAT FAQ](https://developers.meta.com/wearables/faq/) · [Road to VR on DAT](https://roadtovr.com/meta-ray-ban-smart-glasses-third-party-app-sdk-device-access-toolkit/) · [MentraOS GitHub](https://github.com/Mentra-Community/MentraOS) · [MentraOS site](https://mentra.glass/os) · [Mentra open-source release coverage](https://www.engadget.com/wearables/mentras-first-smart-glasses-are-open-source-and-come-with-their-own-app-store-150021126.html) · [Brilliant Labs Halo](https://brilliant.xyz/products/halo) · [Halo open-source coverage (designboom)](https://www.designboom.com/technology/halo-open-source-glasses-private-ai-agent-brilliant-labs-08-01-2025/) · [Omi GitHub](https://github.com/BasedHardware/omi) · [Project Aria Gen 2 docs](https://facebookresearch.github.io/projectaria_tools/gen2/) · [Aria Gen 2 applications open](https://www.meta.com/blog/aria-gen-2-updates/) · [Aria Research Kit](https://www.projectaria.com/research-kit/)

**On-device ML**: [whisper.cpp](https://github.com/ggml-org/whisper.cpp) · [android-vad](https://github.com/gkonovalov/android-vad) · [Silero VAD overview](https://medium.com/axinc-ai/silerovad-machine-learning-model-to-detect-speech-segments-e99722c0dd41) · [Edge transcription guide (Ionio)](https://www.ionio.ai/blog/running-transcription-models-on-the-edge-a-practical-guide-for-devices) · [DeepSpectrumLite (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8969434/) · [EgoTrigger (arXiv 2508.01915)](https://arxiv.org/abs/2508.01915) · [AUGlasses (arXiv 2405.13289)](https://arxiv.org/pdf/2405.13289)

**Medical-data linkage**: [Patient engagement with consumer wearables in the EHR (Frontiers 2026)](https://www.frontiersin.org/journals/digital-health/articles/10.3389/fdgth.2026.1784621/full) · [Apple Health, FHIR R4 and the future of medical records](https://www.healthcare.digital/single-post/apple-health-fhir-r4-and-the-future-of-medical-records) · [Apple Health FHIR import (Rhapsody)](https://rhapsody.health/blog/apple-health-fhir/) · [LLM on FHIR (arXiv 2402.01711)](https://arxiv.org/pdf/2402.01711) · [Fasten Health on-prem](https://github.com/fastenhealth/fasten-onprem) · [Fasten intro blog](https://blog.fastenhealth.com/introducing-fasten-health) · [RADAR-Base (JMIR mHealth 2019)](https://mhealth.jmir.org/2019/8/e11734/) · [RADAR-Base digital phenotyping (PMC)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11524428/) · [HOPES platform (arXiv 2008.12431)](https://arxiv.org/pdf/2008.12431)

**Competitive (new since foundation doc)**: [MemoMind One (official)](https://www.memo-mind.com/pages/memomind-one) · [Android Central hands-on](https://www.androidcentral.com/wearables/i-tested-memomind-one-at-mwc-2026) · [Tom's Guide hands-on](https://www.tomsguide.com/computing/smart-glasses/memomind-one-ai-smart-glasses-hands-on-review) · [BGR CES 2026 hands-on](https://www.bgr.com/2067803/memomind-memo-one-ai-glasses-hands-on-ces-2026/)

**Sentiment corpus**: `scrape/data/_corpus.jsonl` (269 posts, 18 queries, 9 subreddits) · synthesis in [`scrape/reddit-sentiment-synthesis.md`](./scrape/reddit-sentiment-synthesis.md) · collected with [Scrapling](https://github.com/d4vinci/Scrapling)
