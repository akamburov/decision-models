# Demo plan: "One ticket, two decision models, one LLM"

Goal (10 min, section 7 of the talk): show live that the **same request** goes to
EU-hosted and local decision models through **one API**. Then compare answers,
confidence, latency and cost with an LLM generating JSON, and end with the
"decision model first, LLM for the hard cases" pattern.

## Architecture

```mermaid
flowchart LR
    B["Browser<br/>demo page (localhost:8080)"] --> C["demo backend (FastAPI)<br/>one SystemOne client<br/>holds the API key"]
    S["scenarios/*.json<br/>state + questions"] --> C
    C -->|"POST /inference/v1/systemone"| P["pplx-decider-v1.3<br/>Munito EU"]
    C -->|"POST /v1/systemone"| L["Laya (laya-serve)<br/>podman, localhost, CPU"]
    C -->|"POST /inference/v1/chat/completions<br/>JSON prompt + parse"| Q["qwen3.8-27b (LLM baseline)<br/>Munito EU"]
    P & L & Q --> N["normalise answers"]
    N --> G["policy gate<br/>confidence ≥ threshold → act<br/>else → escalate to LLM"]
    N & G --> B
```

**Why these three endpoints**

| Endpoint | Role in the story |
|---|---|
| `perplexity-ai/pplx-decider-v1.3` (Munito EU) | Strong hosted model and the gate's primary. Borchers found pplx-decider matches Jev and could automate about half of decisions at a 5% error target. Output tokens are free. Accepts images. |
| **Laya** (local, CPU, podman) | "Runs on my laptop, no internet, data never leaves." Small (322–421M params). Expected to be weaker zero-shot, which is an honest point for the reality check. The multilingual checkpoint lets us try a **Bulgarian** ticket. |
| `qwen/qwen3.8-27b` (Munito EU, chat) | LLM baseline: the same questions as a JSON prompt. It's the backbone Cloudflare froze for Clef, so the story is "same brain, chatting vs. deciding". |

Both decision models speak the same `state` + `questions` protocol, so only
the base URL and model name change. The LLM gets the same questions as a JSON
prompt.

The live disagreement moment comes from Laya:
on the main ticket it says urgency "now" (1.82, conf 0.54) while pplx-decider
says "today" (1.08, conf 0.82).

## Configuration

```
presentation/demo/
├── .env                  # MUNITO_API_KEY (git-ignored)
├── config.yaml           # endpoints, models, prices, thresholds
├── compose.yaml          # podman compose: laya + demo app
├── app/
│   ├── main.py           # FastAPI: /api/scenarios, /api/run (parallel calls, + replay mode)
│   ├── static/index.html # single page: ticket editor, model cards, bars, gate
│   └── Containerfile
├── scenarios/            # one JSON per demo step (EN + BG)
├── recordings/           # saved responses for offline fallback
└── laya/Containerfile    # local Laya server
```

`config.yaml` (current, abridged):

```yaml
endpoints:
  pplx:
    kind: systemone
    url: https://api.eu.munito.ai/inference/v1/systemone
    model: perplexity-ai/pplx-decider-v1.3
    auth_env: MUNITO_API_KEY
    price_per_m: {input: 0.02, output: 0.0}
  laya:
    kind: systemone
    url: http://127.0.0.1:8000/v1/systemone   # overridden by LAYA_URL in compose
    model: multilingual                        # only checkpoint we download (EN + BG)
    price_per_m: {input: 0.0, output: 0.0}

llm:
  url: https://api.eu.munito.ai/inference/v1/chat/completions
  models:                                      # tried in order on quota/5xx errors
    - id: qwen/qwen3.8-27b
      price_per_m: {input: 0.20, output: 2.70}
    - id: google/gemma-4-12b
      price_per_m: {input: 0.11, output: 0.33}

policy:
  primary: pplx                                # whose answers the gate acts on
  threshold: 0.90                              # act if confidence >= threshold, else escalate
```

**Laya container:** `python:3.12-slim` with `pip install "laya[serve]"` and
CPU-only PyTorch wheels. The Hugging Face cache sits in a named volume so the
weights download once. Runs with
`podman run -p 127.0.0.1:8000:8000 ...`. Why a container: the host has
Python 3.15, which PyTorch wheels may not support yet, and a container gives the
same setup on the day of the talk.

**Web page (decided: web page, not terminal):** a small FastAPI backend plus
**one static HTML page** (no front-end build step). The backend keeps the API key
server-side and calls all endpoints in parallel. The page shows:

- the ticket text (editable live) and the questions with their options
- one card per model: chosen answer, **probability bars** for every option,
  confidence, latency (ms), tokens and estimated cost
- the LLM card showing the raw JSON it wrote, parse time and cost
- a **policy gate** strip: ✅ act / ↗ escalate per question, with the threshold
  on a slider
- a scenario dropdown, a language switch (EN / BG) and a "replay" toggle for the
  offline fallback

Both containers run with `podman compose up`. The page is served at
`http://localhost:8080` and opened in a browser tab next to the slides (or
embedded in Slidev with an iframe).

## Demo flow (10 min)

| # | Step | Scenario | What the audience sees | Talk section it supports |
|---|---|---|---|---|
| 1 | One call, three decisions | `01-ticket.json` | pplx-decider v1.3: billing 1.00, urgency 1.08 ("today", conf 0.82), refund yes, in about 0.3 s | 3. What a decision model is |
| 2 | Same request, cloud and laptop | `01-ticket.json` | pplx and Laya side by side; Laya (on the laptop, ~200 ms) says "now"; the gate escalates urgency only | 5. Landscape, API as a standard |
| 3 | vs. an LLM | `01-ticket.json` | Qwen writes JSON: ~1.3 s, reasoning tokens, has to be parsed, no real probabilities; $317 vs. $3 per 1M tickets | 4/8. Cost and latency |
| 4 | New label, no training | `02-new-label.json` | Add a "subscriptions" team and run again | 3. Labels in the request |
| 5 | Hard case → escalate | `03-ambiguous.json`, `04-injection.json` | Lower confidence or a manipulated answer: on the injection ticket Laya is fooled ("sales"), pplx and Qwen say "technical"; the gate escalates the unsure questions to the LLM | 4. Calibration, 9. Decision-model-first pattern |
| 6 | Bulgarian ticket | `05-bulgarian.json` | Laya-multilingual vs. pplx on a ticket in Bulgarian | Local / EU angle |

Optional backup scenario: `06-policy-swap.json`, the reranker example (same 4
chunks, two plain-English policies, two rankings) if time allows or as a Q&A answer.

## Risks and fallbacks

| Risk | Mitigation |
|---|---|
| Network or Munito outage during the talk | The **Replay** toggle (or `?replay`) shows the last successful live run from `recordings/`. Backup slides 20–21 hold screenshots. Laya still works offline. |
| Provider drops or renames a model | Check `GET /models` the day before and run every scenario once. |
| LLM slow on the hard scenarios | Qwen reasons first: scenario 2 takes 10–18 s, scenario 4 ~10 s. Token limits are 1,500 (baseline) and 2,000 (escalation); at 400, answers came back empty. Keep Replay ready for scenario 2. |
| Rate limits | Free tier is 400–600 requests per minute; the demo makes about 30 calls in total. |
| Laya slow or out of memory on CPU | Measure beforehand. Warm it up before the session (first call loads the model). |
| Laya gives poor answers | Present it honestly as "small and local = weaker; that's the trade-off". |
| Model behaviour changes before 7 Dec | Re-record the replays during the final rehearsal. |

## Cost

pplx-decider v1.3 is about 150–220 input tokens per call at $0.02 per 1M, which
is effectively zero ($3 per 1M tickets). Qwen costs about $0.0003 per baseline
call ($317 per 1M tickets) and up to $0.004 for a long escalation. The whole demo,
including rehearsals, should cost **well under $0.10**.

## Decisions

1. LLM baseline: `qwen/qwen3.8-27b` (the Clef backbone). ✅
2. Escalation in step 5: **live**. Low-confidence answers are sent to Qwen, which returns reasoning and a decision; the page shows the extra time and cost. ✅
3. Bulgarian scenario: included (the **ticket** only; the page UI stays in English). ✅
4. Output: web page. ✅
5. Local model: **laya-multilingual only** (one download, covers both the EN and the BG ticket). ✅
