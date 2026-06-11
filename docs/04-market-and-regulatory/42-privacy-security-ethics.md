# Privacy, Security & Ethics

*Status: research note — as of June 2026.*

An always-on(-ish) camera fused with continuous health data is the single highest-liability surface in this product. The honest position: most of the privacy risk is not technical but social and legal — we capture **bystanders who never consented**, and we hold **non-HIPAA health data** that an expanding patchwork of state laws (and the FTC) now treats as sensitive. This note documents the real constraints in 2026 and the engineering + product mitigations that materially reduce them, ending with a privacy-by-design checklist.

## Why this surface is uniquely hard

Two regulated data streams collide. The **camera** captures third parties — coworkers, kids, strangers at the ATM — who have legal rights and zero relationship with us. The **biometric stream** (HRV, sleep, recovery from Whoop/Oura/Fitbit) is health data that, outside a clinical context, is *not* covered by HIPAA but *is* covered by the FTC Health Breach Notification Rule and a growing set of state health-data laws. We inherit the worst of both: a recording device's bystander exposure and a health app's data-governance burden. The [EFF's March 2026 "Think Twice Before Buying or Using Meta's Ray-Bans"](https://www.eff.org/deeplinks/2026/03/think-twice-buying-or-using-metas-ray-bans) is the canonical statement of how badly this can go — and a roadmap of mistakes to avoid.

## Bystander consent & recording law

**Two-party (all-party) consent states.** ✅ Confirmed: 13 states require *every* participant in a private conversation to consent to recording — California, Connecticut, Delaware, Florida, Illinois, Maryland, Massachusetts, Michigan, Montana, Nevada (by case law), New Hampshire, Oregon, Pennsylvania, and Washington ([Recording Law, 2026](https://www.recordinglaw.com/party-two-party-consent-states/)). These laws apply where there is a reasonable expectation of privacy and cover **audio** primarily, but several extend to **video**. Passive glasses "collapse the gap between seeing and capturing" ([Built In](https://builtin.com/articles/are-smart-glasses-legal)), so a user walking into a private home or office while our app buffers audio can commit a crime without any deliberate act.

**Biometric capture of bystanders.** 🔴 In Illinois, scanning a non-consenting person's facial geometry — even incidentally, to recognize *our* user's food — implicates [BIPA (740 ILCS 14)](https://www.recordinglaw.com/us-laws/data-privacy-laws/illinois-data-privacy-laws/biometric-privacy/), which requires *written* consent before collecting face scans and carries a private right of action ($1,000–$5,000 per violation; a 2024 amendment, held retroactive by the Seventh Circuit on April 1 2026, limits repeated scans to a single violation but does not remove liability). **Design rule: never run face *recognition* on bystanders. Face *detection* for blurring is fine; face *templating* is not.**

**EU.** 🔴 The [EU AI Act](https://artificialintelligenceact.eu/article/5/) (prohibitions effective Feb 2025, fully enforceable Aug 2 2026) bans biometric *categorization* to infer race, religion, sexual orientation, etc., and real-time remote biometric identification in public. GDPR additionally treats any identifiable bystander's image as personal data requiring a lawful basis — practically unobtainable for strangers. **For the EU, ship with face recognition disabled and on-device blurring mandatory.**

**Recording minors.** 🟡 Capturing children carries elevated risk: most states require parental consent to record a minor in private settings, and [COPPA treats photos, videos, and voice of under-13s as personal information](https://www.fenwick.com/insights/publications/ftcs-new-coppa-guidance-on-recording-childrens-voices-five-tips-for-app-developers-and-toymakers-to-comply) requiring verifiable parental consent before any retention or processing. We cannot reliably get this for incidental capture — the mitigation is **not to retain** it.

**The LED problem.** The capture indicator is the entire social contract of camera glasses — and it is trivially defeated. ✅ Confirmed: a [$60 mod permanently disables the Meta Ray-Ban LED](https://www.megamobilecontent.com/news/2026/06/04/ray-ban-meta-led-mod-covert-recording-privacy/) by rewiring the circuit (bypassing Meta's tape-detection), and the [EFF documents](https://www.eff.org/deeplinks/2026/03/think-twice-buying-or-using-metas-ray-bans) human reviewers annotating sensitive footage. 🟡 [Pennsylvania HB 2603](https://gizmodo.com/smart-glasses-would-legally-require-a-recording-light-under-proposed-law-2000768694) (Rep. Ciresi, 2026) would mandate a non-disableable indicator and make covering it illegal — the first such US law if passed. We do not control the hardware LED, so our mitigation must be in software: **capture should be deliberate and visibly indicated in-app, not continuous.**

## Data minimization & on-device processing (the core mitigation)

The strongest privacy lever is to **never let raw video leave the device.** 🔴 Streaming continuous raw video to the cloud is off the table — it is the exact pattern that drew the EFF warning and the human-review scandal. Instead:

- **On-device keyframe filtering.** A small on-device model selects a few relevant frames (a plate of food, a coffee cup) and discards the rest of the stream. Most captured pixels never persist.
- **On-device face blurring before any upload.** Run face *detection* (not recognition) on-device and irreversibly blur bystanders prior to any cloud call. [Edge-AI redaction](https://www.technexion.com/resources/privacy-challenges-of-smart-cameras-edge-ai-as-a-solution/) "masks identities at capture," satisfying GDPR data-minimization and purpose-limitation by default.
- **Extract, then drop.** Where possible, run food/drink recognition on-device and upload only the *structured result* ("oat-milk latte, ~12oz"), not the image. The pixels are a liability; the label is the asset.

This also reduces FTC exposure: data you never collect cannot be breached.

## Encryption, token security & retention

| Layer | Requirement | Status |
|---|---|---|
| In transit | TLS 1.3 for all API and sync traffic | ✅ Standard |
| At rest (device) | OS keystore (iOS Keychain / Android Keystore), AES-256 | ✅ Standard |
| At rest (cloud) | Per-user encryption; consider envelope encryption with per-user keys | ✅ Achievable |
| OAuth tokens | Encrypted in Keychain/Keystore, **never** in SharedPreferences/UserDefaults | ✅ Required |
| Refresh tokens | Rotation (single-use), PKCE on all flows, short-lived access tokens (5–15 min for health APIs) | ✅ Per [RFC 9700](https://developers.google.com/identity/protocols/oauth2/resources/best-practices) |
| Raw video | E2E or simply **never uploaded** | 🔴 Don't upload raw |

Wearable APIs (Whoop, Oura, Fitbit) are accessed via OAuth 2.0 — see [wearable device APIs](../02-wearables-health-data/20-wearable-device-apis.md). Following [IETF RFC 9700](https://www.obsidiansecurity.com/blog/refresh-token-security-best-practices) (Jan 2025): mandatory PKCE, refresh-token rotation with reuse detection, and optionally DPoP sender-constrained tokens. Compromise of these tokens exposes a user's entire physiology history, so they warrant the same protection as financial credentials.

## Health-data governance & legal exposure

✅ Confirmed: most of what we hold is **not HIPAA-covered** (we are not a provider/insurer), but is squarely in scope of:

- **FTC Health Breach Notification Rule** (amended July 2024): apps and connected devices drawing health data from multiple sources must notify users + FTC within 60 days of a breach; penalties up to **$53,088/violation/day** (inflation-adjusted) ([FTC guidance](https://www.ftc.gov/business-guidance/blog/2024/04/updated-ftc-health-breach-notification-rule-puts-new-provisions-place-protect-users-health-apps)).
- **Washington My Health My Data Act** (MHMDA): broad "consumer health data" definition, ban on geofencing near health facilities, opt-in consent for collection *and* a separate authorization to share/sell, plus a **private right of action** ([IAPP overview](https://iapp.org/resources/article/washington-my-health-my-data-act-overview)).
- **California CCPA/CPRA**: health and biometric data are "sensitive personal information"; new regulations effective Jan 1 2026 add mandatory **risk assessments** for high-risk processing ([CPPA](https://oag.ca.gov/privacy/ccpa)).

The single best risk-reducer across all three is **not selling or sharing data with data brokers or ad networks** — this is also what FTC enforcement (GoodRx, BetterHelp) has consistently targeted, and it builds the trust this product depends on.

## Deletion & consent UX

- **Granular, durable deletion.** Unlike Meta — where [voice recordings are stored up to a year with no opt-out, deletable only one-by-one](https://www.tomsguide.com/ai/meta-sued-over-smart-glasses-privacy-claims-6-changes-you-should-make-right-now) — offer one-tap "delete this moment," "delete today," and "delete everything," propagated to all backends within a stated SLA.
- **User-owned retention windows.** Let users pick a default retention (e.g., 7/30/90 days) after which media auto-deletes; derived structured logs may persist longer if the user opts in.
- **Layered consent.** Separate consent for (1) on-device capture, (2) cloud processing (off by default), (3) wearable connection, (4) any future AI-training use. No dark patterns; AI-training opt-in only.

## Privacy-by-design checklist

- [ ] Raw video **never** leaves the device; only keyframes/structured labels sync (default).
- [ ] On-device face **blurring** before any upload; on-device face **recognition** of bystanders is **never** performed.
- [ ] Cloud processing is **off by default** and clearly indicated when on.
- [ ] Clear in-app capture indication; respect deliberate (not continuous) capture.
- [ ] OAuth tokens in Keychain/Keystore; PKCE + refresh-token rotation; short-lived access tokens.
- [ ] TLS 1.3 in transit; AES-256 + per-user keys at rest.
- [ ] User-set retention windows + one-tap deletion propagated to all backends.
- [ ] No sale/share of data to brokers or ad networks; AI-training opt-in only.
- [ ] EU mode: face recognition disabled, blurring mandatory, no biometric categorization.
- [ ] Documented CCPA risk assessment; FTC breach-notification runbook (60-day clock).
- [ ] Auto-discard suspected minors / private-space capture rather than retain.

## Bottom line

The product is buildable in 2026, but only with an **on-device-first architecture** as the non-negotiable foundation: keyframe extraction and face blurring before anything touches the cloud, raw video that never leaves the phone, user-owned retention, and a hard line against face recognition of bystanders and any data-broker sharing. The legal and social risk lives almost entirely in the camera + bystander surface and in non-HIPAA health-data governance — both are manageable by *collecting less*, not by collecting carefully. Treat privacy as the core feature, not a compliance afterthought; it is also the most credible differentiator against Meta (see [competitive landscape](./40-competitive-landscape.md)).
