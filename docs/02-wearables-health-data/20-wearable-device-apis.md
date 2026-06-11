# Wearable Device APIs

*Status: research note — as of June 2026.*

A direct-integration reference for the biometric side of the product (HRV, resting HR, recovery, strain, sleep). Each major wearable is profiled for API version, auth model, data types, rate limits, real-time/webhook freshness, partner gates, and — critically — **commercial-use restrictions**. The two findings that most shape architecture: **WHOOP contractually forbids selling or licensing its API data to third parties even with user consent**, and **the legacy Fitbit Web API is turned down in September 2026**, forcing migration to Google's Health API. Apple HealthKit remains **on-device only** with no server API. For aggregator alternatives that wrap several of these behind one contract, see [aggregator platforms](./21-aggregator-platforms.md).

---

## Summary table

| Provider | API / version | Auth | Real-time | Freshness | Partner gate | Commercial use |
|---|---|---|---|---|---|---|
| **WHOOP** | API v2 (v1 removed) | OAuth2 | Webhooks ✅ | Post-sync (typically tens of seconds) | Self-serve; rate-limit increase by request | 🔴 **Cannot sell/license data to 3rd parties, even with consent** |
| **Oura** | API v2 | OAuth2 (PATs removed Dec 2025) | Webhooks ✅ | Near-real-time on sync | 🟡 Approval required past **10 users** | App-by-app; check ToS |
| **Garmin** | Health API (REST) | OAuth | Push (webhook) + ping/pull ✅ | Post-sync | 🟡 Gated program; eval → prod | 🟡 License fee or device MOQ for commercial; raw beat-to-beat needs license |
| **Fitbit → Google** | Google Health API (legacy Fitbit Web API sunsets **Sept 2026**) | Google OAuth2 | Webhooks ✅ (incl. intraday) | Post-sync | 🟡 Security review past **100 users** | Restricted scopes; CASA assessment |
| **Apple** | HealthKit (on-device framework) | iOS permission prompt | On-device only | 🔴 No server API | Native app required | App-by-app; you build the pipe |
| **Polar** | Open AccessLink v3/v4 | OAuth2 | Webhooks ✅ | Post-sync | Self-serve | Standard rate limits |
| **Samsung** | Health Data SDK (Android) | On-device | On-device only | No server API | 🟡 Partner program (paused; dev mode for read) | Partner approval required |
| **Withings** | Public Health Data API | OAuth2 | Webhooks ✅ | Near-real-time | Partner Hub | B2B/RPM-oriented |

---

## WHOOP

✅ **API v2** is current; **v1 endpoints and v1 webhooks have been removed** ([changelog](https://developer.whoop.com/docs/api-changelog/), [v1→v2 migration](https://developer.whoop.com/docs/developing/v1-v2-migration/)). v2 uses UUID identifiers throughout.

- **Auth:** OAuth2; include the `offline` scope to receive a refresh token ([OAuth docs](https://developer.whoop.com/docs/developing/oauth/)).
- **Data types** ([API reference](https://developer.whoop.com/api/)): recovery (`recovery_score`, `resting_heart_rate`, `hrv_rmssd_milli`, `spo2_percentage`, `skin_temp_celsius`), sleep (stage breakdown, `sleep_performance_percentage`, efficiency, `respiratory_rate`, disturbance/cycle counts), cycle/strain (strain score, kJ, avg/max HR), workouts (strain, HR, distance, five-zone durations, sport), and body measurement (height, weight, max HR).
- **Rate limits:** ✅ **100 req/min and 10,000 req/day** by default; increases via a [request form](https://developer.whoop.com/docs/developing/rate-limiting/). Defaults comfortably support ~60–80 connected users per app.
- **Webhooks:** ✅ Six events — `recovery.updated/deleted`, `workout.updated/deleted`, `sleep.updated/deleted`. Fired when data is created or updated post-sync; failed deliveries retried five times over ~1 hour. Validate the signature ([webhooks](https://developer.whoop.com/docs/developing/webhooks/)).
- **⚠️ Correction to common assumptions:** the WHOOP **API does not expose raw/26 Hz beat-by-beat heart rate.** Continuous HR is only available via **BLE Heart Rate Broadcast** to a paired device (Peloton, Wahoo, Zwift, etc.) — a live local stream, not a cloud/server feed ([Heart Rate Broadcast](https://support.whoop.com/s/article/Heart-Rate-Broadcast?language=en_US)). For a backend, you get aggregated scores and per-activity HR summaries, not raw samples.
- 🔴 **Commercial-use blocker (read this twice):** the [WHOOP API Terms of Use](https://developer.whoop.com/api-terms-of-use/) explicitly forbid developers to *"Market, sell, license or lease data transferred or accessed through the API, directly or indirectly, to any third party **even if an End User consents** to such use,"* plus no sublicensing and no exposing WHOOP data to others without explicit opt-in. You may charge for functionality you add, but not for the underlying WHOOP data. **This means a WHOOP integration must stay first-party** — you cannot resell/relicense it, and a downstream data buyer is off the table.

## Oura

✅ **API v2** ([docs](https://cloud.ouraring.com/v2/docs)).

- **Auth:** OAuth2 only — **personal access tokens were deprecated in December 2025** and no longer work, so plan for the full OAuth flow even in prototypes.
- **Data types:** daily readiness, daily sleep, sleep periods, daily activity, daily stress, daily SpO2, sessions, workouts, tags, and a heart-rate time series. HRV and HR are exposed at **5-minute granularity** (5-min interval HRV across the sleep period; the `heartrate` endpoint returns 5-minute samples) — finer than WHOOP's API.
- **Rate limits:** ✅ **5,000 requests / 5 minutes**, enforced at two layers (per-token and per-application aggregate); a 429 returns an `X-RateLimit-Tier` header indicating which limit fired.
- **Webhooks:** ✅ Subscribe per data type + event type (scopes include `daily`, `heartrate`, `workout`, `session`, `tag`, `spo2Daily`); near-real-time on sync and recommended to avoid polling-induced 429s.
- **Partner gate:** 🟡 An app is limited to **10 users before requiring Oura approval**; no cap once approved.

## Garmin

✅ **Garmin Health API** (REST), part of the [Garmin Connect Developer Program](https://developer.garmin.com/gc-developer-program/health-api/).

- **Model:** push (webhook) **or** ping/pull; subscribe only to the feeds you need. Data lands after the user syncs to Garmin Connect.
- **Data types:** steps, heart rate, calories, sleep, respiration, body composition, stress, pulse-ox, all-day epoch summaries, and **second-level HR within activities**. Beat-to-beat (RR-interval) data is available but flagged for licensed commercial use.
- **Gating & cost:** 🟡 Evaluation is free with no maintenance fees, but the program is **approval-gated** (eval environment → production) and **commercial access may require a license fee or a minimum device-order quantity** — a Garmin Health rep designs the business model with you. Standard metrics generally have no per-metric fee; premium/raw metrics do.

## Fitbit → Google Health API

🟡 **Major migration in flight.** The **legacy Fitbit Web API is turned down in September 2026** ([Google Health: about](https://developers.google.com/health/about)); all integrations must move to the **Google Health API** before then.

- **Timeline:** Fitbit accounts must convert to Google Accounts before **May 19, 2026**; both APIs run in parallel from ~May 2026 until the Sept 2026 sunset. **Tokens do not transfer** — users must re-consent under Google OAuth2 ([Thryve migration overview](https://www.thryve.health/blog/fitbit-api-deprecation), [Validic migration FAQ](https://help.validic.com/space/VCS/5436309513/General+FAQs+for+the+Fitbit+to+Google+Health+Migration)).
- **Auth:** Google OAuth2 (standard Google libraries). **All `googlehealth.*` scopes are Restricted**, requiring Google's privacy/security review for production.
- **Data:** activity, heart rate, sleep, SpO2 today, expanding (175+ activity types, glucose, body temp, blood pressure, women's health on the roadmap). Covers Fitbit **and** Pixel Watch. **Intraday data and webhooks are now available by default** through a list endpoint — no special tier needed (an improvement over the old Fitbit intraday-access process).
- **Gate:** 🟡 Supporting **>100 users requires a third-party security review** (CASA / OWASP ASVS), ~2–6 weeks and **$500–$4,500** in assessor fees depending on tier ([app verification](https://developers.google.com/health/app-verification)).

## Apple HealthKit

🔴 **No server API. On-device only.** Per Apple's [HealthKit documentation](https://developer.apple.com/documentation/healthkit), all queries run locally on the user's iPhone/Apple Watch, and there is **no cloud or backend endpoint to pull a user's HealthKit data** — by design, for privacy.

- **Implication for this product:** to use Apple Watch / iPhone biometrics, you must ship a **native iOS app** that reads HealthKit on-device and explicitly syncs the chosen data types to your backend. Apple Watch is the largest installed base in this category, so this native bridge is likely unavoidable — but it is the heaviest lift here and adds App Store review surface.

## Polar / Samsung / Withings (brief)

- **Polar — Open AccessLink** (OAuth2, self-serve): workouts, sleep, daily activity, continuous HR, Nightly Recharge, cardio load; **webhooks** on new exercise/sync ([Polar AccessLink](https://www.polar.com/blog/introducing-polar-open-accesslink-api/)). Light commercial restrictions beyond rate limiting.
- **Samsung — Health Data SDK** (Android, on-device, replaces the SDK deprecated July 31, 2025): read works in **developer mode without a partner request**; writing/production needs partner approval, and the **Partner Apps Program is currently paused**. No server API — Android-app-mediated only.
- **Withings — Public Health Data API** (OAuth2, [developer hub](https://developer.withings.com/)): weight/body composition, BP, sleep, ECG, SpO2; **webhooks** for real-time updates; positioned for B2B / remote-patient-monitoring and EHR workflows.

---

## Bottom line

For a passive food-plus-biometrics assistant in 2026, **no single wearable API gives you everything cleanly**, and the constraints are mostly legal/operational rather than technical:

1. **WHOOP is the strongest biometric source for HRV/recovery/strain but is commercially boxed in.** Keep any WHOOP integration strictly first-party; the ToS bar on selling/licensing data — *even with consent* — kills any data-resale or downstream-buyer model.
2. **Oura is the most developer-friendly direct integration** (5-min HRV/HR, generous rate limits, clean webhooks) but needs approval past 10 users and is OAuth-only now.
3. **Budget for the Fitbit→Google Health migration before September 2026** if Fitbit is in scope — re-consent flows, Google OAuth2, and a $500–$4,500 CASA review past 100 users.
4. **Apple is on-device only:** plan a native iOS HealthKit bridge as a first-class component, not an afterthought — it is the only way to reach the large Apple Watch base.
5. **Garmin and Withings carry commercial/partner friction** (license fees, device MOQ, partner hubs). For breadth across all of these with one contract and one webhook surface, evaluate an [aggregator platform](./21-aggregator-platforms.md) — at the cost of an extra data-processor in the chain and per-user fees.

The honest gap: the "fuse glasses + wearable in real time" vision implies near-instant biometric freshness and raw signals, but **real consumer wearables sync in batches (typically every ~15–60 minutes), expose mostly aggregated scores rather than raw HR, and gate scale behind approvals.** Design the assistant to reason over data that may be tens of minutes stale, and treat truly real-time HR (e.g., WHOOP/Polar BLE broadcast) as a separate, device-local capability rather than something your cloud sees live.
