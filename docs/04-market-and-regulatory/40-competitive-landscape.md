# Competitive Landscape: Wearables + AI Chat

*Status: research note — as of June 2026.*

The market is crowded with AI health assistants, but they cluster into two non-overlapping camps: physiology-first chat (Whoop, Oura, Ultrahuman) that reasons over HRV/sleep/recovery but is blind to what you actually did, and intake-first tools (January AI, Meta's glasses) that capture food via images but cannot reason over biometrics. **No shipping product fuses passive *visual* context (food, drinks, activity seen by a camera) with continuous physiology into one causal chat assistant.** That gap is the product's moat — but it is a narrow and contested one, because Meta and Apple both already own pieces of it.

## The product we are benchmarking against

The north-star use case is causal, cross-stream reasoning: *"Why do I feel jittery?" → "You had 5 coffees this morning (seen by the glasses) and your HRV dropped 8 ms (from Whoop)."* This requires three things at once: (1) passive visual capture of intake/activity, (2) live biometric streams, and (3) an LLM that joins them causally. Every competitor below has at most two of the three.

## Competitor profiles

### Whoop Coach — physiology chat, biometrics only
Launched September 2023, [WHOOP Coach is powered by OpenAI](https://www.whoop.com/us/en/thelocker/whoop-unveils-the-new-whoop-coach-powered-by-openai/) and reasons over Recovery, Strain, Sleep, Stress, and Journal entries. It explicitly markets causal answers — "identify *why* you're feeling the way you are." ✅ Confirmed strong at HRV/sleep causal reasoning. But it has **no vision or camera capability**; intake context only exists if the user manually logs it in the Journal (300+ trackable behaviors). The [2026 roadmap](https://www.whoop.com/us/en/thelocker/2026-whats-new/) adds voice/text journaling and a "My Memory" personalization layer, but still depends on self-report. 🔴 No passive visual capture. **Lacks:** any automatic knowledge of food/drinks/activity.

### Oura Advisor — physiology chat + baselines, no vision
[Oura Advisor](https://ouraring.com/blog/oura-advisor/) rolled out to all members in 2025; it is an LLM over Sleep, Activity, Readiness, and Stress Resilience with a "Memories" feature for long-term trends, and in April 2026 added a [proprietary women's-health model](https://ouraring.com/blog/womens-health-ai-model/). ✅ Confirmed conversational, trend-aware. 🔴 No image recognition, no food-image analysis, no daily-activity visual capture — it sees only ring biometrics and manual tags. **Lacks:** intake context entirely.

### Ultrahuman — ring biometrics + CGM, predictive but not visual
[Ultrahuman](https://www.ultrahuman.com/us/ring/) pairs its Ring AIR (HRV, temp, sleep, activity) with the M1 CGM to produce a Metabolic Score and "Food Spike Risk" predictions. This is the closest competitor to true intake↔physiology fusion — but the intake signal comes from a *glucose sensor and manual food logs*, not vision. ✅ Confirmed metabolic fusion. 🔴 No passive visual capture; food still typed in. **Lacks:** automatic visual intake, broad causal chat (it is metric-dashboard-first).

### January AI — food images + glucose prediction, no HRV/sleep reasoning
[January AI](https://www.january.ai/press/january-ai-launches-the-worlds-first-glucose-prediction-app-scan-your-food-see-the-impact-all-without-a-glucose-monitor) is the only consumer product that uses **food images** as a primary input: scan a meal photo, get predicted glucose impact via a clinically validated model (published in *npj Digital Medicine*), no CGM required. As of January 2026 it pivoted toward [enterprise APIs](https://hitconsultant.net/2026/01/06/beyond-the-sensor-how-january-ais-food-scanner-replaces-cgm-friction-for-glp-1-care/) for food recognition + glucose prediction. ✅ Confirmed food-vision. 🔴 No HRV, sleep, recovery, or strain reasoning; capture is active (user photographs the plate), not passive. **Lacks:** physiology fusion and passive capture.

### Bevel — multi-wearable aggregation + coaching, no vision
[Bevel](https://www.bevel.health/) aggregates Apple Watch, Garmin, Oura, and Amazfit into a unified dashboard with a chat coach grounded in your own metrics, plus a "Biological Age" feature combining wearable data and bloodwork. ✅ Confirmed best-in-class aggregation + chat (directly relevant to our [aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md) layer). 🔴 No camera, no visual intake. **Lacks:** any non-wearable, real-world context.

### Superpower & Function Health — bloodwork intelligence, episodic not continuous
[Superpower](https://superpower.com/) (100+ biomarkers, ~$199/yr, AI chat "Why is my magnesium low?") and [Function Health](https://techcrunch.com/2025/11/19/function-health-closes-298m-series-b-at-a-2-5b-valuation-launches-medical-intelligence/) (100+ biomarkers, $2.5B valuation, "Medical Intelligence Lab" AI on labs/imaging/wearables/records) are biomarker-first. Their AI is impressive but operates on **2 blood draws a year** — episodic, not the minute-to-minute "why am I jittery now" loop. ✅ Confirmed deep biomarker chat. 🔴 No real-time visual or behavioral capture. **Lacks:** continuous and visual context; orthogonal to (and potentially complementary with) our product.

### Bryan Johnson Blueprint — biomarker tracking, closed ecosystem
The [Blueprint Biomarkers app](https://blueprint.bryanjohnson.com/pages/biomarkers) tracks 160+ measurements across 100+ biomarkers ($365/yr) with an "AI health companion." It is a protocol-and-supplement brand, not an open data platform — **no public API**, no wearable fusion, no vision. 🔴 Not a passive-capture competitor. **Lacks:** real-time data, vision, openness.

### Apple Health+ / "Project Mulberry" — the vision-fused coach that was shelved
Apple's planned AI health coach (codename Mulberry, to ship as Health+) was [scaled back in February 2026](https://9to5mac.com/2026/02/05/apple-reportedly-scales-back-plans-for-ai-powered-health-coach/) after Eddy Cue took over health and judged Oura/Whoop already "more compelling." Tellingly, Mulberry *did* include a vision component — using the **iPhone camera to analyze gait** — and physician-trained content. 🟡 Announced, then de-scoped: features (a health chatbot, camera-based analysis) may trickle into the Health app, with a reduced "Quartz" premium tier later in 2026. This is the single most important signal: the platform owner closest to our concept tried, stumbled on AI reliability and FDA risk, and retreated — leaving the lane open *for now*.

## Feature matrix

| Product | HRV / Sleep / Recovery | Visual food / activity context | Passive capture | Causal cross-stream reasoning | Conversational chat |
|---|---|---|---|---|---|
| Whoop Coach | ✅ Strong | 🔴 No | 🔴 No | 🟡 Within physiology only | ✅ Yes |
| Oura Advisor | ✅ Strong | 🔴 No | 🔴 No | 🟡 Within physiology only | ✅ Yes |
| Ultrahuman | ✅ Strong (+CGM) | 🔴 No | 🔴 No | 🟡 Glucose↔metrics | 🟡 Limited |
| January AI | 🔴 No | ✅ Food images | 🔴 Active (photo) | 🔴 Food→glucose only | 🟡 Limited |
| Bevel | ✅ Aggregated | 🔴 No | 🔴 No | 🟡 Within wearables | ✅ Yes |
| Superpower / Function | 🟡 Some wearable | 🔴 No | 🔴 No | 🟡 On bloodwork | ✅ Yes |
| Blueprint | 🔴 No (biomarkers) | 🔴 No | 🔴 No | 🔴 No | 🟡 Companion |
| Apple Health+ (Mulberry) | ✅ Planned | 🟡 Gait camera (de-scoped) | 🔴 No | 🟡 Planned | 🟡 Shelved |
| **Meta glasses food logging** | 🔴 No biometrics | ✅ Food images | 🟡 Promised, not shipped | 🔴 Food→suggestion only | 🟡 Limited |
| **Our concept** | ✅ Via Whoop/Oura/Fitbit | ✅ Glasses-native | ✅ Goal | ✅ Goal | ✅ Goal |

## The specific moat — and the adjacent risk

**Moat:** ✅ Confirmed — as of June 2026, **no shipping product fuses passive visual context with continuous physiology in a causal chat assistant.** The physiology camp (Whoop/Oura/Ultrahuman/Bevel) is blind to what you ate or did unless you type it; the intake camp (January AI) is blind to your body; biomarker players (Superpower/Function/Blueprint) are episodic. The visual-intake + biometric join is genuinely unoccupied.

**Adjacent risk — Meta is one step away.** As of April 2026, [Meta's Ray-Ban and Oakley glasses log food via the camera](https://roadtovr.com/meta-health-food-logging-ray-ban-smart-glasses/) (rolling out summer 2026), and Meta explicitly says **passive automatic food recognition is "coming later."** 🟡 Crucially, today the glasses capture **no biometrics** and do not integrate Apple Health / Samsung Health / Garmin natively — so they have the *vision* half but not the *physiology* half, and capture is still user-prompted. The risk is obvious: Meta owns the hardware and the visual-capture pipeline; if it adds wearable ingestion + causal reasoning, it closes the gap directly. Apple is the other latent threat — it has HealthKit, the camera, and (per Mulberry) the intent, but has pulled back on AI-reliability and FDA grounds.

**Implication:** the defensible position is not "AI chat over health data" (commoditized) nor "glasses that see food" (Meta will own this) — it is the **causal fusion layer and the multi-wearable + multi-vendor neutrality** that neither a single-ring vendor nor a single-glasses vendor will prioritize. See the [Meta Ray-Ban deep dive](../01-hardware/11-meta-ray-ban-deep-dive.md) and [capture strategy](../01-hardware/12-capture-strategy.md) for platform-dependency risk.

## Bottom line

The honest gap is real but time-boxed. Today (June 2026) the passive-visual-context + physiology + causal-chat combination ships nowhere — Whoop/Oura reason over the body but not the day, January AI sees food but not the body, and Apple's vision-fused coach was shelved. That is a genuine, currently-open moat. But Meta has the camera and is one wearable integration away, and Apple could reverse course. The strategy should assume **the window is 12-24 months**: win on causal-fusion quality and cross-vendor neutrality, build on a wearable-aggregation layer (so we are not hostage to one ring or one pair of glasses), and treat Meta/Apple platform moves as the primary competitive watch items rather than the smaller AI-coach startups.
