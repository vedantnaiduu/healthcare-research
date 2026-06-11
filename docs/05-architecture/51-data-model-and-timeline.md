# Data Model & Unified Personal Health Timeline

*Status: research note — as of June 2026.*

This note specifies the concrete data model that joins the glasses' visual event log to the wearables' biometric streams into one queryable personal timeline. It defines the core entities, commits to a **bi-temporal** model (separating *when something was true* from *when we recorded it*) because both glasses and wearables report late and baselines drift, and shows how a single Postgres-anchored schema serves both semantic retrieval (pgvector) and time-range queries (TimescaleDB). It is the storage contract under the [lifelogging pipeline](../03-ai-ml/31-lifelogging-pipeline.md), the [memory architecture](../03-ai-ml/32-memory-architecture.md), and the [biometric data model](../02-wearables-health-data/22-biometric-data-model.md).

## Design principles

Three commitments from the sibling notes drive every table:

- **One transactional store.** The signature fusion query — join a "coffee" event to the HRV reading minutes (or a night) later — should be a SQL `JOIN`, not a cross-service orchestration. Postgres + pgvector + TimescaleDB owns the data; specialized layers (Graphiti KG, Mem0) sit on top per the [memory architecture](../03-ai-ml/32-memory-architecture.md).
- **Biometrics are time-series, not vectors.** A number like `HRV=34` carries no semantic content worth embedding. Only *event summaries* and *chat* get vectorized; raw biometrics get range-scanned and aggregated, always compared to the user's own rolling baseline, never a population threshold (see [biometric data model](../02-wearables-health-data/22-biometric-data-model.md)).
- **Bi-temporality is non-negotiable.** Glasses process footage late; wearables emit overnight summaries hours after the fact; baselines change. We *close* old facts, we do not delete them.

## Core entities

| Entity | Grain | Purpose | Key relationships |
|---|---|---|---|
| **User** | 1 row | Account, timezone, connected devices | parent of everything |
| **UserFact / Baseline** | 1 row per fact-version | Durable, bi-temporal facts: caffeine sensitivity, HRV baseline, intolerances, goals | `user_id`; superseded by newer versions |
| **CaptureFrame** | 1 row per selected keyframe | Surviving keyframe after on-device dedup; raw evidence | `user_id`; referenced by `DetectedItem`, `Event.evidence` |
| **DetectedItem** | 1 row per detection | A labeled object/text in a frame (espresso cup, "BLUE BOTTLE" OCR) | `frame_id`, rolls up into `Event` |
| **Event** | 1 row per episode | meal/coffee/workout/commute/etc. with start/end, type, items, source, confidence | `user_id`; aggregates `DetectedItem`s; embedded summary |
| **BiometricSample** | time-series row | metric+value+unit+timestamp+device (HRV, RHR, strain, glucose) | `user_id`, `device_id`; TimescaleDB hypertable |
| **BiometricDailyScore** | 1 row per user-day-source | recovery/readiness/sleep score, decomposable to inputs | `user_id`, `device_id` |
| **ChatMessage** | 1 row per turn | conversation history; embedded for RAG | `user_id`; may cite `Insight`s |
| **Insight** | 1 row per generated insight | a correlation/answer linking `Event`s + biometrics | `user_id`; FKs to source events & samples |

## The bi-temporal model (and why it matters here)

Every fact-shaped row (`UserFact/Baseline`, `Event`, `Insight`) carries **two independent timelines**, following Zep/Graphiti's bi-temporal pattern:

- **Valid time** — when the fact was true *in the world*: `valid_from`, `valid_to` (`NULL` = still true).
- **Ingestion time** — when *we* recorded it: `observed_at`, `recorded_at`.

Why this is load-bearing for *this* product specifically:

1. **Glasses report late.** A coffee happened at 08:12 (`valid_from`), but the on-device pipeline may only emit the "espresso drink" event at 11:30 after a Wi-Fi sync (`observed_at`). Storing both keeps retrieval correct ("what did I drink this morning") and the audit trail honest.
2. **Wearables are overnight summaries.** Whoop's single weighted HRV value for last night arrives minutes-to-hours after wake; its `valid_from` is the sleep window, its `observed_at` is the morning sync. The assistant must reason about the night the value *describes*, not the moment it *landed*.
3. **Baselines drift — close, don't delete.** When the HRV baseline moves from 58 to 63 ms over six months, we do not overwrite. We set `valid_to` on the old version and insert a new one. "Your resting-HR baseline drifted from 58 to 63 over six months" then becomes a first-class query, and any past `Insight` still references the baseline that was valid *at the time it was generated*.

Practically: never `UPDATE` a fact's value in place. **Close the old row** (`valid_to = now`) and **insert** the new version. Time-range and "as-of" queries filter on `valid_*`; replay/debugging and "what did we know when" filter on `recorded_*`.

## Example records

**(a) A detected-coffee `Event`** — glasses-sourced, processed late:

```json
{
  "event_id": "evt_2026-06-09T08:12-coffee-01",
  "user_id": "u_8821",
  "type": "coffee",
  "valid_from": "2026-06-09T08:12:30-07:00",
  "valid_to":   "2026-06-09T08:14:10-07:00",
  "observed_at": "2026-06-09T11:31:04-07:00",
  "recorded_at": "2026-06-09T11:31:05-07:00",
  "items": [{"label": "espresso drink", "container": "to-go cup", "count": 1}],
  "evidence": {"keyframes": ["kf_0412","kf_0413"], "ocr": ["BLUE BOTTLE"],
               "caption": "a paper coffee cup on a café counter"},
  "source": "glasses",
  "confidence": 0.86,
  "summary_text": "Morning espresso (Blue Bottle), to-go cup, ~8:12am",
  "embedding": "<vector(1536) in pgvector>"
}
```

**(b) An HRV `BiometricSample`** — one weighted overnight value (Whoop):

```json
{
  "sample_id": "bs_99312",
  "user_id": "u_8821",
  "metric": "hrv_rmssd",
  "value": 34.0,
  "unit": "ms",
  "ts": "2026-06-09T05:48:00-07:00",
  "valid_window": "overnight",
  "device": "whoop",
  "measurement_window": "weighted_last_sws",
  "observed_at": "2026-06-09T07:02:11-07:00",
  "baseline_28d": 42.0,
  "delta_vs_baseline": -8.0
}
```

**(c) A daily recovery `BiometricDailyScore`** — decomposable to inputs:

```json
{
  "score_id": "ds_2026-06-09_u8821_whoop",
  "user_id": "u_8821",
  "score_type": "recovery",
  "value": 41,
  "scale": "0-100",
  "for_date": "2026-06-09",
  "device": "whoop",
  "inputs": {"hrv_rmssd": 34.0, "rhr": 61, "sleep_h": 5.1, "resp_rate": 15.2, "skin_temp_dev": 0.3},
  "observed_at": "2026-06-09T07:02:12-07:00"
}
```

**(d) A generated `Insight`** — links the coffees to the HRV drop:

```json
{
  "insight_id": "ins_4471",
  "user_id": "u_8821",
  "question": "why do I feel jittery?",
  "answer_text": "You had 3 coffees before noon (glasses), the last at 11:40. Your overnight HRV came in at 34 ms, ~8 ms below your 28-day baseline, and Recovery is 41%. Caffeine + a 5.1h night is the most likely driver.",
  "linked_events": ["evt_2026-06-09T08:12-coffee-01","evt_2026-06-09T10:05-coffee-02","evt_2026-06-09T11:40-coffee-03"],
  "linked_samples": ["bs_99312"],
  "linked_scores": ["ds_2026-06-09_u8821_whoop"],
  "confidence": 0.72,
  "caveat": "Daytime HRV is not captured; the cited drop is last night's value, and acute caffeine→HRV effects are dose/timing-dependent.",
  "valid_from": "2026-06-09T12:05:00-07:00",
  "recorded_at": "2026-06-09T12:05:00-07:00",
  "embedding": "<vector(1536) in pgvector>"
}
```

Note the `caveat` field is mandatory and is generated from the [biometric data model](../02-wearables-health-data/22-biometric-data-model.md)'s honesty constraints — the assistant must not surface last-night HRV as if it were a live, moment-of-jitter reading.

## Embeddings, semantic retrieval, and time-range queries

Embeddings live **in the same Postgres** via [pgvector](https://github.com/pgvector/pgvector). We embed three things only: `Event.summary_text`, `ChatMessage` content, and `Insight.answer_text` — each stored in a `vector` column (e.g. `vector(1536)`) on its own table with an **HNSW** index. Raw `BiometricSample` rows are never embedded; they sit in **TimescaleDB hypertables** for compression and range aggregation.

The timeline supports two query shapes from one store:

- **Semantic retrieval (RAG):** ANN search on the embedding column, filtered by `user_id` and a `valid_from` window. pgvector 0.8.0's `hnsw.iterative_scan` makes the `WHERE user_id = ... AND valid_from BETWEEN ...` pattern accurate (no overfiltering) — exactly our per-user, time-bounded access pattern.
- **Time-range / aggregation:** ordinary SQL over the hypertable — `time_bucket`, window functions, `delta_vs_baseline` rollups — and `JOIN`s from `Event` to `BiometricSample`/`BiometricDailyScore` on `user_id` + a time predicate.

The fusion query is therefore one statement: retrieve the morning's coffee `Event`s by semantic+time filter, `JOIN` the overnight HRV `BiometricSample` and the day's `BiometricDailyScore`, and hand the rows to the LLM. A nightly "sleep-time" job summarizes the day's events → embeds them (vectors), updates durable `UserFact/Baseline` rows (closing superseded ones), and writes bi-temporal edges if/when the Graphiti KG layer is added.

## ER-style sketch

```
                        ┌──────────────┐
                        │     User     │
                        └──────┬───────┘
        ┌──────────────┬───────┼────────────┬───────────────┬─────────────┐
        │              │       │            │               │             │
        ▼              ▼       ▼            ▼               ▼             ▼
┌───────────────┐ ┌─────────┐ ┌──────────────┐ ┌────────────────────┐ ┌──────────┐
│ UserFact /    │ │  Event  │ │BiometricSample│ │BiometricDailyScore │ │ChatMessage│
│ Baseline      │ │ (bi-tmp)│ │ (TS hypertable)│ │ (recovery/readiness)│ │  (vector) │
│ (bi-temporal) │ │ +vector │ │ metric/val/dev │ │ inputs{hrv,rhr,...} │ └─────┬────┘
└───────────────┘ └────┬────┘ └───────┬───────┘ └─────────┬──────────┘       │
                       │ aggregates    │                  │                  │
                       ▼               │                  │                  │
                ┌──────────────┐       │                  │                  │
                │ DetectedItem │       │                  │                  │
                └──────┬───────┘       │                  │                  │
                       │ in            │                  │                  │
                       ▼               │                  │                  │
                ┌──────────────┐       │                  │                  │
                │ CaptureFrame │       │                  │                  │
                └──────────────┘       │                  │                  │
                                       │                  │                  │
                       ┌───────────────┴──────┬───────────┴──────────────────┘
                       ▼                       ▼
                ┌──────────────────────────────────────┐
                │            Insight (vector)           │
                │ links Events + Samples + Scores →      │
                │ answer_text + confidence + caveat      │
                └────────────────────────────────────────┘
```

## Bottom line

Anchor on **Postgres (pgvector + TimescaleDB)** with `User` at the root; model glasses output as `CaptureFrame → DetectedItem → Event`, wearables as `BiometricSample` (time-series) plus daily `BiometricDailyScore`, and store the assistant's reasoning as `Insight` rows that FK back to their evidence. Make every fact-shaped table **bi-temporal** (`valid_*` vs `*_at`) so late-arriving captures, overnight summaries, and drifting baselines are all correct and auditable — close old versions, never delete. Embed only summaries, chat, and insights in pgvector; keep biometrics as range-scannable time-series — so one `JOIN` answers "5 coffees this morning + HRV down 8 ms vs your baseline."
