# Wearable-Data Aggregator Platforms

*Status: research note — as of June 2026.*

Our product needs to fuse passive context (glasses) with biometrics from whatever wearable the user already owns — Whoop, Oura, Fitbit, Garmin, Apple Watch. Building and maintaining 5–15 OAuth integrations and normalizers is a multi-month distraction from the actual differentiator (the dual-stream reasoning layer). This note compares the major aggregators that hide that complexity behind one API, and recommends a path for an early-stage build. The honest summary up front: an aggregator gets a working biometric feed in **days to weeks**, but it does **not** unlock Whoop's proprietary scores for resale, and it inserts a third party between us and the user's most sensitive data — a tradeoff to manage, not ignore.

## Why aggregate at all

Each wearable vendor ships its own OAuth flow, its own JSON schema, its own webhook semantics, its own rate limits, and its own review/approval gate. An aggregator normalizes all of them into one schema, one auth widget, and one webhook endpoint. For a team whose moat is the AI/fusion layer (see [overview](../00-overview/)), this is straightforwardly buy-not-build for the MVP.

## Decision matrix

| Platform | Device coverage | Pricing model | Startup entry cost | Real-time webhooks | Normalization | AI / LLM hooks | EU / GDPR posture | Best fit |
|---|---|---|---|---|---|---|---|---|
| **[Terra](https://tryterra.co/)** | 500+ ("99% of market": Garmin, Oura, Fitbit, Whoop, Apple, Samsung, Polar…) ✅ | Credit-based; ~200 credits/active auth/mo | $399/mo (annual) / $499/mo (monthly), 100k credits ≈ ~500 active users ✅ | Yes — webhook POST + WebSocket streaming (beat-by-beat HR) ✅ | Strong, consistent JSON schema ✅ | REST + docs; no first-party MCP server 🟡 | US + EU hosting options, GDPR-aware | Broadest device coverage, MVP in weeks |
| **[Spike](https://www.spikeapi.com/)** | 500+ wearables, IoT, labs, nutrition ✅ | Usage-based; sandbox tier ~$450/mo (per their MCP page) 🟡 | ~$450/mo sandbox; dedicated impl. engineer ✅ | Yes, real-time ✅ | Standardized + pre-formatted for LLMs ✅ | **First-party MCP server** — connect any LLM directly to health data ✅ | HIPAA, GDPR, CCPA, ISO; "does not store user data" ✅ | AI-first builds; our north-star fusion use case |
| **[Junction (Vital)](https://www.tryvital.com/)** | 300+ wearables **+ lab testing** (50-state blood/saliva) ✅ | Per-user: $0.50/user/mo, $300/mo min | "Start for free," no card; $300/mo floor at scale ✅ | Yes — events pushed as discovered ✅ | Strong ✅ | REST/SDK; no first-party MCP advertised 🟡 | NY-HQ (London origin); GDPR-capable | Adding diagnostics/labs later |
| **[Rook](https://www.tryrook.io/)** | 400+ devices ✅ | Tiered by active users | $399/mo Core (≤750 users); no free tier | Yes (webhooks are a paid add-on $99–499/mo on lower tiers) 🟡 | Strong; "ROOKScore" 🟡 | REST/SDK 🟡 | FHIR on enterprise; GDPR-capable | Insurance / B2B underwriting volume |
| **[Thryve](https://www.thryve.health/)** | 500+ ✅ | Per-user: from €0.50/user; startup plan ~€999/10k users | Starter (500 users, 1 app) + startup plan for <10yr-old cos ✅ | Yes ✅ | Strong; harmonized RestJSON w/ annotations ✅ | REST 🟡 | **100% Germany/EU hosted, GDPR + HIPAA + ISO 27001** ✅ | EU-first / strict-residency products |
| **[Sahha](https://sahha.ai/)** | Phone-first; also Apple/Oura/Whoop/Garmin/etc. ✅ | Usage / contact sales | Contact sales | Yes ✅ | Produces **scores, not just raw passthrough** (Sleep, Activity, Readiness, Wellbeing, Mental) ✅ | "SahhaGPT"; behavioral insights API 🟡 | GDPR-capable | Phone-only behavioral signal, 100% audience coverage |
| **[Open Wearables](https://openwearables.io/)** | Garmin, Whoop, Oura, Apple, Polar, Samsung, Strava, Suunto, Ultrahuman | **MIT, self-host — $0/user fee** ✅ | $0 license; you run/pay for infra | Yes ✅ | Open scoring (sleep/recovery/strain/HRV) ✅ | **Bundled MCP server for AI reasoning** ✅ | You own residency end-to-end ✅ | Data-sovereignty, cost-at-scale, or forkable scoring |

### Notes that don't fit the grid

- **Terra credit math** is the cleanest to reason about: per their [docs](https://docs.tryterra.co/health-and-fitness-api/pricing), ~200 credits per active authentication per month means the base 100k-credit plan covers roughly **500 connected users** before overages ($0.005/credit, dropping to $0.003 at >1M). Terra also offers explicit **usage-spike protection** (one-time refund eligibility in the first 6 months) and a 30-day money-back guarantee — startup-friendly.
- **Spike's MCP** is the one feature that maps directly to our product. Their [MCP layer](https://www.spikeapi.com/mcp-health-ai-integration) hands an LLM data already pre-formatted for consumption (sleep stages, HRV, stress, and even lifestyle context like caffeine/alcohol timing per their [AI sleep coach writeup](https://www.spikeapi.com/blog/build-an-ai-sleep-coach-with-spike-mcp)). For a "why am I jittery?" assistant, that removes a real chunk of plumbing.
- **Sahha is categorically different**: it returns *interpreted behavioral scores* from phone sensors with [no wearable required](https://sahha.ai/health-scores) — useful as a fallback so the app produces signal even for users who own no wearable, but it's not a substitute for raw Whoop/Oura biometrics.
- **Open Wearables** (by the Momentum studio) is the only $0-per-user option and ships its own [MCP server + open scoring algorithms](https://github.com/the-momentum/open-wearables); the cost moves entirely to running and securing infrastructure.

## The Whoop catch (read before assuming "Whoop is covered")

Whoop appears in Terra's, Spike's, and Open Wearables' catalogs, and access genuinely works: the user OAuths into Whoop through the aggregator's widget and their Sleep/Recovery/Strain/HRV data is pushed to us via webhook ([Terra Whoop integration](https://tryterra.co/integrations/whoop)). 🟡 But the [WHOOP API Terms of Use](https://developer.whoop.com/api-terms-of-use/) bind whoever consumes that data. Developers may not *"market, sell, license or lease data transferred or accessed through the API… to any third party even if an End User consents,"* nor *"sell, rent, lease, redistribute, or syndicate access"* to Whoop services. 🔴

Practical reading for us:
- **Allowed:** showing a consenting user their own Whoop data inside our app, and letting our LLM reason over it for that same user.
- **Not allowed:** reselling Whoop-derived data, building a data brokerage, or exposing one user's Whoop data to other users/third parties without explicit opt-in. The resale ban **survives** the aggregator — using Terra/Spike does not launder it away. Whoop also reviews integrations before broad availability.

This isn't fatal — our use case is per-user self-reflection, which is squarely allowed — but it kills any future "sell aggregated cohort biometrics" monetization idea on the Whoop stream specifically. Garmin and Oura carry their own (looser, but non-zero) terms; do not assume uniform rights across providers.

## Direct vs. aggregator vs. hybrid

| Approach | Time to first data | Eng. cost | Data control | Proprietary depth | Cost at 10k users |
|---|---|---|---|---|---|
| **Direct** (call Whoop/Garmin/Oura APIs ourselves) | Months (per-vendor OAuth, review, schema) | High, ongoing | Full | Deepest (raw vendor fields, no abstraction loss) | API often free, but heavy eng. burn |
| **Aggregator** (Terra or Spike) | Days–weeks | Low | Third party in the path | Some fields flattened by normalization | ~$0.30–0.50/user/mo equiv. |
| **Hybrid** | Weeks, then incremental | Medium | Mixed | Best of both | Aggregator base + direct for 1–2 key vendors |
| **Self-host** (Open Wearables) | Weeks (run infra) | Medium-high (DevOps) | Full | Open scores; you maintain connectors | $0/user + infra |

The real tension: aggregators are fastest and put us out of the data-retention firing line (Spike claims it doesn't store user data), but they (a) charge per-user-ish fees that compound at scale, (b) can lag or break when a vendor changes its API, and (c) flatten some proprietary fields during normalization. Direct integration is the opposite on every axis.

## Recommendation

**Start aggregator, plan for hybrid, keep self-host as the escape hatch.**

1. **MVP (now → 8 weeks): pick one aggregator.** Choose **Spike** if we commit to the LLM-fusion thesis early — its first-party MCP server is the shortest path from a Whoop/Oura feed to "your HRV dropped 8 ms and the glasses saw 5 coffees." Choose **Terra** if device breadth and predictable, well-documented credit pricing matter more than out-of-the-box AI hooks. Either gets a real biometric stream in days. *(For an EU-first launch, substitute **Thryve** for residency reasons.)*
2. **Phase 2 (post-PMF): go hybrid.** When one or two devices dominate our user base, add **direct** integration for them (likely Whoop and/or Garmin) to capture raw fields the normalizer flattens, and to reduce per-user aggregator cost at volume. Keep the aggregator for the long tail.
3. **Hold Open Wearables in reserve** as the self-host fallback if aggregator economics break at scale or a customer demands full data sovereignty — its bundled MCP server means migrating our AI layer wouldn't be a rewrite.
4. **Respect the Whoop resale ban from day one.** Architect for per-user, user-consented reasoning only. Do not design any feature that redistributes or resells Whoop-derived data — even aggregated, even anonymized, even with consent.

Related: [direct device APIs](./), [data normalization & FHIR](./), and the [AI/fusion architecture](../03-ai-ml/).

## Bottom line

Buy the integration layer, build the fusion layer. An aggregator (Spike for AI hooks, Terra for breadth) removes months of OAuth plumbing for ~$400–500/mo at MVP scale and is the right call for an early-stage team. Migrate Whoop/Garmin to direct integrations once usage justifies the depth and cost, and keep Open Wearables as a $0-per-user, MCP-ready self-host fallback. Throughout, treat Whoop's resale prohibition as a hard constraint — it binds us whether or not an aggregator sits in the middle.
