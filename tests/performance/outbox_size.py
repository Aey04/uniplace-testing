"""PERF-05: measure the size and time of the coordinator Outbox page (should be paginated).
Usage: python outbox_size.py   (Portal on 8080, coordinator / Uniplace!2026)"""
import re, time, requests

B = "http://127.0.0.1:8080"
s = requests.Session()
t = re.search(r'name="_csrf"[^>]*value="([^"]+)"', s.get(B + "/login").text).group(1)
s.post(B + "/login", data={"username": "coordinator", "password": "Uniplace!2026", "_csrf": t})
for _ in range(3):
    t0 = time.time(); r = s.get(B + "/coordinator/outbox"); dt = time.time() - t0
    rows = r.text.count("<tr")
    print(f"status {r.status_code}  {len(r.content)/1024:.0f} KB  {rows} rows  {dt:.2f} s")
