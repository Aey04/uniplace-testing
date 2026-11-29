# Presentation outline (solo: about 4 + 2 minutes; check the exact time with the instructor)
1. Understanding and strategy (1 slide): Portal + Engine diagram, risk table, 3 modules, techniques.
2. Process: Git history screenshot (commits, PRs), templates, labels, what changed (Engine first; vendor tests run locally).
3. Results: table of suites (62 API tests 42/20, 13 Portal tests 12 fail 1 manual, 66 test cases incl. 14 white-box, vendor tests 147/147 pass, JaCoCo 51% instructions total, service layer 71%/52% branches); 45 defects: 6 critical, 30 major, 9 minor (3 of them specification defects); 0 duplicate/invalid; list the 6 critical ones.
4. Root causes: (a) authorization not central, (b) wrong boundary operators, (c) caches/static state, (d) fail-open error handling. Recommendations.
5. AI: how I used it (log), what failed (unverified claims), AI Assistant findings (personal data in the prompt, no validation, no timeout).
Individual part and live demo (system running, `--reset` before): demo P-01 (log in as student.amal, open /applications/60) or E-06 (curl /rank). Prepare to explain how each defect was found and its technique.
