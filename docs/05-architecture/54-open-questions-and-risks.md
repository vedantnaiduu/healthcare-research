# Open Questions & Risks

*Status: research note — as of June 2026.*

An honest register of what could break or kill this product before it ships. The pattern across every category is the same: the hard constraints are **legal, platform, and social, not technical** — capture works, biometrics flow, the reasoning engine is buildable, but the platform won't let us run it the way we want, the regulator draws a bright line we must not cross, and the highest-liability surface (a camera on a face) is the one we control least. Each risk below carries a severity, the specific unknown to resolve, and a cheap next step; the closing section lists the questions whose answers could invalidate the whole concept.

---

## 1. Technical risks

The reasoning stack is the most de-risked layer — the [health reasoning engine](../03-ai-ml/33-health-reasoning-engine.md) shows a credible layered architecture (stats for numbers, LLM for narrative, causal inference rationed). The exposure is the *inputs*: real hardware capture and real-world vision accuracy on egocentric frames.

| Risk | Severity | What we don't yet know | Cheap next step |
|---|---|---|---|
| Capture reliability on real hardware — Meta DAT is **trigger-only, no background capture**, and continuous streaming is thermally/battery-impractical ([Meta deep dive](../01-hardware/11-meta-ray-ban-deep-dive.md)) | **High** | How many of a day's food/drink events a user will actually capture when each requires a deliberate trigger; whether "passive-ish" is even achievable on this hardware | 1-week self-logging diary study (5–10 people) on Ray-Ban + phone: count missed vs. captured eating events to size the "passive gap" |
| Vision accuracy on real-world egocentric frames, esp. food & portions | **High** | Real-world accuracy of food ID and especially *portion/volume* estimation on motion-blurred, off-angle, poorly-lit POV frames (lab demos overstate this badly) | Collect ~200 real POV food frames; score an off-the-shelf VLM on item ID + portion within ±25%; compare to a deliberate-photo baseline |
| LLM reasoning hallucination — fabricated numbers/citations, false causal confidence | **High** | Whether our guardrail stack (RAG over curated corpus, tool-grounded numbers, cross-model verify) holds the documented 22%→84% gain *on our own data* and survives red-teaming | Build a 100-question eval set against synthetic logs; measure fabricated-figure and diagnosis-language rates; gate release on a threshold |
| Data freshness/latency undercutting the "real-time" feel | **Med** | Whether tens-of-minutes-stale biometrics (wearables sync in ~15–60 min batches, expose aggregated scores not raw HR — [wearable APIs](../02-wearables-health-data/20-wearable-device-apis.md)) feels "live" enough to users | Wizard-of-Oz test: show answers built on 30-min-old data and measure whether users notice/care; reserve true real-time HR for local BLE only |
| On-device pipeline cost — keyframe filtering + face blurring + food recognition all on-phone before upload ([privacy note](../04-market-and-regulatory/42-privacy-security-ethics.md)) | **Med** | Battery/thermal budget and latency of running the full on-device redaction + extraction chain in practice | Prototype the on-device chain on a mid-tier phone; measure ms/frame and battery drain per hour of active capture |

## 2. Platform & partnership risks

We do not own our two most important inputs. The glasses platform gates publishing and routes data through Meta; the strongest biometric source contractually boxes us in; and at least one major API sunsets this year.

| Risk | Severity | What we don't yet know | Cheap next step |
|---|---|---|---|
| Meta publishing gate — general publishing locked to "select partners" through 2026; no self-serve store ([Meta deep dive](../01-hardware/11-meta-ray-ban-deep-dive.md)) | **High** | Whether Meta will partner with an early-stage health app at all, and on what timeline GA opening actually lands | Join the DAT developer preview now; open a BD conversation with Meta; meanwhile ship to internal testers only |
| Meta data routing — media/voice route to Meta servers, human review occurs, **no BAA** | **Med** | Whether our on-device-first design can keep PHI-adjacent imagery out of Meta's pipeline entirely | Audit exactly what DAT frames touch Meta infra vs. stay on-phone; document the data-flow boundary before building |
| WHOOP bans reselling/licensing API data — *even with user consent* ([wearable APIs](../02-wearables-health-data/20-wearable-device-apis.md)) | **High** | Nothing ambiguous here — it forecloses any data-resale/downstream-buyer model on the strongest HRV source | Treat WHOOP strictly first-party in all designs; kill any roadmap item implying data monetization; confirm in writing with WHOOP if borderline |
| API deprecations — legacy **Fitbit Web API sunsets Sept 2026**, forced migration to Google Health API; tokens don't transfer, re-consent required | **Med** | Migration effort, CASA review cost ($500–$4,500 past 100 users), and re-consent drop-off | Spike the Google Health API now against test accounts; budget the CASA review; design re-consent UX early |
| Aggregator lock-in — wrapping several wearables behind one contract adds a data processor and per-user fees | **Med** | Whether the breadth is worth an extra processor in a sensitive-health-data chain vs. direct integrations | Price 2–3 aggregators against the cost of maintaining 3–4 direct integrations; decide build-vs-buy per source |
| Apple HealthKit is on-device only — no server API ([wearable APIs](../02-wearables-health-data/20-wearable-device-apis.md)) | **Med** | The effort of a native iOS HealthKit bridge to reach the largest installed wearable base | Scope the native bridge as a first-class component, not an afterthought; prototype the on-device sync of chosen data types |

## 3. Regulatory risks

The product is shippable in the US as **general wellness** — the Jan 2026 FDA guidance widened that lane ([regulatory compliance](../04-market-and-regulatory/41-regulatory-compliance.md)) — but only with strict claims discipline. The EU and state recording laws are the sharper edges.

| Risk | Severity | What we don't yet know | Cheap next step |
|---|---|---|---|
| Drifting from general wellness into SaMD — generating our *own* clinical-parameter estimate (the WHOOP blood-pressure red line) | **High** | Whether any roadmapped feature crosses from "correlate-and-nudge" into estimating a clinical vital (BP, glucose, arrhythmia) | Run an intended-use review on every feature against the WHOOP precedent; hard rule: consume wearable metrics, never self-generate clinical parameters |
| EU AI Act — bans real-time biometric categorization / emotion inference of third parties; fines up to €35M or 7% turnover; full enforcement Aug 2 2026 | **High** (EU) | Whether any "read the room" framing creeps in; whether EU launch is in scope at all near-term | Treat EU as a separate go/no-go; spec the product to infer *only the user's own* state from *their* wearable, never profile bystanders |
| US state two-party recording laws — 13 all-party-consent states; passive audio buffering in a private space can be a crime ([privacy note](../04-market-and-regulatory/42-privacy-security-ethics.md)) | **High** | Whether our capture model can stay legal across states without crippling the UX | Map the 13 states; default to deliberate, visibly-indicated capture; consider audio-off-by-default; get a recording-law legal read |
| FTC HBNR / §5 / state health-privacy (MHMDA, CPRA) — ad-tech data sharing is the likely trip-wire; penalties ~$51k+/violation | **Med** | Whether any analytics/SDK in the stack silently shares health-linked data | Audit every SDK for data egress; no health data to ad/analytics without affirmative consent; write the breach-notification runbook |

## 4. Privacy & trust risks

This is the single highest-liability surface ([privacy note](../04-market-and-regulatory/42-privacy-security-ethics.md)). The risk is mostly social — we capture people who never consented and hold data the law increasingly protects.

| Risk | Severity | What we don't yet know | Cheap next step |
|---|---|---|---|
| Bystander capture & consent — face geometry (BIPA, $1k–5k/violation), minors (COPPA), EU GDPR Article 9 | **High** | Whether on-device face *detection*+blur is robust enough to never template a bystander, and whether users accept the friction | Build the on-device blur-before-upload prototype; never run face *recognition*; test blur recall on a hard bystander set |
| Breach exposure of fused health + visual data — worst of both worlds | **High** | Whether "collect less" (keyframes/labels only, raw video never leaves device) actually holds under real product pressure | Enforce on-device-first as a hard architectural invariant; pen-test the token store (Keychain/Keystore, PKCE, rotation); data you never collect can't leak |
| Defeated recording indicators — Meta LED defeatable by a ~$50–100 physical mod; we don't control the hardware | **Med** | Whether we can build trust when the hardware social contract is broken outside our control | Make capture deliberate and visibly indicated *in-app*; don't rely on the hardware LED as the trust signal |
| Generic/creepy insights eroding trust | **Med** | Whether fused glasses+biometric insights feel valuably specific or invasively obvious | Test insight quality with users early; if insights feel generic, the privacy cost isn't worth it (see retention risk below) |

## 5. Business risks

| Risk | Severity | What we don't yet know | Cheap next step |
|---|---|---|---|
| Incumbent fast-follow — Apple/Meta/Whoop/Oura could ship the fused experience natively (Apple's Mulberry retreat shows even they hesitate on FDA reliability) | **High** | How defensible the "plumbing that keeps the model honest" moat is once an incumbent with the hardware decides to build it | Land-grab on privacy-as-differentiator and trust; track incumbent signals; assume an 18–24 month window |
| High CAC for a hardware-dependent product — user must own glasses *and* a supported wearable | **High** | Real CAC and the size of the "owns both devices" beachhead market | Size the dual-device-owner TAM from public sales data; run a small paid-acquisition test against that segment |
| Retention if insights feel generic — the core value is specific, fused, personal insight | **High** | Whether users return after the novelty fades, i.e. whether fused insights beat what each app already says alone | Run a 4-week retention pilot on a Wizard-of-Oz version; measure week-4 active use and whether fused insight drives it |
| Dependence on partner goodwill — Meta gate + WHOOP ToS mean key inputs are revocable | **Med** | Whether the product survives losing any single input source | Design device-agnostic capture and multi-source biometrics so no single platform is load-bearing |

---

## Top kill questions

These five could invalidate the whole concept. Each has a cheap, fast test — answer them before heavy build.

1. **Can capture be "passive-ish" enough to be magical?** If trigger-only capture means users miss most of their day, the "it just sees what you eat" promise is dead. **Test (1 week, ~$0):** diary study counting captured vs. missed eating events on Ray-Ban. If capture rate is low, the product is a deliberate-photo logger, not an ambient companion.

2. **Is real-world food/portion vision accurate enough to trust?** If portion estimation on egocentric frames is unreliable, every downstream insight is built on sand. **Test (days):** score a VLM on ~200 real POV food frames for item ID and portion within ±25%. Below a usable bar = no credible "5 coffees → HRV" reasoning.

3. **Will any platform actually let us ship?** Meta publishing is partner-gated through 2026 with no self-serve path. **Test (weeks):** open a Meta BD conversation and join the DAT preview; in parallel, validate a device-agnostic fallback so the answer "no" isn't fatal.

4. **Do fused insights beat what each app already tells the user — and does that survive the novelty?** If retention is generic-insight-driven and fades, there's no business. **Test (4 weeks):** Wizard-of-Oz retention pilot measuring week-4 active use driven specifically by *fused* (not single-source) insight.

5. **Can we stay inside general wellness and recording law without crippling the UX?** Cross into SaMD (the WHOOP BP line) or violate two-party-consent states and the product is legally cornered. **Test (days, one legal read):** map every feature against the intended-use line and the 13 all-party-consent states; if compliance requires deliberate-capture-only and no clinical estimates, confirm that constrained product is still worth building.

The honest synthesis: the technology is the easy part. This concept lives or dies on whether trigger-gated capture can feel ambient, whether a platform lets us ship, and whether fused insights are specific enough to justify the privacy cost and the hardware CAC — and all three are testable cheaply before committing real engineering.
