# Capture Strategy

*Status: research note — as of June 2026.*

Given the hard battery, thermal, and storage limits of 2026 smart glasses, all-day continuous high-resolution video is not viable, and continuous photographic lifelogging (SenseCam-style) is only marginally viable on dedicated hardware and impossible within Meta's policy. The practical answer is a **hybrid event-driven model**: trigger-based capture (voice/button/gaze) for high-value moments — meals, drinks, activities — augmented by occasional low-FPS "context" snapshots where the hardware allows, with **on-device keyframe selection and filtering before any cloud call**. This note recommends a concrete capture profile for the prototype hardware (Brilliant Labs Frame / AugmentOS-class) and a separate, more constrained profile for Meta later.

## The core constraint: you cannot stream all day

The product vision needs a usable stream of "what the user did." The hardware does not let you get it by brute force.

- **Continuous video is out.** Ray-Ban Meta (Gen 2) records 3K up to 60 fps but caps clips at ~3 minutes, and Meta enforces minimum-power thresholds because *"the battery drains after 60 seconds of recording during continuous use"* and there is brownout risk below 15% charge ([Meta newsroom](https://about.fb.com/news/2025/09/ray-ban-meta-gen-2-better-battery-life-video-capture/), [Cybernews review](https://cybernews.com/vr-ar/ray-ban-smart-glasses-review/)). Eight-hour "typical use" battery assumes *mostly idle*, not recording. ✅ Confirmed
- **Thermal is the harder ceiling.** Cameras, ISP, AI accelerator, and radio in an unventilated plastic frame heat the skin-contact surface fast. Labs target ~41–42 °C for comfortable extended wear (international safety max ~48 °C), and *"4–6 hours of continuous AI operation is typical for 150–200 mAh cells within safe thermal limits"* — the system throttles or stops the camera as it nears the ceiling ([xMEMS](https://xmems.com/will-heat-limit-the-future-of-ai-glasses/), [Goodway Technologies](https://www.goodwaytechs.com/smart-glasses-overheating-thermal-design.html), [Sensors thermal model, MDPI](https://www.mdpi.com/1424-8220/20/5/1446)). Thermal shutdown is a real, repeatable failure mode, not an edge case. ✅ Confirmed
- **Prototype hardware is tiny.** Brilliant Labs Frame ships a **210 mAh** battery, a **1280×720** camera (cropped to 720×720, YCbCr) over BLE, and draws **45–100 mA** active vs **~580 µA** sleep ([Frame hardware manual](https://docs.brilliant.xyz/frame/hardware/)). Reviewers measure **~6 hours** with camera-heavy use and "all-day" only at *10–20 minutes of use per hour* ([Pocket-lint](https://www.pocket-lint.com/brilliant-labs-frame-ai-glasses-review/), [Skywork review](https://skywork.ai/blog/brilliant-labs-frame-ai-glasses-review-2025/)). ✅ Confirmed

See sibling notes for the underlying device specs and constraints: [hardware overview](../01-hardware/) and [thermal/battery budget](../01-hardware/).

## The three capture paradigms

**1. Trigger-based capture (voice / button / gaze).** The user (or an intent signal) initiates capture at the moment that matters. This is how Meta's new nutrition feature works today: food logging is *manual and prompted* — *"users need to prompt Meta AI to log their food"* — with automatic recognition explicitly framed as future work ([Road to VR](https://roadtovr.com/meta-health-food-logging-ray-ban-smart-glasses/)). Gaze can sharpen triggers: the **Gaze Archive / GAHMA** work (arXiv [2511.16214](https://arxiv.org/abs/2511.16214)) argues continuous logging produces redundant data, AI-initiated logging misjudges intent, and phone-based logging is effortful — and uses **gaze as an attention signal** for intent-precise, low-effort capture, beating non-gaze baselines on a new GAVER dataset. 🟡 Announced, not yet available (research prototype; consumer glasses lack eye tracking).

**2. Low-FPS passive lifelogging (SenseCam-style).** Microsoft's SenseCam captured **up to ~2,000 VGA images/day** (~1,900 typical), a frame roughly **every 30–50 s** by timer, plus event-triggered frames from onboard sensors: light-intensity/color, **PIR body-heat**, temperature, and a **3-axis accelerometer** (a new capture fires on a white-light change >4,500 units or PIR-detected nearby human movement) ([Hodges et al. 2006, PDF](http://www.hcitang.org/uploads/Teaching/2006-hodges-sensecam.pdf), [MSR SenseCam](https://www.microsoft.com/en-us/research/project/sensecam/), [Wikipedia](https://en.wikipedia.org/wiki/Microsoft_SenseCam)). This is the proven all-day pattern — but SenseCam was a dedicated, neck-worn device with no cloud, no AI, and a forgiving thermal envelope. ✅ Confirmed (as research), 🟡 only partially reproducible on glasses.

**3. Short on-demand bursts.** A 1–3 s burst at trigger time (vs a single frame) materially improves downstream accuracy: passive-capture nutrition research shows *more images around an eating episode improves energy-intake estimation* ([JMIR / PMC9257202](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9257202/)). Bursts give the VLM multiple angles of the plate/drink at modest battery cost.

## On-device keyframe selection (non-negotiable)

Whatever the cadence, **dedup and filter on-device before any cloud call**. SenseCam-scale lifelogs are mostly redundant, and the lifelogging literature treats keyframe selection / event segmentation as the central problem ([keyframe selection study, ResearchGate](https://www.researchgate.net/publication/29651919_M_Investigating_keyframe_selection_methods_in_the_novel_domain_of_passively_captured_visual_lifelogs)). For this product, on-device selection is load-bearing for three reasons at once:

- **Battery + cost:** sending ~1,900 frames/day to a VLM is wasteful; a perceptual-hash / inter-frame-difference / blur gate plus a lightweight "is this food/drink/activity-relevant?" classifier can drop >90% of frames.
- **Privacy:** filtering faces, screens, and bathrooms locally means raw video never leaves the glasses — only selected, relevant keyframes do. See [privacy & compliance](../04-market-and-regulatory/) and [architecture / data flow](../05-architecture/).
- **Bandwidth:** Frame ships frames over BLE; you physically cannot stream raw video, which forces keyframe-first design anyway.

## Privacy-preserving capture

- **Recording indicator is mandatory and increasingly enforced.** Meta enlarged the capture LED from 1 mm to 2 mm, made it constant during video, and added **tamper detection** — *"if the capture LED is covered, you'll be notified to clear it before taking a photo or video"* ([Meta privacy page](https://www.meta.com/ai-glasses/privacy/), [404 Media](https://www.404media.co/how-to-disable-meta-rayban-led-light/)). A Pennsylvania bill would *legally require* a visual recording indicator and ban disabling it ([Gizmodo](https://gizmodo.com/smart-glasses-would-legally-require-a-recording-light-under-proposed-law-2000768694)). Any low-FPS passive mode we ship must drive a visible indicator. 🟡 (law announced, not yet enacted)
- **Bystander concerns are real and reputationally loaded** — EFF and human-rights groups have flagged Ray-Ban Meta for normalizing covert capture ([EFF](https://www.eff.org/deeplinks/2026/03/think-twice-buying-or-using-metas-ray-bans)). On-device filtering of bystander faces is a feature, not a nicety.

## Capture modes vs. tradeoffs

| Mode | Cadence | Battery | Thermal | Privacy | "What you did" coverage |
|---|---|---|---|---|---|
| Continuous 1080p+ video | 30–60 fps | 🔴 <1 hr | 🔴 shutdown risk | 🔴 records everything | 🔴 infeasible all-day |
| Passive low-FPS lifelog | ~1 frame / 30–50 s | 🟡 ~3–5 hr w/ filtering | 🟡 manageable if camera duty-cycled | 🟡 needs on-device filter + LED | ✅ high, ambient |
| Sensor/gaze-triggered snapshot | event-driven | ✅ good | ✅ good | ✅ intent-scoped | 🟡 misses unflagged moments |
| Voice/button trigger + 1–3 s burst | on-demand | ✅ good | ✅ good | ✅ explicit consent per shot | 🟡 depends on user diligence |
| On-demand burst + nudges | trigger + reminders | ✅ good | ✅ good | ✅ | 🟡→✅ nudges raise capture rate |

## Recommended capture profiles

**Prototype hardware (Frame / AugmentOS-class):** *Trigger-first hybrid.* Default to **voice/button trigger + 1–3 s burst** for meals, drinks, and activity moments, fused with wearable biometrics (see [aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md)). Layer an **opt-in low-FPS "context" mode** — one frame every **45–60 s**, camera fully power-gated between shots (lean on Frame's 580 µA sleep), with **on-device perceptual-hash dedup + relevance gate** before BLE upload. Use IMU/accelerometer (SenseCam-style) to suppress capture when stationary/dark and to trigger extra frames on motion. Cap the passive mode by a battery/thermal budget: pause when charge <20% or skin-temp proxy nears threshold. Add **proactive nudges** ("looks like you're eating — log it?") to raise capture rate without continuous streaming.

**Meta (later):** *Event-driven only.* Meta exposes **no continuous-capture API** and policy forbids covert/always-on recording; the LED + tamper detection make silent passive lifelogging a non-starter. 🔴 Not possible / against policy. The Meta profile is therefore **trigger-only**: ride the official capture moments (meal/scan via "Hey Meta", and the native food-logging feature as it gains auto-recognition), plus button-initiated bursts. Treat Meta as a *consented-moment* sensor, not an ambient one.

## Bottom line

The honest gap: the "passively captures everything you do all day" vision is **not achievable on 2026 glasses** — battery and thermal kill continuous video, and Meta's policy kills covert passive lifelogging entirely. What *is* achievable and defensible is a **trigger-first hybrid with aggressive on-device keyframe filtering**, optional SenseCam-style low-FPS context on open hardware, and a strict event-only profile on Meta. Build the capture pipeline keyframe-first and privacy-first from day one; the cadence dials (45–60 s passive, 1–3 s bursts) are tunable, but "never stream raw video to the cloud" and "always drive the recording indicator" are fixed.
