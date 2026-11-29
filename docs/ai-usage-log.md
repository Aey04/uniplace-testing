# AI usage log

Member: Awab Ahmed (60104883), solo project. Tool: Claude (Anthropic), used through Claude Code in the Claude app, 29/11/2026 to 30/11/2026.
Rule: a defect or a number is used only if it was reproduced by running the system or confirmed in the source code.

| Date | Member | Tool and model | Purpose | Prompt summary | Kept | Modified (how) | Rejected (why) |
|---|---|---|---|---|---|---|---|
| 29/11 | Awab | Claude | Understand the brief and plan the work | Gave the Instructions, Requirements, Rubric and template; asked for all deliverables for a solo student | Deliverable list, module choice, plan | Order of work (Engine and security first) | A UI-first plan (low risk) |
| 29/11 | Awab | Claude | Engine tests | Asked for black-box tests of the Engine contract with boundary values | 62 pytest tests (tests/api) | Claude ran probes and corrected tests to match the contract; on 30/11 I ran them on my own computer: 20 failed, 42 passed, same as Claude's run | Expected values that the contract does not state |
| 29/11 | Awab | Claude | Portal tests and code review | Asked for HTTP tests of the Portal and a review of the source for access control, caches, validation | 13 tests (tests/e2e), list of suspicious code | Suspicions were turned into tests or manual steps; I ran `test_USR_05_recruiter_cannot_edit_other_company_posting` myself: failed as expected | 7 suspicions that could not be reproduced (docs/defects.md, section D) |
| 29/11 | Awab | Claude | AI Assistant tests | Asked for a local mock AI provider that records prompts and returns bad or slow answers | Mock provider and findings AI-01 to AI-06 | Claude ran the mock scenarios in its own environment. I did **not** rerun the mock; I checked AI-01 in the source code (PromptBuilder.java line 43) | Repeated live-model tests (no provider key) |
| 29/11 | Awab | Claude | Defect drafts | Asked for issue-ready defect texts with steps, expected and actual results | 42 drafts (docs/defects.md, issues/); on 30/11 I reviewed the Requirements myself with Claude and filed 3 specification defects (#43 to #45) | I reproduced the critical ones in the browser (#15 IDOR, #17 document download, #18 XSS, #19 Engine down) and took the screenshots; the others were reproduced by Claude's scripts | Claims that the running system did not show |
| 29/11-30/11 | Awab | Claude | Documents | Asked for strategy, test cases, report, statement, outline | Structure and content | I replaced placeholders with my name, issue numbers and my own vendor-test and coverage numbers (147/147, JaCoCo) | Statements about Git pull requests (I pushed to main) |
| 30/11 | Awab | Claude | Setup and repository | Asked for help with Java and Python installation, running tests, and pushing to GitHub | Commands for Windows | Claude pushed the commits to my repository and created the labels and the 42 issues through the GitHub API on my request; I took over the evidence screenshots and attached them | |
| 30/11 | Awab | Claude | Repeated-run test of the AI Assistant | Asked for a script that runs the Portal prompt on the ai-eval letters 5 times and checks the properties | tests/ai-eval/run_eval.py | I created my own OpenRouter key and ran the script on my computer (8 letters x 5 runs, 40 calls); I read the results and Claude wrote them into docs/ai-experiment.md and issue #46 | A full 20-letter run (quota of about 50 requests a day) |

## Rejected AI output (summary)
- A suspected offer-deadline defect was dropped (not confirmed).
- Claims about repeated-run stability of the AI Assistant were dropped (no provider key; not tested).
- A process-killing command that broke Claude's sandbox shell was replaced by a port-based command.

## Reflection
The AI was fast at generating boundary tests and reading the source code, and it found defects that a manual test would probably miss (cache keys, `th:utext`, caches ignoring input). Its weakness was claiming behaviour that the running system did not show, so every defect needed a reproduction. The severity levels were proposed by the assistant and I reviewed and accepted them; the instructor confirms them. The commits and the issues were created by the AI assistant under my account on my instruction; the evidence screenshots and the local test runs were done by me. The AI Assistant was tested with one free model only (OpenRouter); its answers varied by up to 15 points, so single runs are not enough.
