# Benchmark results: 2026-12-05

Setup: same ticket and 3 questions (team: choice, urgency: score 0–2, refund:
noul); 1 warm-up + 20 timed calls per row. Laya runs locally in podman on the CPU
(Intel Core Ultra 7 258V, WSL2, 22 GB), `laya-multilingual` only. pplx-decider
v1.3 is hosted on Munito EU (`api.eu.munito.ai`), called from Bulgaria.
Raw data is in `results/`.

| Endpoint | Ticket | Median | p95 | team | urgency (0–2) | refund |
|---|---|---|---|---|---|---|
| Laya (local CPU) | EN | **195 ms** | 203 ms | billing, conf 0.99 | 1.82 ("now"), conf 0.54 | 0.98 |
| Laya (local CPU) | BG | **222 ms** | 229 ms | billing, conf **0.63** | 1.71 ("now"), conf 0.40 | 1.00 |
| pplx-decider v1.3 (EU) | EN | 303 ms | 330 ms | billing, conf 1.00 | 1.08 ("today"), conf 0.82 | 1.00 |
| pplx-decider v1.3 (EU) | BG | 296 ms | 330 ms | billing, conf 1.00 | 1.17 ("today"), conf 0.74 | 1.00 |

LLM baseline (not in `bench.py`; 5 calls through the demo app, EN ticket):
`qwen/qwen3.8-27b` on Munito EU, median **1,308 ms**, 180 input + 104 output
tokens (76 of them reasoning), **$317 per 1M tickets** (pplx-decider v1.3: $3.00).

## Findings for the talk

1. **Local is as fast as the cloud.** Laya on a laptop CPU (195 ms EN, 222 ms BG)
   is faster than pplx-decider over the network (about 300 ms).
2. **All models agree on the easy questions** (team = billing, refund = yes).
3. **They disagree on the judgement call.** Urgency ranges from "today" (pplx,
   1.08) to "now" (Laya, 1.82), and every confidence is low (0.40–0.82). This is
   exactly where the policy gate should escalate. Good live material.
4. **Language matters for the small model.** Laya's team confidence drops from
   0.99 (EN) to 0.63 (BG), which would be escalated at a 0.9 threshold. pplx stays
   at 1.00 in both languages.
5. Caveat: one ticket, 20 repetitions. This measures latency and consistency,
   not accuracy.

## Ops notes

- Pin the model with `LAYA_MODELS=multilingual`, `LAYA_DEFAULT_MODEL=multilingual`,
  `LAYA_MAX_LOADED=1`, and send `"model": "multilingual"` in each request (the
  response's `routing.reason` confirms it). Without these settings, laya-serve
  preloads all 3 checkpoints, using about 7.5 GB of RAM.
- `laya-serve` ignores `--help` and starts the server. Configure it with
  environment variables only.
- When all checkpoints were loaded, laya printed a warning that one checkpoint
  "ships invalid temperatures … treat confidence … as uncalibrated". The warning
  doesn't appear with multilingual only.
