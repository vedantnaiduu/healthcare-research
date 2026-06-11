# Smart Glasses Trade Study

*Status: research note — as of June 2026.*

This is a hardware-agnostic comparison of camera-equipped smart glasses (and audio lifelog pendants) for **passive/semi-passive capture** — the "glasses" half of a system that fuses visual context with wearable biometrics. The central, uncomfortable finding: in June 2026 there is **no consumer device that does open-ended, all-day, app-controlled passive visual capture with off-device data egress**. Every camera platform is gated on at least one of three axes — *publishing access*, *data egress*, or *passive-capture policy* — and all of them hit a hard **battery wall** at roughly 40–60 minutes of continuous capture. The honest path is a developer-platform prototype today (Brilliant Labs Frame or Mentra Live / MentraOS) and a Meta partnership as the mass-market endgame.

## What "passive capture" actually requires

For the product vision — the glasses *seeing* 5 coffees so the assistant can correlate them with an HRV drop — we need four things the marketing rarely separates:

1. **Camera access for a 3rd-party app** (not just first-party AI).
2. **Passive or interval capture** — frames without an explicit per-event button press / wake word.
3. **Data egress** — frames leaving the device to *our* backend, not the vendor's AI.
4. **A publishing path** — shipping to real users, not just a tethered dev unit.

Almost every device gives you one or two of these. None gives all four to a third party today.

## Decision matrix

| Device | Camera access for 3rd-party apps | SDK openness / maturity | Publishing gate | Data-egress control | Passive-capture feasibility | Battery under capture | Price (USD) | Ecosystem reach |
|---|---|---|---|---|---|---|---|---|
| **Meta Ray-Ban (Gen 2) / Oakley** via [Wearables Device Access Toolkit](https://developers.meta.com/blog/introducing-meta-wearables-device-access-toolkit/) | 🟡 720p@30fps stream + photo, via Meta AI app bridge | Mature SDK (iOS/Android), but new + closed | 🔴 Select partners only; GA "2026" | 🔴 Routes through Meta AI app | 🔴 Trigger-only (button / "Hey Meta"); no gallery; no timer | ~8h device life; [3-min max clip](https://www.digitaltrends.com/home-theater/ray-ban-meta-longer-video-recording/) | ~$379+ | **Highest** (millions sold) |
| **Meta Ray-Ban Display** | 🟡 Camera imagery only via toolkit; no HUD output to 3rd parties | Same toolkit | 🔴 Same gate | 🔴 Same | 🔴 Same | ~6h | ~$799 | High (premium tier) |
| **Brilliant Labs Frame** | ✅ Direct camera (Python / Flutter / Lua) | ✅ Fully open-source, no approval gate | ✅ None — you ship your own app | ✅ Full — frames go where you code | 🟡 App-controlled interval capture possible; tiny battery | Minutes of continuous capture; [Mister Power](https://brilliant.xyz/products/frame) top-up | [~$349](https://www.geeky-gadgets.com/open-source-ai-smart-glasses/) | Low (hobbyist) |
| **Brilliant Labs Halo** | 🔴 Camera is "AI-inference only," not exposed to user/app capture | Open-source ethos, on-device "Narrative" memory | n/a (closed capture) | 🔴 On-device only by design | 🔴 No user-accessible frames; no capture LED | [Up to 14h](https://www.tomsguide.com/computing/smart-glasses/brilliant-labs-unveils-halo-the-worlds-thinnest-ai-glasses-and-it-wants-to-be-your-everyday-specs) (display, not capture) | ~$299–349 | Low (new) |
| **Mentra Live + [MentraOS](https://github.com/Mentra-Community/MentraOS)** | ✅ `requestPhoto()`, RTMP/RTSP stream; 12MP cam | ✅ Open-source (MIT); full SDK + camera docs | 🟡 MiniApp Store, but self-host/sideload open | ✅ Raw buffers + RTMP to your servers | ✅ Interval photo capture is feasible | [~1h+ video, 40min stream](https://mentraglass.com/live) (2,200mAh case = +50h standby) | [~$349](https://www.engadget.com/wearables/mentras-first-smart-glasses-are-open-source-and-come-with-their-own-app-store-150021126.html) | Low–Med (open, multi-brand) |
| **Snap Spectacles 5** | 🟡 [CameraModule](https://developers.snap.com/spectacles/about-spectacles-features/apis/camera-module): frame stream + still requests | Mature (Lens Studio); but Lens sandbox | 🟡 Lens publishing; capture features experimental | 🟡 Egress via `RemoteMediaModule` (in-Lens) | 🟡 Continuous frame stream possible in a Lens | [~45 min](https://www.neowin.net/news/snap-announces-the-fifth-generation-of-spectacles-with-45-minutes-battery-life/) | [$99/mo dev lease](https://www.uploadvr.com/snap-spectacles-5-ar/) | Low (devs only) |
| **XREAL Project Aura (Android XR)** | 🟡 3 outward cameras (gesture); Android XR camera APIs TBD | Early — dev kits summer 2026 | 🔴 Pre-launch; small first cohort | 🟡 Android XR app model (likely permissioned) | 🟡 Plausible but unproven; tethered puck | Tethered to compute puck (helps) | TBD | TBD (Google-backed) |
| **RayNeo X3 Pro** | 🟡 12MP Sony IMX681; Unity/Android ARDK | Moderate (Snapdragon AR1, open portal) | 🟡 Open dev platform | 🟡 On-device Android; egress via your app | 🟡 Technically capable; not a passive-capture product | [~"compromised" runtime](https://9to5toys.com/2026/01/27/tested-rayneo-x3-pro-glasses/) | ~$1,500+ | Low |
| **Even Realities G2 + [Even Hub](https://hub.evenrealities.com/)** | 🔴 **No camera by design** (text-first, privacy) | ✅ Open web-app SDK (HTML/TS) | 🟡 Even Hub store | n/a | 🔴 N/A — display/audio only | All-day | ~$599+ | Low–Med (2,000+ devs) |
| **Vuzix Z100** | 🔴 **No camera** (display-only microLED waveguide) | ✅ Android/iOS SDK; also a MentraOS target | n/a | n/a | 🔴 N/A | [2+ days](https://www.vuzix.com/products/z100-smart-glasses) | ~$500 | Low (enterprise) |
| **Limitless Pendant** (audio) | n/a (audio, not camera) | Closed app | 🔴 [Acquired by Meta Dec 2025](https://www.umevo.ai/blogs/ume-all-posts/limitless-pendant-vs-bee-ai-which-always-on-wearable-recorder-is-best); not sold to new users | 🔴 Vendor cloud | ✅ Always-on **audio** | ~12–14h real-world (100h rated) | was ~$199 | n/a (sunset) |
| **Bee Pioneer** (audio) | n/a (audio) | Closed-ish; cheap | Consumer app | 🔴 Vendor cloud | ✅ Always-on **audio** | [~1.5–2 days active](https://www.umevo.ai/blogs/ume-all-posts/bee-ai-pendant-complete-review-features-battery-life-and-pricing-2026) | ~$49 | Med (cheap, popular) |

## Reading the matrix: the three gates

**Gate 1 — Publishing.** Meta has the reach but the [toolkit FAQ](https://developers.meta.com/wearables/faq/) is explicit: *"Publishing is currently not available during the Developer Preview phase,"* and only **select partners** (Twitch, Microsoft Seeing AI, Disney, Streamlabs) can ship to the public, with general availability targeted at "2026." You can build and test on your own glasses now; you cannot ship.

**Gate 2 — Passive capture.** Meta's toolkit is **trigger-only** — a photo or a stream you initiate; there is no background timer, no gallery scrape, and the data is bridged through the Meta AI app, not handed to you raw. That defeats the "saw 5 coffees over the morning" use case unless the *user* deliberately films each one. Open platforms (Frame, MentraOS) let an app call `requestPhoto()` on an interval, which is the closest thing to passive capture that exists for a third party — but see Gate 3.

**Gate 3 — Battery.** This is physics, not policy, and it bites everyone. Continuous video is **~45 min on Spectacles 5**, **~1 hr / ~40 min streaming on Mentra Live**, **3-min clip cap on Ray-Ban**, and **minutes on Frame**. "All-day passive video" is not a 2026 capability on any glasses. The viable pattern is **low-duty-cycle interval stills** (e.g., one frame every N seconds, or motion-/audio-triggered), not a continuous feed.

## Why pendants are the cheap fallback (and their ceiling)

Audio pendants — [Bee](https://www.umevo.ai/blogs/ume-all-posts/bee-ai-pendant-complete-review-features-battery-life-and-pricing-2026) ($49, ~1.5–2 days active) and the now-sunset Limitless (Meta-acquired Dec 2025) — deliver **genuinely all-day always-on capture** and a far simpler legal/consent path because audio-only avoids the bystander-imagery problem. They will tell you "you *said* you wanted a coffee" but not *see* the cup. For a v0 that proves the **fusion-with-biometrics** thesis, audio + a lightweight food-mention NLP pipeline is the fastest, cheapest way to get a real data stream feeding the chat assistant. See [aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md) for the Whoop/Oura/Fitbit side of the fusion.

## Recommendation

**Primary (prototype): Brilliant Labs Frame *or* Mentra Live + MentraOS.** Both give the three things no closed platform will: open camera access, full data egress to our backend, and no publishing gate. **Mentra Live is the stronger primary** — a 12MP camera, `requestPhoto()` / RTMP egress, MIT-licensed SDK, ~$349, and ~1hr capture endurance with a +50hr charging case — and MentraOS is cross-brand (Even G2, Vuzix Z100, NIMO), so the same app code survives a hardware swap. Use **interval stills, not continuous video**, to live within the battery budget.

**Fallback (cheap v0): an audio pendant (Bee).** If the immediate goal is proving the biometric-fusion chat experience rather than visual food logging, ship audio-only first — all-day battery, simplest consent story, $49.

**Mass-market endgame (track, don't build on yet): Meta Ray-Ban via the Wearables Device Access Toolkit.** This is the only platform with real reach, but it is 🟡 announced/preview, 🔴 publishing-gated, and 🔴 trigger-only. Pursue a **partner/keyframe path** with Meta in parallel; do not assume passive capture or public shipping until the toolkit reaches GA with a background-capture allowance — which, as of June 2026, **does not exist**.

## Bottom line

Build the working prototype on an **open developer platform (Mentra Live / MentraOS, with Brilliant Labs Frame as the open alternative)** using **interval stills under a tight battery budget**, validate the fusion experience with an **audio pendant** as the cheapest fallback, and treat **Meta Ray-Ban as a future distribution channel contingent on a partnership** — not as something you can passively capture on or ship to the public in 2026.
