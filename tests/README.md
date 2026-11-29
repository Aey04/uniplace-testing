# Running the tests

Prerequisites: Java 17+, Python 3.10+.

```bash
# 1. fresh system (Portal 8080, Engine 8081)
./start.sh --jar --reset
# 2. dependencies
pip install -r tests/api/requirements.txt
# 3. Engine API tests (black-box, component level)
pytest tests/api -v            # ENGINE_URL=http://127.0.0.1:8081/api/v1 by default
# 4. Portal HTTP tests (system/integration level). Reset before every run: they change data.
./start.sh --jar --reset  &&  pytest tests/e2e -v
# 5. Vendor unit tests and coverage
cd portal && ./mvnw test        # JaCoCo report: portal/target/site/jacoco/index.html
# 6. Performance
pytest tests/api -k PRF -v      # Engine, p95 over 5 runs
python tests/performance/outbox_size.py   # after Coordinator > Tools > Generate (2 x 10,000)
```

Expected result on the delivered build: tests of known defects FAIL (20 of about 62 Engine tests, all 12 Portal defect tests; `test_REL_01` is skipped as manual). They become regression tests once the defects are fixed. Test names carry the TC id (docs/test-cases.md) and the requirement id.

Manual cases (Engine stopped, broken SMTP, AI mock) are described in docs/test-cases.md and docs/defects.md.

One-command run: `tests/run_all.cmd` (Windows, system already started) or `tests/run_all.sh` (Linux/macOS). The GitHub workflow `Tests` runs the Portal unit tests and JaCoCo on every push.

AI Assistant repeated runs: `python tests/ai-eval/run_eval.py --letters L01,L05,L07,L13,L16,L17,L18,L19 --runs 5` (needs `OPENROUTER_API_KEY` in the environment; never commit it). Results and analysis: docs/ai-experiment.md.
