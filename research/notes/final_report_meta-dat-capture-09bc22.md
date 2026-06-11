---
vault_tag: meta-dat-capture-09bc22
created: 2026-06-10
query: What exactly does the Meta Wearables DAT permit for programmatic/background capture, based on SDK docs, sample code, and developer reports?
tier: light
---

# Meta Wearables Device Access Toolkit: What It Actually Permits for Programmatic/Background Capture

**Evidence base**: official SDK docs (wearables.developer.meta.com, fetched June 10 2026), the `meta-wearables-dat-android` v0.7.0 changelog and CameraAccess sample source, and official Meta-staff answers in the repo's GitHub Discussions. SDK version examined: **0.7.0 (May 14, 2026)**.

## Bottom line

**Programmatic capture: YES.** Session creation, stream start, and photo capture are pure API calls — no user tap is required at capture time. **Invisible/background capture: NO by design** — third-party code cannot run on the glasses, media must stream to the phone in real time, the wearer holds hardware-level override gestures, and continuous streaming is bounded by thermal/battery cutoffs. **The glasses microphone is NOT in the SDK at all** — it's a standard Bluetooth HFP route available to any app, but it is 8 kHz mono and beamformed to the *wearer's* voice, which materially limits ambient-conversation capture.

For the "Clip" architecture (wrist-trigger → glasses capture session): **the gating question resolves favorably.** A companion app can programmatically open a capture session on an HRV trigger with no tap on the glasses. The trade-offs are wake latency, the capture LED, and wearer-voice-only audio from the glasses mic.

---

## 1. The capture model (verified in sample code)

The Android flow, from `samples/CameraAccess/.../StreamViewModel.kt`:

```kotlin
Wearables.createSession(deviceSelector)   // programmatic
session.start()                           // programmatic
session.addStream(StreamConfiguration(videoQuality = MEDIUM, frameRate = 24))
stream.start()                            // programmatic
stream.videoStream.collect { frame -> ... }  // raw I420 frames to the phone
stream.capturePhoto()                     // programmatic; returns Bitmap or HEIC
```

No user interaction appears anywhere in this path. Permissions are granted once via `PermissionsSession`/`checkPermission` (mediated by the Meta AI app at setup), not per-capture. Video arrives as raw I420 frames (or compressed HEVC with `StreamConfiguration.compressVideo`, v0.6.0+), photos as Bitmap/HEIC with EXIF.

**Implication**: a trigger event (e.g., HRV z-score excursion delivered via HealthKit) can programmatically open a session, pull 1–3 photos + a video burst, and close — exactly the Solution-A pattern.

## 2. What the wearer controls (hardware override)

Official answer from Meta staff (lansinglee, Discussions #21/#26): supported glasses inputs are **single-tap on the arm = pause/resume the session; tap-and-hold = stop the session**. The sample code handles `DeviceSessionState.PAUSED` from "device-initiated... (tap gesture)" and `SESSION_ENDED_BY_DEVICE`. There is **no API access to the physical capture button** and no other gesture/sensor input ("we expect this is a high priority for developers" — i.e., not coming soon).

The hardware capture LED on Ray-Ban Meta activates during capture and is not software-controllable (long-standing Meta hardware policy; the DAT provides no API touching it). Plan UX assuming every glasses-side capture is visibly indicated.

## 3. What is prohibited / impossible (official statements)

From Meta staff in Discussion #20 — the clearest statement of the platform's shape:

> "We don't support deploying apps to the glasses OS — all third party apps are required to run on a paired mobile device. Videos and photos captured on glasses must be sent to the mobile app in real time — there's no option to store them on device temporarily and import them async / later."

Consequences:
- **No on-glasses ring buffer.** The rolling pre-trigger buffer must live on the phone (phone mic) — the glasses cannot retroactively furnish the 60 seconds before a trigger.
- **No store-and-forward**: if the BT/Wi-Fi link drops mid-session, that capture is lost.
- **No on-glasses ML**: all Tier-0/1 trigger inference runs on the phone.

## 4. Session-duration realities (from the changelog, v0.7.0)

Continuous streaming is explicitly bounded by hardware protection — these typed errors exist because sessions hit them: `StreamError.THERMAL_HOT`, `THERMAL_EMERGENCY`, `BATTERY_LOW`, `PEAK_POWER_LIMIT`, `TIMEOUT`; `DeviceSessionError.BATTERY_CRITICAL`, `PEAK_POWER_SHUTDOWN`, `THERMAL_CRITICAL/EMERGENCY`. Plus `Wearables.getDeviceState()` now exposes a live `ThermalLevel` — Meta expects apps to manage thermal headroom.

**Implication**: "always-streaming video for context" is not viable (independent of policy — physics). Short trigger-opened sessions (seconds to a few minutes) are the designed-for pattern, which is exactly what the Clip architecture needs. Check `ThermalLevel` before opening a session; handle mid-capture aborts.

## 5. Audio: the surprise finding

The glasses microphone is **not part of the DAT**. Official answer (Discussion #8): "you can access the microphone and speakers on the AI glasses via iOS/Android Bluetooth profiles." The dedicated doc page ("Use device microphones and speakers", updated June 4 2026) specifies:

| Profile | Direction | Quality | Notes |
|---|---|---|---|
| A2DP | output only | 44.1/48 kHz stereo | playback/TTS; mutually exclusive with HFP |
| **HFP** | bidirectional | **8 kHz mono** | "the wearable's microphones use **beamforming to isolate the wearer's voice**, which significantly reduces the volume of ambient sounds and other speakers. This is expected behavior, not a bug." |

Three consequences for the behavioral-context use case:
1. **Good**: because mic access is plain Bluetooth, **any app can use the glasses mic — including in the background** under standard OS audio rules (Android foreground-service-with-microphone; iOS background audio mode). No DAT session needed. A continuous wearer-voice channel is available today.
2. **Bad**: 8 kHz beamformed-wearer-only audio is poor for capturing the *other side* of a stressful interaction — the precipitating event often comes from another speaker, whose voice is actively suppressed. **The phone microphone is likely the better ambient-context sensor**; the glasses mic is best treated as a clean wearer-speech/prosody channel.
3. **Ordering constraint** (documented): when combining HFP mic + DAT camera stream, HFP must be fully configured *before* the stream starts, or the audio route "can fail silently."

## 6. Background execution on the phone

The DAT imposes no extra background prohibition — but it inherits standard OS constraints, and the sample apps are foreground-only. Practically: on Android, a long-lived trigger watcher + capture session is implementable as a foreground service (`connectedDevice`/`camera`/`microphone` types — visible notification required); on iOS, BLE accessory wake + background audio are feasible, but opening a *video* session from a fully backgrounded app needs validation in the dev preview. This is the one residual unknown; everything else above is documented or in code. Distribution reality: in preview, integrations are testable within your organization/release channels; **public publishing is gated by Meta until later in 2026** — plan for TestFlight-style cohorts now.

## 7. Capability matrix (as of SDK 0.7.0, June 2026)

| Capability | Status | Source |
|---|---|---|
| Programmatic session/stream/photo, no tap | ✅ | CameraAccess sample |
| Trigger-opened short capture sessions | ✅ designed-for pattern | changelog thermal model |
| Continuous all-day video streaming | ❌ thermal/battery-bounded | StreamError cases |
| On-glasses ring buffer / store-and-forward | ❌ "real time" only | staff, Discussion #20 |
| Third-party code on glasses | ❌ | staff, Discussion #20 |
| Glasses mic (wearer voice, 8kHz, any app, background-capable) | ✅ via Bluetooth HFP | mic doc |
| Ambient multi-speaker audio from glasses | ⚠️ beamform-suppressed | mic doc |
| Capture-button / extra gesture APIs | ❌ ("high priority" feedback noted) | staff, #21/#26 |
| Wearer override (tap pause, hold stop) | ✅ built-in | staff #26; sample code |
| Capture LED suppression | ❌ hardware policy | platform docs/reporting |
| IMU / other sensors | ❌ not exposed | staff #8 |
| Display output (Ray-Ban Display) | ✅ v0.7.0 `mwdat-display` | changelog |
| Public app distribution | ⏳ gated until later 2026 | Meta blog/FAQ |

## 8. Design implications for the Clip architecture

1. **The gating question is answered: build Solution A.** Wrist trigger → programmatic DAT session → photos + short video + HFP wearer-audio → close session. No tap needed.
2. **Put the ring buffer on the phone mic; use glasses HFP as the wearer-prosody channel.** The phone hears the room; the glasses hear the wearer. Fusing both is better than either.
3. **Budget for wake latency**: session creation + stream start over BT/Wi-Fi is seconds, not milliseconds — another reason the phone-side buffer must cover the trigger moment itself.
4. **Embrace the LED**: it's the consent indicator regulators and bystanders want anyway; make it part of the product story.
5. **Verify two things in week 1 of the dev preview**: (a) opening a DAT video session from a backgrounded/foreground-service app on both OSes; (b) realistic session length before `THERMAL_HOT` at MEDIUM/24fps in warm weather.

## Sources

- SDK docs: [Setup/Getting started](https://wearables.developer.meta.com/docs/getting-started-toolkit/) · [Mock Device Kit](https://wearables.developer.meta.com/docs/develop/dat/mock-device-kit/) · [Use device microphones and speakers](https://wearables.developer.meta.com/docs/microphones-and-speakers) (fetched to vault, tag `meta-dat-capture-09bc22`)
- Code: [meta-wearables-dat-android](https://github.com/facebook/meta-wearables-dat-android) — README, CHANGELOG (0.6.0/0.7.0), `samples/CameraAccess/.../StreamViewModel.kt`; [meta-wearables-dat-ios](https://github.com/facebook/meta-wearables-dat-ios) README
- Developer reports (official Meta staff answers): Discussions [#8 sensors](https://github.com/facebook/meta-wearables-dat-android/discussions/8), [#20 recording/app-install clarification](https://github.com/facebook/meta-wearables-dat-android/discussions/20), [#21 gestures](https://github.com/facebook/meta-wearables-dat-android/discussions/21), [#26 capture button](https://github.com/facebook/meta-wearables-dat-android/discussions/26)
- Launch context: [Introducing the Meta Wearables Device Access Toolkit](https://developers.meta.com/blog/introducing-meta-wearables-device-access-toolkit/)
