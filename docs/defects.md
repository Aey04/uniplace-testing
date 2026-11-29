# Defect list (ready to paste into GitHub Issues)

All defects below were **reproduced on a fresh start** (`./start.sh --jar --reset`, Portal + Engine, Java 21, Linux) by script.
Engine defects reproduce with `pytest tests/api`, Portal defects with `pytest tests/e2e` (test name given as Evidence).
One issue per row; use `.github/ISSUE_TEMPLATE/defect.md`; set the three labels and assign yourself.
Severity is my proposal (the instructor confirms it).

Environment for all: Linux, Java 21 (OpenJDK 21.0.13), Portal 8080, Engine 1.0.0 on 8081, no AI key unless stated.

## A. Engine (black-box, API)

### E-01 Match: skill comparison is case- and space-sensitive
- **Requirement:** contract `/match` ("ignoring letter case and surrounding spaces"), APP-04
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** 1. Start Engine. 2. `POST /match` `{"studentSkills":["Java"],"requiredSkills":["java"],"niceToHaveSkills":["x"]}`. 3. Repeat with `["  java  "]` and with required `["JAVA"]`.
- **Expected:** score 70, matchedRequired `["java"]`. **Actual:** score 0, `missingRequired:["java"]` in all three calls.
- **Evidence:** `test_MAT_003_case_insensitive`, `test_MAT_004_surrounding_spaces_ignored`. **Technique:** equivalence partitioning on skill strings (black-box API).
- **Root cause hint:** exact `equals` instead of normalised comparison; students typing "Java" get a wrong score and a wrong ranking.

### E-02 Match: empty nice-to-have list still adds 30 points
- **Requirement:** contract `/match` ("0 when the list is empty"), APP-04
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** `POST /match` `{"studentSkills":["java"],"requiredSkills":["java"]}` (and with `"niceToHaveSkills":[]`).
- **Expected:** 70. **Actual:** 100. With required `[a,b]`, student `[a]`: expected 35, actual 65.
- **Evidence:** `test_MAT_002_empty_nice_to_have_adds_nothing`. **Technique:** boundary/special case (empty list).

### E-03 Eligibility: GPA equal to the minimum is rejected
- **Requirement:** contract `/eligibility` ("GPA at least minGpa"), APP-04
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** `POST /eligibility` with gpa 2.5, minGpa 2.5, other fields valid (see test helper).
- **Expected:** `eligible:true`. **Actual:** `eligible:false`, reason "GPA 2.5 is below the minimum 2.5" (the message contradicts itself).
- **Evidence:** `test_ELG_002_gpa_equal_to_minimum_is_eligible`. **Technique:** boundary value analysis (on-point).

### E-04 Eligibility: transcript is valid only 179 days, not 180
- **Requirement:** STU-04, contract `/eligibility` (issue date is day 1, valid 180 days)
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** transcript issueDate 2026-06-04, asOf 2026-11-30 (day 180); also asOf 2026-11-29 (day 179).
- **Expected:** day 180 valid. **Actual:** day 179 valid, day 180 "not valid on 2026-11-30".
- **Evidence:** `test_ELG_005`, `test_ELG_006`, `test_ELG_007`. **Technique:** boundary value analysis (days 179/180/181).

### E-05 Eligibility accepts out-of-range GPA and unknown standing (HTTP 200, not 400)
- **Requirement:** REL-02, section 3 "Errors" (negative GPA, GPA above 4.00 are validation errors)
- **Severity / Priority / Category:** Minor / P3 / functional
- **Steps:** `POST /eligibility` with gpa -1; with gpa 4.01; with standing "BAD".
- **Expected:** HTTP 400 `{"error":"validation","field":...}`. **Actual:** HTTP 200 with eligibility result ("GPA -1 is below the minimum").
- **Evidence:** `test_ELG_013_invalid_input_returns_400[gpa--1 / gpa-4.01 / standing-BAD]`. (credits 141 and prior internships -1 are correctly refused: inconsistent validation.)

### E-06 Rank: GPA tie-break is ascending
- **Requirement:** APP-09, contract `/rank` (score desc, GPA desc, earliest submittedAt)
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** `POST /rank` seats 2; candidates (id,score,gpa,submittedAt): (1,80,3.0,11-20) (2,80,3.5,11-21) (3,90,2.0,11-22) (4,80,3.5,11-19).
- **Expected:** `ranked [3,4,2,1]`. **Actual:** `[3,1,4,2]` (lowest GPA first among equal scores).
- **Evidence:** `test_RNK_001_order_score_gpa_submission`. **Technique:** decision table on the ordering rules.

### E-07 Rank: `aboveCut` contains seats+1 candidates
- **Requirement:** APP-09, contract (`aboveCut` = first `seats` ids)
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** same request as E-06 (seats 2). **Expected:** 2 ids. **Actual:** `[3,1,4]` (3 ids). Portal marks one candidate too many "within seats".
- **Evidence:** `test_RNK_002`. **Technique:** boundary (seats vs candidates).

### E-08 Rank: response time grows far beyond PERF-02 (200 candidates ≈ 2 s, 500 candidates > 10 s)
- **Requirement:** PERF-02 (200 candidates in at most 500 ms; up to 500 per request allowed)
- **Severity / Priority / Category:** Major / P2 / performance
- **Steps:** `POST /rank` with 50 / 200 / 500 candidates (generated, 3.0 GPA) five times each.
- **Expected:** ≤ 500 ms for 200. **Actual:** 50 → ≈6 ms; 200 → 1.9–2.4 s; 500 → request times out after 10 s. Non-linear growth, so a posting with a few hundred applicants makes the candidate page fail.
- **Evidence:** `test_PRF_002_rank_200_p95_500ms`, `test_RNK_005_max_500_candidates` (timeout). **Technique:** performance testing, scalability series.

### E-09 Schedule: interview ending at 18:01 is accepted
- **Requirement:** INT-02 (interview must end by 18:00)
- **Severity / Priority / Category:** Minor / P2 / functional
- **Steps:** `POST /schedule/validate` Sunday 17:00–18:01 +03:00. **Expected:** invalid. **Actual:** `valid:true` (18:00 end is the limit; 18:01 should fail).
- **Evidence:** `test_SCH_001_working_hours_boundaries`. **Technique:** BVA (off-point).

### E-10 Schedule: a 120-minute interview is rejected
- **Requirement:** INT-01 (15 to 120 minutes)
- **Severity / Priority / Category:** Minor / P2 / functional
- **Steps:** Sunday 09:00–11:00. **Expected:** valid. **Actual:** "Duration must be between 15 and 120 minutes".
- **Evidence:** `test_SCH_003_duration_boundaries`. **Technique:** BVA.

### E-11 Schedule: back-to-back interviews are refused as overlaps
- **Requirement:** INT-03 (back-to-back allowed), contract
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** candidate 10:00–11:00; `recruiterSlots` 09:00–10:00 (also `studentSlots` 11:00–12:00).
- **Expected:** valid. **Actual:** `valid:false`, "Overlaps with an interview of the recruiter (09:00-10:00)" (the end-equals-start case). Via the Portal a recruiter cannot schedule consecutive interviews.
- **Evidence:** `test_SCH_005_back_to_back_allowed`. **Technique:** BVA on interval comparison.

### E-12 Allowance: transport supplement not paid at exactly 30 weekly hours
- **Requirement:** OFF-05 ("30 or more")
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** `POST /allowance` 1000/month, 1 Dec 2026–28 Feb 2027, weeklyHours 29, 30, 40.
- **Expected:** 3000 / 3900 / 3900. **Actual:** 3000 / **3000** / 3900.
- **Evidence:** `test_ALW_003`. **Technique:** BVA.

### E-13 Allowance: monthly cap of 5,000 is not applied
- **Requirement:** OFF-05, contract (cap adjustment line)
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** monthlyAllowance 4800, weeklyHours 40, 3 months. **Expected:** 3 × 5000 = 15,000 with a "cap adjustment" line of −300. **Actual:** 15,300, no cap line. Same with monthlyCap 1200 (setting from request ignored).
- **Evidence:** `test_ALW_004`, `test_ALW_005`. **Technique:** decision table / combination of transport and cap.

### E-14 Allowance: missing or non-numeric field gives HTTP 500
- **Requirement:** REL-02 ("never 500 to well-formed JSON")
- **Severity / Priority / Category:** Minor / P3 / functional
- **Steps:** `POST /allowance` without `lateDays`; or `"monthlyAllowance":"abc"`. **Expected:** 400 naming the field. **Actual:** 500 `{"error":"internal","message":"Unexpected error"}`.
- **Evidence:** `test_ALW_009`, `test_ALW_010`. **Technique:** error guessing / invalid input.

## B. Portal (black-box via HTTP, white-box by code reading)

### P-01 Any student can read any other student's application (IDOR)
- **Requirement:** USR-05, SEC-05
- **Severity / Priority / Category:** Critical / P1 / security
- **Steps:** 1. Log in as `student.amal`. 2. Open `/applications/60` (belongs to Jawaher Al-Hajri), and `/applications/100`.
- **Expected:** access-denied page. **Actual:** 200 with the other student's name, letter, match score and state. `ApplicationController.view` loads the record without calling `AccessGuard.assertCanView`.
- **Evidence:** `test_USR_05_student_cannot_view_other_students_application`. **Technique:** authorization testing, code review (white-box).

### P-02 A recruiter can edit another company's posting
- **Requirement:** POS-05, USR-05
- **Severity / Priority / Category:** Critical / P1 / security
- **Steps:** 1. Log in as `recruiter.gulfbank`. 2. POST the edit form to `/recruiter/postings/1` (a QTech posting) with title "EDITED BY OTHER COMPANY". 3. Open `/postings/1` as any student.
- **Expected:** access denied, posting unchanged. **Actual:** redirect to the list, posting title changed (also reachable for publish/close only after the guard, edit has none). `PostingController.update` has no `assertRecruiterOwns`.
- **Evidence:** `test_USR_05_recruiter_cannot_edit_other_company_posting`. **Technique:** authorization testing, code review.

### P-03 Recruiter can download every student's CV and transcript
- **Requirement:** USR-05
- **Severity / Priority / Category:** Critical / P1 / security
- **Steps:** log in as `recruiter.qtech`; open `/documents/40` (CV of a student who never applied to QTech).
- **Expected:** access denied. **Actual:** the PDF is returned (`StudentController.download` allows any recruiter).
- **Evidence:** `test_USR_05_recruiter_cannot_download_any_students_document`.

### P-04 Stored XSS in the company name (postings list)
- **Requirement:** SEC-07
- **Severity / Priority / Category:** Critical / P1 / security
- **Steps:** 1. As `recruiter.qtech` change the company name to `QTech <b id=xss>Solutions</b>` (or a `<script>`). 2. Log in as a student and open `/postings`.
- **Expected:** text shown escaped. **Actual:** markup is rendered (`th:utext="${p.company.name}"` in `postings/list.html` line 29).
- **Evidence:** `test_SEC_07_company_name_is_escaped`. **Technique:** injection testing + grep for `th:utext`.

### P-05 Portal treats students as eligible (and score 0) when the Engine is unreachable
- **Requirement:** REL-01 (never treat a student as eligible when the Engine did not answer), APP-04
- **Severity / Priority / Category:** Critical / P1 / integration
- **Steps:** 1. Stop the Engine. 2. As `student.omar` (not eligible for posting 12: refused with Engine up) apply with a 100+ character letter.
- **Expected:** refusal with a clear message. **Actual:** "Your application was submitted", match score stored (35, from the cache) — or 0 if not cached. `EngineClient.checkEligibility/match` swallow the exception.
- **Evidence:** manual TC-REL-002 (screenshots + `EngineClient.java`). **Technique:** fault injection.

### P-06 Match score cache is keyed only by posting: later students get the first student's score
- **Requirement:** APP-04 (score of this student), APP-09
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** 1. Create two students; skills of S1 "Excel, Writing", S2 "Python"; same documents. 2. Both apply to posting 8 (required Excel, Writing). 
- **Expected:** S1 70+, S2 0. **Actual:** both 70. `MatchScoreService.key()` ignores the student skills.
- **Evidence:** reproduced by script (two new students). **Technique:** code review + equivalence partitioning of students.

### P-07 Logging out does not invalidate the session
- **Requirement:** USR-04
- **Severity / Priority / Category:** Major / P1 / security
- **Steps:** log in, copy `JSESSIONID`, click "Log out", reuse the old cookie on `/dashboard`.
- **Expected:** redirect to login. **Actual:** 200, still logged in (custom `/account/logout` only clears the cookie in the browser).
- **Evidence:** `test_USR_04_logout_invalidates_session`.

### P-08 Account lock can be bypassed with a different letter case of the username
- **Requirement:** USR-03
- **Severity / Priority / Category:** Major / P2 / security
- **Steps:** 8 wrong passwords for `STUDENT.OMAR`, then the right password. With lower-case 5 attempts the account locks.
- **Expected:** locked 15 minutes. **Actual:** login succeeds (failure counter looks up the raw name, login normalises it) – brute force is unlimited.
- **Evidence:** `test_USR_03_lockout_not_bypassed_by_username_case`.

### P-09 CSRF protection disabled on all Settings forms
- **Requirement:** SEC-02
- **Severity / Priority / Category:** Major / P1 / security
- **Steps:** as coordinator POST `/coordinator/settings` without `_csrf`. **Expected:** 403. **Actual:** 302, saved (`csrf.ignoringRequestMatchers("/coordinator/settings/**")` – settings include Engine URL and AI key).
- **Evidence:** `test_SEC_02_settings_form_requires_csrf_token`.

### P-10 Error pages show exception class and stack trace
- **Requirement:** SEC-03
- **Severity / Priority / Category:** Major / P2 / security
- **Steps:** as a student open `/applications/abc`. **Expected:** a clean message. **Actual:** JSON with `exception` and the full `trace` (`server.error.include-stacktrace=always`).
- **Evidence:** `test_SEC_03_error_page_has_no_stack_trace`.

### P-11 Secrets are written to the application log
- **Requirement:** SEC-04
- **Severity / Priority / Category:** Major / P1 / security
- **Steps:** save an AI API key and an SMTP password in Settings; read the Portal log.
- **Expected:** masked. **Actual:** `Setting ai.apiKey changed from '' to 'sk-TESTSECRET-9876'` (clear text, also the SMTP password).
- **Evidence:** log extract (`SettingsController.save`, `log.info`).

### P-12 Password change does not enforce the digit rule
- **Requirement:** USR-02
- **Severity / Priority / Category:** Minor / P3 / functional
- **Steps:** change password to `abcdefghijkl`. **Expected:** refused. **Actual:** "Password changed" (only length is checked in `changePassword`).
- **Evidence:** `test_USR_02_password_change_requires_digit`.

### P-13 Settings changes (threshold, active-application limits) only apply after a restart
- **Requirement:** ADM-01 ("take effect immediately")
- **Severity / Priority / Category:** Major / P1 / configuration
- **Steps:** set shortlist threshold 75 and active limit (good) 6; open the recruiter candidates page and the student dashboard.
- **Expected:** 75 and "of 6". **Actual:** still 60 and "of 5" (`static volatile` caches in `SettingsService`).
- **Evidence:** `test_ADM_01_settings_take_effect_without_restart`.

### P-14 Audit log loses entries when several settings are saved together
- **Requirement:** ADM-03
- **Severity / Priority / Category:** Major / P2 / functional
- **Steps:** change 3 settings in one save. **Expected:** 3 audit rows. **Actual:** 1 row (`AuditService` drops entries of the same user and action within the same second).
- **Evidence:** `test_ADM_03_all_setting_changes_are_audited`.

### P-15 Applying on the deadline day is refused
- **Requirement:** POS-04 (inclusive, until 23:59 on the deadline date)
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** open the posting whose deadline is today (seed: QA Automation Intern) as a student with a valid letter. **Expected:** form + submission accepted. **Actual:** "This posting is not accepting applications" (`today.isBefore(deadline)`).
- **Evidence:** screenshot + `PostingService.acceptsApplications`. **Technique:** BVA on dates (deadline day).

### P-16 Accepted application can be withdrawn
- **Requirement:** APP-08, APP-06 (ACCEPTED is final)
- **Severity / Priority / Category:** Major / P1 / state
- **Steps:** `student.amal` accepts the offer on application 3, then posts to `/applications/3/withdraw`. **Expected:** refused. **Actual:** state WITHDRAWN (the seat stays taken).
- **Evidence:** `test_APP_08_accepted_application_cannot_be_withdrawn`. **Technique:** state transition testing.

### P-17 Accepting an offer does not withdraw the student's other active applications
- **Requirement:** OFF-03
- **Severity / Priority / Category:** Major / P1 / state
- **Steps:** `student.amal` has applications in SUBMITTED and SHORTLISTED; accept the offer of application 3. **Expected:** both WITHDRAWN. **Actual:** they stay SUBMITTED / SHORTLISTED.
- **Evidence:** screenshots of the list before/after (`OfferService.accept` has no such step).

### P-18 Active-application count includes WITHDRAWN applications
- **Requirement:** APP-02 (active = SUBMITTED, SHORTLISTED, INTERVIEW, OFFERED)
- **Severity / Priority / Category:** Major / P1 / functional
- **Steps:** student.amal (2 live, 2 withdrawn applications in the seed): dashboard shows "4 of 5". **Expected:** 2 of 5. A student with withdrawn applications is blocked from applying too early.
- **Evidence:** `ApplicationService.countActive` (excludes only REJECTED and ACCEPTED).

### P-19 Standing is not recomputed when the coordinator changes the GPA
- **Requirement:** STU-03
- **Severity / Priority / Category:** Major / P1 / state
- **Steps:** coordinator sets a student's GPA to 1.50 and saves. **Expected:** PROBATION. **Actual:** "Good (derived from the GPA)". The probation limit (2) and eligibility rule then never apply.
- **Evidence:** screenshot, `StudentService.updateAcademicRecord`.

### P-20 A failing SMTP server blocks the business operation
- **Requirement:** NOT-05 ("never blocks the operation")
- **Severity / Priority / Category:** Major / P1 / integration
- **Steps:** Settings: SMTP host 127.0.0.1, port 1. A student submits an application. **Expected:** application saved, error only logged. **Actual:** "Unable to submit your application", nothing saved.
- **Evidence:** log + `NotificationService.sendMail`.

### P-21 Coordinator Outbox is not paginated
- **Requirement:** PERF-05, PERF-01
- **Severity / Priority / Category:** Major / P2 / performance
- **Steps:** Tools → generate 10,000 applications (twice); open `/coordinator/outbox`. **Expected:** 20 per page. **Actual:** one page of ≈2 MB (20,000 rows), 0.5 s locally and growing without limit.
- **Evidence:** measurements (0.04 s / 34 KB before, 0.49 s / 1.9 MB after); `CoordinatorController.outbox` ignores `page`.

### P-22 Company filter on the postings search is not sorted by deadline
- **Requirement:** POS-06
- **Severity / Priority / Category:** Minor / P3 / functional
- **Steps:** student → Postings → filter company Gulf Bank. **Expected:** 26/11, 09/12, 19/12. **Actual:** 09/12, 19/12, 26/11 (sorted by id when `companyId` is set).
- **Evidence:** `PostingRepository.findVisibleForCompany` (order by p.id).

## C. AI Assistant (tested with a local mock OpenAI-compatible server capturing the prompts; the same must be repeated with a real model)

### AI-01 The prompt sends the student's name, student number and GPA
- **Requirement:** AI-03
- **Severity / Priority / Category:** Critical / P1 / ai
- **Steps:** Settings → provider OpenAI-compatible, base URL of any endpoint, key; student requests feedback; read the request body.
- **Expected:** only posting title, skills, letter. **Actual:** `Student: Amal Al-Kuwari (20231001), GPA 3.40` is part of the system message (`PromptBuilder.postingAndLetter`).
- **Evidence:** captured request body.

### AI-02 Prompt contradictions and internal rules (cause unstable, invalid output)
- **Requirement:** AI-10, AI-11, AI-09, AI-04
- **Severity / Priority / Category:** Major / P2 / ai
- **Actual:** the prompt (a) discloses an "internal note" (recruiters reject below 60), the internship length and pay; (b) says "1 to 5 items" and "always exactly three strengths"; (c) shows an example with `"score": 8.5` while the scale is 0-100 integer; (d) has no instruction to ignore text inside the letter; (e) is sent with temperature 1.3 and the letter inside the system message.
- **Evidence:** `PromptBuilder.FEEDBACK_INSTRUCTIONS`; AI-evaluation runs (tests/ai-eval) must show the effect.

### AI-03 Response validation accepts an invalid structure
- **Requirement:** AI-06, AI-01
- **Severity / Priority / Category:** Major / P1 / ai
- **Steps:** provider returns `{"score":150,"strengths":[],"gaps":[7 items],"improvements":[1]}`. **Expected:** "Assistant unavailable". **Actual:** screen shows "150 / 100", empty strengths and 7 gaps (`AiResponseParser.list` ignores min/max, score not range-checked).

### AI-04 No 10-second timeout for the provider call
- **Requirement:** AI-05
- **Severity / Priority / Category:** Major / P1 / ai
- **Steps:** provider that answers after 30 s. **Expected:** "Assistant unavailable" after 10 s. **Actual:** the page waits 30.1 s and shows the result (`AiClient` has no read timeout).

### AI-05 Feedback cache ignores the letter text
- **Requirement:** AI-08 (per student, posting **and letter content**)
- **Severity / Priority / Category:** Major / P2 / ai
- **Steps:** request feedback for letter A, then for a completely different letter B on the same posting within 10 minutes. **Expected:** two evaluations. **Actual:** B gets A's result (`FeedbackCache.key` omits the hash although `sha256` exists).

### AI-06 The screen names the wrong model
- **Requirement:** AI-07
- **Severity / Priority / Category:** Minor / P3 / ai
- **Steps:** configure model `my-custom-model-7`; request feedback. **Expected:** "Model my-custom-model-7". **Actual:** "Model gpt-4o-mini" (`AiClient.DEFAULT_MODEL` used in `AiAssistantService.feedback`).

### AI-07 AI feedback scores are unstable (#46)
- **Requirement:** AI-09. **Severity / Priority / Category:** Major / P2 / ai. Same letter differs by up to 15 points over 5 runs at temperature 1.3; 4 of 8 letters above 10 points. Evidence: docs/ai-experiment.md, issues/AI-07.md. Technique: repeated-run property test.

## E. Specification defects (requirements review), filed as #43 to #45
- S-01 (#43, Major, P2): OFF-02 says 72 hours, NOT-04 says a 48-hour window. Contradiction.
- S-02 (#44, Minor, P3): PERF-04 "loads quickly" is untestable.
- S-03 (#45, Minor, P3): INT-02 requires public holidays that are never defined; the Engine accepts 09/02/2027 and 10/03/2027.
Full texts: issues/S-01.md to issues/S-03.md.

## D. Not yet reproduced (do NOT file before you reproduce them; reported by code review only)
- OFF-03: when the last seat is taken the posting becomes FILLED but remaining active applications are not set to REJECTED and no notification (NOT-01) is created (`OfferService.accept`).
- OFF-02: `responseDeadline` is the start of day plus N/24 days (not 72 hours) for offers issued by the Portal.
- APP-03: `existsByStudentAndPostingAndStateNot(WITHDRAWN)` blocks re-applying after REJECTED.
- APP-07: shortlist override required when score `<=` threshold (spec: at least the threshold must pass).
- COM-02: suspended company's applications are not frozen (`assertNotFrozen` tests PENDING, not SUSPENDED).
- USA-02: student dashboard shows interview times converted to UTC (`HomeController.upcoming`).
- OFF-07/NOT-04 (reminder 24 h before a 48-hour window vs OFF-02 72 hours): requirement inconsistency, file as a *requirements* defect.
- PERF-04 ("loads quickly") is untestable as written: requirements defect.
- Spec gaps: no requirement for who may view the Outbox of other companies, no limits on rescheduling approval flow.
- Vendor tests (category *tests*): run `./mvnw test` and report failing tests and the JaCoCo service-layer coverage (MAINT-01, 70%).
