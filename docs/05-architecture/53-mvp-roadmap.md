# MVP Roadmap

*Status: research note — as of June 2026.*

This is a phased build plan that turns the north-star — smart glasses (visual context) **fused** with wearable biometrics into a chat assistant that reasons over both ("why am I jittery?" → "5 coffees + an HRV drop") — into something a small team can actually ship in 2026. It deliberately front-loads the *core loop* (capture → fuse → reason) on **open, ungated glasses** and an **aggregator-backed** wearable, and treats the polished, passive, Meta-distributed experience as a later prize earned by validation. Every phase is honest about the three structural gaps from the [vision & scope](../00-overview/00-vision-and-scope.md): no always-on passive capture on 2026 glasses, near-real-time (not live) physiology, and a strict US general-wellness lane.

See [reference architecture](50-reference-architecture.md) and [tech stack](52-tech-stack.md) for the system design these phases assemble.

---

## Phase overview

| Phase | Theme | Glasses | Capture | Wearables | Headline goal | Rough effort |
|---|---|---|---|---|---|---|
| **0 — Prototype** | Prove the core loop | Brilliant Labs Frame **or** Mentra Live (MentraOS) | Manual / triggered burst | 1 via aggregator | The join works end-to-end | ~6–8 weeks, 1–2 eng |
| **1 — MVP** | Make it usable & safe | Same open platform | Polished triggered capture + vision detection | 1–2 via aggregator | A daily-usable wellness assistant | ~3–4 months |
| **2 — Semi-passive + validation** | Lower friction, earn trust | Same | Low-FPS context mode + triggers | 3–5 via aggregator | Passive-feeling capture + a study | ~3–5 months |
| **3 — Scale** | Reach & distribution | + Meta Ray-Ban (partner path) | Event-only on Meta | Many; hybrid direct + aggregator | Mass-market channel | Open-ended |

---

## Phase 0 — Prototype (prove the core loop)

**Goals.** Demonstrate the *only* thing that matters at this stage: a glasses frame and a wearable metric can be time-aligned in one personal timeline, and a chat assistant can answer a question by reasoning over **both**. Optimize for learning, not polish.

**In scope.**
- One **open, ungated** glasses platform — **Brilliant Labs Frame or Mentra Live + MentraOS** (open camera access, full data egress to our backend, no publishing gate, per the [glasses trade study](../01-hardware/10-smart-glasses-trade-study.md)).
- **Manual / button- or voice-triggered** capture with a short 1–3 s burst (per the [capture strategy](../01-hardware/12-capture-strategy.md)); on-device blur/dedup gate before any cloud call.
- **One wearable via one aggregator** — Spike (first-party MCP, shortest path to LLM fusion) or Terra (breadth) — OAuth a single Whoop or Oura account.
- A vision model call to turn a keyframe into a structured event ("espresso, 1 cup"); a minimal timeline store; a bare-bones RAG/MCP chat that can answer "why am I jittery?".

**Key risks de-risked.**
- *Assumption #1/#2:* can a triggered frame become a useful structured event at acceptable latency/cost?
- *Assumption #3:* is near-real-time wearable freshness (Whoop recovery posts after sleep; Oura webhooks ~30 s post-sync) good enough to reason over?
- The integration risk of joining two asynchronous streams on one clock.

**Success metrics.** End-to-end demo answers ≥3 north-star questions correctly on real data; capture → event latency < ~10 s; wearable webhook ingested and queryable; the team *believes* the loop.

**Effort / timeline.** ~6–8 weeks, 1–2 engineers. Aggregator gives a biometric feed in days.

---

## Phase 1 — MVP (polished, daily-usable, safe)

**Goals.** Turn the prototype into something a real "Maya" uses daily — low-friction capture, trustworthy reasoning, and hard regulatory guardrails — positioned as a US **general-wellness** product.

**In scope.**
- **Polished one-gesture capture UX** — the riskiest assumption (capture must *feel* passive even though it is trigger-based). Proactive nudges ("looks like you're eating — log it?") to raise capture rate.
- **Vision food/activity detection** producing structured events (food, drink count, activity), with confidence and easy user correction.
- **Timeline + memory:** a temporal store of fused events and biometrics enabling "what happened around when X" queries.
- **PHIA-style reasoning chat** grounded in the personal timeline (RAG/MCP), speaking in honest evidence terms ("your HRV *this morning*…," "the coffees you logged…").
- **Guardrails + disclaimers** enforcing the [regulatory](../04-market-and-regulatory/41-regulatory-compliance.md) DO/DON'T table: correlate-and-nudge, never diagnose/treat, never name a disease, never self-generate a clinical parameter (the WHOOP blood-pressure red line). Red-team LLM outputs for disease/diagnostic language.
- **US "general wellness" positioning**; HBNR breach plan; no health data to ad/analytics SDKs; WA/NV/CT consumer-health-data consent; recording-indicator + bystander handling.

**Key risks de-risked.** *Assumption #1* (one-gesture trigger drives daily logging — the whole UX rests here); *Assumption #5* (durable insight while staying inside the wellness lane); claims discipline at the model layer.

**Success metrics.** D7/D30 retention on a small cohort; median captures/day per active user; ≥X% of insights rated "useful/accurate"; **zero** guardrail breaches in red-team; capture-trigger completion rate.

**Effort / timeline.** ~3–4 months on the Phase 0 base.

---

## Phase 2 — Semi-passive capture + validation

**Goals.** Close the friction gap toward the "feels passive" promise within battery/thermal limits, broaden wearable support, deepen insight quality, and produce a **venture-grade validation asset**.

**In scope.**
- **Semi-passive low-FPS "context" mode** on open hardware — one frame every ~45–60 s, camera fully power-gated between shots, IMU-gated to skip stationary/dark moments, with **on-device perceptual-hash dedup + relevance gate** dropping >90% of frames before upload. Hard battery/thermal cutoffs (pause < 20% charge / near skin-temp limit) and a driven recording indicator. This is the closest thing to passive capture a third party can do in 2026 — and only on open glasses.
- **More wearables** (3–5 via the aggregator: add Fitbit/Garmin/Apple).
- **Richer correlation insights** — behavior↔recovery/HRV/sleep trends over time, proactive nudges before repeated mistakes.
- A **small prospective validation study** (see note below).

**Key risks de-risked.** That low-FPS context capture is viable inside battery/thermal/privacy limits; that fused insights hold up against measured ground truth; that the value compounds with more wearables.

**Success metrics.** Passive-mode battery life hitting target (~3–5 hr with filtering); capture coverage of eating/activity episodes vs. a diary; study read-outs on insight accuracy and self-reported behavior change; retention lift from lower-friction capture.

**Effort / timeline.** ~3–5 months, overlapping the study.

---

## Phase 3 — Scale & distribution

**Goals.** Reach mainstream users via the only platform with real reach, and broaden hardware support without rewrites.

**In scope.**
- **Meta Ray-Ban partnership path** via the **Wearables Device Access Toolkit** — pursued as a *partner/keyframe* track, **event-only** (trigger / "Hey Meta" / native food-logging), since Meta is publishing-gated (select partners only) and offers **no background/always-on capture** API. Track GA; do not assume passive capture or public shipping until that exists.
- **Broaden hardware** across MentraOS-compatible brands so app code survives a hardware swap.
- **Hybrid wearable integration** — direct Whoop/Garmin connectors for raw fields and unit-cost relief at scale, aggregator for the long tail; Open Wearables held as the self-host / data-sovereignty escape hatch.

**Key risks de-risked.** Distribution dependence on a single closed vendor; per-user aggregator economics at volume; portability across glasses brands.

**Success metrics.** Signed Meta partner status / GA shipping; user growth post-distribution; blended per-user data cost trending down; multi-device support live.

**Effort / timeline.** Open-ended; gated on Meta's GA and a partnership, neither of which exists as of June 2026.

---

## What to build in the first 2 weeks (starter checklist)

1. **Order hardware** — a Mentra Live (or Brilliant Labs Frame) dev unit; confirm `requestPhoto()` / burst capture and BLE/RTMP egress to a laptop.
2. **Stand up the aggregator** — Spike or Terra sandbox; OAuth **one** wearable (your own Whoop/Oura); receive a webhook and persist a recovery/HRV/sleep record.
3. **Capture → keyframe pipeline** — trigger a 1–3 s burst, run an on-device blur/dedup gate, push one keyframe to the backend.
4. **Vision call** — send the keyframe to a VLM; return a structured event `{type: food|drink|activity, label, count, ts}`.
5. **Timeline store** — write both visual events and biometric records to one time-indexed store on a single clock.
6. **Chat over the join** — wire an LLM (RAG/MCP) to retrieve same-window timeline slices and answer "why am I jittery?" citing the logged coffees *and* this morning's HRV.
7. **Bake in guardrails from line one** — a system prompt + output filter enforcing the wellness DO/DON'T table; honest evidence phrasing ("this morning's HRV," "the coffees you logged"). **Never** ship "live monitoring" language.
8. **Demo script** — replay 2–3 north-star scenarios end-to-end on real data.

Deliverable: a working, if rough, dual-stream chat demo — Phase 0 in miniature.

---

## Note: the validation study as a venture-grade asset

The Phase 2 **small prospective cohort study** (e.g., ~20–50 quantified-self users over 4–8 weeks) is not academic decoration — it is a strategic asset. It (a) measures whether fused insights are *accurate* against a food/activity diary and whether they drive *self-reported behavior change*, (b) generates the credibility a closed platform like Meta will want before granting partner access, (c) de-risks the core PMF question with evidence rather than anecdote for investors, and (d) does all of this **while staying inside the general-wellness lane** — it studies correlation-and-nudge wellness outcomes, makes **no** diagnostic or disease claims, and self-generates **no** clinical parameters (respecting the WHOOP red line). Designed carefully, it is both a product-truth instrument and a fundraising/partnership lever.

---

## Bottom line

Build the core loop **now** on open, ungated glasses + an aggregated wearable + triggered capture (Phase 0); make it daily-usable and rigorously wellness-safe (Phase 1); approach "feels passive" via low-FPS context capture and earn trust with a prospective study (Phase 2); and only then chase Meta-scale distribution through a partnership (Phase 3). The plan never pretends the gaps away: there is **no** always-on passive capture on 2026 glasses, physiology is **near-real-time not live**, and Meta is a **future, gated channel** — so each phase ships real value within today's constraints while buying the right to a more automated future.
