# Test cases

Format: ID | Requirement | Technique | Type | Input / steps | Expected | Automated in | Result on the delivered build.
Type: F = functional, NF = non-functional; BB = black-box, WB = white-box (code review).
Result: PASS or FAIL (defect id from defects.md). Results are from a run on a fresh `--reset` start (Engine 1.0.0, Portal).

## Module 1: Eligibility, matching and ranking (Engine, risk: wrong decisions about students)

| ID | Req | Technique | Type | Input / steps | Expected | Automated | Result |
|---|---|---|---|---|---|---|---|
| TC-ELG-001 | APP-04 | EP | F/BB | Student meets every rule | eligible true, no reasons | test_ELG_001 | PASS |
| TC-ELG-002 | APP-04 | BVA on-point | F/BB | gpa = minGpa (2.5/2.5) | eligible | test_ELG_002 | FAIL E-03 |
| TC-ELG-003 | APP-04 | BVA | F/BB | gpa = minGpa - 0.01 | not eligible, reason names GPA | test_ELG_003 | PASS |
| TC-ELG-004 | APP-04 | BVA | F/BB | credits = minCredits and minCredits-1 | eligible / not eligible | test_ELG_004 | PASS |
| TC-ELG-005 | STU-04 | BVA | F/BB | transcript age day 179 | valid | test_ELG_005 | PASS |
| TC-ELG-006 | STU-04 | BVA | F/BB | transcript age day 180 (issue date is day 1) | valid | test_ELG_006 | FAIL E-04 |
| TC-ELG-007 | STU-04 | BVA | F/BB | transcript age day 181 | not valid | test_ELG_007 | PASS |
| TC-ELG-008 | STU-03 | EP | F/BB | standing PROBATION | not eligible | test_ELG_008 | PASS |
| TC-ELG-009 | APP-04 | Decision table | F/BB | two rules broken (GPA, credits) | both reasons listed | test_ELG_009 | PASS |
| TC-ELG-010 | REL-02 | Error guessing | NF/BB | gpa -1, 4.01, standing BAD, credits 141, internships -1 | HTTP 400 with field | test_ELG_013 | FAIL E-05 (3 of 5) |
| TC-MAT-001 | APP-04 | EP | F/BB | all required + all nice-to-have | 100 | test_MAT_001 | PASS |
| TC-MAT-002 | APP-04 | Special case | F/BB | empty nice-to-have, all required | 70 | test_MAT_002 | FAIL E-02 |
| TC-MAT-003 | APP-04 | EP | F/BB | "Java" against "java" | counted as match | test_MAT_003 | FAIL E-01 |
| TC-MAT-004 | APP-04 | EP | F/BB | " java " with spaces | counted as match | test_MAT_004 | FAIL E-01 |
| TC-MAT-005 | APP-04 | EP | F/BB | no required skill matched | 0 required points, missing list filled | test_MAT_005 | PASS |
| TC-RNK-001 | APP-09 | Decision table | F/BB | ties on score, GPA, time | order score desc, GPA desc, time asc | test_RNK_001 | FAIL E-06 |
| TC-RNK-002 | APP-09 | BVA | F/BB | seats 2, 4 candidates | aboveCut has 2 | test_RNK_002 | FAIL E-07 |
| TC-RNK-005 | PERF-02 | Load | NF/BB | 500 candidates | answer < 10 s | test_RNK_005 | FAIL E-08 |
| TC-PRF-002 | PERF-02 | Load series | NF/BB | 200 candidates x5, p95 | <= 500 ms | test_PRF_002 | FAIL E-08 |
| TC-REL-001 | REL-02 | Fault | NF/BB | empty body / bad JSON on each endpoint | 400, never 500 | test_REL_001 | PASS (Allowance FAIL E-14) |

(20 cases. Notes: unit-level cases for the vendor `MatchScoreService` are covered by `./mvnw test`.)

## Module 2: Access control and security (Portal, risk: data of other students, accounts)

| ID | Req | Technique | Type | Input / steps | Expected | Automated | Result |
|---|---|---|---|---|---|---|---|
| TC-USR-001 | USR-05 | Authorization | F/BB | student A opens /applications/{B's id} | 403 | test_USR_05_student... | FAIL P-01 |
| TC-USR-002 | USR-05, POS-05 | Authorization | F/BB | recruiter of company B edits posting of A | 403, unchanged | test_USR_05_recruiter_cannot_edit... | FAIL P-02 |
| TC-USR-003 | USR-05 | Authorization | F/BB | recruiter downloads document of non-applicant | 403 | test_USR_05_recruiter_cannot_download... | FAIL P-03 |
| TC-USR-004 | USR-04 | Session | F/BB | reuse cookie after logout | login redirect | test_USR_04 | FAIL P-07 |
| TC-USR-005 | USR-02 | EP | F/BB | new password without digit | refused | test_USR_02 | FAIL P-12 |
| TC-USR-006 | USR-03 | BVA / EP | F/BB | 6 failures with other letter case, then valid login | locked | test_USR_03 | FAIL P-08 |
| TC-USR-007 | USR-01 | EP | F/BB | wrong password message | same message for unknown user and wrong password | manual | PASS |
| TC-USR-008 | USR-05 | Authorization | F/BB | student opens /coordinator/users, recruiter opens /coordinator | 403 | manual | PASS |
| TC-SEC-001 | SEC-03 | Error guessing | NF/BB | /applications/abc | no stack trace | test_SEC_03 | FAIL P-10 |
| TC-SEC-002 | SEC-02 | CSRF | NF/BB | POST /coordinator/settings without token | 403 | test_SEC_02 | FAIL P-09 |
| TC-SEC-003 | SEC-07 | Injection | NF/BB | company name with HTML | escaped | test_SEC_07 | FAIL P-04 |
| TC-SEC-004 | SEC-04 | Log review | NF/WB | save AI key, read log | masked | manual | FAIL P-11 |
| TC-SEC-005 | SEC-01 | Code review | NF/WB | passwords stored hashed (BCrypt) | yes | code review | PASS |
| TC-SEC-006 | SEC-05 | SQL injection | NF/BB | `' OR 1=1 --` in search fields | no error, no extra data | manual | PASS |
| TC-AI-001 | AI-03 | Prompt capture | NF/BB | mock provider, read request | no name, number, GPA | mock AI | FAIL AI-01 |
| TC-AI-002 | AI-06 | Fault | F/BB | provider returns invalid JSON structure | "Assistant unavailable" | mock AI | FAIL AI-03 |

(16 cases.)

## Module 3: Applications, offers, schedule and allowance (state machine and money)

| ID | Req | Technique | Type | Input / steps | Expected | Automated | Result |
|---|---|---|---|---|---|---|---|
| TC-SCH-001 | INT-02 | BVA | F/BB | 17:00-18:00 and 17:00-18:01 | valid / invalid | test_SCH_001 | FAIL E-09 |
| TC-SCH-002 | INT-02 | BVA | F/BB | start 08:59 / 09:00 | invalid / valid | test_SCH_002 | PASS |
| TC-SCH-003 | INT-01 | BVA | F/BB | 14, 15, 120, 121 minutes | no / yes / yes / no | test_SCH_003 | FAIL E-10 |
| TC-SCH-004 | INT-02 | EP | F/BB | Friday / Saturday | invalid on Friday and Saturday (Qatar weekend) | test_SCH_004 | PASS |
| TC-SCH-005 | INT-03 | BVA | F/BB | back-to-back slots | valid | test_SCH_005 | FAIL E-11 |
| TC-ALW-001 | OFF-05 | EP | F/BB | 20 h/week, 3 months | no supplement | test_ALW_001 | PASS |
| TC-ALW-003 | OFF-05 | BVA | F/BB | 29 / 30 / 40 weekly hours | no / yes / yes | test_ALW_003 | FAIL E-12 |
| TC-ALW-004 | OFF-05 | Decision table | F/BB | 4800 + supplement, cap 5000 | capped to 5000 per month, cap line | test_ALW_004 | FAIL E-13 |
| TC-ALW-009 | REL-02 | Error guessing | NF/BB | missing field | 400 | test_ALW_009 | FAIL E-14 |
| TC-APP-001 | APP-08 | State transition | F/BB | ACCEPTED then withdraw | refused | test_APP_08 | FAIL P-16 |
| TC-APP-002 | APP-02 | BVA | F/BB | student with withdrawn applications, count active | withdrawn not counted | manual | FAIL P-18 |
| TC-APP-003 | POS-04 | BVA | F/BB | apply on the deadline day | accepted | manual | FAIL P-15 |
| TC-OFF-001 | OFF-03 | State transition | F/BB | accept an offer with other active applications | others withdrawn | manual | FAIL P-17 |
| TC-REL-002 | REL-01 | Fault injection | NF/BB | stop Engine, apply as not eligible student | refused with message | manual | FAIL P-05 |
| TC-NOT-001 | NOT-05 | Fault injection | NF/BB | broken SMTP, apply | saved, error only logged | manual | FAIL P-20 |
| TC-PRF-005 | PERF-05 | Load | NF/BB | 20,000 records, open Outbox | paginated | manual | FAIL P-21 |
| TC-ADM-001 | ADM-01 | Regression | F/BB | change threshold, no restart | effective | test_ADM_01 | FAIL P-13 |
| TC-ADM-002 | ADM-03 | EP | F/BB | three settings in one save | three audit rows | test_ADM_03 | FAIL P-14 |

(18 cases.)

## White-box test cases (source code review and coverage)

The Portal source is available, so these cases inspect the code (statement and decision level) and then confirm the behaviour on the running system. Engine cases are black-box because the Engine ships only as a jar.

| ID | Module | Req | Technique | Type | Code under test | Expected | Result |
|---|---|---|---|---|---|---|---|
| TC-WB-001 | 1 | REL-01, APP-04 | Code review, fault injection | NF/WB | `EngineClient.checkEligibility` and `match` | an Engine error refuses the operation | FAIL #19 (exception swallowed, student eligible) |
| TC-WB-002 | 1 | APP-04 | Code review, decision coverage on the cache | F/WB | `MatchScoreService` cache key | key contains student and posting | FAIL #20 (posting only) |
| TC-WB-004 | 1 | APP-02 | Statement review of state sets | F/WB | `ApplicationService.countActive` | counts SUBMITTED, SHORTLISTED, INTERVIEW, OFFERED only | FAIL #32 (WITHDRAWN counted) |
| TC-WB-010 | 2 | SEC-02 | Configuration review | NF/WB | `SecurityConfig` CSRF matchers | no exclusion for data-changing forms | FAIL #23 |
| TC-WB-011 | 2 | SEC-07 | Static search (`th:utext`) | NF/WB | `postings/list.html` | all user text escaped (`th:text`) | FAIL #18 |
| TC-WB-012 | 2 | USR-05 | Code review of access checks per controller method | F/WB | `ApplicationController.view`, `PostingController.update`, document download | each method calls `AccessGuard` | FAIL #15, #16, #17 |
| TC-WB-005 | 3 | POS-04 | Boundary review of date comparison | F/WB | `PostingService.acceptsApplications` | deadline day inclusive (`!today.isAfter`) | FAIL #29 |
| TC-WB-006 | 3 | OFF-03 | Path coverage of accept | F/WB | `OfferService.accept` | other active applications withdrawn | FAIL #31 |
| TC-WB-007 | 3 | APP-06, APP-08 | Transition table against the specification | F/WB | `ApplicationStateMachine`, withdraw path | ACCEPTED is final | FAIL #30 |
| TC-WB-008 | 3 | ADM-01, MAINT-02 | Code review of settings access | F/WB | `SettingsService` (static cached values) | read per request or invalidated on save | FAIL #27 |
| TC-WB-009 | 3 | ADM-03 | Code review of de-duplication | F/WB | `AuditService` | one row per change | FAIL #28 |
| TC-WB-013 | 3 | MAINT-01 | Coverage measurement (JaCoCo) | NF/WB | whole Portal, vendor suite (147 tests) | service layer at least 70% of lines | PASS (service layer 71% instructions, about 72% of lines in the JaCoCo table) |

With the white-box cases the modules have 23, 19 and 24 test cases (66 in total).

## Test case to issue map (black-box cases)

| Test case | Issue | Test case | Issue |
|---|---|---|---|
| TC-MAT-003/004 | #1 | TC-MAT-002 | #2 |
| TC-ELG-002 | #3 | TC-ELG-006 | #4 |
| TC-ELG-010 | #5 | TC-RNK-001 | #6 |
| TC-RNK-002 | #7 | TC-RNK-005, TC-PRF-002 | #8 |
| TC-SCH-001 | #9 | TC-SCH-003 | #10 |
| TC-SCH-005 | #11 | TC-ALW-003 | #12 |
| TC-ALW-004 | #13 | TC-ALW-009 | #14 |
| TC-USR-001 | #15 | TC-USR-002 | #16 |
| TC-USR-003 | #17 | TC-SEC-003 | #18 |
| TC-REL-002 | #19 | TC-USR-004 | #21 |
| TC-USR-006 | #22 | TC-SEC-002 | #23 |
| TC-SEC-001 | #24 | TC-SEC-004 | #25 |
| TC-USR-005 | #26 | TC-ADM-001 | #27 |
| TC-ADM-002 | #28 | TC-APP-003 | #29 |
| TC-APP-001 | #30 | TC-OFF-001 | #31 |
| TC-APP-002 | #32 | TC-NOT-001 | #34 |
| TC-PRF-005 | #35 | TC-AI-001/002 | #37, #39 |

Requirements reviewed statically (specification defects): OFF-02 / NOT-04 (#43), PERF-04 (#44), INT-02 holidays (#45).

## Traceability matrix (requirement to test case)

| Requirement | Test cases |
|---|---|
| USR-01..05 | TC-USR-001..008 |
| STU-03, STU-04 | TC-ELG-005..008, defect P-19 |
| APP-02, APP-04, APP-08, APP-09 | TC-APP-001/002, TC-ELG-001..010, TC-MAT-001..005, TC-RNK-001/002 |
| POS-04, POS-05, POS-06 | TC-APP-003, TC-USR-002, defect P-22 |
| INT-01..03 | TC-SCH-001..005 |
| OFF-03, OFF-05 | TC-OFF-001, TC-ALW-001..009 |
| ADM-01, ADM-03 | TC-ADM-001/002 |
| SEC-01..07 | TC-SEC-001..006 |
| AI-03, AI-06 | TC-AI-001/002 (others in defects AI-02..06) |
| NOT-05 | TC-NOT-001 |
| REL-01, REL-02 | TC-REL-001/002 |
| PERF-02, PERF-05 | TC-RNK-005, TC-PRF-002, TC-PRF-005 |

Requirements without a test (known gaps, stated honestly): COM-*, USA-*, NOT-01..04, AI-08..11 beyond the prompt review, MAINT-01 (needs `./mvnw test` on your machine).
