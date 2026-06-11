# Memory Architecture

*Status: research note — as of June 2026.*

How do we store a year of a person's life — every coffee the glasses saw, every HRV dip Whoop recorded, every "I'm lactose intolerant" they once said — so an LLM can reason over it on demand? This note maps the three storage primitives the problem actually needs (semantic vectors, a temporal fact graph, and durable user facts), evaluates the 2026 tools for each (pgvector/Pinecone/Weaviate/Chroma, Zep-Graphiti/Cognee, Mem0/Letta), and recommends a concrete hybrid. The honest headline: no single product stores all three streams well, and the **bi-temporal** requirement — separating *when something was true* from *when we recorded it* — is the part most "AI memory" tools get only partially right.

## The data has three shapes, not one

Our north-star query ("why do I feel jittery?" → "5 coffees this morning + HRV down 8 ms") forces us to retrieve across three fundamentally different kinds of memory. Conflating them into one store is the most common architectural mistake.

| Memory type | Example | Access pattern | Right primitive |
|---|---|---|---|
| **Event log** (episodic) | "Drank a latte, 8:42am, kitchen" (from glasses) | Semantic + time-range recall | Vector search over summaries + relational rows |
| **Time-series biometrics** | HRV 42ms → 34ms over the morning (Whoop) | Range scan, aggregation, anomaly | Columnar/time-series table (not vectors) |
| **Durable facts** | "Lactose intolerant", "resting HR baseline ~58" | Always-on, must be in context | Key-value / fact store + KG |

Biometrics are the trap: people reflexively want to embed everything, but a number like HRV=34 carries no semantic content worth vectorizing. It belongs in a time-series table you `JOIN` and aggregate, not an ANN index. Vectors are for the *event summaries* and *chat history*; the graph is for *relationships and causality hints*; the fact store is for *the handful of things that must never fall out of context*.

## Layer 1 — Vectors for semantic recall (RAG)

We embed natural-language **event summaries** ("morning: 5 espressos, skipped breakfast, 40-min walk") and retrieve them by similarity + metadata filter (user_id, time window) to ground the LLM. This is classic RAG; the only real decision is the store.

| Store | Type | Hybrid (BM25+vector) | Practical ceiling | Best fit for us |
|---|---|---|---|---|
| **[pgvector](https://github.com/pgvector/pgvector)** | Postgres extension | ✅ (with `tsvector`) | ~10–50M vectors single-node, 500M+ with Citus | ✅ Lowest friction — one DB for vectors, biometrics, and relational facts |
| **[Pinecone](https://www.pinecone.io/)** | Managed SaaS | 🟡 sparse-dense | Billions, auto-scale | Only if vector count blows past ~100M |
| **[Weaviate](https://weaviate.io/)** | OSS / managed | ✅ native BM25 | 1B+ clustered | If we need native hybrid + multi-tenant isolation at scale |
| **[Chroma](https://www.trychroma.com/)** | OSS, local-first | 🟡 experimental | ~5–10M | Prototyping only — plan to migrate off |

The decisive point for a single-user-history product: ✅ **pgvector keeps vectors, time-series, and durable facts in one transactional database**, so a single query can `JOIN` "the latte event" to "the HRV reading 90 minutes later." Pinecone and Chroma are vector-*only*, forcing a second store and a distributed join you'd otherwise get for free. [pgvector 0.8.0](https://www.postgresql.org/about/news/pgvector-080-released-2952/) (Oct 2024) specifically fixed the filtered-query weakness with **iterative index scans** (`hnsw.iterative_scan`) so a `WHERE user_id = ... AND ts > ...` no longer "overfilters" the HNSW results — exactly the per-user, time-bounded pattern we run constantly. ✅ Benchmarks put pgvector at ~5–30 ms p95 up to 10M vectors and the cheapest option below ~50M ([2026 comparison](https://www.groovyweb.co/blog/vector-database-comparison-2026)) — well above where a personal-history app lives for years. For raw biometric storage, [TimescaleDB hypertables](https://www.tigerdata.com/blog/refining-vector-search-queries-with-time-filters-in-pgvector-a-tutorial) sit in the same Postgres and handle the time-series compression/aggregation pgvector doesn't.

## Layer 2 — Temporal knowledge graph for time-aware facts

RAG retrieves *similar text*; it cannot answer "what was my caffeine **baseline** in March vs now" or "which foods **preceded** poor-recovery mornings." That needs a graph where facts carry time and supersede each other. This is where **[Zep / Graphiti](https://github.com/getzep/graphiti)** (20k+ stars, [arXiv 2501.13956](https://arxiv.org/html/2501.13956v1)) is the strongest 2026 option.

The load-bearing concept is **bi-temporal modeling**. Per [Zep's docs](https://www.getzep.com/ai-agents/temporal-knowledge-graph/), every edge carries two independent timelines:

- **Valid time** — when the fact was true *in the world* (`valid_from`, `valid_to`).
- **Ingestion/transaction time** — when *we* recorded it (`observed`, `recorded`).

This directly solves a problem our hardware creates: ✅ **the glasses often process footage late**. A lunch happened at 12:30 (valid time) but the on-device pipeline may emit the "ate pasta" fact at 3pm or after a Wi-Fi sync (ingestion time). Bi-temporality keeps that distinction, so retrieval is correct and the audit trail is honest. Crucially, when a fact changes, Graphiti **closes the old validity window instead of deleting** — "superseded facts are invalidated, not deleted," with **episode-level provenance** tracing each fact to its source. For us that means an old resting-HR baseline isn't overwritten; it's closed and queryable, so "your baseline drifted from 58 to 63 over six months" is a first-class query, not a lost history. Graphiti runs on Neo4j or FalkorDB and supports hybrid (semantic + keyword + graph) search.

**[Cognee](https://github.com/topoteretes/cognee)** is the adjacent option: an ECL (Extract → Cognify → Load) pipeline that builds a KG, plus a [**memify**](https://docs.cognee.ai/core-concepts/main-operations/memify) post-processing layer that enriches the graph via feedback loops (rated responses re-weight edges — "self-improving" memory). It's compelling but younger and less explicitly bi-temporal than Graphiti; 🟡 treat it as a fast-follow experiment, not the foundation.

## Layer 3 — Durable fact store (always-in-context truths)

A handful of facts must be available on *every* turn without a retrieval round-trip: intolerances, medication flags, baselines, stated goals. **[Mem0](https://github.com/mem0ai/mem0)** (~58k stars, [arXiv 2504.19413](https://arxiv.org/abs/2504.19413)) is the lightweight fit. It LLM-extracts salient facts from conversation, then runs an **ADD / UPDATE / DELETE / NOOP** consolidation against existing memories so contradictions resolve instead of piling up. Its paper reports **+26% over OpenAI's memory** on LOCOMO with **~91% lower p95 latency and >90% token savings** vs stuffing full context; a 2026 update claims 91.6 on LOCOMO. ✅ Mem0 supports pgvector/Qdrant/Pinecone backends and a graph mode — so it can sit *on top of* Layer 1 rather than adding new infrastructure.

The heavier alternative is **[Letta / MemGPT](https://www.letta.com/)** (~22k stars), a full "agent OS" with an in-context / recall / archival hierarchy the model self-edits, plus [**sleep-time compute**](https://www.letta.com/blog/sleep-time-compute) that reorganizes memory during idle periods using a slower model off the user's critical path. Letta is powerful but opinionated — it wants to own the whole agent loop. 🟡 For a product whose moat is the *fusion reasoning*, adopting Letta wholesale risks ceding architectural control; its sleep-time pattern, however, is worth borrowing (run nightly "memify"-style consolidation of the day's events into durable facts).

## Recommended architecture

**Postgres (pgvector + TimescaleDB) as the system of record, a temporal KG (Graphiti) for relations/causality, and a Mem0-style fact layer on top of the same Postgres.** One database owns the data; specialized layers add semantics.

```
                         ┌──────────────────────────────┐
   glasses events ──┐    │      Chat Assistant (LLM)     │
   (food/activity)  │    │  "5 coffees + HRV −8ms → ..." │
                    │    └───────────────┬──────────────┘
  Whoop/Oura/Fitbit │           context  │  retrieval
   biometrics ──────┤        assembly    ▼
                    │   ┌────────────────────────────────────┐
   user statements  │   │   RETRIEVAL / FUSION ORCHESTRATOR   │
   ("lactose...") ──┘   └───┬───────────┬──────────────┬─────┘
                            │           │              │
              ┌─────────────▼──┐  ┌─────▼───────┐  ┌───▼──────────────┐
              │  L1 VECTORS    │  │ L2 TEMPORAL │  │ L3 DURABLE FACTS │
              │  pgvector      │  │ KG: Graphiti│  │ Mem0 (on pgvector)│
              │  event summ.   │  │ bi-temporal │  │ intolerances,    │
              │  + chat (RAG)  │  │ edges,causal│  │ baselines, goals │
              └───────┬────────┘  └─────┬───────┘  └───────┬──────────┘
                      │                 │ (Neo4j/FalkorDB) │
              ┌───────▼─────────────────▼──────────────────▼──────────┐
              │   POSTGRES  (pgvector + TimescaleDB hypertables)       │
              │   raw biometrics time-series · event rows · vectors    │
              └────────────────────────────────────────────────────────┘
                      ▲  nightly "sleep-time" job: summarize day's
                      └─ events → embed (L1), update facts (L3),
                         write bi-temporal edges (L2)
```

**Why this shape:**
- ✅ **One transactional store** means the signature fusion query — join a glasses event to the biometric reading minutes later — is a SQL `JOIN`, not a cross-service orchestration. This is the single biggest reason to anchor on Postgres.
- ✅ **Biometrics stay as time-series, not vectors.** Numbers get aggregated/range-scanned; only summaries and chat get embedded.
- ✅ **Bi-temporality is non-negotiable** for late-processing glasses and drifting baselines. Get it from Graphiti rather than reinventing valid-time/ingest-time edges.
- ✅ **Fact layer reuses existing infra.** Mem0 on pgvector adds a consolidation behavior, not a new database.
- 🟡 **Start lean:** ship Layers 1 + 3 (pgvector + Mem0) for the MVP; the temporal KG earns its complexity only once "trend/causality over time" questions become core. Don't pay graph-DB ops cost on day one.

## Bottom line

Build on **Postgres + pgvector + TimescaleDB** as the durable spine, layer **Mem0** for always-in-context user facts, and add **Graphiti's temporal KG** when time-aware causality becomes a headline feature — not before. Avoid the two traps: embedding raw biometrics (they're time-series, not semantics) and adopting a heavyweight agent-OS (Letta) that takes the fusion loop out of your hands. The genuinely hard, differentiating problem isn't the vector store — it's **bi-temporal correctness** for late-arriving glasses data and superseded baselines, which is exactly why a Graphiti-style layer, not raw RAG, is what makes "your baseline drifted over six months" answerable. Related: [aggregator platforms](../02-wearables-health-data/21-aggregator-platforms.md) for the biometric feed, and [wearable device APIs](../02-wearables-health-data/20-wearable-device-apis.md) for raw stream shapes.
