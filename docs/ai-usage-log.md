# AI usage log

Tool: Claude (Anthropic), used as an assistant for planning, test code generation, code reading and drafting. I worked alone. Dates 29-30/11/2026.
Rule I followed: nothing is filed as a defect or written into the report unless it was reproduced on a running system or confirmed in the source code.

| # | Date | Task | What I asked / AI produced | Decision | Verification and reflection |
|---|---|---|---|---|---|
| 1 | 29/11 | Understand the brief | Read the requirements, rubric, template; summary of deliverables | Kept | Cross-checked with the rubric, R5 weights defects by severity |
| 2 | 29/11 | Test planning | Risk table and choice of 3 primary modules | Modified | I accepted the modules, changed priorities (security before UI) |
| 3 | 29/11 | pytest tests for the Engine | About 60 tests with BVA | Modified | Executed; 20 fail, each failure reproduced by hand with curl, and compared with the OpenAPI contract |
| 4 | 29/11 | Portal HTTP tests | CSRF-aware helper and 12 defect tests | Modified | Fixed redirect URLs, cleanup after the tests; ran from reset |
| 5 | 29/11 | Code review of the Portal | List of suspicious checks (access guard, cache, utext) | Kept, then verified | Every item either reproduced through the UI/HTTP or marked "not reproduced" in defects.md section D |
| 6 | 29/11 | Mock AI server | Local OpenAI-compatible server to capture prompts and simulate slow/invalid answers | Kept | Confirmed the captured body contains name, number, GPA |
| 7 | 29/11 | Defect drafts | Issue texts with steps, expected, actual | Modified | Re-ran steps; removed claims I could not reproduce |
| 8 | 29-30/11 | Docs and report | Draft strategy, test cases, report | Modified | Rewritten in my words where needed, numbers checked against the test run |

## Rejected AI output
- A candidate defect that offer deadlines were wrong was dropped (not confirmed, depends on setting).
- Initial claims about the AI Assistant quality over repeated runs were rejected: they need a real model; only prompt and code-level findings are reported.
- A suggestion to kill processes with `pkill -f` broke the sandbox shell; replaced with port-based commands.

## Reflection
AI was fast at generating boundary tests and reading unfamiliar code, and it found issues I would have missed (cache keys, `utext`). Its weaknesses: it sometimes asserted behaviour that the running system did not show, and it cannot judge business severity. Therefore every defect needed a reproduction and my own severity decision. I would not use AI output for the grade-relevant claims without running them.

[TODO before submission: add your own entries (what you personally ran or changed) and delete anything that is not true for you.]
