# Regulatory Compliance (US-first)

*Status: research note — as of June 2026.*

The product can almost certainly ship in the US as an unregulated **general wellness** app **if and only if** its language never crosses into diagnosis, treatment, or disease prevention — the line is drawn by *intended use and claims*, not by the data it touches. HIPAA almost certainly does **not** apply (we are direct-to-consumer, not a covered entity or business associate), but the **FTC Health Breach Notification Rule**, **FTC Act §5**, and a thickening layer of **state health-privacy laws** absolutely do. The two biggest landmines are (1) any feature that estimates a clinical parameter (the WHOOP blood-pressure saga) and (2) the EU AI Act's biometric/emotion-inference prohibitions, which make "glasses that read the room" a genuine EU-market risk.

---

## 1. The FDA line: General Wellness vs. Software-as-a-Medical-Device

Whether the FDA regulates this product turns on **intended use** — what the app *claims to do* — not on the sophistication of the AI or the sensitivity of the data. Two statutory anchors define the safe zone:

- **21st Century Cures Act (2016)** amended FD&C Act §520(o) to carve software *"intended for maintaining or encouraging a healthy lifestyle and unrelated to the diagnosis, cure, mitigation, prevention, or treatment of a disease or condition"* **out of the device definition entirely**. If a function fits here, it is not a device at all. ✅ Confirmed.
- **FDA General Wellness: Policy for Low Risk Devices** applies enforcement discretion to products that are (1) intended for *only* general-wellness use and (2) **low risk** (non-invasive, not implanted, no laser/radiation hazard). General-wellness claims come in two flavors: claims with **no reference to disease** (e.g., weight management, sleep, relaxation, fitness), and claims that a healthy lifestyle *may reduce the risk of* a chronic disease *where that link is well-understood* — but stated only as risk-reduction, never diagnosis ([FDA guidance overview](https://www.regdesk.co/blog/fda-guidance-summary-general-wellness-policy-for-low-risk-devices/)).

The product's north-star answer — *"your caffeine intake correlated with HRV drops; consider an earlier cutoff"* — is squarely general wellness: it correlates behavior with a wellness metric and gives a lifestyle nudge. It names no disease and makes no diagnostic claim. ✅ This framing is defensible.

### The January 2026 guidance updates — a real loosening

At CES on **January 6, 2026**, FDA Commissioner Makary announced **revised** General Wellness and Clinical Decision Support (CDS) guidances, explicitly to "adapt with the times" and encourage AI/wearable investment ([AHA News](https://www.aha.org/news/headline/2026-01-06-fda-issues-guidance-wellness-products-clinical-decision-support-software); [Covington analysis](https://www.cov.com/en/news-and-insights/insights/2026/01/fda-issues-revised-guidance-on-general-wellness-products)). Two changes matter for us:

- **General Wellness (revised):** ✅ FDA now says a non-invasive wearable can be a general-wellness product based on **how it is advertised and promoted**, *not* on whether its output is "inherently associated" with a disease. Sensor outputs once viewed as automatically medical — blood pressure, glucose estimation, HRV, SpO₂ — can stay wellness-classified **if** claims avoid disease references, clinical thresholds, "medical-grade"/clinical-accuracy claims, treatment guidance, and any claim of equivalence to a cleared device ([Covington](https://www.cov.com/en/news-and-insights/insights/2026/01/fda-issues-revised-guidance-on-general-wellness-products); [DLA Piper](https://www.dlapiper.com/en-us/insights/publications/2026/01/fda-updates-its-clinical-decision-support-and-general-wellness-guidances-key-points)). This is a notable swing back toward a **claims-based** test — and toward exactly the position WHOOP argued in 2025.
- **Clinical Decision Support (revised):** The Cures Act exempts software meeting all four CDS criteria — most importantly, that the clinician can **independently review the basis** for a recommendation and need not rely primarily on the software. The 2026 update relaxed the prior demand that CDS present *multiple* options, allowing a single recommendation via enforcement discretion ([DLA Piper](https://www.dlapiper.com/en-us/insights/publications/2026/01/fda-updates-its-clinical-decision-support-and-general-wellness-guidances-key-points)). **Note:** CDS is the carve-out for software that advises *healthcare providers*; a consumer-facing chatbot that tells a *patient* what to do does **not** get the CDS exemption and must rely on the general-wellness lane instead.

### The WHOOP blood-pressure episode — the cautionary tale

This is the single most instructive recent event for our product.

| Date | Event |
|---|---|
| May 2025 | WHOOP launches **Blood Pressure Insights (BPI)** — estimates systolic/diastolic ranges from HR, HRV, and blood-flow patterns during sleep. |
| **Jul 14, 2025** | FDA **warning letter**: BPI is an unapproved, **adulterated and misbranded** device marketed without 510(k) clearance ([MedTech Dive](https://www.medtechdive.com/news/whoop-fda-warning-letter-blood-pressure-wellness/753489/); [Duane Morris](https://www.duanemorris.com/alerts/fda_issues_warning_letter_classifying_wearable_blood_pressure_monitor_device_0725.html)). |
| Nov 18, 2025 | **Class action** *Rowe v. WHOOP* (N.D. Cal.) — uses the warning letter to allege unlawful "medical-grade" marketing under California UCL/FAL/CLRA ([ArentFox Schiff](https://www.afslaw.com/perspectives/longevity-lens/whoop-there-it-fda-warning-letter-now-anchors-class-action-against)). |
| Jan 6, 2026 | Revised General Wellness guidance **softens** the FDA's stance — BP output can be wellness *if* claims stay non-clinical. |
| May 21, 2026 | Dispute **still unresolved**; WHOOP and FDA "in discussions" ([STAT News](https://www.statnews.com/2026/05/21/whoop-has-not-resolved-fda-dispute-over-blood-pressure-feature/)). |

The FDA's 2025 logic: blood-pressure estimation is *"inherently associated with the diagnosis of hypo- and hypertension"* — a phrase the letter repeated five times — and **disclaimers did not save it** ([FDA Law Blog](https://www.thefdalawblog.com/2025/07/blood-pressure-rising-fda-warning-letter-takes-an-aggressive-approach-on-general-wellness-product/)). **Three lessons:**

1. **Estimating a recognized clinical vital (BP, glucose, blood oxygen as diagnosis, arrhythmia) is the bright red line.** Correlating our *own* behavioral observations against a *wellness* metric (HRV, recovery, strain) is not. Our app should **consume** Whoop/Oura/Fitbit metrics and reason over them — it should **not generate its own clinical-parameter estimates**.
2. **Disclaimers are not a shield.** "Not a medical device" boilerplate did not rescue WHOOP; the *function and presentation* control.
3. **Regulatory exposure breeds private litigation.** An FDA letter became the anchor for a consumer class action — the financial risk is downstream of, and larger than, the FDA action itself.

Even with the friendlier 2026 guidance, the prudent posture is to stay clearly inside general wellness rather than litigate the edge as WHOOP is doing.

---

## 2. Privacy: HIPAA usually doesn't apply — but plenty else does

### HIPAA — almost certainly N/A 🔴 (does not apply)

HIPAA binds **covered entities** (providers, plans, clearinghouses) and their **business associates**. A direct-to-consumer app that collects data *for its own purposes* — not on behalf of a provider — is **not** covered, even though it handles intimate health data. HHS and the FTC have repeatedly stressed this gap, and surveys show most consumers wrongly assume their app data is HIPAA-protected ([Dickinson Wright](https://www.dickinson-wright.com/news-alerts/app-users-beware); [HIPAA Journal](https://www.hipaajournal.com/americans-mistakenly-believe-health-app-hipaa/)). HIPAA only attaches if we later sell into health systems/payers or integrate as a provider's tool. **Implication:** do not market "HIPAA-compliant" as a trust signal — it would be misleading and is not the operative regime.

### FTC Health Breach Notification Rule (HBNR) — applies ✅

The HBNR, **expanded effective July 29, 2024**, explicitly reaches "developers of health apps and connected devices" that are not HIPAA-covered. It defines covered health data broadly — anything tracking **vital signs, fitness, diet, sleep, symptoms, mental health**, etc. — exactly our feature set. Critically, an **unauthorized disclosure** (e.g., piping health data to an ad/analytics SDK without clear consent) is itself a reportable "breach," and penalties run up to **$51,744 per violation** ([FTC blog](https://www.ftc.gov/business-guidance/blog/2024/04/updated-ftc-health-breach-notification-rule-puts-new-provisions-place-protect-users-health-apps); [FTC final rule](https://www.ftc.gov/news-events/news/press-releases/2024/04/ftc-finalizes-changes-health-breach-notification-rule)).

### FTC Act §5 — applies ✅

§5 (unfair/deceptive practices) is the FTC's main lever and has driven a wave of health-data enforcement: **GoodRx** ($1.5M, first-ever HBNR action), **BetterHelp** ($7.8M), plus **Flo, Premom, and Kochava** — all for sharing sensitive health data with ad platforms (Facebook, Google, Snap, Criteo) contrary to privacy promises or without express consent ([FTC: GoodRx](https://www.ftc.gov/news-events/news/press-releases/2023/02/ftc-enforcement-action-bar-goodrx-sharing-consumers-sensitive-health-info-advertising); [FTC: BetterHelp](https://www.ftc.gov/news-events/news/press-releases/2023/07/ftc-gives-final-approval-order-banning-betterhelp-sharing-sensitive-health-data-advertising)). For a passive-capture product fusing **glasses video + biometrics**, ad-tech SDKs and third-party data sharing are the most likely §5 trip-wire.

### State laws — applies ✅ (rising bar)

- **Washington My Health My Data Act (MHMDA)** — sweepingly broad "consumer health data" (anything *reasonably linkable to health*, including inferences), requires a separate CHD privacy policy and **affirmative consent** to collect/share, bans **geofencing** within 2,000 ft of healthcare facilities, and — uniquely — carries a **private right of action** ([Morgan Lewis](https://www.morganlewis.com/pubs/2023/07/the-broad-reach-of-washington-states-my-health-my-data-act); [RCW 19.373](https://app.leg.wa.gov/RCW/default.aspx?cite=19.373&full=true)). Nevada has a parallel law; Connecticut and others add health-data consent rules. These reach us even though we are not a Washington company if we serve Washington residents.

---

## 3. EU notes (flag as market-entry risk, not day-one blocker)

If/when we enter the EU, two regimes bite hard on a **camera that infers state in public**:

- **EU AI Act, Article 5 — prohibited practices.** ✅ **Emotion-recognition** AI is banned in **workplace and education** contexts (medical/safety exceptions aside); **biometric categorisation** to infer sensitive traits (race, beliefs, sexual orientation) is banned outright. These prohibitions took effect **February 2, 2025**, with the **GPAI/transparency layer and broader obligations phasing in August 2, 2026** ([Article 5 guide](https://fpf.org/blog/red-lines-under-the-eu-ai-act-understanding-the-prohibition-of-biometric-categorization-for-certain-sensitive-characteristics/); [EU AI Act text](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-5)). Fines reach **€35M or 7% of global turnover**. A glasses feature that "reads the mood of the room" or categorizes bystanders is the clear danger zone — our product must infer the *user's own* wellness state from *their* wearable, not infer others' emotions or attributes in public.
- **GDPR.** Health data is **Article 9 "special category"** — processing is prohibited absent **explicit consent** or another narrow basis. Passive glasses capture also implicates **bystanders** who never consented (camera in public), a recurring pain point for smart-glasses products in the EU.

---

## 4. Safe-framing DO / DON'T (product language)

| ✅ DO say | 🔴 DON'T say |
|---|---|
| "Your HRV dropped 8 ms after 5 coffees — consider an earlier caffeine cutoff." | "You have an arrhythmia / hypertension / a sleep disorder." |
| "This pattern *correlates with* lower recovery." | "This *causes* / *diagnoses* / *treats* [disease]." |
| "Wellness insights to support a healthy lifestyle." | "Medical-grade," "clinically accurate," "FDA-equivalent." |
| "Consider talking to a healthcare professional." (no disease named) | "You should take [drug] / stop [medication]." |
| "Estimated recovery, strain, sleep quality." | "Your blood pressure is 140/90." (clinical-parameter estimate) |
| Frame outputs as observations + general lifestyle nudges. | "This will cause injury / prevent disease." |

The governing principle from WHOOP: it is the **function and presentation**, not a disclaimer, that determines device status — so build the safe framing into the model's outputs, not just the footer.

---

## 5. Compliance checklist (US-first)

- [ ] **Intended-use review** every feature: keep all claims in the general-wellness lane; no diagnosis/treatment/clinical-threshold language. Re-screen any new "metric estimate" against the WHOOP precedent.
- [ ] **No self-generated clinical parameters** (BP, glucose-as-diagnosis, arrhythmia). Consume wearable metrics; reason over them as wellness signals only.
- [ ] **Constrain the LLM's outputs** with guardrails enforcing the DO/DON'T table; log and red-team for disease/diagnostic language.
- [ ] **Do not claim "HIPAA-compliant"**; it is inaccurate and misleading for a D2C app.
- [ ] **HBNR readiness**: breach-notification plan (consumers + FTC, ≤60 days), and treat any undisclosed third-party health-data sharing as a reportable breach.
- [ ] **§5 hygiene**: no health data to ad/analytics SDKs without **affirmative express consent**; privacy policy must match actual data flows (the GoodRx/BetterHelp failure mode).
- [ ] **State coverage**: separate **consumer-health-data privacy policy** + opt-in consent for WA/NV/CT; no geofencing near healthcare facilities; honor deletion/access requests.
- [ ] **Bystander capture**: recording-indicator and consent design for the glasses (privacy and, in EU, GDPR exposure).
- [ ] **EU gate**: before any EU launch, confirm **no emotion-inference of third parties** and **no biometric categorisation**; map GDPR Article 9 explicit-consent basis. Treat as a separate go/no-go, not a US blocker.

---

## Bottom line

✅ **The product is shippable in the US as a general-wellness app** — and the January 2026 FDA guidance updates make that lane *wider* than it was a year ago, provided language stays non-diagnostic. The discipline that matters is **claims discipline**: correlate-and-nudge, never diagnose-or-treat, and never generate clinical-parameter estimates of our own (the WHOOP red line). HIPAA is a non-issue; **the FTC HBNR, FTC Act §5, and state laws like Washington's MHMDA are the real day-one obligations**, with ad-tech data sharing the most likely enforcement trigger. The **EU is a deferrable but real risk** — the AI Act's emotion/biometric-categorisation bans make any "read the room" glasses feature a market-entry hazard, so design the product to infer the *user's* wellness from *their* wearable, never to profile bystanders. See also the [competitive landscape](40-competitive-landscape.md) (Apple's Mulberry retreat was driven partly by these same FDA-reliability concerns) and the [capture strategy](../01-hardware/12-capture-strategy.md) for bystander-consent design.
