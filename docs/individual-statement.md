# Individual statement (one page, submit on D2L individual folder)

**Name / ID:** Awab Ahmed, 60104883  **Project:** UniPlace, solo (no teammates).

## My contribution
I carried out all roles of the project, using Claude as an AI assistant (see docs/ai-usage-log.md). Strategy and risk analysis: docs/test-strategy.md. Test design: docs/test-cases.md (66 cases in 3 primary modules, traceability matrix). Automation (drafted with AI assistance, run and checked by me on my computer): tests/api/test_engine.py (62 tests, Engine), tests/e2e/test_portal.py (13 tests, Portal), tests/performance/outbox_size.py, mock AI server for prompt capture, tests/ai-eval/run_eval.py (repeated-run AI test, which I ran with my own OpenRouter key). Defects: 46 reproduced and filed as GitHub issues #1 to #46: Engine E-01..E-14, Portal P-01..P-22, AI Assistant AI-01..AI-07, specification S-01..S-03 (techniques: BVA, equivalence partitioning, decision tables, state transitions, authorization testing, fault injection, load series, code review). Documents: final report, AI usage log. AI assistance is recorded in docs/ai-usage-log.md.


## Peer evaluation (confidential)
Not applicable: I worked alone.
