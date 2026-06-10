---
vault_tag: wellness-samd-boundary-5c8142
created: 2026-06-10
query: What is the regulatory boundary between a wellness product and SaMD for passive behavioral-context capture linked to EHR data?
tier: light
---

# The Wellness/SaMD Boundary for Passive Behavioral-Context Capture Linked to EHR Data

**Evidence base**: the FDA WHOOP warning letter (July 14, 2025 — full text fetched to vault), FDA's General Wellness guidance page, 21st Century Cures Act §3060 software exclusions (FD&C Act §520(o)), legal analyses of the WHOOP action (Wilson Sonsini, Arnold & Porter — fetched to vault), and EU MDR Rule 11 / AI Act analyses.

## Bottom line

The boundary is **not** drawn by what your sensors measure, what data you store, or whether you touch the EHR. It is drawn by **intended use as objectively manifested** — your marketing language, your UI design, and how users demonstrably use the product. Capturing behavioral context, correlating it with physiology, and reading/writing EHR data can all be done as a non-device wellness product. The product becomes SaMD the moment any feature **measures or estimates a parameter "inherently associated" with a disease, names a diagnosable condition, or feeds clinical decision-making about an identified patient**. The WHOOP letter shows FDA is enforcing this line against wearables aggressively and that disclaimers will not save a feature whose design says otherwise. The strategic implication: build the wellness core with disciplined claim hygiene, and treat each clinical capability (therapy prep, PHQ-9-class assessment, relapse prediction) as a deliberately gated module on a regulatory pathway — not as feature creep.

---

## 1. The US statutory structure (three nested tests)

**Test 1 — Is it a device at all?** FD&C Act §201(h): intended for use in the *diagnosis, cure, mitigation, treatment, or prevention of disease*, or to affect the structure/function of the body. Intended use is judged objectively under 21 CFR 801.4: "expressions, the design or composition of the article, or the circumstances surrounding its distribution" — i.e., your website copy, your color-coded gauges, and your users' observed behavior all count as evidence.

**Test 2 — Does a Cures Act software exclusion apply?** §520(o)(1) (added by Cures Act §3060, 2016) removes from the device definition, among others:
- **(B) healthy-lifestyle software**: intended for "maintaining or encouraging a healthy lifestyle **and** unrelated to the diagnosis, cure, mitigation, prevention, or treatment of a disease or condition" — the main shelter for wellness wearables;
- **(C)/(D) administrative & records software**: transferring, storing, converting formats, and *displaying* clinical data including personal health records — **this is why EHR/FHIR linkage does not itself create a device** (see §4);
- **(E) clinical decision support** — but only if the clinician can independently review the basis of recommendations *and* the software does not analyze medical images or **physiological signals** (analyzing HRV/EDA for clinical purposes forfeits the CDS exclusion).

**Test 3 — If disease-adjacent, is it within the General Wellness enforcement-discretion policy?** FDA's *General Wellness: Policy for Low Risk Devices* guidance tolerates two claim categories: **(1)** general-state-of-health claims with *no* disease reference (stress management, relaxation, sleep quality, self-esteem, mental acuity); **(2)** disease-*related* claims only where the association is well-established in peer-reviewed literature AND framed as "may help reduce the risk of"/"may help living well with" — and in both cases the product must be **low risk** (not invasive, not implanted, no hazardous technology). FDA also asks whether CDRH "actively regulates products of the same type."

## 2. What the WHOOP warning letter establishes (the live precedent)

FDA's July 14, 2025 letter on WHOOP's Blood Pressure Insights is the controlling enforcement precedent for wearables, and its doctrine generalizes:

1. **"Inherently associated" parameters poison wellness framing.** Blood pressure estimation "is inherently associated with the diagnosis of hypo- and hypertension" — so the feature is a device *even with no diagnostic claim in the labeling*. WHOOP's defense ("wellness feature, like HRV tracking") was rejected.
2. **Design is evidence of intent.** FDA cited the gauge with green/yellow/orange color-coding toward a "target blood pressure range" as proof of diagnostic intent. UI affordances are regulatory statements.
3. **Disclaimers don't outweigh design**, and **observed user behavior counts**: "the inefficacy of such disclaimers is demonstrated by evidence of individuals using BPI to monitor their hypertension."
4. **Marketing language is discoverable intent**: "medical-grade health & performance insights" and "**higher** blood pressure may be an indicator of poor sleep" were both quoted against WHOOP. A single causal sentence linking a measured parameter to a condition can reclassify a feature.
5. **Daily estimates ≠ different from real-time readings**; aggregation doesn't change intended use.
6. **The low-risk gate has teeth**: even if BPI had qualified as a category-2 wellness claim, FDA held BP estimation is "not a low-risk function" (false reassurance → delayed hypertension treatment), and noted CDRH actively regulates BP devices (21 CFR 870.1130). Aftermath worth knowing: the letter now anchors a consumer class action against WHOOP — misclassification creates private-litigation exposure, not just FDA exposure.

## 3. Applying the boundary to passive behavioral-context capture

Feature-by-feature mapping for our product (Solutions A–E in `passive-sensing-proposed-solutions.md`):

**Safely wellness (non-device) — with claim hygiene:**
- Capturing context clips/events on physiological triggers; the trigger threshold is framed as "notable moments," **not** detection of any condition
- "Why" correlation cards ("your stress score was elevated during X") — *stress management* is an FDA-named category-1 wellness claim, and "stress" is not a diagnosable disease
- Automatic context journaling, memory support, pattern digests, sleep-context insights ("mental acuity," "relaxation" framings)
- User-initiated sharing of their own records with their clinician (the user is exercising their right to their data; see §4)

**Boundary-crossing (device territory) — each requires a regulatory decision before shipping:**
- Any output that **names a condition**: depression/anxiety/ADHD scores, "relapse risk," "burnout detection" — the mental-health analogs of "higher blood pressure"
- **Inherently-associated parameters**: administering/scoring PHQ-9, GAD-7, EPDS (FDA-cleared products of this type exist — the "actively regulates same type" factor); pupillometry-based ADHD/PTSD markers (Carolina Instruments is pursuing these *as* medical claims)
- **JITAIs framed as treatment**: "intervention to reduce anxiety symptoms" is a mitigation claim; the identical breathing exercise framed as "a moment to reset" is wellness
- **Clinician-facing analysis of physiological signals about an identified patient**: the therapy-prep sheet that *interprets* HRV/affect for a treating clinician likely forfeits the CDS exclusion (§520(o)(1)(E) bars signal analysis) — whereas a chronological export of user-approved moments *without algorithmic clinical interpretation* stays within records/display territory
- Design tells that mimic WHOOP's gauge: color-coded "risk zones" against clinical thresholds, condition-named tags, "medical-grade" anywhere in marketing

## 4. Does EHR/FHIR linkage change device status? (No — with one trap)

- **Reading EHR data** via patient-mediated SMART on FHIR and **displaying** it is squarely within §520(o)(1)(C)/(D) (transfer/storage/display of records, including PHRs). Apple Health Records — which imports FHIR clinical records onto consumer phones at scale — operates as a non-device. Fasten Health likewise.
- **Writing** behavioral-context Observations into a PHR/EHR is still records-transfer, *provided the written data isn't itself a device output* (a raw context event is fine; a "depression-risk score" written to the chart is a device output regardless of where it's stored).
- **The trap**: *algorithmically combining* EHR data with sensor data to flag, predict, or stratify a condition ("your record shows an SSRI prescription; your patterns suggest worsening") is analysis for diagnosis/treatment — device function, and not eligible for the CDS exclusion because it analyzes physiological signals. EHR linkage doesn't create the problem; the *inference layer on top of it* does.
- HIPAA is orthogonal: it governs data handling (and applies once you service covered entities, e.g., therapist portals), not device status.

## 5. The EU is stricter on both axes

- **MDR Rule 11** (Annex VIII): software intended for diagnosis/monitoring/prediction/prognosis/treatment is **minimum Class IIa** (notified-body CE marking) — including "monitoring of physiological processes." There is no US-style enforcement-discretion wellness buffer: the qualification question (MDCG 2019-11) turns on intended purpose, and once qualified, Class I is rarely available for anything that informs clinical decisions. The same condition-naming features that are "device territory" in the US are *notified-body* territory in the EU.
- **AI Act**: emotion-recognition AI is **prohibited in workplaces and education** (Art. 5, in force Feb 2025) and **high-risk** (Annex III) in most other deployments — *except* systems placed on the market for **medical or safety** purposes. Two consequences: (a) the consumer wellness product in the EU should infer affect *for the user's own self-knowledge* and avoid any workplace-deployment framing; (b) paradoxically, the **medical pathway is the AI Act shelter** — a CE-marked medical device doing affect inference is on firmer AI Act ground than a wellness gadget doing the same thing.

## 6. The actionable boundary discipline

1. **Claim-language firewall (enforced in copy review, like a brand book):** allowed — stress, recovery, balance, "notable moments," "understand your patterns," self-knowledge; forbidden without a regulatory decision — detect/diagnose/treat/risk-of + any DSM/ICD condition name, "medical-grade," causal sentences linking a measured parameter to a condition.
2. **Design firewall**: no clinical-threshold color zones, no condition-named tags in defaults, no screening-instrument scoring in the consumer app.
3. **Architecture for severability**: keep clinical capabilities (therapist interpretation layer, validated assessments, JITAI-for-diagnosed-conditions) in a separable module with its own gating, so the wellness core never inherits device status — and the clinical module can pursue 510(k)/De Novo deliberately (precedent: Apple ships wellness features broadly and sought De Novo specifically for AFib notification — the split-portfolio model).
4. **Monitor your users' public behavior**: FDA used WHOOP users' own hypertension-monitoring posts as evidence. If your community starts publicly using the product to manage a condition, that's a signal to either correct the framing or accept and pursue the pathway.
5. **EU sequencing**: launch wellness-only in the US first; treat any EU launch of affect-touching features as requiring MDR qualification analysis + AI Act conformity review up front.
6. **Treat the clinical pathway as strategy, not burden**: per the foundation doc's "go clinical before Meta goes consumer-health" thesis, the De Novo/510(k) route for one well-chosen claim (e.g., EMA-instrument-for-clinical-research, or therapy-augmentation with a defined indication) is the moat — the WHOOP letter shows FDA will police the wellness lane, which *raises* the value of being the player that crossed properly.

## Sources

- [FDA Warning Letter — WHOOP, Inc., July 14 2025](https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/warning-letters/whoop-inc-709755-07142025) (full text in vault, tag `wellness-samd-boundary-5c8142`)
- [FDA — General Wellness: Policy for Low Risk Devices](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/general-wellness-policy-low-risk-devices) (guidance PDF: fda.gov/media/90652/download)
- FD&C Act §520(o) software exclusions (Cures Act §3060), 21 CFR 801.4 (intended use)
- [Wilson Sonsini — The FDA and WHOOP Debate](https://www.wsgr.com/en/insights/the-fda-and-whoop-debate-challenges-the-line-between-wellness-products-and-medical-devices.html) (vault) · [Arnold & Porter advisory](https://www.arnoldporter.com/en/perspectives/advisories/2025/09/fda-warning-letter-to-fitness-wearable-sponsor) (vault) · [Mintz viewpoint](https://www.mintz.com/insights-center/viewpoints/2791/2025-07-21-fda-warning-letter-reminds-industry-wellness-claims-only) · [MedTech Dive lessons](https://www.medtechdive.com/news/whoop-warning-letter-lessons-learned/807352/) · [ArentFox Schiff on the follow-on class action](https://www.afslaw.com/perspectives/alerts/whoop-there-it-fda-warning-letter-now-anchors-class-action-against-whoop)
- EU: [Johner Institute — MDR Rule 11](https://blog.johner-institute.com/regulatory-affairs/mdr-rule-11/) · [NAMSA — Classifying MDSW (MDCG 2019-11)](https://namsa.com/resources/blog/eu-mdr-and-ivdr-classifying-medical-device-software-mdsw/) · [Sidley — SaMD EC guidance](https://www.sidley.com/en/insights/publications/2019/12/software-as-medical-device-new-european-commission-guidance) · EU AI Act Art. 5 / Annex III (emotion recognition; medical/safety exemption — see also foundation doc §9)
