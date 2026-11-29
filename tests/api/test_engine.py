"""Black-box tests of the UniPlace Engine API (Part B).
Run: pip install -r tests/api/requirements.txt ; java -jar engine/uniplace-engine.jar & ; pytest tests/api -v
Each test names the requirement and the designed test case (docs/test-cases.md).
A failing test marked DEFECT demonstrates a defect (issue number in docs/defects.md)."""
import os, time
import pytest, requests

BASE = os.environ.get("ENGINE_URL", "http://127.0.0.1:8081/api/v1")


def call(path, body):
    return requests.post(BASE + "/" + path, json=body, timeout=10)


DOCS_OK = [{"type": "CV", "sizeBytes": 100, "mimeType": "application/pdf"},
           {"type": "TRANSCRIPT", "sizeBytes": 100, "mimeType": "application/pdf", "issueDate": "2026-11-30"}]


def elig(**kw):
    body = {"gpa": 3.0, "creditsCompleted": 60, "standing": "GOOD", "priorInternships": 0, "minGpa": 2.5,
            "minCredits": 50, "asOf": "2026-11-30", "documents": DOCS_OK}
    body.update(kw)
    return call("eligibility", body)


def transcript(issue, as_of):
    docs = [DOCS_OK[0], {"type": "TRANSCRIPT", "sizeBytes": 100, "mimeType": "application/pdf", "issueDate": issue}]
    return elig(asOf=as_of, documents=docs).json()


def match(student, required, nice=None):
    body = {"studentSkills": student, "requiredSkills": required}
    if nice is not None:
        body["niceToHaveSkills"] = nice
    return call("match", body).json()


def slot(s, e):
    return {"start": s, "end": e}


def sched(c, rec=None, stu=None):
    return call("schedule/validate", {"candidate": c, "recruiterSlots": rec or [], "studentSlots": stu or []}).json()


def allow(**kw):
    body = {"monthlyAllowance": 1000, "startDate": "2026-12-01", "endDate": "2027-02-28", "weeklyHours": 20,
            "lateDays": 0}
    body.update(kw)
    return call("allowance", body)


def cand(i, score, gpa, at):
    return {"applicationId": i, "score": score, "gpa": gpa, "submittedAt": at}


# ---------------------------------------------------------------- eligibility (STU-04, APP-04)
def test_ELG_001_all_rules_pass():
    """TC-ELG-001 APP-04 valid student"""
    assert elig().json() == {"eligible": True, "reasons": []}


def test_ELG_002_gpa_equal_to_minimum_is_eligible():
    """TC-ELG-002 boundary GPA = minGpa (rule: GPA at least minGpa). DEFECT"""
    assert elig(gpa=2.5).json()["eligible"] is True


def test_ELG_003_gpa_below_minimum_rejected():
    """TC-ELG-003 GPA just below minGpa"""
    r = elig(gpa=2.49).json()
    assert r["eligible"] is False and any("GPA" in x for x in r["reasons"])


def test_ELG_004_credits_boundary():
    """TC-ELG-004 credits = min eligible, min-1 not"""
    assert elig(creditsCompleted=50).json()["eligible"] is True
    assert elig(creditsCompleted=49).json()["eligible"] is False


def test_ELG_005_transcript_day_179_valid():
    """TC-ELG-005 STU-04 day 179"""
    assert transcript("2026-06-04", "2026-11-29")["eligible"] is True


def test_ELG_006_transcript_day_180_valid():
    """TC-ELG-006 STU-04 issue date is day 1, so day 180 is valid. DEFECT"""
    assert transcript("2026-06-04", "2026-11-30")["eligible"] is True


def test_ELG_007_transcript_day_181_invalid():
    """TC-ELG-007 STU-04 day 181 expired"""
    assert transcript("2026-06-04", "2026-12-01")["eligible"] is False


def test_ELG_008_transcript_not_valid_before_issue_date():
    """TC-ELG-008 future-dated transcript"""
    assert transcript("2026-12-01", "2026-11-30")["eligible"] is False


def test_ELG_009_file_size_limits():
    """TC-ELG-009 CV 2 MB / transcript 5 MB boundaries"""
    ok = elig(documents=[{"type": "CV", "sizeBytes": 2097152, "mimeType": "application/pdf"},
                         {"type": "TRANSCRIPT", "sizeBytes": 5242880, "mimeType": "application/pdf",
                          "issueDate": "2026-11-30"}]).json()
    big = elig(documents=[{"type": "CV", "sizeBytes": 2097153, "mimeType": "application/pdf"},
                          {"type": "TRANSCRIPT", "sizeBytes": 5242881, "mimeType": "application/pdf",
                           "issueDate": "2026-11-30"}]).json()
    assert ok["eligible"] is True and big["eligible"] is False and len(big["reasons"]) == 2


def test_ELG_010_missing_documents_and_pdf_only():
    """TC-ELG-010 missing docs, non-PDF"""
    assert len(elig(documents=[]).json()["reasons"]) == 2
    r = elig(documents=[{"type": "CV", "sizeBytes": 10, "mimeType": "image/png"}, DOCS_OK[1]]).json()
    assert r["eligible"] is False


def test_ELG_011_probation_prior_internships():
    """TC-ELG-011 PROBATION allows at most 1 prior internship"""
    assert elig(standing="PROBATION", priorInternships=1).json()["eligible"] is True
    assert elig(standing="PROBATION", priorInternships=2).json()["eligible"] is False
    assert elig(standing="GOOD", priorInternships=5).json()["eligible"] is True


def test_ELG_012_all_failed_rules_are_listed():
    """TC-ELG-012 APP-04 every failed rule in reasons"""
    assert len(elig(gpa=1.0, creditsCompleted=1, documents=[]).json()["reasons"]) == 4


@pytest.mark.parametrize("field,value", [("gpa", -1), ("gpa", 4.01), ("creditsCompleted", 141),
                                         ("standing", "BAD"), ("priorInternships", -1)])
def test_ELG_013_invalid_input_returns_400(field, value):
    """TC-ELG-013 REL-02 out-of-domain input must be 400. DEFECT (gpa, standing)"""
    assert elig(**{field: value}).status_code == 400


# ---------------------------------------------------------------- match
def test_MAT_001_basic_scores():
    """TC-MAT-001 formula"""
    assert match(["java", "python"], ["java", "python"], ["x", "y"])["score"] == 70
    assert match(["java", "python", "x"], ["java", "python"], ["x", "y"])["score"] == 85


def test_MAT_002_empty_nice_to_have_adds_nothing():
    """TC-MAT-002 contract: second term is 0 when list empty. DEFECT"""
    assert match(["java"], ["java"], [])["score"] == 70
    assert match(["java"], ["java"])["score"] == 70


def test_MAT_003_case_insensitive():
    """TC-MAT-003 skills compared ignoring case. DEFECT"""
    assert match(["Java"], ["java"], ["x"])["score"] == 70
    assert match(["java"], ["JAVA"], ["x"])["score"] == 70


def test_MAT_004_surrounding_spaces_ignored():
    """TC-MAT-004 surrounding spaces ignored. DEFECT"""
    assert match(["  java  "], ["java"], ["x"])["score"] == 70


def test_MAT_005_rounding_half_up():
    """TC-MAT-005 1 of 20 required = 3.5 -> 4"""
    assert match(["a"], [chr(97 + i) for i in range(20)], ["z"])["score"] == 4


def test_MAT_006_no_match_is_zero():
    """TC-MAT-006"""
    assert match(["zzz"], ["java"], ["x"])["score"] == 0


def test_MAT_007_empty_required_returns_400():
    """TC-MAT-007 REL-02"""
    assert call("match", {"studentSkills": ["a"], "requiredSkills": []}).status_code == 400


def test_MAT_008_response_lists():
    """TC-MAT-008"""
    r = match(["java"], ["java", "sql"], ["git"])
    assert r["matchedRequired"] == ["java"] and r["missingRequired"] == ["sql"]


# ---------------------------------------------------------------- rank (APP-09)
def test_RNK_001_order_score_gpa_submission():
    """TC-RNK-001 score desc, GPA desc, earliest first. DEFECT"""
    r = call("rank", {"seats": 2, "candidates": [
        cand(1, 80, 3.0, "2026-11-20T09:00:00+03:00"), cand(2, 80, 3.5, "2026-11-21T09:00:00+03:00"),
        cand(3, 90, 2.0, "2026-11-22T09:00:00+03:00"), cand(4, 80, 3.5, "2026-11-19T09:00:00+03:00")]}).json()
    assert r["ranked"] == [3, 4, 2, 1]


def test_RNK_002_above_cut_has_exactly_seats_entries():
    """TC-RNK-002 aboveCut = first `seats` ids. DEFECT"""
    r = call("rank", {"seats": 2, "candidates": [cand(i, 90 - i, 3.0, "2026-11-20T09:00:00+03:00")
                                                 for i in range(1, 5)]}).json()
    assert r["aboveCut"] == r["ranked"][:2]


def test_RNK_003_fewer_candidates_than_seats():
    """TC-RNK-003"""
    r = call("rank", {"seats": 5, "candidates": [cand(1, 80, 3.0, "2026-11-20T09:00:00+03:00")]}).json()
    assert r["aboveCut"] == [1]


def test_RNK_004_full_tie_uses_application_id():
    """TC-RNK-004"""
    r = call("rank", {"seats": 1, "candidates": [cand(7, 80, 3.0, "2026-11-20T09:00:00+03:00"),
                                                 cand(5, 80, 3.0, "2026-11-20T09:00:00+03:00")]}).json()
    assert r["ranked"] == [5, 7]


def test_RNK_005_max_500_candidates():
    """TC-RNK-005 boundary 500 / 501"""
    c = [cand(i + 1, i % 100, 3.0, "2026-11-20T09:00:00+03:00") for i in range(501)]
    assert call("rank", {"seats": 3, "candidates": c[:500]}).status_code == 200
    assert call("rank", {"seats": 3, "candidates": c}).status_code == 400


# ---------------------------------------------------------------- schedule (INT-02, INT-03)
D = "2026-11-22"  # Sunday


def test_SCH_001_working_hours_boundaries():
    """TC-SCH-001 must end by 18:00. DEFECT (18:01 accepted)"""
    assert sched(slot(f"{D}T08:00:00+03:00", f"{D}T09:00:00+03:00"))["valid"] is True
    assert sched(slot(f"{D}T07:59:00+03:00", f"{D}T09:00:00+03:00"))["valid"] is False
    assert sched(slot(f"{D}T17:00:00+03:00", f"{D}T18:00:00+03:00"))["valid"] is True
    assert sched(slot(f"{D}T17:00:00+03:00", f"{D}T18:01:00+03:00"))["valid"] is False


def test_SCH_002_weekdays():
    """TC-SCH-002 Sunday-Thursday"""
    for day, ok in (("2026-11-22", True), ("2026-11-26", True), ("2026-11-27", False), ("2026-11-28", False)):
        assert sched(slot(f"{day}T09:00:00+03:00", f"{day}T10:00:00+03:00"))["valid"] is ok


def test_SCH_003_duration_boundaries():
    """TC-SCH-003 15..120 minutes inclusive. DEFECT (120)"""
    assert sched(slot(f"{D}T09:00:00+03:00", f"{D}T09:14:00+03:00"))["valid"] is False
    assert sched(slot(f"{D}T09:00:00+03:00", f"{D}T09:15:00+03:00"))["valid"] is True
    assert sched(slot(f"{D}T09:00:00+03:00", f"{D}T11:00:00+03:00"))["valid"] is True
    assert sched(slot(f"{D}T09:00:00+03:00", f"{D}T11:01:00+03:00"))["valid"] is False


def test_SCH_004_overlap_refused():
    """TC-SCH-004 INT-03"""
    c = slot(f"{D}T10:00:00+03:00", f"{D}T11:00:00+03:00")
    assert sched(c, rec=[slot(f"{D}T10:30:00+03:00", f"{D}T11:30:00+03:00")])["valid"] is False
    assert sched(c, stu=[slot(f"{D}T09:30:00+03:00", f"{D}T10:30:00+03:00")])["valid"] is False


def test_SCH_005_back_to_back_allowed():
    """TC-SCH-005 INT-03 back-to-back allowed. DEFECT"""
    c = slot(f"{D}T10:00:00+03:00", f"{D}T11:00:00+03:00")
    assert sched(c, rec=[slot(f"{D}T09:00:00+03:00", f"{D}T10:00:00+03:00")])["valid"] is True
    assert sched(c, stu=[slot(f"{D}T11:00:00+03:00", f"{D}T12:00:00+03:00")])["valid"] is True


def test_SCH_006_time_zone_is_qatar():
    """TC-SCH-006 05:00Z = 08:00 Qatar"""
    assert sched(slot(f"{D}T05:00:00Z", f"{D}T06:00:00Z"))["valid"] is True
    assert sched(slot(f"{D}T04:30:00Z", f"{D}T05:30:00Z"))["valid"] is False


def test_SCH_007_end_before_start_400():
    """TC-SCH-007 REL-02"""
    r = call("schedule/validate", {"candidate": slot(f"{D}T10:00:00+03:00", f"{D}T09:00:00+03:00")})
    assert r.status_code == 400


# ---------------------------------------------------------------- allowance (OFF-05)
def test_ALW_001_base_three_months():
    """TC-ALW-001"""
    assert allow().json()["total"] == 3000.00


def test_ALW_002_partial_month_days_over_30():
    """TC-ALW-002 1 Dec-15 Jan = 1 month + 15 days"""
    assert allow(monthlyAllowance=3000, endDate="2027-01-15").json()["total"] == 4500.00


def test_ALW_003_transport_from_30_hours():
    """TC-ALW-003 OFF-05 +300/month when weeklyHours >= 30. DEFECT"""
    assert allow(weeklyHours=29).json()["total"] == 3000.00
    assert allow(weeklyHours=30).json()["total"] == 3900.00
    assert allow(weeklyHours=40).json()["total"] == 3900.00


def test_ALW_004_monthly_cap():
    """TC-ALW-004 cap 5000/month after supplement. DEFECT"""
    assert allow(monthlyAllowance=4800, weeklyHours=40).json()["total"] == 15000.00


def test_ALW_005_cap_from_request():
    """TC-ALW-005 (1000+500) capped at 1200 -> 3 x 1200"""
    assert allow(weeklyHours=30, transportSupplement=500, monthlyCap=1200).json()["total"] == 3600.00


@pytest.mark.parametrize("late,pct", [(0, 0), (1, 5), (7, 5), (8, 10), (21, 15), (22, 20), (100, 20)])
def test_ALW_006_penalty_started_weeks_capped(late, pct):
    """TC-ALW-006 5% per started week, cap 20%"""
    assert allow(lateDays=late).json()["total"] == round(3000 * (1 - pct / 100), 2)


def test_ALW_007_rounding_combination():
    """TC-ALW-007 combined rule, expected 2301.84 (transport counted)"""
    r = allow(monthlyAllowance=1234.56, endDate="2027-01-20", weeklyHours=35, lateDays=9).json()
    assert r["total"] == 2301.84


@pytest.mark.parametrize("field,value", [("monthlyAllowance", 5001), ("monthlyAllowance", -1), ("weeklyHours", 9),
                                         ("weeklyHours", 41), ("lateDays", -1), ("endDate", "2026-11-01")])
def test_ALW_008_out_of_domain_400(field, value):
    """TC-ALW-008 REL-02"""
    assert allow(**{field: value}).status_code == 400


@pytest.mark.parametrize("bad", [{"monthlyAllowance": "abc"}, {"startDate": 5}])
def test_ALW_009_malformed_field_never_500(bad):
    """TC-ALW-009 REL-02 well-formed JSON must never give 500. DEFECT"""
    assert allow(**bad).status_code == 400


def test_ALW_010_missing_required_field_never_500():
    """TC-ALW-010 REL-02. DEFECT"""
    body = {"monthlyAllowance": 1000, "startDate": "2026-12-01", "endDate": "2027-02-28", "weeklyHours": 20}
    assert call("allowance", body).status_code == 400


# ---------------------------------------------------------------- non-functional
def p95(fn, n=40):
    ts = []
    for _ in range(n):
        t = time.perf_counter(); fn(); ts.append((time.perf_counter() - t) * 1000)
    return sorted(ts)[int(0.95 * n) - 1]


def test_PRF_001_eligibility_match_p95_200ms():
    """TC-PRF-001 PERF-02"""
    assert p95(lambda: elig()) <= 200
    assert p95(lambda: match(["java"], ["java"], ["x"])) <= 200


def test_PRF_002_rank_200_p95_500ms():
    """TC-PRF-002 PERF-02"""
    c = [cand(i + 1, i % 100, 3.0, "2026-11-20T09:00:00+03:00") for i in range(200)]
    assert p95(lambda: call("rank", {"seats": 5, "candidates": c}), n=30) <= 500


def test_REL_001_unknown_route_and_malformed_json():
    """TC-REL-001"""
    assert requests.get(BASE + "/nothing").status_code == 404
    r = requests.post(BASE + "/match", data="{bad", headers={"Content-Type": "application/json"})
    assert r.status_code == 400 and r.json()["error"] == "validation"
