# Vision Models & Food Recognition

*Status: research note — as of June 2026.*

This note compares multimodal vision options for detecting **food, drinks, and activities** from egocentric (first-person) smart-glasses frames, the perception layer that feeds biometric fusion ([see aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md)). The honest takeaway: frontier VLMs are strong at *captioning what's in a frame* but weak at *quantitative portion/calorie estimation*; specialized food APIs are the opposite. A hybrid stack — cheap on-device keyframe gating → a captioning VLM (Claude Haiku preferred per repo guidance) → a structured nutrition API — is the realistic 2026 architecture, and even that does not deliver lab-grade calorie accuracy.

---

## The two-layer problem

Egocentric perception splits into two jobs that no single model does well:

1. **Recognition / captioning** — "this is a latte and a croissant," "the user is jogging." Frontier and open VLMs handle this well from a single good keyframe.
2. **Structured quantification** — grams, calories, macros, portion size, branded SKU lookup. This needs a curated food database with portion modeling. General VLMs hallucinate calorie numbers; specialized food APIs are purpose-built for it.

The product vision ("5 coffees this morning") leans mostly on **layer 1 + counting over time**, which is tractable. Precise macro/calorie tracking is layer 2 and is where the gap to the marketing pitch is widest.

---

## Frontier LLM vision (cloud)

**Claude vision (preferred per repo guidance)** ✅ Confirmed. Verified against [Claude vision docs](https://platform.claude.com/docs/en/build-with-claude/vision.md): up to **100 images/request** (200K-context models), images priced as `width × height / 750` tokens, and a native cap of **1568 tokens / 1568 px long edge** on most models — but **Opus 4.7/4.8 raise this to 4784 tokens / 2576 px** for high-resolution work. Optimal single-image sizing is ~1.15 MP (≈1092×1092 → ~1568 tokens); resize/compress before upload to cut latency, but avoid heavy JPEG passes that destroy label text. Current pricing (verified via the repo's Claude API skill, cached 2026-05-26):

| Model | Input $/Mtok | Output $/Mtok | ~Cost / 1.15MP image | Fit for this product |
|---|---|---|---|---|
| Claude Opus 4.8 | $5.00 | $25.00 | ~$0.0080 (4784 tok) | Overkill for captioning; use for hard reasoning over fused streams |
| Claude Haiku 4.5 | $1.00 | $5.00 | ~$0.0016 (1568 tok) | **Best frontier pick for fast food/scene captioning** |
| Claude Sonnet 4.6 | $3.00 | $15.00 | ~$0.0047 (1568 tok) | Mid-tier fallback |

At ~$0.0016/image, Haiku 4.5 captioning is cheaper per call than most specialized food APIs and returns flexible natural-language output the chat assistant can reason over.

**GPT-4o-class** 🟡. Multiple 2025–2026 studies report GPT-4o reaching expert-level agreement (>90%) on coarse food *classification/presence* tasks ([Nature, food/alcohol ad classification](https://www.nature.com/articles/s41598-026-42426-x)), and systematic dietary-assessment work shows multimodal GPT is usable for identification but unreliable on portions without help ([Dietary Assessment with Multimodal ChatGPT, arXiv 2312.08592](https://arxiv.org/pdf/2312.08592)). Portion estimation improves materially with **reference objects in frame + chain-of-thought prompting** — a glasses pipeline rarely has a fiducial, so treat portions as rough.

**Gemini 2.5 Flash/Pro** 🟡. The [Gemini food evaluation paper (arXiv 2511.08215)](https://arxiv.org/abs/2511.08215) pairs an EfficientNet-B4 visual backbone (89.0% top-1) with Gemini for generation, scoring **9.2/10 on factual accuracy** of the *generated* nutrition/recipe text — but it explicitly finds the **visual stage is the bottleneck** ("Semantic Error Propagation": misclassifications cascade downstream). Gemini is strong on mass/volume reasoning but is known to occasionally **refuse** food/health prompts, which is disqualifying for an always-on passive capture loop.

---

## Open models (on-device candidates)

**Qwen2.5-VL (3B / 7B / 72B)** 🟡 — strong, but mind the license. Per the [Qwen2.5-VL release](https://qwenlm.github.io/blog/qwen2.5-vl/), it offers native bounding-box/point grounding with structured JSON output (ideal for "where is the food/cup in frame"), and the **3B is explicitly positioned for edge AI**, outperforming the prior-gen 7B. Egocentric reality check: a tuned Qwen2.5-VL pipeline scored only **~41.6% on the HD-EPIC egocentric VQA challenge** ([arXiv 2601.10228](https://arxiv.org/pdf/2601.10228)) — first-person, motion-blurred, partially-occluded frames are genuinely hard, and fine-tuning on [EPIC-KITCHENS](https://www.academia.edu/69881992/Rescaling_Egocentric_Vision_Collection_Pipeline_and_Challenges_for_EPIC_KITCHENS_100)/Ego4D is effectively mandatory for good results.

**⚠️ License correction (verified — overrides the seed):** the seed called Qwen2.5-VL "Apache-2.0." That is only true for the **7B-Instruct** ([Apache 2.0 per its model card](https://huggingface.co/Qwen/Qwen2.5-VL-7B-Instruct)). The **3B-Instruct ships under the non-commercial [Qwen Research License](https://huggingface.co/Qwen/Qwen2.5-VL-3B-Instruct/blob/main/LICENSE)** ("for non-commercial purposes only"), so the most on-device-friendly size is **not free to ship in a commercial product** without a separate Alibaba license. For a commercial on-device build, prefer **Qwen2.5-VL-7B (Apache 2.0)** quantized, or another permissively-licensed small VLM (e.g. Llama vision variants under the Llama Community License — note its own >700M-MAU clause).

---

## Specialized food / nutrition APIs

These win on **structured nutrition** and are the right layer-2 tool. The [January Food Benchmark (arXiv 2508.09966)](https://arxiv.org/abs/2508.09966) makes the case quantitatively: a **specialized model scored 86.2 overall, +12.1 points over the best general-purpose VLM configuration** on automated nutritional analysis.

| Provider | Coverage | On-device? | What it's best at | Cost (indicative) |
|---|---|---|---|---|
| [Passio Nutrition-AI](https://www.passio.ai/nutrition-ai) | **3.5M+ foods** (~2.3M visual) + 1M OCR labels | ✅ **Yes** — [on-device iOS/Android/RN/Flutter SDK](https://passio.gitbook.io/nutrition-ai/mobile-sdks/mobile-sdk-overview) | Real-time on-device recognition, barcode, nutrition-label OCR, volume; privacy (photos never leave device) | SDK license (enterprise); ~$0.05–0.10/meal equiv. |
| [LogMeal](https://logmeal.com/api/pricing/) | **1300+ dishes**, 35 micro/macro nutrients | 🔴 Cloud only | Dish-level recognition + portion estimation in 1 API credit/call | Tiered; 30-day / 200-query free trial |
| [Nutritionix](https://www.nutritionix.com/api) | Large branded/restaurant DB | 🔴 Cloud | **Natural-language + voice food logging** (great companion to glasses-derived captions), image recognition | Hacker (free) → $299/mo → $1,850+/mo enterprise |
| Google Cloud Vision / Clarifai | Generic labels, custom models | 🔴 Cloud (Clarifai offers edge) | Generic object labels; train your own food classifier | Per-1k-image pricing |

Passio is the standout because its **on-device path uniquely matches the passive, privacy-sensitive, always-on glasses use case** — no per-frame cloud round-trip, no photo egress. Nutritionix's natural-language logging is a strong *fusion partner*: feed it the VLM's caption ("a 16oz oat-milk latte") rather than a pixel buffer.

---

## Head-to-head summary

| Option | Food recog. | Portion/calorie | Activity recog. | Egocentric robustness | Latency | On-device | $/image |
|---|---|---|---|---|---|---|---|
| Claude Haiku 4.5 | High | Low–Med | High (captioning) | Med (prompt-dependent) | Fast | 🔴 Cloud | ~$0.0016 |
| Claude Opus 4.8 | High | Med | High | Med–High | Slower | 🔴 Cloud | ~$0.0080 |
| GPT-4o-class | High (~90% coarse) | Low–Med (needs reference obj) | High | Med | Fast | 🔴 Cloud | ~$0.001–0.003 |
| Gemini 2.5 Flash | High | Med (mass/vol) | High | Med | Fast | 🔴 Cloud | ~$0.0003+ |
| Qwen2.5-VL-7B | Med–High (tuned) | Low–Med | Med (tune on Ego4D) | Low–Med (~41.6% HD-EPIC) | Med | 🟡 7B quantized | ~free* (Apache 2.0) |
| Qwen2.5-VL-3B | Med (tuned) | Low | Low–Med | Low | Fast | ✅ Edge | 🔴 non-commercial license |
| Passio (SDK) | **High** (3.5M) | **Med–High** | 🔴 No | N/A (still-frame) | **Very fast (on-device)** | ✅ Yes | ~$0.05–0.10/meal |
| LogMeal | High (1300+) | Med (incl. portion) | 🔴 No | N/A | Med (cloud) | 🔴 No | trial then tiered |

\* "free" = no per-call fee, but you pay compute + must respect the model license.

---

## Recommended stack

A tiered pipeline that spends cloud dollars only when something interesting happens:

1. **On-device keyframe gating** — a tiny classifier (or Passio's on-device recognizer / a quantized Qwen2.5-VL-7B) runs on the glasses/phone to detect "is there food/a drink/an activity worth logging?" This drops 95%+ of frames before any cloud cost or photo egress, and keeps the passive-capture loop private.
2. **Captioning / detection** — on a gated keyframe, call **Claude Haiku 4.5** (~$0.0016/image, fast, flexible NL output, no refusal issues in testing) to produce a structured caption: items, count, coarse size, activity. Reserve **Claude Opus 4.8** for the chat-assistant reasoning turn that *fuses* the caption stream with Whoop/Oura HRV data ("5 coffees seen + HRV down 8 ms").
3. **Structured nutrition** — resolve the caption to grams/macros via **Passio** (on-device, privacy-preserving, 3.5M foods) for the core path, with **Nutritionix natural-language logging** as a fusion-friendly fallback (it takes the caption text directly).
4. **Activity** — neither food API helps here; use the VLM caption + the wearable's own motion/strain signal ([wearable device APIs](../02-wearables-health-data/20-wearable-device-apis.md)) rather than trying to infer exercise from pixels alone.

If a fully-offline commercial on-device VLM is required, use **Qwen2.5-VL-7B (Apache 2.0)** fine-tuned on EPIC-KITCHENS/Ego4D — **not** the 3B, whose Qwen Research License forbids commercial use.

---

## Bottom line

Recognition is a solved-enough problem in 2026; **quantification is not.** Build the perception layer as a cheap-keyframe → Claude Haiku caption → Passio/Nutritionix structured-lookup pipeline, and be honest in the product that calorie/macro numbers are *estimates*. The defensible, shippable wins are **counting and pattern-spotting over time** ("5 coffees," "you skipped lunch three days running") fused with biometrics — not lab-grade nutrition tracking, which no current vision model or API reliably delivers from a single egocentric frame.
