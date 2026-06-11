# Lifelogging Pipeline

*Status: research note — as of June 2026.*

This note specifies how to turn a stream of first-person frames into a structured, timestamped daily timeline of "what the user did" — the substrate the chat assistant reasons over when it fuses activity with biometrics. It covers the full pipeline (sampling → on-device dedup → scene/activity classification → OCR → captioning → event-boundary detection → structured event log), grounds each stage in prior art and current methods, and is honest about which stages are solved versus still research. It assumes capture is already keyframe-first and privacy-first per the [capture strategy](../01-hardware/12-capture-strategy.md); this doc is everything *downstream* of capture.

## Where this fits

Capture (the [hardware](../01-hardware/) layer) hands this pipeline a sparse stream of selected keyframes, not raw video. The pipeline's job is to convert that stream into an **event log** that joins on time with the wearable streams from the [aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md), so the assistant can say "5 coffees this morning (glasses) + HRV down 8 ms (Whoop)." The output contract is what matters: timestamped events with a type, detected items, and a confidence.

## Pipeline stages

```
                        ON-DEVICE (glasses / phone)                        |        CLOUD / EDGE
                                                                           |
  frames ──► [1] sample/cadence ──► [2] dedup + non-informative gate ──────┼──► [3] scene + activity classify
  (BLE,                              (pHash, CLIP-embed                     |        (VLM zero-shot / fine-tuned)
   low-FPS)                           cosine, blur/dark)                    |              │
                                          │ drops >90%                      |             ▼
                                          ▼                                 |       [4] OCR (labels, menus, signage)
                                   selected keyframes ──────────────────────┼──────────────┤
                                                                           |             ▼
                                                                           |       [5] caption per keyframe
                                                                           |             │
                                                                           |             ▼
                                                                           |   [6] event-boundary detection
                                                                           |       (embedding similarity +
                                                                           |        change-point, e.g. ADWIN)
                                                                           |             │
                                                                           |             ▼
                                                                           |   [7] emit structured event log
                                                                           |       (join w/ biometrics on time)
```

### 1. Frame sampling / cadence
The classic all-day cadence is **one frame every 30–50 s**, the SenseCam timer rate that yielded **~1,900–2,000 VGA images/day**, augmented by sensor-triggered frames on motion/light/PIR change ([Hodges et al. 2006, PDF](http://www.hcitang.org/uploads/Teaching/2006-hodges-sensecam.pdf), [MSR SenseCam](https://www.microsoft.com/en-us/research/project/sensecam/)); the [Narrative Clip](https://en.wikipedia.org/wiki/Narrative_Clip) used a fixed 30 s timer. For this product the cadence is **adaptive** — a low-FPS passive floor (45–60 s) plus short bursts at trigger time — and the pipeline must be cadence-agnostic, consuming whatever the capture layer emits.

### 2. Near-duplicate & non-informative frame removal ✅ Confirmed (mature)
This is the load-bearing on-device stage; lifelogs are overwhelmingly redundant. Three cheap gates, in order:
- **Blur / darkness / occlusion gate** — variance-of-Laplacian and luminance thresholds drop unusable frames (pocket, dark room) before any model runs.
- **Perceptual-hash near-duplicate removal** — Hamming distance on pHash/dHash collapses runs of identical frames at near-zero cost.
- **CLIP-embedding clustering** — embed survivors with a small CLIP/MobileCLIP image encoder and cluster by cosine similarity; keep one representative ("keyframe") per cluster. This is the basis of modern keyframe extraction: recent **LMSKE**-style pipelines use CLIP features plus adaptive clustering and explicit redundancy elimination ([LMSKE, arXiv 2401.04962](https://arxiv.org/html/2401.04962v1)), and CLIP-feature summarization of egocentric photostreams is well established ([representative-keyframes, arXiv 1505.01130](https://arxiv.org/pdf/1505.01130)).

The lifelogging literature unified this dedup step with the boundary step (stage 6) via **R-Clustering** and **SR-Clustering**: agglomerative clustering bounded by the **ADWIN** concept-drift detector inside an **energy-minimization / graph-cut** framework, which fixes the over-segmentation that naive clustering produces on egocentric streams. R-Clustering was validated on **>13,000 images** from multiple wearable cameras ([R-Clustering, arXiv 1704.02809](https://arxiv.org/abs/1704.02809)); SR-Clustering adds semantic/contextual features and graph-cut smoothing ([SR-Clustering, arXiv 1512.07143](https://arxiv.org/abs/1512.07143), [code](https://github.com/MarcBS/SR-Clustering)).

### 3. Scene & activity classification 🟡 Partially solved
Two sub-problems: *where* (scene: kitchen, café, gym, desk) and *what* (activity: eating, drinking, exercising). In 2026 the practical answer is a **VLM doing zero-shot scene tagging** plus a light fine-tuned head for the handful of activity classes we care about (eat/drink/exercise/commute/work/other). The benchmark ground truth lives in two datasets:
- **Ego4D** — Meta's egocentric benchmark, **3,670 hours**, 931 wearers, 74 locations, 9 countries, organized as **five tasks** (episodic memory, hands-and-objects, forecasting, audio-visual diarization, social interaction) rather than a fixed flat activity taxonomy ([ego4d-data.org](https://ego4d-data.org/), [benchmarks overview](https://ego4d-data.org/docs/benchmarks/overview/), [arXiv 2110.07058](https://arxiv.org/abs/2110.07058)). *(The "110 activity classes" figure in some summaries is not the canonical structure — Ego4D is scenario- and task-based; cite the five benchmarks, not a class count.)*
- **EPIC-KITCHENS / -100** — the food-and-kitchen workhorse: **100 hours**, ~90K action segments, **97 verb / 300 noun** classes (EPIC-100; the original EPIC-55 had 125 verbs / 331 nouns) ([EPIC-KITCHENS, arXiv 1804.02748](https://arxiv.org/abs/1804.02748)). This is the dataset to fine-tune/evaluate the *food* path on.

### 4. OCR for labels, menus & signage ✅ Confirmed (mature, with caveats)
Text in-frame is high-value structured signal: a cup logo, a menu, a "Nutrition Facts" panel, a storefront. Production-grade OCR runs on-device today via **Apple Vision / Google ML Kit / PaddleOCR**, and food-label pipelines pair OCR + barcode scan + an LLM to resolve ingredients and nutrition ([read food labels w/ CV, Roboflow](https://blog.roboflow.com/read-food-labels-computer-vision/), [PaddleOCR + LLM ingredient app, MDPI](https://www.mdpi.com/2571-5577/8/6/176)). Caveat: nutrition-panel extraction is still error-prone (label size, curvature, motion blur), so treat OCR output as evidence that raises confidence, not as ground truth.

### 5. Captioning per keyframe 🟡 Best-effort
Each surviving keyframe gets a short natural-language caption ("a flat white on a wooden table," "person running on a treadmill") from a VLM. In 2026, **GPT-4-class / Gemini 2.0 Flash-class VLMs** are routinely used to caption egocentric frames, including gaze-augmented subsets ([Gaze-VLM, arXiv 2510.21356](https://arxiv.org/pdf/2510.21356), [Unsupervised ego/exo captioning, arXiv 2504.04840](https://arxiv.org/pdf/2504.04840)). Captions are the human-readable layer and a retrieval key; they are also the weakest link (hallucination, missing items), so the structured fields in stage 7 should be extracted with constrained/JSON-mode prompting rather than parsed from free text.

### 6. Embedding-based event-boundary detection 🟡 Active research
This is where "frames" become "events" (meal start/end, workout start/end). The durable idea across two decades is **change-point detection on frame descriptors**: SenseCam segmented days using image-image similarity from global features down to regional **SIFT**, fused with onboard sensors ([event segmentation review, ResearchGate](https://www.researchgate.net/publication/323755737_Approaches_for_event_segmentation_of_visual_lifelog_data)). Modern equivalents replace SIFT with CLIP/embedding **temporal self-similarity** and learned **Generic Event Boundary Detection (GEBD)** — including streaming/online variants suited to a live pipeline ([Online GEBD, arXiv 2510.06855](https://arxiv.org/html/2510.06855v1), [DiffGEBD, arXiv 2508.12084](https://arxiv.org/pdf/2508.12084)). Recommended approach: a cosine-distance signal over the keyframe embedding sequence, smoothed and thresholded with an ADWIN-style change detector (per SR-Clustering), **fused with biometrics** — a HR/strain rise from Whoop is a strong prior for a workout boundary; this cross-stream fusion is exactly the product's edge.

### 7. Emit a structured event log
Boundaries + per-event aggregation of detections/OCR/captions produce the final record. Keep it append-only, timestamped in the user's local tz, and joinable to biometrics on time. Each event carries a **type**, **items**, **evidence** (frame IDs, OCR strings), and a **confidence**.

## Example structured-timeline output

```json
[
  {
    "event_id": "2026-06-09T08:12-meal-01",
    "type": "coffee",
    "start": "2026-06-09T08:12:30-07:00",
    "end":   "2026-06-09T08:14:10-07:00",
    "items": [{"label": "espresso drink", "container": "to-go cup", "count": 1}],
    "evidence": {"keyframes": ["kf_0412","kf_0413"], "ocr": ["BLUE BOTTLE"], "caption": "a paper coffee cup on a café counter"},
    "source": "glasses",
    "confidence": 0.86
  },
  {
    "event_id": "2026-06-09T17:40-workout-01",
    "type": "exercise",
    "subtype": "run",
    "start": "2026-06-09T17:40:00-07:00",
    "end":   "2026-06-09T18:22:00-07:00",
    "items": [],
    "evidence": {"keyframes": ["kf_1180"], "caption": "outdoor trail, motion-blurred"},
    "biometric_corroboration": {"source": "whoop", "signal": "HR_zone>=3", "strain_delta": 6.1},
    "source": "fusion",
    "confidence": 0.93
  }
]
```

## Prior art at a glance

| System / dataset | Role here | Status / note |
|---|---|---|
| Microsoft SenseCam + MyLifeBits | The original always-on photolog; ~1,900 img/day; SIFT + sensor event segmentation | Research, foundational ✅ |
| [Narrative Clip](https://en.wikipedia.org/wiki/Narrative_Clip) | Consumer 30 s-timer lifelogger | Company shut down 2016; assets to Third Dot 🔴 |
| Rewind.ai → Limitless | Continuous personal capture (screen, then audio Pendant) | **Acquired by Meta 5 Dec 2025**; Pendant sales stopped, Rewind capture killed **19 Dec 2025**, EU/UK/others cut off with data deletion by 19 Dec 2025 ([TechCrunch](https://techcrunch.com/2025/12/05/meta-acquires-ai-device-startup-limitless/), [WinBuzzer](https://winbuzzer.com/2025/12/05/meta-acquires-ai-wearables-startup-limitless-kills-pendant-sales-and-sunsets-rewind-app-xcxwbn/)) |
| [OpenGlass](https://github.com/BasedHardware/OpenGlass) | Open-source ESP32-S3 "any glasses → AI glasses," ~$20–25; record/recognize/translate | Active hackable reference design ✅ |
| Ego4D | 3,670 h egocentric benchmark; 5 tasks; train/eval activity & memory | Available ✅ |
| EPIC-KITCHENS-100 | 100 h food/kitchen benchmark; 97 verbs / 300 nouns | Available; the food path's ground truth ✅ |

## The honest gap

The vision-shaped reading ("a model watches everything and writes a perfect diary") is **not** what 2026 buys you. The reality:
- **Boundary detection is the bottleneck**, not classification. Telling a meal apart from "looking at a table" and finding its precise start/end on sparse, motion-blurred egocentric keyframes is still research-grade (🟡); expect to lean heavily on biometric fusion and OCR/caption evidence to disambiguate.
- **Captioning hallucinates.** Use VLMs for retrieval and evidence, extract structured fields with constrained decoding, and never surface a low-confidence item as fact to the assistant.
- **The market just signaled regulatory pressure.** Limitless's continuous-capture model being wound down and acqui-hired into Meta — with EU/UK service cut entirely — confirms that *always-on* lifelogging is a legal/privacy minefield. The pipeline's >90% on-device drop rate (stage 2) and event-only emission are not just efficiency, they are the compliance posture.

## Bottom line

Build a **seven-stage, embedding-centric pipeline** where stages 1–2 (sample + CLIP/pHash dedup) run on-device and discard the vast majority of frames, and stages 3–7 (VLM scene/activity, OCR, caption, ADWIN/GEBD boundary detection, structured-log emission) run in the cloud on a tiny keyframe set. Borrow the proven skeleton from SR-/R-Clustering (clustering + change-point + smoothing), modernize the descriptors to CLIP embeddings, fine-tune and evaluate the food path on EPIC-KITCHENS-100 and the general activity path on Ego4D, and — the product's actual differentiator — **fuse biometric change-points into boundary detection** so a Whoop strain spike or HRV drop helps cut events the camera alone would miss. Treat event-boundary detection and caption reliability as the two unsolved risks to prototype first.
