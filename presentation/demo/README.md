# Demo: one ticket, two decision models, one LLM

## Run

```bash
cd presentation/demo
./run.sh          # starts podman's API socket, builds and starts laya + demo app
# open http://localhost:8080
./run.sh down     # stop
```

Needs `.env` with `MUNITO_API_KEY` (git-ignored). Podman storage is **per user**:
the first run on a new account builds both images (about 1.5 min) and downloads
the Laya weights (about 650 MB) into the `laya-hf` volume. Later starts take seconds.

## Use

- **Scenario** dropdown: 5 prepared tickets (`scenarios/*.json`). You can edit
  the ticket text live.
- **Gate on / Threshold:** which model the policy gate trusts, and the
  confidence needed to act.
- **Escalate to LLM:** sends low-confidence questions to the LLM, which returns
  reasoning and a decision.
- **Replay:** shows the last successful live run (`recordings/`). Use it as the
  fallback if the network fails. Every successful live run overwrites its recording.
- Keyboard shortcut: Ctrl+Enter runs. URL parameters: `?s=04-injection&replay&autorun`.

## Notes

- LLM order is set in `config.yaml`: `qwen/qwen3.8-27b`, then `google/gemma-4-12b`.
  If Qwen's quota runs out, the page falls back to Gemma and the card shows it
  (happened on 9 Nov 2026). Qwen reasons before answering, so the LLM token
  limits are 1,500 (baseline) and 2,000 (escalation); at 400, scenario 2 came back
  empty because all tokens went to reasoning.
- Decision models: pplx-decider v1.3 (Munito EU) and Laya (local).
- Warm up before the talk: run every scenario once (this also refreshes the recordings).
- Benchmark: `python3 bench/bench.py --runs 20` → `bench/RESULTS.md`.
