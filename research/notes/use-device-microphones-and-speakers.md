---
title: Use device microphones and speakers
id: use-device-microphones-and-speakers
tags:
- meta-dat-capture-09bc22
created: '2026-06-10T23:47:24.093938Z'
source: https://wearables.developer.meta.com/docs/microphones-and-speakers
source_domain: wearables.developer.meta.com
fetched_at: '2026-06-10T23:47:24.028052Z'
fetch_provider: crawl4ai
status: draft
type: note
tier: ground_truth
content_type: docs
deprecated: false
---

# Use device microphones and speakers
Updated: Jun 4, 2026
## Overview
Device audio uses two Bluetooth profiles:  
| Profile  | Direction  | Quality  | Use case  |  
| --- | --- | --- | --- |  
|  **A2DP** (Advanced Audio Distribution Profile)  | Output only  | High quality (44.1/48 kHz stereo)  | Music, media playback, TTS  |  
|  **HFP** (Hands-Free Profile)  | Bidirectional  | 8 kHz mono  | Voice capture from the glasses microphone  |  
In HFP mode, the wearable’s microphones use beamforming to isolate the wearer’s voice, which significantly reduces the volume of ambient sounds and other speakers. This is expected behavior, not a bug.
## Choose a profile
Use **A2DP** when you only need to play audio to the glasses, since it provides significantly higher fidelity than HFP. Use **HFP** when you need microphone input from the wearer. The two profiles are mutually exclusive: activating HFP switches the glasses away from A2DP, and audio output quality drops to 8 kHz mono for the duration of the session.
Wearables Device Access Toolkit sessions share microphone and speaker access with the system Bluetooth stack on the glasses.
### A2DP (output only) — Play audio to the glasses
A2DP is the high-quality Bluetooth media route on iOS. Configure your app for playback, and the system can route output to paired glasses automatically.

```
importAVFoundationlet audioSession =AVAudioSession.sharedInstance()try audioSession.setCategory(.playback, mode: .default, options: [])try audioSession.setActive(true, options: .notifyOthersOnDeactivation)
```

Use `AVAudioPlayer`, `AVSpeechSynthesizer`, or any standard audio API to play audio, then verify the active route before assuming output is on the glasses.

```
let player =tryAVAudioPlayer(contentsOf: audioFileURL)player.play()
```

#### Verify the route

```
let hasA2DPOutput = audioSession.currentRoute.outputs.contains {0.portType== .bluetoothA2DP
```

### HFP (bidirectional) — Capture audio from the glasses microphone
HFP requires more setup than A2DP. Use `.allowBluetoothHFP` for microphone capture; A2DP output options do not provide microphone access. If your SDK only exposes the older `.allowBluetooth` option, use that option for HFP.
**Ordering constraint:** When using HFP with a DAT camera stream, the HFP microphone must be fully configured before the stream starts. The correct ordering is:
  1. Add the DAT camera stream to the session.
  2. Configure and start the HFP microphone. Wait for the route to settle.
  3. Start the DAT camera stream.


Starting the DAT stream before HFP is ready can cause the audio route to fail silently.
#### Configure the audio session

```
importAVFoundation// Request microphone permissionlet granted = await withCheckedContinuation { continuation inAVAudioApplication.requestRecordPermission { granted in        continuation.resume(returning: granted)guard granted elsereturn }// Configure the session for HFPlet audioSession =AVAudioSession.sharedInstance()try audioSession.setCategory(.playAndRecord, mode: .default, options: [.allowBluetoothHFP])try audioSession.setActive(true, options: .notifyOthersOnDeactivation)
```

#### Select glasses as the preferred input
The system may have multiple Bluetooth inputs available. Find the HFP port that corresponds to the glasses and set it as the preferred input.

```
iflet hfpInput = audioSession.availableInputs?.first(where: { $0.portType== .bluetoothHFP }) {try audioSession.setPreferredInput(hfpInput)
```

#### Capture audio with `AVAudioEngine`
Install a tap on the audio engine’s input node to receive raw PCM buffers from the glasses microphone.

```
let audioEngine =AVAudioEngine()let inputNode = audioEngine.inputNodelet format = inputNode.inputFormat(forBus:0)inputNode.installTap(onBus:0, bufferSize:1024, format: format) { buffer,in// Forward the buffer to your audio pipeline (e.g., LiveKit, a file writer, etc.)    handleAudioBuffer(buffer)audioEngine.prepare()try audioEngine.start()
```

#### Wait for the route to settle
After starting the audio engine, the Bluetooth HFP route needs time to stabilize. After waiting, verify the route is active before starting the DAT stream.

```
// Allow the Bluetooth HFP route to settletry await Task.sleep(nanoseconds:2* NSEC_PER_SEC)// Verify HFP is actually routedlet hasHFPRoute = audioSession.currentRoute.inputs.contains { $0.portType== .bluetoothHFP }guard hasHFPRoute else {    audioEngine.stop()try audioSession.setActive(false, options: .notifyOthersOnDeactivation)throwMyError.hfpRouteUnavailable
```

#### Teardown
When you’re done capturing, call `removeTap(onBus:)` to stop receiving input buffers, then deactivate the session. If you need to return to A2DP playback, reconfigure the audio session with `.playback` category after deactivation.

```
inputNode.removeTap(onBus:0)audioEngine.stop()try audioSession.setActive(false, options: .notifyOthersOnDeactivation)
```

## Android

```
import android.content.Contextimport android.media.AudioDeviceInfoimport android.media.AudioManagerimport android.os.Buildprivatefun routeAudioToBluetooth(context: Context): Boolean {if (Build.VERSION.SDK_INTBuild.VERSION_CODES.S) {returnfalseval audioManager = context.getSystemService(AudioManager::class.java)// Get list of currently available devicesval devices = audioManager.availableCommunicationDevices// User chooses one of the devices from the list.val userSelectedDeviceType = AudioDeviceInfo.TYPE_BLUETOOTH_SCOval selectedDevice = devices.firstOrNull { device ->    device.type == userSelectedDeviceTypeif (selectedDevice == null) {returnfalse  audioManager.mode = AudioManager.MODE_IN_COMMUNICATIONreturn audioManager.setCommunicationDevice(selectedDevice)
```

For guidance on how to use audio in your app, refer to the corresponding iOS API and Android API docs:
  * iOS API: [AVAudioSession⁠](https://developer.apple.com/documentation/AVFAudio/AVAudioSession)
  * Android API: [AudioManager⁠](https://developer.android.com/reference/android/media/AudioManager)


About us
Support and legal
About us
Support and legal
About us
Support and legal
English (US)
© 2026 Meta
