# Biometric Data Model

*Status: research note — as of June 2026.*

This note defines which biometric signals matter for the dual-stream assistant and how to model them so the LLM can answer "why do I feel jittery / tired / wired?" Two findings dominate the design: **personal rolling baselines beat population norms for almost every metric** (two healthy adults can differ by 40–50 ms in resting HRV and both be fine), and **consumer wearables deliver mostly overnight summaries and 5-minute-to-batch intraday data, not live raw signals.** The honest gap: the vision implies real-time fusion; the reality is mostly daily, baseline-relative deltas.

For the upstream plumbing this note sits on, see [wearable device APIs](./20-wearable-device-apis.md) and [aggregator platforms](./21-aggregator-platforms.md).

## How to think about every metric

Three rules apply to all signals below and should be baked into the data model:

1. **Store a per-user rolling baseline, not a population threshold.** There is no universal "good HRV." Individual variability is biological information, not noise — population reference ranges are weak for healthy people ([MDPI/IJERPH on personalized HRV monitoring](https://www.mdpi.com/1660-4601/20/24/7146), [personalized baselines in wearable sleep data](https://www.fortunejournals.com/articles/personalized-baselines-in-vital-signs-insights-from-wearablederived-sleep-data-in-healthy-adults.html)). The useful signal is the **deviation from the user's own 14–28-day mean** (e.g., "HRV down 8 ms / ~15% vs your 28-day average"). Vendor scores already do this internally — Oura's HRV Balance compares today to a **28-day rolling average** ([Oura readiness contributors](https://support.ouraring.com/hc/en-us/articles/360057791533-Readiness-Contributors)).
2. **Normalize units, but never normalize away the source.** RMSSD in ms is comparable across devices in principle, but each vendor's pipeline (measurement window, motion filtering, weighting) differs, so a Whoop HRV and an Oura HRV are not interchangeable values for the *same* person on the *same* night. Model `metric + value + unit + source_device + measurement_window` and compare each device only to its own baseline.
3. **Treat composite scores (Recovery / Readiness) as opaque, vendor-specific, daily.** They are useful as a headline but are black-box weighted blends; the assistant should be able to fall back to the underlying inputs (HRV, RHR, sleep, temp) when explaining *why*.

## Metric reference table

| Metric | Source devices | Granularity | Freshness (latency) | Relevance to "why do I feel X" |
|---|---|---|---|---|
| **HRV (RMSSD, ms)** | Whoop, Oura, Garmin, Apple Watch, Fitbit | Whoop: **one weighted overnight value**; Oura: **5-min intervals across sleep**; Apple: spot readings | Overnight, available after morning sync (minutes–hours after wake) | **Workhorse.** Low vs baseline → stress, under-recovery, illness, alcohol, late caffeine |
| **Resting HR (bpm)** | All of the above | Nightly value (lowest sustained nocturnal HR) | After morning sync | **Workhorse.** Elevated vs baseline → strain, illness, dehydration, stimulants |
| **Recovery / Readiness (0–100)** | Whoop (Recovery), Oura (Readiness), Garmin (Body Battery–like) | **Daily, one value** | Computed overnight, static all day unless sleep is edited | Headline "how primed am I" — explains a general off day, not a moment |
| **Strain / Load** | Whoop (Strain 0–21), Garmin (Training Load), Polar (Cardio Load) | **Intraday, continuous/cumulative** | Updates through the day on sync | Explains "why am I wiped" *tonight* from today's exertion |
| **Sleep stages + duration** | Oura, Whoop, Fitbit, Apple, Garmin | Per-night hypnogram + totals | After wake sync | Short/fragmented/low-deep sleep → fatigue, low next-day HRV |
| **SpO2 (%)** | Oura, Whoop, Apple, Fitbit, Garmin | Nightly average/min (some spot) | Overnight | Weak day-to-day signal; useful for illness/altitude, not jitter |
| **Skin temperature (Δ°C)** | Oura, Whoop, Apple Watch | Nightly **deviation from baseline** | Overnight | Early illness, menstrual phase, alcohol — explains feeling "off" |
| **Respiratory rate (brpm)** | Whoop, Oura, Garmin, Apple, Fitbit | Nightly value | Overnight | Elevated vs baseline → illness, stress, alcohol |
| **Steps / activity** | All; phone fallback | Intraday, near-continuous | Minutes–~60 min on sync | Context for energy/strain, sedentary vs active day |
| **Glucose (mg/dL)** | OTC CGM (Dexcom Stelo, Abbott Lingo) — *separate device* | **~1–5 min, continuous** | ~9–15 min interstitial lag, otherwise live-ish | **Best real-time food↔feeling link**: post-meal spike→crash explains energy/jitter |

## Metric-by-metric notes

### HRV and resting heart rate — the workhorses ✅
Reduced resting HRV is robustly associated with anxiety and worry and is a transdiagnostic marker of poor stress tolerance ([worry & HRV, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC4891851/), [PTSD & HRV meta-analysis](https://pmc.ncbi.nlm.nih.gov/articles/PMC6992856/)). In a 14-day observational study, higher daily RMSSD tracked with self-reported rest, low stress, and good sleep even after adjusting for RHR, respiratory rate, alcohol, and activity ([daily HRV & wellness, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12300306/)). So **low HRV + elevated RHR vs the user's baseline** is the single most reliable physiological correlate of "feeling stressed / under-recovered."

Critical modeling caveat: **Whoop does not give you continuous overnight HRV.** It computes a single value weighted toward the last slow-wave-sleep phase of the night — one number per day, optimized for night-to-night comparability ([Whoop HRV guide](https://www.whoop.com/us/en/thelocker/heart-rate-variability-hrv/)). **Oura exposes 5-minute interval HRV across the sleep period** via its API (finer; see [device APIs](./20-wearable-device-apis.md)). Either way, **daytime HRV is generally not available** — you cannot watch HRV drop live when the user drinks their fifth coffee; you see it the next morning.

### Recovery (Whoop) / Readiness (Oura) — daily composites 🟡
Both are proprietary 0–100 weighted blends computed overnight and **static for the day**. Whoop Recovery is built primarily from HRV (which "carries most of the predictive value"), plus RHR, sleep performance, respiratory rate, skin temp, and SpO2 ([Whoop Recovery 101](https://www.whoop.com/us/en/thelocker/how-does-whoop-recovery-work-101/)). Oura Readiness blends previous-night sleep, HRV Balance (vs 28-day avg), RHR trend, body-temperature deviation, and prior-day activity ([Oura readiness contributors](https://support.ouraring.com/hc/en-us/articles/360057791533-Readiness-Contributors), [Oura readiness blog](https://ouraring.com/blog/readiness-score/)). For the assistant, treat these as the daily headline but **always be able to decompose them** — "your Recovery is 41% mainly because HRV is down and you slept 5h."

### Strain / load — the one genuinely intraday score ✅
Whoop Strain (0–21, Borg-scale based) is scored **continuously through the day** and updates on sync ([Whoop 101](https://developer.whoop.com/docs/whoop-101/)). This is the metric that can explain "why am I exhausted tonight" causally from today's exertion, and it pairs naturally with the glasses' activity context.

### Sleep stages & duration — good but not clinical 🟡
Consumer staging runs ~75–85% night-level accuracy vs polysomnography. A 2024 Brigham & Women's study (n=35, *Sensors*) found Oura the most accurate of three rings/watches: **79% four-stage agreement, Cohen's κ 0.65** (Apple Watch 0.60, Fitbit Sense 0.55); deep-sleep sensitivity 79.5% / 61.7% / 50.5% respectively ([Oura validation study](https://ouraring.com/blog/2024-sensors-oura-ring-validation-study/)). A broader six-device wrist study found κ ranging 0.21–0.53 ([Oxford SLEEP Advances](https://academic.oup.com/sleepadvances/article/6/2/zpaf021/8090472)), and a JMIR systematic review confirms total-sleep-time is reliable but stage-level scoring is weaker ([JMIR mHealth review](https://mhealth.jmir.org/2024/1/e52192)). **Model duration and "vs baseline" sleep debt as high-confidence; treat individual stage minutes as approximate.**

### SpO2, skin temperature, respiratory rate — slow context, not jitter signals 🟡
All three are **nightly** values and poor at explaining acute daytime feelings. SpO2 is the weakest: wearable pulse oximetry overestimates at low saturation and degrades with darker skin pigmentation (RMS error ~4–4.7% across pigment groups), so it is not clinical-grade ([skin pigmentation & SpO2 meta-analysis](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11502980/)). **Skin temperature is the most useful of the three** — reported as deviation from the user's baseline, it is an early illness / menstrual-phase / alcohol signal and is heavily weighted inside Oura Readiness. Elevated respiratory rate vs baseline similarly flags illness, stress, or alcohol. Validation note: Oura's nocturnal HRV/RHR are highly accurate (CCC ≈ 0.97–0.99), Whoop moderate (CCC ≈ 0.94) ([nocturnal RHR/HRV validation, PMC](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12367097/)).

### Steps / activity — context glue ✅
Near-continuous, low-latency, available on every device and as a **phone fallback** when the user owns no wearable (see Sahha-style phone signal in [aggregators](./21-aggregator-platforms.md)). Not a feeling-signal on its own, but essential context.

### Glucose — the best real-time food↔feeling bridge, if present ✅/🟡
This is the one stream that is **continuous (~1–5 min) and near-live** and maps directly onto the glasses' food capture. OTC CGMs are now real: **Dexcom Stelo (FDA-cleared March 2024)** and **Abbott Lingo (cleared June 2024)** sell without a prescription for non-insulin users ([MedTech Dive on OTC CGM](https://www.medtechdive.com/news/abbott-dexcom-over-the-counter-cgm-launch/719928/), [Stelo](https://www.stelo.com/en-us)). A post-meal spike→insulin→crash cycle is a well-documented cause of fatigue, jitter, and cravings ([CGM meal curves, Snaq](https://www.snaq.ai/blog/5-common-cgm-curves-after-meals)). Caveat: interstitial glucose lags blood by **~9–15 min**, so even "real-time" is delayed during fast changes. Few users wear a CGM today, so treat it as a **high-value optional stream**, not a baseline assumption.

## Caffeine reality check (for the canonical demo)
The "5 coffees → jittery + HRV down 8 ms" story is directionally sound but should be stated honestly: acute HRV effects of caffeine are **dose- and timing-dependent and inconsistent** across studies — modest doses (100–200 mg) often show no significant resting-HRV change within 90 minutes in habitual users ([acute caffeine & HRV, PubMed](https://pubmed.ncbi.nlm.nih.gov/16640511/), [coffee & HRV ELSA-Brasil cohort](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5537855/)). And because daytime HRV is not captured by Whoop/Oura, the *measured* HRV drop the assistant cites usually comes from **the following night**, not the moment of jitter. The most defensible real-time physiological corroboration of "jittery after coffee" is actually **glucose and HR**, not HRV.

## Cadence the app can realistically reason over

| Reasoning mode | What's available | When |
|---|---|---|
| **Daily / morning** (primary) | Recovery/Readiness, HRV, RHR, sleep, temp, respiratory rate, SpO2 — all vs baseline | After overnight sync; the strongest, most reliable layer |
| **Intraday (coarse)** | Strain/load, steps, HR summaries | Updates on sync, typically ~15–60 min stale |
| **Near-real-time** | Glucose (if CGM), phone steps, glasses food/activity context | Glucose ~9–15 min lag; glasses live |
| **Live raw HR** 🔴 | Not via cloud APIs (Whoop/Polar BLE broadcast is device-local only) | Out of scope for backend fusion |

## Bottom line

Model biometrics as **per-user, baseline-relative deltas** keyed on `metric + value + unit + source + window`, not absolute population thresholds. Lead the reasoning layer with the **daily, overnight tier** — HRV, RHR, and the vendor Recovery/Readiness composite (always decomposable to inputs) — because that is where the science is strongest and the data most complete. Use **strain and steps** for coarse intraday context, and treat **glucose (CGM)** as the one near-real-time stream that genuinely fuses with the glasses' food capture, when present. Be explicit in the product copy: the assistant explains *patterns and baseline deviations*, and most "live" biometric corroboration is **last-night data plus today's coarse activity**, not a real-time HRV feed — that feed does not exist through any consumer cloud API in 2026.
