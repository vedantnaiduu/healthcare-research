# Feasibility Summary

*Status: research note — as of June 2026.*

This is the executive synthesis of the 14 research notes in this repo. **Verdict: the product is feasible in 2026 — but only as a *triggered* (not always-on) visual capture app fused with *near-real-time* (not live) wearable data, framed strictly as *general wellness* (not medical).** The genuinely novel, defensible wedge — fusing what the glasses see with what the body reports into a causal chat assistant — does not ship anywhere today, but it must be built on three honest concessions, not the literal vision.

---

## The verdict in one paragraph

The north-star scenario ("you had 5 coffees this morning *and* your HRV dropped 8 ms") is a **fusion JOIN** that no shipping product performs as of June 2026 ([competitive landscape](../04-market-and-regulatory/40-competitive-landscape.md)) — wearables see only the body, food loggers see only intake, and neither reasons across both. That intersection is real, valuable, and unoccupied. But every word of the demo sentence collides with a 2026 platform or regulatory reality: capture is **trigger-based**, biometric data is **tens of minutes stale**, you **cannot publish on Meta** yet, you are **not HIPAA-anything**, and the assistant **must not give medical answers**. The product is buildable *today* if it is honest about all five. The honest gap is the most valuable output of this repo.

---

## Vision vs. 2026 reality (read this first)

| Vision claim | 2026 reality | Implication | Our mitigation |
|---|---|---|---|
| **Always-on passive capture** — glasses silently see everything | 🔴 No consumer platform allows app-controlled background capture. Meta's [Wearables Device Access Toolkit](https://developers.meta.com/blog/introducing-meta-wearables-device-access-toolkit/) is **trigger-only**, camera access only inside an active session; a hard **battery + thermal wall** caps continuous capture at ~45–60 min on every device ([trade study](../01-hardware/10-smart-glasses-trade-study.md), [capture strategy](../01-hardware/12-capture-strategy.md)) | "Glasses saw your coffees" = the user gestured/tapped at each one in v1 | Make the **one-gesture trigger so cheap it *feels* passive**; interval-still bursts + on-device keyframe gating, never continuous video. Add proactive nudges so logging is near-zero-friction |
| **True real-time fuse** ("your HRV is dropping *now*") | 🟡 Wearable cloud data is **15–60 min stale**. WHOOP HRV/Recovery is computed **only after a completed sleep cycle**; Oura HRV is 5-min interval but sync is intermittent. **Daytime HRV is not captured at all** by Whoop/Oura ([wearable APIs](../02-wearables-health-data/20-wearable-device-apis.md), [biometric data model](../02-wearables-health-data/22-biometric-data-model.md)) | The assistant must say "**this morning's** HRV," never imply live monitoring | Tier the reasoning: overnight vitals (strongest), coarse intraday strain/steps (~15–60 min stale), and **CGM glucose** as the one genuinely near-real-time stream that fuses with food capture |
| **Ship to everyone on Meta Ray-Ban** | 🟡 Publishing is restricted to hand-picked "select partners" (Disney, Microsoft Seeing AI, Be My Eyes, Twitch); general availability "[in 2026](https://www.uploadvr.com/meta-wearables-device-access-toolkit-public-preview/)" but not open. No "Hey Meta" hook, no gallery read ([Meta deep dive](../01-hardware/11-meta-ray-ban-deep-dive.md)) | Cannot launch publicly on Ray-Ban today | Build **device-agnostic**; prototype on an open platform (Mentra Live / Frame); treat Ray-Ban as a future distribution bet contingent on a direct Meta partnership |
| **"HIPAA-compliant health app"** | 🔴 Meta **will not sign BAAs** ([deep dive](../01-hardware/11-meta-ray-ban-deep-dive.md)); HIPAA almost certainly **does not even apply** to a D2C app (no covered-entity relationship). Marketing "HIPAA-compliant" would be misleading ([regulatory](../04-market-and-regulatory/41-regulatory-compliance.md)) | HIPAA is the wrong frame entirely | Comply with what **actually binds**: FTC Health Breach Notification Rule, FTC Act §5, and Washington **My Health My Data Act** (private right of action). Do not sell/share to ad-tech — the #1 enforcement trip-wire |
| **AI gives "medical" answers** ("is my HRV abnormal?") | 🔴 Against FDA policy and a litigation magnet. WHOOP's BP feature drew a [July 2025 FDA warning letter](https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/warning-letters/whoop-inc-709755-07142025) (still unresolved May 2026) and a class action — disclaimers did **not** save it ([regulatory](../04-market-and-regulatory/41-regulatory-compliance.md)) | No disease references, no clinical thresholds, no "abnormal," no self-generated clinical estimates | Stay in the FDA **general-wellness lane** — *widened* by the [Jan 6, 2026 revised guidance](https://www.cov.com/news-and-insights/insights/2026/01/fda-issues-revised-guidance-on-general-wellness-products) which explicitly permits HRV/sleep/pulse commentary. Correlate-and-nudge in lifestyle language; **consume** wearable metrics, never re-estimate clinical parameters |

**The favorable surprise:** the FDA's [January 6, 2026 revision](https://www.medtechdive.com/news/fda-exempts-wearable-ai-features-guidance/809099/) (announced by Commissioner Makary at CES) *widened* the wellness lane — HRV, sleep, recovery, and pulse commentary are explicitly permitted as long as claims avoid disease, clinical thresholds, and "medical-grade." Regulation moved *toward* this product, not away.

---

## Recommended paths (one-liners → deep docs)

- **Hardware path:** Prototype on an **open developer platform — Mentra Live + MentraOS** (12MP, MIT SDK, `requestPhoto()`/RTMP egress, ~$349), Brilliant Labs Frame as the open alternative, an audio pendant (Bee, ~$49) as the v0 fusion validator. Use **interval stills, not continuous video**. Treat Meta Ray-Ban as the device-agnostic mass-market *endgame*, not the foundation. → [trade study](../01-hardware/10-smart-glasses-trade-study.md), [Meta deep dive](../01-hardware/11-meta-ray-ban-deep-dive.md), [capture strategy](../01-hardware/12-capture-strategy.md)
- **Data path:** **Buy the integration layer, build the fusion layer.** Start with one aggregator — **Spike** (ships an LLM/MCP server, shortest path to the chat assistant) or **Terra** (broadest coverage, predictable credits) — for a real biometric feed in days. Go hybrid post-PMF with direct Whoop/Garmin. Model biometrics as **per-user baseline-relative deltas**, never population thresholds, and store them as **time-series (never embedded)**. → [aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md), [wearable APIs](../02-wearables-health-data/20-wearable-device-apis.md), [biometric data model](../02-wearables-health-data/22-biometric-data-model.md)
- **AI path:** A **cheap on-device keyframe-gate → Claude Haiku 4.5 caption → Passio/Nutritionix structured lookup** perception pipeline (>90% of frames dropped on-device); a **PHIA-style ReAct + Pandas** reasoning engine that *never lets the LLM do the math* (the published 22% → 84% reliability lever); RAG over a curated corpus so the model cites numbers it cannot invent. **Postgres (pgvector + TimescaleDB) + Mem0** as the system of record; add a Zep/Graphiti **bi-temporal** knowledge graph only when over-time causality becomes core. → [vision & food](../03-ai-ml/30-vision-models-and-food-recognition.md), [lifelogging pipeline](../03-ai-ml/31-lifelogging-pipeline.md), [memory architecture](../03-ai-ml/32-memory-architecture.md), [reasoning engine](../03-ai-ml/33-health-reasoning-engine.md)

---

## Top risks, ranked

1. **The trigger doesn't feel passive enough** → no daily logging → no fused timeline → no product. The *entire UX rests here*. This is the riskiest assumption in the whole repo ([vision & scope](00-vision-and-scope.md)).
2. **Bystander capture / privacy law.** 13 US all-party-consent states, Illinois BIPA face-geometry exposure, and an unreliable hardware LED (defeated by a ~$60 mod) make the camera+bystander surface the dominant legal risk. Mitigate by **collecting less**: on-device face-blurring, upload structured labels not pixels ([privacy & ethics](../04-market-and-regulatory/42-privacy-security-ethics.md)).
3. **AI hallucination in a health context.** GPT-4 fabricated 28.6% of medical references in testing; ~two-thirds of citations in a 2025 study were fabricated. This is existential. Mitigate with tool-grounded numbers + curated RAG + never-diagnose disclaimers ([reasoning engine](../03-ai-ml/33-health-reasoning-engine.md)).
4. **Platform dependency on Meta.** No public publishing path and no BAA today; Meta is also one wearable-integration away from doing this itself, and already ships [voice/photo food logging](https://9to5google.com/2026/04/06/metas-smart-glasses-will-watch-what-you-eat-to-track-nutrition-data/) with automatic recognition "coming later." Mitigate with device-agnostic architecture and cross-vendor neutrality.
5. **Regulatory drift into SaMD.** One feature that estimates a clinical parameter (the WHOOP BP red line) reclassifies the whole product as a device. Mitigate with strict claims discipline: consume metrics, never self-generate clinical estimates.
6. **FTC / state-privacy enforcement on data sharing.** Ad-tech SDKs are the most likely trip-wire (GoodRx, BetterHelp precedents); penalties up to ~$51,744/violation. Mitigate with a firm no-data-broker, no-ad-sharing stance ([regulatory](../04-market-and-regulatory/41-regulatory-compliance.md)).
7. **Time-boxed moat.** The fusion lane is open but ~12–24 months wide — Meta holds the vision half, [Apple shelved its Mulberry coach](https://9to5mac.com/2026/02/05/apple-reportedly-scales-back-plans-for-ai-powered-health-coach/) in Feb 2026 but could reverse. Mitigate by winning on causal-fusion quality and multi-wearable neutrality neither giant will prioritize.

---

## The single biggest bet

**That a one-gesture trigger can be made cheap enough to *feel* passive — and that the fused, time-aligned personal record built from it is a defensible moat that single-ring and single-glasses vendors won't build.** Everything else (the wearable APIs, the vision pipeline, the reasoning engine, the regulatory lane) is solvable engineering and discipline. The unlock is the UX of frictionless triggered capture plus the **bi-temporal correctness** to join late-arriving glasses events to the right biometric window. Win that, and "your health, explained by your life" becomes real — and earns the right to a more automated future as hardware policy loosens.

---

## Bottom line

**Build it — but build the honest version.** Ship a v1 of one-gesture visual capture + aggregated wearables + conversational reasoning that makes *triggered* logging feel passive, runs on-device-first for privacy, stays entirely in the general-wellness lane, and speaks only in the language of actual evidence ("this morning's HRV," "the coffees you logged"). Do **not** architect for always-on capture, live biometrics, public Meta distribution, HIPAA, or medical answers — none of those exist for this product in 2026. The fusion wedge is genuinely novel and the regulatory wind is at your back; the gap between vision and reality is a set of concessions to design around, not a reason to wait.

### Sources

- [Meta — Introducing the Wearables Device Access Toolkit](https://developers.meta.com/blog/introducing-meta-wearables-device-access-toolkit/) · [UploadVR — built with, not yet shipped](https://www.uploadvr.com/meta-wearables-device-access-toolkit-public-preview/)
- [FDA Warning Letter to WHOOP (July 14, 2025)](https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/warning-letters/whoop-inc-709755-07142025)
- [Covington — FDA Revised General Wellness Guidance (Jan 2026)](https://www.cov.com/news-and-insights/insights/2026/01/fda-issues-revised-guidance-on-general-wellness-products) · [MedTech Dive — FDA exempts more wearable/AI features](https://www.medtechdive.com/news/fda-exempts-wearable-ai-features-guidance/809099/)
- [9to5Google — Meta glasses food/nutrition tracking](https://9to5google.com/2026/04/06/metas-smart-glasses-will-watch-what-you-eat-to-track-nutrition-data/)
- [9to5Mac — Apple scales back Project Mulberry AI health coach (Feb 2026)](https://9to5mac.com/2026/02/05/apple-reportedly-scales-back-plans-for-ai-powered-health-coach/)
- Sibling research notes linked inline throughout.
