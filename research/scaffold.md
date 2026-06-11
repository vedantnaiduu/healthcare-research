# Scaffold — dual light-tier run (manual orchestration)

> Note: skills were installed mid-session, so Skill-tool invocation is unavailable; orchestrator (Opus) executes step procedures inline per SKILL.md files, using the hyperresearch CLI for fetch/vault. Tier gate respected.

## Run 1
- vault_tag: meta-dat-capture-09bc22
- query_file: research/query-meta-dat-capture-09bc22.md
- modality: collect (enumerative: capabilities/constraints with named fields; evidence-ranked)
- tier: light (bounded factual question about a specific SDK's permissions; no dialectical thesis required)
- response_format: structured
- Decomposition:
  1. What capture APIs exist (camera, mic, streaming session model)?
  2. Can a session be opened programmatically (no user tap)? Background execution model?
  3. Hardware/firmware constraints (LED, session length, concurrent streams)?
  4. Policy constraints (review, allowed use cases, health data)?
  5. What do developers report in practice (issues, forums, blog posts)?
- Source plan: wearables.developer.meta.com docs (getting-started, core-concepts, API refs, policy) + facebook/meta-wearables-dat-{ios,android} READMEs/samples/issues + independent dev reports.

## Run 2
- vault_tag: wellness-samd-boundary-5c8142
- query_file: research/query-wellness-samd-boundary-5c8142.md
- modality: synthesize (boundary definition + application to our product)
- tier: light (bounded regulatory-analysis question; well-documented primary guidance exists)
- response_format: structured
- Decomposition:
  1. US: FDA General Wellness guidance — low-risk criteria; 21st Century Cures §3060 software exclusions.
  2. US: what makes software SaMD/device — intended use, disease claims, CDS guidance 4-factor test.
  3. Enforcement precedent: WHOOP BP warning letter 2025; Apple Watch AFib De Novo split strategy.
  4. EHR-linkage question: does writing/reading FHIR data change device status?
  5. EU: MDR Rule 11, AI Act emotion-recognition prohibition + medical exemption.
  6. Application: which of our features cross the line; claim-language guardrails.
- Source plan: FDA guidance PDFs (General Wellness, CDS final 2022), FDA warning letter (WHOOP), legal analyses, EU MDR/AI Act texts/analyses.
