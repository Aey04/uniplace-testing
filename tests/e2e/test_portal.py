"""Black-box HTTP tests of the UniPlace Portal (integration Portal <-> Engine).
Run from a FRESH start:  ./start.sh --jar --reset   (Portal 8080, Engine 8081), then:  pytest tests/e2e -v
Tests are independent of dates (they use whatever the seed provides). Failing tests marked DEFECT demonstrate a defect.
Note: some tests change data; always reset (start --reset) before a new run."""
import re, requests, pytest

B = "http://127.0.0.1:8080"
PW = "Uniplace!2026"


def tok(html):
    m = re.search(r'name="_csrf"[^>]*value="([^"]+)"', html) or re.search(r'value="([^"]+)"[^>]*name="_csrf"', html)
    return m.group(1) if m else None


def login(user, pw=PW):
    s = requests.Session()
    t = tok(s.get(B + "/login").text)
    r = s.post(B + "/login", data={"username": user, "password": pw, "_csrf": t}, allow_redirects=False)
    return s, r


def post(s, path, data=None, page=None):
    t = tok(s.get(B + (page or path)).text)
    d = dict(data or {}); d["_csrf"] = t
    return s.post(B + path, data=d, allow_redirects=False)


def text(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html)).strip()


# ---------------------------------------------------------------- USR (access, session, login)
def test_USR_05_student_cannot_view_other_students_application():
    """TC-USR-001 USR-05/SEC-05 IDOR on /applications/{id}. DEFECT"""
    s, _ = login("student.amal")
    r = s.get(B + "/applications/60")
    assert r.status_code == 403


def test_USR_05_recruiter_cannot_edit_other_company_posting():
    """TC-USR-002 USR-05/POS-05 horizontal privilege escalation. DEFECT"""
    g, _ = login("recruiter.gulfbank")
    data = {"title": "EDITED BY OTHER COMPANY", "description": "d", "requiredSkills": "Java", "niceToHaveSkills": "",
            "minGpa": "2.00", "minCredits": "45", "seats": "1", "deadline": "2099-01-01", "startDate": "2099-02-01",
            "endDate": "2099-05-01", "weeklyHours": "30", "monthlyAllowance": "3500"}
    post(g, "/recruiter/postings/1", data, page="/recruiter/postings/new")
    s, _ = login("student.amal")
    assert "EDITED BY OTHER COMPANY" not in s.get(B + "/postings/1").text


def test_USR_05_recruiter_cannot_download_any_students_document():
    """TC-USR-003 USR-05 recruiter limited to own company's applicants. DEFECT (docs of any student)"""
    q, _ = login("recruiter.qtech")
    assert q.get(B + "/documents/40").status_code == 403


def test_USR_04_logout_invalidates_session():
    """TC-USR-004 USR-04 session must die at logout. DEFECT"""
    s, _ = login("student.amal")
    cookie = s.cookies.get("JSESSIONID")
    post(s, "/account/logout", page="/dashboard")
    s2 = requests.Session(); s2.cookies.set("JSESSIONID", cookie)
    assert s2.get(B + "/dashboard", allow_redirects=False).status_code in (302, 401, 403)


def test_USR_02_password_change_requires_digit():
    """TC-USR-005 USR-02 change-password rule. DEFECT"""
    s, _ = login("student.omar")
    post(s, "/account/password", {"current": PW, "next": "abcdefghijkl", "confirm": "abcdefghijkl"})
    r = s.get(B + "/account/password")
    ok = "Password changed" in text(r.text)
    if ok:  # restore
        post(s, "/account/password", {"current": "abcdefghijkl", "next": PW, "confirm": PW})
    assert not ok


def test_USR_03_lockout_not_bypassed_by_username_case():
    """TC-USR-006 USR-03 five failures lock the account regardless of letter case. DEFECT"""
    for _ in range(6):
        s = requests.Session(); t = tok(s.get(B + "/login").text)
        s.post(B + "/login", data={"username": "STUDENT.OMAR", "password": "wrong", "_csrf": t})
    _, r = login("student.omar")
    locked = "error=locked" in r.headers.get("Location", "")
    # cleanup: unlock
    c, _ = login("coordinator")
    for uid in re.findall(r"/coordinator/users/(\d+)/unlock", c.get(B + "/coordinator/users").text):
        post(c, f"/coordinator/users/{uid}/unlock", page="/coordinator/users")
    assert locked


# ---------------------------------------------------------------- SEC
def test_SEC_03_error_page_has_no_stack_trace():
    """TC-SEC-001 SEC-03. DEFECT"""
    s, _ = login("student.amal")
    body = s.get(B + "/applications/abc").text
    assert "springframework" not in body and "Exception" not in body


def test_SEC_02_settings_form_requires_csrf_token():
    """TC-SEC-002 SEC-02. DEFECT (CSRF disabled for /coordinator/settings)"""
    c, _ = login("coordinator")
    r = c.post(B + "/coordinator/settings", data={"shortlist.threshold": "60"}, allow_redirects=False)
    assert r.status_code == 403


def test_SEC_07_company_name_is_escaped():
    """TC-SEC-003 SEC-07 stored XSS via th:utext in postings list. DEFECT"""
    q, _ = login("recruiter.qtech")
    data = {"name": "QTech <b id=xss>Solutions</b>", "sector": "Software", "contactEmail": "hr@qtech.example"}
    post(q, "/recruiter/company", data, page="/recruiter/company")
    s, _ = login("student.amal")
    raw = "<b id=xss>" in s.get(B + "/postings").text
    data["name"] = "QTech Solutions"
    post(q, "/recruiter/company", data, page="/recruiter/company")
    assert not raw


# ---------------------------------------------------------------- APP / OFF / ADM
def test_ADM_01_settings_take_effect_without_restart():
    """TC-ADM-001 ADM-01 shortlist threshold change visible immediately. DEFECT (static cache)"""
    c, _ = login("coordinator")
    post(c, "/coordinator/settings", {"shortlist.threshold": "75"}, page="/coordinator/settings")
    q, _ = login("recruiter.qtech")
    shown = re.findall(r"[Tt]hreshold[^<]{0,20}?(\d+)", q.get(B + "/recruiter/postings/1/candidates").text)
    post(c, "/coordinator/settings", {"shortlist.threshold": "60"}, page="/coordinator/settings")
    assert "75" in shown


def test_ADM_03_all_setting_changes_are_audited():
    """TC-ADM-002 ADM-03 three changes in one save -> three audit rows. DEFECT (de-duplication drops rows)"""
    c, _ = login("coordinator")
    before = len(re.findall(r"SETTING_CHANGED", c.get(B + "/coordinator/audit").text))
    post(c, "/coordinator/settings", {"limits.active.good": "6", "limits.active.probation": "3",
                                      "offer.response.hours": "96"}, page="/coordinator/settings")
    rows = re.findall(r"SETTING_CHANGED", c.get(B + "/coordinator/audit").text)
    rows = rows[before:] if len(rows) > before else []
    post(c, "/coordinator/settings", {"limits.active.good": "5", "limits.active.probation": "2",
                                      "offer.response.hours": "72"}, page="/coordinator/settings")
    assert len(rows) >= 3  # new rows only (the audit page may be paginated: check manually if 0)


def test_APP_08_accepted_application_cannot_be_withdrawn():
    """TC-APP-001 APP-08/APP-06 ACCEPTED is final. DEFECT"""
    s, _ = login("student.amal")
    html = s.get(B + "/applications/3").text
    oid = re.search(r"/offers/(\d+)/accept", html)
    if oid:
        post(s, f"/offers/{oid.group(1)}/accept", page="/applications/3")
    post(s, "/applications/3/withdraw", page="/applications/3")
    assert "Withdrawn" not in text(s.get(B + "/applications/3").text)[:400]


def test_REL_01_engine_down_must_not_make_student_eligible():
    """Manual test (needs Engine stopped): documented in docs/test-cases.md TC-REL-002. DEFECT"""
    pytest.skip("manual: stop the Engine, apply with a student who is not eligible, observe 'submitted'")
