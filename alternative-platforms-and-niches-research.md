# Beyond Meta Ray-Ban: Alternative Platforms & Niche Deep Dives

> **Research Date**: June 10, 2026
> **Scope discipline**: This document contains **only new findings**. The Meta DAT constraints are in [`research/notes/final_report_meta-dat-capture-09bc22.md`](./research/notes/final_report_meta-dat-capture-09bc22.md); the regulatory boundary in [`research/notes/final_report_wellness-samd-boundary-5c8142.md`](./research/notes/final_report_wellness-samd-boundary-5c8142.md); the five solution architectures and the original ecosystem survey (MentraOS, Omi, Halo, Aria) in [`passive-sensing-proposed-solutions.md`](./passive-sensing-proposed-solutions.md); the first 269-post sentiment corpus in [`scrape/reddit-sentiment-synthesis.md`](./scrape/reddit-sentiment-synthesis.md).
> **New inputs here**: a second Scrapling sweep (339 unique posts, 12 subreddits, niche-targeted — raw data in `scrape/data2/`), and fresh research on alternative hardware, voice-biomarker tech, and per-niche competitive landscapes.

---

## 1. The Headline New Findings (one paragraph each)

**1. Even Realities is the sleeper platform for this exact product.** The G2 glasses ($599, 36g, titanium/magnesium, dual micro-LED displays, 4-mic array, **no camera and no speakers by design**) pair with the **Even R1 smart ring ($249, 4-day battery) that tracks vitals, sleep, and stress** — and in April 2026 the company launched **Even Hub**, an official SDK + app store with 2,000+ registered developers and ~50 launch apps. This is the only vendor on earth shipping the physiological trigger and the on-face context device as one native ecosystem — the HeartbeatCam hardware stack, productized, with an app store to distribute through. A community project ([i-soxi/even-g2-protocol](https://github.com/i-soxi/even-g2-protocol)) is additionally reverse-engineering the BLE protocol for full openness.

**2. Kintsugi collapsed — and open-sourced production-grade voice-biomarker models.** The Berkeley company behind depression/anxiety detection from 20 seconds of speech (peer-reviewed in *Annals of Family Medicine*, Jan 2025) shut down in early 2026 after burning **$30M total, $16M and four years on FDA regulatory engagement without ever filing its De Novo**. Its parting act: posting its foundational voice-biomarker models and methods **free on Hugging Face**. Two consequences: (a) the clinical voice-biomarker pathway is a proven company-killer at startup scale — a direct warning for any "detect depression from voice" ambition; (b) the best-validated models in the field are now a free Tier-1 feature extractor for anyone building *wellness-framed* voice analysis.

**3. Big Tech absorbed the always-on pendant category in six months.** Amazon acquired Bee (July 22, 2025; shown at CES 2026 inside the Alexa/Echo roadmap; $49.99 + $19/mo). Meta had already absorbed Limitless — its pendant is **no longer sold to new customers**. The only notable independent left is Plaud (NotePin S, CES 2026: 20h continuous recording, 40-day standby, 64GB local storage). Read: the giants validated always-on personal capture and then removed the independent options — the *glasses-native, health-linked* version of this remains unclaimed.

**4. The journaling-purist community actively rejects AI — the ADHD community begs for it.** r/Journaling's top "voice journal app" results include "Return of the JORL. **AI isn't allowed here** even when you try to claim it's not AI" (1,036 pts) — the hobbyist journaling market is hostile territory. Meanwhile the ADHD sweep produced the strongest demand signals of either scrape (below). Target assistive capture, not journaling-as-craft.

**5. The single best product-defining quote of both scrapes** — r/adhdwomen, 1,415 pts:
> *"I struggle to bring up problems in close relationships because **I can't remember the problem unless it's happening right at that moment**."*
That is, verbatim, the moment-triggered narrated-capture use case: the value isn't the recording, it's the *retrieval of in-the-moment truth at the time when it can actually be used* (a conversation, a therapy session).

---

## 2. Alternative Hardware Landscape (new data only)

### 2.1 Comparison table

| Device | Price | Capture hardware | SDK / openness | Always-on viable? | Best-fit niche |
|---|---|---|---|---|---|
| **Even Realities G2 + R1 ring** | $599 + $249 | 4-mic array, dual micro-LED display; **no camera/speakers**; ring: HR/vitals/sleep/stress | **Even Hub SDK + app store (Apr 2026, 2,000+ devs)**; community BLE reverse-eng | Yes (no camera = no thermal/social problem) | Voice-first context + physiological trigger, one ecosystem |
| **Mentra Live** | $349, shipping now (US; intl through 2026) | 12MP camera (119° FOV), 3 mics, stereo speakers; MediaTek MTK8766 | MentraOS (MIT) — full hardware access, MiniApp store | Camera-gated yes — you own the firmware constraints | Open research rig with camera; B2B prototypes |
| **Rokid Glasses / AI Glasses Style** | ~$549 / lighter Style variant | 12MP Sony IMX681, dual display (or non-display Style), Snapdragon AR1, 49g/38.5g | Consumer-first; no public open SDK found | 12h mixed-use battery claimed; 1700mAh case | Consumer camera-glasses alternative if Meta lock-out bites |
| **Halliday** | $369–489 | 35g, "DigiWindow" 3.5mm invisible display, mic; **no camera** | No public SDK | Yes for audio/display | Proactive-AI display UX reference; not a build platform |
| **Looktech Memo** | ~$199–299 | Camera + "Hey Memo" GPT-5 assistant | No public SDK | Unknown | Watch as competitor, not platform |
| **Vuzix M400** | ~$1,800 (enterprise) | 12.8MP camera, voice-driven, rugged, head-mounted | Enterprise Android — full control | Yes (industrial duty cycle) | **B2B clinical/field capture — already deployed in healthcare** |
| **Plaud NotePin S** | $169 + sub | 20h continuous rec, 64GB local, 0.59oz | Closed but proven always-on | Yes | Pendant fallback / capture-layer benchmark |
| **Bee (Amazon)** | $49.99 + $19/mo | Always-on mic wristband/clip | Closed (Alexa roadmap) | Yes | Platform-risk signal, not a platform |

(Meta Ray-Ban remains the distribution king — 1M+ units — but see the DAT report for its capture constraints. MemoMind One, Omi, Halo, Aria Gen 2 already covered in prior docs.)

### 2.2 What's genuinely new strategically

- **The "no camera" design is winning the wearability war.** G2, Halliday, MemoMind, and Rokid's Style variant all shipped camera-free flagships in the same 12 months. The market is converging on exactly the conclusion the EgoTrigger battery math and the privacy sentiment predicted. A voice+display+physiology product concept now has *multiple* viable hardware homes.
- **Even Hub changes the distribution question.** Before April 2026, building on non-Meta glasses meant no install base and no store. Even Hub gives a small developer a discoverable channel to a privacy-self-selected user base — arguably a *better-fit* early-adopter pool than Ray-Ban's general consumers.
- **Vuzix M400 healthcare deployments de-risk the B2B wedge**: documented uses include AI wound-surface-area measurement, telehealth consults via Gemvision, virtual rounds in nursing homes, and dictated documentation with photo/video filing. The institutional precedent (and procurement path) for "glasses that document care" already exists — the white space is bringing the *behavioral/contextual* layer, not the basic capture.

### 2.3 Recommended hardware strategy (updated)

1. **Voice-first consumer build (the pivot)**: target **two backends from day one** — Meta Ray-Ban via Bluetooth HFP (zero SDK dependency, 1M+ installed base) **and Even G2 via Even Hub** (privacy-selected early adopters + the R1 ring as native trigger). The abstraction layer is trivial since both are "wearer audio in, short prompts out."
2. **Research/clinical rig**: Mentra Live (now confirmed $349 and shipping) for camera-inclusive studies; Even G2+R1 for trigger-fidelity studies without camera confounds.
3. **B2B wedge**: Vuzix M400 — sell into workflows where it's already procured; don't fight the hardware battle in enterprise.

---

## 3. Niche Deep Dives (new findings only)

### 3.1 ADHD externalized memory — demand confirmed, competition is phone-bound

**New sentiment evidence (sweep 2, r/ADHD + r/adhdwomen + r/ADHD_Programmers, 100 posts):**
- "My life is just a continuous loop of eating, sleeping, and trying to remember what I forgot" — 3,886 pts
- "I went through 700 reddit comments and collected 131 ADHD pro-tips" — 9,588 pts (the community hand-assembles coping infrastructure at enormous effort)
- "I got a **shower note pad** and it is so helpful" — 1,711 pts (capture demand in device-inaccessible moments — precisely where hands-free glasses beat the phone)
- "Do you find that it's hard to voice your 'arguments' in an intelligent way at times?" — 2,487 pts (in-the-moment articulation failure → value of captured prior thoughts)
- "Hearing two voices at the same time shuts my brain down" — 1,593 pts (UX constraint: glasses prompts must never overlap human speech)

**New competitive finding**: the 2026 ADHD-AI app market is crowded **on the phone** — Saner.AI ("Executive OS": capture → auto-tag → synthesize across notes/tasks/email/calendar), Codot.ai (voice-first capture for ADHD professionals), Recordo ("second brain"), Goblin.tools (task breakdown), BlabbyAI (system-wide dictation). **Zero of them have a hardware/wearable layer; zero touch physiology.** The differentiated entry is not another capture app — it's (a) capture *anywhere* (hands busy, phone away — the shower-notepad gap), and (b) capture *triggered by your body* rather than your discipline (the thing every phone app still demands). An integration play (pipe glasses capture into Saner/Recordo via API) is also a plausible cold-start wedge before building the full organizing layer.

### 3.2 Therapy augmentation — patient-side white space confirmed; the buyer is warier than assumed

**New competitive finding**: the between-session market is **measurement-based care (MBC) platforms bought by clinicians** — Blueprint (AI notes + "therapeutic homework," scheduled assessments trending over time) and Greenspace (SMS/email-prompted validated questionnaires visualized for the clinician). Both are *active questionnaire* engines: the engagement layer literally "is built around the measurement." Nobody offers **passively-triggered, patient-owned context capture** feeding the session. The 1,415-pt "can't remember the problem unless it's happening" quote is the patient-side demand those platforms structurally can't serve.

**New buyer-psychology evidence (r/therapists sweep, 50 posts):**
- Documentation pain is constant and quantified: "Therapists who write notes in ~5–10 minutes… how?? Would anyone be willing to share examples?" (486 pts, 334 comments) — plus an insurance-audit thread (686 pts) and rate-cut anger (420 pts). Time-saving claims will land.
- **Confidentiality is the community's sacred value** — a mod announcement on "the primacy of maintaining confidentiality" is pinned at 722 pts. Any product touching session-adjacent data must lead with the privacy architecture, not the AI.
- AI ambivalence is live: "ChatGPT as co-therapist? More clients referencing it in session" (381 pts) — therapists are encountering AI *through clients* and are uneasy. Position the product as the *patient's* tool that the therapist receives output from (patient-approved summaries), not as an AI in the room.

**Design implication (new)**: sell to the **patient**, with a therapist-receivable artifact — inverted from the Blueprint/Greenspace clinician-buyer model. This both matches the sentiment (patients can't remember; therapists distrust new tech) and keeps the product on the wellness side of the SaMD line (patient-owned record sharing vs. clinician-directed signal analysis — see regulatory report).

### 3.3 Voice-as-biomarker — the path is now "free models, wellness claims"

**New findings:**
- **Kintsugi's open-sourced assets** (Hugging Face, early 2026): foundational models + methods connecting vocal patterns to depression/anxiety, validated in a prospective double-blind study design and the *Annals of Family Medicine* primary-care paper (PMC11772039). Free to build on.
- **The cautionary math**: $16M and 4 years of FDA engagement without reaching a De Novo *filing*. No seed-stage company should plan to cross the clinical voice-biomarker line head-on.
- **Survivors**: Canary Speech (vocal screening for cognitive/behavioral conditions, healthcare B2B), Sonde Health (still marketing voice-based mental-fitness scoring), Ellipsis Health — all selling into *enterprise/health-system* channels rather than consumer claims, which is itself a signal about where the viable business sits.
- **Fit with the 8kHz constraint**: prosodic/energy features used by these models substantially survive narrowband audio — the wearer-beamformed HFP channel (see DAT report) is usable input for *trend-level* self-state tracking, with the phone mic as the wideband channel when available.

**Implication**: ship voice-state as **"energy/strain patterns in your own voice"** (wellness vocabulary per the regulatory firewall), built on Kintsugi's freed models — and treat any condition-named claim as a someday-clinical module that would need the war chest Kintsugi didn't have.

### 3.4 B2B clinical/field capture — precedent exists; the frontline is wary

**New findings:**
- Vuzix M400 healthcare deployments (above) prove procurement, IT integration, and clinician workflows for glasses-based documentation already exist — including **AI wound-measurement**, the closest live analog to "structured extraction from egocentric capture" in a clinical setting.
- **Frontline wariness is real**: r/nursing's "Smart Glasses privacy risk" (533 pts) and license-discipline anxiety threads (748 pts) say deployments succeed top-down with explicit policy cover, never bottom-up via enthusiast clinicians. Sales motion: CISO/compliance-first, with the worker's protection (documentation that defends *them* in audits/disputes) as the adoption hook.
- r/Paramedics body-camera discussions echo the same shape: documentation tech is accepted when it's framed as protecting the worker.

### 3.5 The "Why" layer — unchanged, but sweep 2 adds the behavior-change market

r/DecidingToBeBetter surfaced a parallel demand pool: high-effort manual self-tracking posts (quit-habit logs, mood-trigger tracking at 1,686–2,033 pts) from people *without* diagnoses doing longitudinal self-experiments by hand. This is a second beachhead population for automatic context-tagging that requires no hardware at all — confirming the "Why layer ships first, glasses enhance later" sequencing.

---

## 4. Synthesis: the updated recommendation

The Meta-constraints problem now has three answers instead of one:

1. **Don't leave Meta — de-prioritize its SDK.** The voice-first pivot needs only Bluetooth HFP + HealthKit, which Meta cannot gate. Ray-Ban stays the reach play.
2. **Add Even Realities as the flagship second platform.** G2 + R1 is the only native trigger+glasses ecosystem; Even Hub provides distribution to privacy-selected early adopters; no camera means no thermal ceiling, no LED politics, no bystander problem — the constraint profile of the pivot product matches this hardware almost exactly.
3. **Let Vuzix carry the B2B wedge and Mentra Live carry the research rig** — both purchasable today, both outside any platform gatekeeper.

And one portfolio-level conclusion from the Kintsugi and Bee/Limitless events combined: the field is consolidating around either **Big-Tech absorption** or **clinical-pathway death-marches**. The surviving independent position is exactly the one this project has been converging on — *wellness-framed, privacy-led, multi-platform, with clinical ambitions held as a deliberate later module rather than a launch requirement*.

---

## 5. New Sources

**Hardware**: [Even G2 product/buy page](https://www.evenrealities.com/products/g2-a) · [Even R1 ring](https://www.evenrealities.com/smart-ring) · [Even Hub developer platform](https://hub.evenrealities.com/) · [Even Hub docs](https://hub.evenrealities.com/docs/getting-started/overview) · [Even Hub launch coverage](https://androidguys.com/news/even-realities-even-hub-app-store-for-g2-smart-glasses-launches/) · [Tom's Guide G2 review](https://www.tomsguide.com/computing/smart-glasses/even-realities-g2-smart-glasses-review) · [G2 BLE reverse-engineering](https://github.com/i-soxi/even-g2-protocol) · [Mentra Live product page](https://mentraglass.com/live) · [Mentra vs Ray-Ban comparison](https://mentraglass.com/compare) · [Digital Trends on Mentra](https://www.digitaltrends.com/wearables/your-ray-ban-meta-alternative-is-open-source-and-that-changes-everything/) · [Rokid Glasses](https://global.rokid.com/products/rokid-glasses) · [Rokid Style](https://global.rokid.com/products/rokid-ai-glasses-style) · [PhoneArena Rokid review](https://www.phonearena.com/reviews/rokid-glasses-review_id7961) · [Halliday](https://hallidayglobal.com/) · [Halliday CNX coverage](https://www.cnx-software.com/2025/02/27/halliday-proactive-ai-smart-glasses-feature-invisible-display-real-time-translation-and-hands-free-control/) · [Looktech](https://www.looktech.ai/products/buy)

**Pendant consolidation**: [TechCrunch — Why Amazon bought Bee](https://techcrunch.com/2026/01/12/why-amazon-bought-bee-an-ai-wearable/) · [UMEVO — Wearable AI Wars 2026 (Limitless/Bee/Plaud status)](https://www.umevo.ai/blogs/ume-all-posts/wearable-ai-wars-2026-limitless-pendant-vs-bee-pioneer-vs-plaud-notepin) · [Plaud NotePin](https://www.plaud.ai/products/notepin)

**Voice biomarkers**: [Kintsugi open-source announcement ($30M gift)](https://www.kintsugihealth.com/blog/open-source) · [TechBuzz — Kintsugi shutdown analysis](https://techbuzz.ai/articles/kintsugi-shuts-down-after-fda-clearance-failure) · [CTOL — the Kintsugi collapse](https://www.ctol.digital/news/when-science-isnt-enough-the-kintsugi-collapse/) · [Annals of Family Medicine study (PMC11772039)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11772039/) · [CB Insights voice-biomarker market map](https://www.cbinsights.com/esp/healthcare-&-life-sciences/monitoring,-imaging-&-diagnostics-tech/mental-health-voice-biomarkers)

**Niche landscapes**: [Saner.AI](https://www.saner.ai/) · [Saner 44-app ADHD review](https://www.saner.ai/blogs/best-adhd-apps) · [rivva — 9 AI assistants for ADHD](https://blog.rivva.app/p/ai-assistants-for-adhd) · [Recordo](https://recordo.app/en/) · [Blueprint review (Mentalyc)](https://www.mentalyc.com/blog/blueprint-reviews) · [Greenspace MBC](https://greenspacehealth.com/en-us/what-makes-a-measurement-based-care-platform-effective/) · [Vuzix M400 healthcare + AI (Display Daily)](https://displaydaily.com/vuzix-m400-smart-glasses-support-healthcare-application-with-ai-integration/) · [Vuzix healthcare page](https://www.vuzix.com/pages/healthcare)

**Sentiment corpus #2**: `scrape/data2/` — 339 unique posts, 12 subreddits, 20 queries (collected with Scrapling; script: `scrape/reddit_sentiment2.py`)
