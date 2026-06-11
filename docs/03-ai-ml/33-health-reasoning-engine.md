# Health Reasoning Engine

*Status: research note — as of June 2026.*

This note specifies how the assistant actually answers *"why do I feel X?"* by fusing passive glasses-captured context (food, drinks, activity) with wearable biometrics (HRV, resting HR, recovery, strain, sleep — see [wearable APIs](../02-wearables-health-data/20-wearable-device-apis.md) and [aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md)). The honest bottom line up front: a credible engine is buildable today, but only as a **layered** system — cheap statistics for the numbers, an LLM-with-code for the narrative, and causal claims that are gated behind heavy caveats. Raw LLMs cannot do this reliably alone; the published state of the art only works because it offloads arithmetic to a Python runtime and grounds language in retrieved data.

## The question, decomposed

"Why do I feel jittery?" is three sub-questions wearing one coat:

1. **What changed in my data?** (descriptive) — HRV down 8 ms vs. baseline, resting HR up, sleep latency longer.
2. **What in my logged context co-moves with that?** (associative) — 5 coffees seen by the glasses this morning.
3. **Did the coffee cause the change?** (causal) — the hard one, and the one users actually mean.

Each maps to a different technique with very different reliability. Conflating them is the main way these products lie.

## Three reasoning layers compared

| Layer | Technique | What it answers well | Cost / latency | Failure mode | Honesty status |
|---|---|---|---|---|---|
| **1. Statistical correlation** | Pearson / Spearman over daily logs (Pandas) | "Caffeine days *associate* with lower next-morning HRV (ρ = −0.41)" | Milliseconds, deterministic | Spurious correlations, confounding, multiple-comparisons inflation | ✅ Reliable as *association*, never causation |
| **2. Causal inference** | Causal graphs + [DoWhy](https://arxiv.org/pdf/2011.04216) / EconML estimators | "Estimated effect of evening caffeine on deep sleep, adjusting for stress/exercise" | Seconds; needs a hand-built DAG | Unmeasured confounders (the glasses don't see everything), no randomization | 🟡 Only defensible for a few *pre-validated* relationships |
| **3. LLM narrative reasoning** | ReAct + code-execution grounded in retrieved data + literature (RAG) | Plain-language synthesis: "your 5 coffees likely explain the jitter, and your HRV agrees" | 1–10 s, $; non-deterministic | Hallucinated numbers, fabricated citations, false confidence | ✅ Good *with tools*; 🔴 unsafe raw |

### Why Layer 1 alone is not enough — and why Layer 3 alone is dangerous

Correlation gives you a defensible number but no story a user understands, and it silently breaks on confounders. The classic warning is exactly our domain: noisy lifestyle confounders are why researchers keep flip-flopping on "is coffee good for you" ([observational causal-inference review, PMC 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11684594/)).

The LLM is the opposite failure: great prose, untrustworthy arithmetic. Asked to compute a 30-day HRV trend from a raw table in-context, base LLMs are wrong most of the time. In the PHIA evaluation, a pure text-based numerical-reasoning agent scored only **22%** on objective queries — versus **84%** when the same model was allowed to *write and run Python* ([PHIA, arXiv 2406.06464](https://arxiv.org/html/2406.06464v3); published in [Nature Communications, Jan 2026](https://www.nature.com/articles/s41467-025-67922-y)). The lesson is blunt: **never let the LLM do the math.**

## The PHIA-style pattern: ReAct + code execution ✅

PHIA ("Personal Health Insights Agent," Google) is the most directly relevant published architecture and should be the template for Layer 3. It runs the **ReAct** loop:

- **Thought** — plan: "I need this user's HRV for the last 7 days and a baseline."
- **Act** — call a tool: a **Python/Pandas runtime** for the numbers, or **web search** for domain knowledge.
- **Observe** — read the tool output back into context, then loop until ready to answer.

Reported results (650-hour expert evaluation, Gemini-class model):

| Agent variant | Objective query accuracy | Open-ended favorable rating |
|---|---|---|
| Numerical reasoning (text only, no tools) | 22% | — |
| Code generation (single-shot, no iteration) | 74% | baseline |
| **PHIA (ReAct + iterative code + search)** | **84%** | **83% rated favorable**, ~2× as likely to earn the top quality rating |

The takeaway PHIA states explicitly: numbers produced by executed code "are factual and reliably maintain arithmetic precision," which raw token-generation does not. Google's follow-on [Personal Health Agent (PHA)](https://arxiv.org/abs/2508.20148) generalizes this into a multi-agent system whose **Data Science agent** does exactly the time-series tool-use job (and even there, expert scores only reached ~75.6% with critical data-handling errors at 11% — a useful reality check on the ceiling). Academic precursors [PhysioLLM (MIT, arXiv 2406.19283)](https://arxiv.org/abs/2406.19283) and Personal Health LLM make the same architectural bet: a statistics layer feeds an LLM, not the other way around.

## Worked example: caffeine → HRV / HR / sleep, end to end

User, 4 p.m.: *"Why do I feel wired and why won't I wind down?"*

1. **Retrieve (deterministic):** Glasses log = 5 coffees (last at 14:30, ~400 mg total). Whoop = resting HR +6 bpm, HRV −8 ms vs. 30-day baseline.
2. **Layer 1 — code-executed stats:** Pandas computes today's caffeine load and the z-score of HRV/HR deltas vs. the user's *personal* baseline. (Personal baselines matter: individual caffeine sensitivity varies by genetics/metabolism, so population thresholds mislead.)
3. **Layer 3 — RAG-grounded narrative:** The agent retrieves curated literature, e.g. a [dose/timing RCT (SLEEP, 2025)](https://academic.oup.com/sleep/article/48/4/zsae230/7815486): 400 mg taken 4 h before bed cut total sleep by ~50.6 min, delayed onset by ~14.2 min, and suppressed deep (N3) sleep by ~29.7 min; caffeine half-life is ~3–6 h. It combines that with the [HRV meta-analysis (PMC, 2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11284693/) showing caffeine's sympathetic activation can depress HRV for hours.
4. **Answer (grounded, hedged):** *"You've had ~400 mg of caffeine, the last cup ~90 minutes ago. Your HRV is down 8 ms and resting HR up 6 bpm versus your normal — a pattern consistent with caffeine's stimulant effect. With its 3–6 h half-life, roughly half is still active at bedtime, which research links to less deep sleep. This is an association from your own data, not a diagnosis."*
5. **Layer 2 (optional, offline):** Only after weeks of logs, a pre-built DoWhy DAG (caffeine → HRV, with sleep, exercise, stress as modeled confounders) can estimate a *personal* effect size — surfaced as "your data suggests," never as proven cause.

Note what the engine never does: it doesn't invent the −29.7 min figure (it's retrieved and cited), and it doesn't compute the HRV delta in its head (Pandas does).

## Causal inference: why Layer 2 stays cautious 🟡

[DoWhy](https://www.microsoft.com/en-us/research/blog/dowhy-a-library-for-causal-inference/) makes the four-step pipeline (model → identify → estimate → refute) tractable, including placebo and added-confounder robustness tests. But the core obstacle is structural, not tooling: our data is **observational**, there is no randomization, and the glasses see only *some* confounders. Stress, illness, alcohol the camera missed, and dehydration all move HRV. So Layer 2 is appropriate for a *small curated set* of well-studied relationships (caffeine, alcohol, late meals, exercise timing) presented as effect *estimates with sensitivity caveats* — not as an open-ended "prove why I feel X" engine.

## Hallucination risk and the mitigation stack

The risk is real and quantified. LLMs fabricate medical references at high rates — **28.6%** for GPT-4 and **91.4%** for Bard in a systematic-review reference test ([JMIR, 2024](https://www.jmir.org/2024/1/e53164)) — and in mental-health citation work nearly **two-thirds** of citations were fabricated or inaccurate ([PMC, 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12658395/)). On open clinical generation, error/hallucination rates well above 50% are common without guardrails. Mitigations, in priority order:

1. **RAG over a *curated*, versioned corpus** — physiology references and the user's own data, not the open web. Retrieve numbers and citations; forbid the model from minting either. The [healthcare-guardrails work (arXiv 2409.17190)](https://arxiv.org/html/2409.17190v1) recommends retrieval rails into trusted sources (PubMed, FDA) plus input guards (Llama Guard) and NeMo Guardrails.
2. **Tool-grounded numbers** — every figure traces to executed code (Layer 1), never free-generated. This is the single biggest reliability lever (the 22% → 84% jump above).
3. **Uncertainty quantification / confidence** — verbalized confidence and self-consistency sampling are better calibrated than raw log-probs and can trigger selective retrieval or a "not sure" response ([UQ survey, arXiv 2503.15850](https://arxiv.org/html/2503.15850)).
4. **Cross-model verification (LLM-checks-LLM)** — a second model audits the first's claims against retrieved evidence before display; multi-agent consistency checks improve medical calibration ([arXiv 2603.24481](https://arxiv.org/pdf/2603.24481)).
5. **Persistent, non-dismissible disclaimers** and a hard policy: surface *associations and possibilities*, never **diagnose** (🔴 against policy) — see [market & regulatory](../04-market-and-regulatory/) for the wellness-vs-medical-device line.

## Recommended architecture

```
Glasses context ─┐
                 ├─► Normalized daily log (store)
Wearable biom. ──┘            │
                              ▼
        Layer 1: Pandas stats engine  ── correlations, baselines, deltas (deterministic)
                              │  (numbers + curated literature via RAG)
                              ▼
        Layer 3: ReAct agent (Thought→Act:run code/search→Observe)
                              │  ── narrative grounded ONLY in retrieved values
                   ┌──────────┴──────────┐
                   ▼                      ▼
        Cross-model verifier      Uncertainty / confidence gate
                   │                      │
                   └──────────┬───────────┘
                              ▼
        Layer 2 (optional, offline): DoWhy on a curated relationship set
                              ▼
              Answer + confidence + persistent disclaimer
```

## Bottom line

- **Build the layered stack, not a monolithic LLM.** Statistics for facts, LLM for language, causal inference only where pre-validated. ✅
- **Adopt the PHIA ReAct + code-execution pattern as the core of Layer 3.** It is the published path from 22% to 84% reliability on the exact numeric questions this product asks. ✅
- **Treat causation as a feature you ration, not a default.** Observational data plus partial sensing makes broad causal claims indefensible; ship effect *estimates* for a few well-studied behaviors with explicit caveats. 🟡
- **Hallucination is the existential risk.** RAG over curated sources, tool-grounded numbers, uncertainty gating, cross-model verification, and never-diagnose disclaimers are non-negotiable, not polish.

The differentiator is not a smarter model — it is the *plumbing* that keeps a capable model honest about a user's own two data streams.
