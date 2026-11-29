# Test strategy: UniPlace

Author: Awab Ahmed, 60104883 (solo project, all roles). Version 1.0, 29/11/2026.

## 1. Scope and objective
Quality assurance of UniPlace Portal (Spring Boot) and the Matching & Scheduling Engine (REST jar), against the requirements document. The goal is to find the defects with the highest business impact in the available time (about 2 days, one person), not to cover every requirement equally.

## 2. Risk analysis (drives the priorities)
| Risk | Likelihood | Impact | Decision |
|---|---|---|---|
| Wrong eligibility, score or ranking decides who gets an internship | High (rules with boundaries) | High | Module 1, deep BVA |
| Student data exposed, accounts attacked | Medium | Very high | Module 2, authorization and security tests |
| Wrong allowance, offer, schedule states | Medium | High (money, legal) | Module 3, state and boundary tests |
| Engine down or slow | Medium | High | fault injection, load tests |
| AI Assistant sends personal data, gives unstable output | Medium | High | prompt capture with a mock provider |
| Screens, wording, styling | Low | Low | exploratory only |

## 3. Primary modules (full test design and 10+ cases each)
1. **Eligibility, matching and ranking** (Engine). Most rules, many boundaries, direct effect on students.
2. **Access control and security** (Portal). Role and ownership rules, session, CSRF, XSS, logging.
3. **Applications, offers, schedule and allowance**. State machine plus money plus time rules.
Secondary (exploratory / code review only): AI Assistant, notifications, administration, company management.

## 4. Test design techniques
Equivalence partitioning, boundary value analysis (on/off points for GPA, credits, transcript age, durations, hours, seats), decision tables (ranking, allowance), state-transition testing (application and offer states), error guessing (invalid input, 500s), authorization matrix (role x resource), fault injection (Engine down, SMTP down, slow AI), load series (50/200/500 candidates, 10,000 records), white-box code review (access checks, caches, th:utext, logging, validation).

## 5. Test levels and automation
| Level | Tool | Where |
|---|---|---|
| Unit (vendor) | JUnit via `./mvnw test`, JaCoCo for coverage (MAINT-01, service layer 70%) | portal/ (run by me locally) |
| Component / API (black-box on the Engine) | pytest + requests, 60 tests | tests/api |
| System / integration (HTTP against the Portal, CSRF aware) | pytest + requests | tests/e2e |
| Performance | timing series in pytest and Portal data generator | tests/api (PRF), tests/performance |
| AI | mock OpenAI-compatible server that records the prompts | manual protocol in test-cases.md |
Commands are in tests/README.md. Tests of known defects are expected to fail on the delivered build and pass when fixed (they are regression tests).

## 6. Environment and data
Local machine, Java 17+ , `./start.sh --jar --reset` before every run, seeded accounts, relative dates only (tests do not depend on the calendar). Engine on 8081 independent of the Portal. No real AI key committed.

## 7. Entry and exit criteria
Entry: both services start, health OK. Exit: every primary module has 10+ executed cases, every requirement of the three modules traced, all findings reproducible from `--reset` and logged as issues.

## 8. Defect management
GitHub Issues with the template. Labels: severity (critical/major/minor/enhancement), category (functional, security, performance, ai, integration, state, configuration) and priority. Severity: Critical = data breach, wrong decision about money or people, or no workaround; Major = rule broken with workaround; Minor = small deviation; Enhancement = improvement. Duplicates are merged before filing (a root cause with several symptoms is one issue when the fix is one line, otherwise separate).

## 9. Roles and process (solo)
I act as test manager, designer, automation engineer and analyst. Work in a Git repository, small commits, each commit message names the TC or defect. Order of work: strategy, test design, automation, exploratory, defects, report.

## 10. Risks of the test effort
Limited time (one person), no real AI provider in the lab, Maven wrapper blocked in my sandbox (vendor tests run on my machine). Mitigation: automate the critical checks, document gaps honestly in the report.

## 11. Change log
- 29/11/2026: first version, risk analysis and module choice.
- 29/11/2026 (evening): first Engine probes showed many boundary errors, so Engine automation moved before UI exploration (risk: decisions about students).
- 29/11/2026: Maven wrapper could not download in the lab sandbox; the vendor suite and JaCoCo are run on my own computer instead.
- 29/11/2026: the AI Assistant could not be tested with a live model (no provider key); decision: test it with a local mock provider that records prompts, and by code review.
- 30/11/2026: after seeing that the vendor suite passes 147 of 147 while many defects exist, I added white-box code-review cases to every module and a static review of the Requirements (3 specification defects, #43 to #45).
- 30/11/2026: results added after execution (see test-cases.md).
