# Vision & Scope

*Status: research note — as of June 2026.*

This document frames the product: an app paired to smart glasses that passively captures the visual context of a user's day (food, drinks, activities) and fuses it with wearable biometrics (Whoop / Oura / Fitbit) into a chat assistant that reasons over **both** streams. The differentiator versus every existing health/wearable app is the fusion of **passive visual context** with **physiology** — answering not just "your HRV dropped" but "your HRV dropped *because* of what you did." This note is honest about the large gap between that north-star vision and what 2026 hardware and policy actually permit, because that gap is the most decision-useful output.

---

## 1. North-star scenario (user story)

> It's 2:30 PM. Maya, a 31-year-old product manager who tracks everything, feels jittery and can't focus. She taps the temple of her glasses and asks her assistant, *"Why do I feel jittery?"*
>
> The assistant replies: *"You've had what looks like 5 coffees since 8 AM — I saw espresso cups at your desk at 8:10, 9:45, 11:30, 1:15, and 2:05. Your Whoop also shows HRV down 8 ms versus your 30-day baseline and resting HR up 6 bpm. The combination of high caffeine load and a low-recovery day (you slept 5h 40m) is a likely explanation for the jitters. Want me to set a 'no caffeine after noon' nudge for tomorrow?"*

The magic is the **join**: the glasses supply *what happened in the world* (5 coffees, observed visually), the wearable supplies *what happened in the body* (HRV, RHR, recovery, sleep), and the assistant reasons over the timeline that connects them. Neither stream alone produces that answer.

The honest caveat — covered in §4 — is that on 2026 hardware Maya cannot rely on her glasses *silently* logging all 5 coffees in the background. Capture today is **trigger-based**, and physiology is **near-real-time, not live**. The product must be designed around those constraints, not in denial of them.

## 2. Core value proposition

**"Your health, explained by your life."** Existing wearables (Whoop, Oura, Fitbit) are excellent at measuring the *body* but blind to *behavior* — they know your HRV fell but not that you drank, slept poorly, or skipped lunch. Food/photo loggers (MyFitnessPal, Cronometer) capture *some* behavior but require tedious manual entry and ignore physiology. We sit at the intersection: **low-friction behavioral capture × continuous physiology × conversational reasoning over both.** The moat is the fused, time-aligned record and the reasoning layer on top of it.

## 3. Scope for v1

| In scope (v1) | Out of scope (v1) |
|---|---|
| Pair to **one** smart-glasses platform (Meta Wearables Device Access Toolkit) | Building our own glasses hardware |
| **User-triggered** visual capture (tap/voice/gesture) of meals, drinks, activities | Always-on / passive / background recording (not permitted — see §4) |
| Ingest 1-2 wearables via aggregator (Whoop + Oura/Fitbit) | Direct medical-grade sensing or our own biometric hardware |
| Vision model → structured events (food, drink count, activity) | Precise calorie/macro estimation as a clinical claim |
| Conversational assistant (RAG over a personal timeline) | Diagnosis, treatment, dosing, or disease-specific advice (see §4, §7) |
| Wellness framing: trends, correlations, gentle nudges | Real-time biometrics during the day (recovery posts after sleep) |
| Privacy-first storage, on-device-first where feasible | Sharing/social, marketplace, clinician portal |

See [aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md) and [hardware constraints](../01-hardware/) for the dependencies these choices rest on.

## 4. What's realistic in 2026 (the honest gap)

Three hard constraints shape everything:

**Glasses capture is trigger-only, not passive. 🔴 Not possible (always-on passive capture).** Meta opened its glasses to third-party developers via the **Meta Wearables Device Access Toolkit** (developer preview announced May 2026, general availability expected later in 2026) ✅ Confirmed. The toolkit gives apps **camera/photo/video-streaming access** — but **only inside an active, user-initiated streaming session**, and current samples cap capture at **1440×1080 and only support image capture *during* streaming** ([Meta developer blog](https://developers.meta.com/blog/introducing-meta-wearables-device-access-toolkit/), [Meta forum: camera access limitations](https://communityforums.atmeta.com/discussions/Questions_Discussions/camera-access-limitations-in-the-meta-wearable-device-toolkit/1365415), [Next Reality SDK analysis](https://virtual.reality.news/news/meta-ray-ban-display-developer-preview-sdk-paths-and-platform-gaps/)). There is **no documented background or always-on capture path** for third-party apps. So "the glasses saw your 5 coffees" must, in v1, mean *the user pointed and tapped at each coffee* (or used a quick gesture), not silent continuous logging. The product's job is to make that trigger so cheap (one gesture, instant) that it *feels* passive.

**Wearable data is near-real-time, not live. 🟡 Near-real-time only.** Oura webhooks arrive **~30 seconds after the phone syncs**, but sync itself is intermittent and some metrics need the app opened. Whoop's **recovery/HRV score is only computed after a completed sleep cycle** — it is *not* available mid-afternoon — and Whoop webhooks retry **5 times over ~1 hour** on failure ([Whoop webhooks docs](https://developer.whoop.com/docs/developing/webhooks/), [Whoop engineering: resilient webhooks](https://engineering.prod.whoop.com/dev-platform-3/), [Oura API docs](https://cloud.ouraring.com/v2/docs)). Practically, "your HRV is down 8 ms" reflects **this morning's** reading, refreshed on the order of **15–60 minutes**, not the last beat. The assistant must speak in those terms ("your HRV *this morning* was…") and never imply live monitoring.

**We must stay in the FDA "general wellness" lane. 🔴 Diagnosis/treatment claims against policy.** The FDA issued **revised General Wellness guidance on Jan 6, 2026** that *explicitly permits* non-invasive products to surface physiologic parameters like **HRV, sleep, and pulse for general wellness** — but **prohibits** referencing specific diseases, using clinical/diagnostic thresholds, characterizing outputs as "abnormal," or guiding medical management ([FDA General Wellness guidance](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/general-wellness-policy-low-risk-devices), [Covington analysis](https://www.cov.com/en/news-and-insights/insights/2026/01/fda-issues-revised-guidance-on-general-wellness-products), [AHA News summary](https://www.aha.org/news/headline/2026-01-06-fda-issues-guidance-wellness-products-clinical-decision-support-software)). The 2026 revision is *favorable* to us — HRV/recovery commentary is squarely allowed — **provided** we stay descriptive and lifestyle-framed and avoid disease language. This keeps us out of **SaMD** (Software as a Medical Device) territory. See [market & regulatory](../04-market-and-regulatory/) for the full analysis.

## 5. Primary persona

**"Maya, the quantified-self early adopter."** 25–40, already wears a Whoop/Oura/Fitbit, already owns or will buy smart glasses, already logs *something* (and is frustrated by the friction). She is data-curious, privacy-aware, and tolerant of rough edges in exchange for novel insight. She is **not** a patient seeking medical care — that distinction is both a positioning choice and a regulatory necessity (§4, §7). Biohackers and optimization-minded knowledge workers are the beachhead; mainstream health comes later, if ever.

## 6. Jobs to be done

- **"When I feel off, explain why — using what I actually did, not a generic tip."** (the flagship job)
- **"Log what I eat, drink, and do with near-zero effort."**
- **"Show me which behaviors move my recovery/HRV/sleep over time."**
- **"Nudge me before I repeat a mistake (e.g., late caffeine, no water)."**
- **"Let me ask my own history in plain language."**

## 7. Key assumptions

1. A **one-gesture trigger** can make capture feel passive enough to drive daily logging. *(Riskiest — the whole UX rests here.)*
2. Vision models can reliably turn a glasses frame into a useful structured event ("espresso, 1 cup") at acceptable cost/latency.
3. Near-real-time wearable freshness (15–60 min) is **good enough** for the reasoning use case.
4. Users will connect a wearable *and* wear glasses — a meaningful but growing intersection.
5. We can deliver durable insight while staying entirely within the **general-wellness** lane.
6. Aggregators / official APIs remain accessible and affordably priced.

## 8. Glossary

| Term | Meaning |
|---|---|
| **Egocentric capture** | First-person ("from the eyes") imagery/video from a wearable camera — the glasses' point of view. |
| **Lifelogging** | Continuous or frequent automatic recording of one's daily life as a searchable personal record. |
| **HRV** | Heart-rate variability — beat-to-beat timing variation; a core recovery/stress signal from wearables. |
| **Recovery** | A wearable's daily readiness score (e.g., Whoop), computed after sleep from HRV, RHR, sleep, etc. |
| **Strain** | A wearable's measure of cardiovascular load/exertion accumulated over a day or workout. |
| **SaMD** | Software as a Medical Device — software with a medical purpose; regulated by the FDA. We aim to stay *outside* this category. |
| **RAG** | Retrieval-Augmented Generation — an LLM answers using retrieved personal context (here, the user's timeline) rather than memory alone. |
| **Temporal knowledge graph** | A graph of entities/events stamped in time, enabling "what happened around when X" queries — the backbone of the fused timeline. |
| **Aggregator** | A platform (e.g., Terra, Spike, Thryve) that normalizes many wearable APIs behind one integration. |
| **Keyframe** | A representative still frame selected from a capture/stream to analyze (vs. processing every frame). |
| **Webhook** | A push notification from a service (e.g., Whoop/Oura) signaling new data is ready to fetch. |

## Guiding principles

1. **Privacy-first.** Egocentric capture is uniquely sensitive. Default to on-device/local processing, explicit user-triggered capture, clear indicators, minimal retention, and user-owned data. No silent recording — also the only path Meta's toolkit allows.
2. **Wellness, not medical.** Stay firmly in the FDA general-wellness lane: describe trends and correlations, never diagnose, treat, or reference disease. Insight, not advice.
3. **Honest about limits.** Speak in the language of what we actually know — "this morning's HRV," "the coffees you logged" — never imply live monitoring or passive omniscience. The credibility of the assistant depends on never overstating its evidence.

## Bottom line

The fusion of **passive visual context** with **physiology** is a genuinely novel and defensible wedge that no current wearable or food-logging app occupies. But in 2026 the vision must be built on three concessions: glasses capture is **trigger-based, not always-on** (Meta toolkit permits session-based capture only); wearable data is **near-real-time (15–60 min), not live** (recovery posts after sleep); and the product must live entirely in the **general-wellness** lane (favorable but strict after the Jan 2026 FDA revision). v1 should ship a **one-gesture capture + aggregated wearables + conversational reasoning** experience that makes triggered logging *feel* passive — and earn the right to a more automated future as hardware policy loosens.
