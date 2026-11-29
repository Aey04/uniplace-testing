# AI Assistant test results
- `raw-20261130-0148.jsonl`, `summary-20261130-0148.md`: baseline run, 8 letters x 5 runs (40 calls), the Portal prompt at temperature 1.3.
- `raw-20261130-0142.jsonl`, `summary-20261130-0142.md`: first successful check, letter L17, 2 runs.
- A run at 01:39 used a wrong key (HTTP 401, no answers) and is not kept.
Model `nvidia/nemotron-3-ultra-550b-a55b:free` (OpenRouter). Analysis: docs/ai-experiment.md. No key is stored in these files.
