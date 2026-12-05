# Research notes: Decision Models SOTA

Read on 2026-11-09. These are summaries of the fetched pages. Numbers are as the
sources report them, and none of them has been reproduced by us.

**Not read** (login, paywall or non-text): Medium reranker article (HTTP 403),
the LinkedIn short links and comment thread, the Gemini shared chat, the YouTube
video, the secondbrainos.dev reader (single-page app).

---

## 1. Vendor claims: TypeSafe Jev
Source: https://typesafe.ai/

- Early access ("Version 0.01"), launched 15 Sep 2026. Claims a new architecture,
  a new sampler and a new training algorithm (RLCD), with no technical details.
- Headline: **"193.6x faster, 444.6x cheaper"** than LLMs on System One workflows.
  The page's own example ($0.000081 / 0.114 s vs. $0.013880 / 8.566 s) works out
  to about **171x cheaper and 75x faster**, which doesn't match the headline.
- $42 per **billion** input tokens, output free. Also claims "Zero Hallucinations".
- MindStudio: per Vercel AI Gateway data, Jev was the fastest-adopted model in
  that gateway's history. MindStudio frames it as a third building block next to
  deterministic code and LLMs, for "semi-deterministic" problems.

## 2. Reverse engineering: Archer Hume, "Jev's architecture unmasked"
Source: https://archerhume.com/posts/jevs-architecture-unmasked/

- About 10,000 black-box API calls: latency, token accounting, option-order tests,
  calibration.
- All probabilities come out **in parallel, not token by token**. The "sampler" is
  most likely a direct softmax readout, and `output_tokens` is a billing artefact.
- Best guess: a causal transformer that encodes the shared state once, with
  isolated question branches. Possibly a sparse MoE (unverifiable).
- The tokenizer matches none of 192 public tokenizers. The closest is Qwen, at
  348 of 415 probes.
- MMLU-Pro 84.6%. MMLU calibration error 0.031 over 1,200 items, but 990 of those
  are in the 0.9–1.0 bin.
- Caveats: one account, one region, and parts are speculative.

## 3. Independent evaluation: Dr. Oliver Borchers
### 3a. "Is Jev actually any good? A field test on fresh data"
Source: https://www.drborchers.com/en/blog/jev-field-test/
**Origin of `which_tool.png`.** The repo is `decision-model-audit`.

- Data: 400 arXiv papers from Sep 2026 (8 CS categories), 358 Federal Register
  documents, and constructed Noul cases.
- Compared: Jev 1.13; GPT-6 Luna, Gemini 3.5 Flash-Lite, Claude Haiku 4.5,
  Claude Sonnet 5; open zero-shot models (GLiNER2.5-Decide, DeBERTa-v3 NLI,
  GLiClass, Laya, Eikos-4B, SemIf); embeddings + logistic regression.

| Metric | Jev | Others |
|---|---|---|
| Accuracy | 86.3% | LLMs 87.3–89.8% (not significantly different); open zero-shot 43.5–80.5% |
| Cost / 1,000 decisions | $0.035 | GPT-6 Luna $0.065, Sonnet $2.48 |
| Median latency | 0.47 s | LLMs 0.77–2.14 s |
| ECE (calibration error) | 0.068 | — |
| Embeddings + LR, 50 labels/category | — | 85.0% |

- **Calibration problem:** 51.5% of Jev's answers have confidence 1.0. Yes/no
  probabilities summed to a median of 1.25, and calibration error rose to 0.251
  when the same thing was asked as a yes/no question.
- Jev is more stable across prompt variations than LLMs. Asking models for
  written justifications *lowered* accuracy by 4.5–7 points.
- Caveats: mostly Choice questions; snapshot of hosted APIs; local models limited
  to 16 GB; most conditions run once.

### 3b. "Do you even need a decision model?"
Source: https://www.drborchers.com/en/blog/do-you-need-a-decision-model/

- 15 decision models on the same 400 papers plus new tasks. Main point: accuracy
  barely separates the models, so choose by **labels, autonomy and cost**.
- With labels, use embeddings + LR: 85% with 400 labels, about the same as Jev
  zero-shot (86%). That beat fine-tuned Laya and ModernBERT (about 80%), which
  needed 42 runs and about 5 GPU hours.
- With no labels: Clef (85.8%, open weights) and pplx-decider match Jev, but
  prices differ by up to 13x.
- Changing options (pick 1 of 5 titles): decision models score 97–99%, and plain
  embedding similarity scores 97%.
- **Autonomy at a 5% error target:** Jev could automate almost nothing because
  of its overconfidence. GLiDE, Clef and pplx-decider could each automate a
  little over half.
- OpenAI Decisions API (measured during its beta; GA since 22 Oct 2026): 85.5% accuracy, 60% of answers at confidence 1.0.

## 4. Clef (Cloudflare)
Sources: https://blog.cloudflare.com/clef-decision-models/,
https://developers.cloudflare.com/workers-ai/models/clef/

- Clef uses a frozen Qwen3.8-27B backbone. Clef-flash uses Qwen3.5-9B. Apache-2.0
  open weights, and also hosted on Workers AI (`@cf/cloudflare/clef`).
- Prefill-only: all valid schema choices are scored in parallel. Training used
  label-smoothed cross-entropy + Brier loss + RLCD.
- Accepts images (Jev: text only). 64k context (Jev: 32k). Jev-compatible API.
- BFCL: Clef 98.47, Clef-flash 98.76, Jev 95.75. Median latency: Clef 209 ms,
  Clef-flash 39 ms, Jev 524 ms.
- Cloudflare says it doesn't store or train on requests.

## 5. Applications

### Retrieval: DecisionRAG
Source: https://academy.dair.ai/papers/retriever-free-retrieval-navigating-documents-with-decision-models-2610.35868

- Replaces the first-stage retriever: a decision model walks topic → document →
  passage, scoring all branches in one pass.
- Beats dense retrieval + an 8B reranker with no training: **+13.8 R@1**
  (MultiDoc2Dial), **+17.4 Hit@1** (NQ). Judging candidates in a shared context
  alone adds +7.7 / +6.5.
- 0.7–1.8 s and 0.2–2.3 ¢ per query. Needs a well-organized corpus hierarchy, and
  a branch pruned early stays lost.

### Routing: vLLM Semantic Router
Source: https://vllm-sr.ai/blog/decision-models/

- "Decision 1.0" family of six open-weight models: Kai-0.6B and Lex-0.6B
  (encoders), Eos-0.8B, Sol-2B, Nox-4B and Lux-9B (Qwen3.5 + a shared candidate head).
- Across 54 tasks: Lux 76.94, Nox 73.09, Sol 66.32, Eos 61.89, Kai 53.52; hosted Jev 81.05.
- Native integration in vLLM-SR is still **planned**. The models expose the SystemOne API.

### Evaluation
- **DeepEval JevEval** (https://deepeval.com/blog/introducing-jev-as-a-judge):
  Jev answers bounded questions and DeepEval computes the score with fixed math.
  Supports weighted questions, strict mode and multi-turn. No cost or agreement
  figures are published.
- **jeval** (https://jeval.dev/): 60 evaluators (autoevals, RAGAS, UiPath,
  promptfoo), 38 answered by Jev and 22 code checks, all in **one call**.
  About $0.00004 per item and about 200 ms for a 6-evaluator RAG suite. Claims
  272x lower cost than judge calls. Free tier: 1,000 evaluations per day.

### Coding agents
- **jevgrep** (https://github.com/dzhng/jevgrep): Jev judges relevance across
  folders, files and declarations. On 10 SWE-bench tasks, both setups solved
  8/10, and cost fell 28.6% (25.8% including Jev). Single run.
- **pi** (https://pi.dev/docs/latest/models): classifier models (Jev, Clef,
  GPT-6 Luna, Microsoft-Decision-1, llama.cpp) are reachable only through the
  `codemode` tool (`"defaultTools": ["+codemode"]`) via
  `models.classify(model, {state, questions})`.

## 6. Open / local models

The **SystemOne API** (`POST /v1/systemone` with `state` and `questions`, question
types Choice / Score / Noul) has become a de facto standard. Kev, Strands
Decider, usejev (Laya), Clef, the vLLM-SR models and the TypeSafe SDK all speak it.

| Model / tool | Approach | Size | Runs on | Notable numbers | Licence |
|---|---|---|---|---|---|
| **Strands Decider** | Qwen3.5-2B-Base + pointer head | 1.9B (+ Gemma 4 variants) | GPU / Apple / **CPU**; `pip install strands-decider` | JevBench 180/231; at confidence ≥0.9 about 95% correct; 115 ms on RTX 3090; retrains in about 11 h on one 3090 | Apache-2.0 |
| **Kev** | Qwen fine-tune + decision head | 0.8B / 4B / 9B / 27B | 0.8B: 4 GB GPU or Mac; **CPU** via `--device cpu` | Kev-27B 52.3 vs Jev 54.0 on held-out index; MMLU-Pro 0.675 vs 0.840 | Apache-2.0 |
| **Laya** / **usejev** | ModernBERT / mmBERT encoder | 322–421M | **CPU** (ONNX, Docker); `pip install laya` | 32.8 ms on T4; 0.766 (fine-tuned); weak zero-shot; multilingual variant covers 100+ languages | Apache-2.0 |
| **AnyJev** | Logit readout from any LLM + order/prior debiasing | any | transformers, vLLM, SGLang, **llama.cpp (GGUF)** | BANKING77 / Qwen3-8B: accuracy 0.747→0.803, auto-decidable share at 5% risk 7.7%→46.3% | Apache-2.0 |
| **SemIf** (ex-OpenJev) | Logit readout from frozen Qwen3.5-4B | 0.6B–27B | CUDA (RTX 3090), MLX, **CPU via llama.cpp**, browser WebGPU demo | 1.02 s direct readout vs 5.33 s generating JSON (21 decisions) | MIT |
| tev1-4B-exp (Together) | LoRA on Qwen3.5-4B, answers with option letters | 4B | Hosted on Together | 880/1000 (dev set); logprobs not calibrated | MIT code |
| jevlike | Train-your-own option scorer | small | CPU / MPS / CUDA | about 98% on synthetic data; research starter | — |
| imajev-4b | LoRA on Qwen3.5-4B, images + **"unknown" probability** | 2B / 4B / 9B | GPU, MLX | 83.9% ImajevBench; #1 on JevBench v1.4.2.2 | Apache-2.0 |
| Jev-Omni | Gemma 4 12B; text, image, audio, video | 12B | CUDA, about 50 GB | 86.15% JevBench | Apache-2.0 |
| Clef / Clef-flash | Frozen Qwen backbone + RLCD | 27B / 9B | Workers AI, or a large GPU | see §4 | Apache-2.0 |

Apidog overview (https://apidog.com/blog/openjev-open-source-jev-alternatives/):
the open alternatives give "a ranking with a confidence gap, not calibrated
probabilities". Test them behind a Jev-shaped adapter and compare with the real API.

## 7. Taxonomy of approaches (synthesis)

1. **Hosted, proprietary, RL-calibrated:** Jev (RLCD), d1, Decider 1.
   - OpenAI Decisions API: hosted on `gpt-6-luna`, OpenAI's small general LLM. OpenAI doesn't say how the probabilities are produced; in spirit it may be closer to group 3 (an existing LLM answering with probabilities) than to Jev. Unconfirmed.
2. **LLM + decision head, fine-tuned:** Clef, Kev, Strands Decider, pplx-decider, imajev, Decision 1.0 (Eos–Lux).
3. **Logit readout from a frozen LLM, no training:** SemIf / OpenJev, AnyJev, mini-jev, tev1.
4. **Encoders (BERT lineage):** Laya, GLiNER2.5-Decide, Von, Kai / Lex.
5. **Contrastive:** CLM (embeds state and actions, ranks by similarity).
6. **Classic baseline:** embeddings + logistic regression (Borchers: 85% with 50 labels per category).

## 8. Tensions worth showing on slides

- **Calibration is the main selling point and also the weakest point.** RLCD
  promises calibrated probabilities. Archer Hume measured a good ECE on MMLU, but
  Borchers found 51.5% of answers at 1.0, so at a 5% error target Jev could
  automate almost nothing.
- **Accuracy doesn't separate the models.** Jev, small LLMs, Clef, pplx-decider
  and embeddings + LR all land in the 85–90% range on the field test. The
  differences are cost, latency, autonomy and data residency.
- **Vendor marketing vs. arithmetic:** "193.6x / 444.6x" vs. the page's own
  example (75x / 171x). "Zero hallucinations" vs. TypeSafe's own known limits
  (arithmetic, counting, dates, prompt injection).
- **The interface outlived the model:** the SystemOne API shape is now an open
  standard that local models implement.

## 9. Hosted access we have: Munito AI (EU)
Docs: https://docs.munito.ai/reference/api/createDecision

- An open-model cloud focused on the EU (backed by Y Combinator). Zero data
  retention by default and a DPA. EU / US hosts: `api.eu.munito.ai`, `api.us.munito.ai`.
- **SystemOne-compatible:** `POST https://api.munito.ai/inference/systemone`, which
  works as a TypeSafe SDK base URL. Auth: `Authorization: Bearer <key>` or `x-api-key`.
- Body: `model`, `state` (string / object / array), `questions` (1–64 entries,
  types `noul` / `choice` / `score`), optional `images` (pplx-decider only, up to 8).
- Response: `answers` (Noul → `noul`; Choice → option + `probabilities` +
  `confidence`; Score → level + `legend` + `probabilities` + `confidence`) and `usage`.

| Model | Input | Context | Price (EU, per 1M tokens) | Free tier limits |
|---|---|---|---|---|
| `perplexity-ai/pplx-decider-v1.3` | text + image | 256K | input $0.02, output $0 (priority $0.035, flex $0.01) | — |
| `perplexity-ai/pplx-decider-v1.2` | text + image | 256K | input $0.02, output $0 | 400 RPM, 75k input TPM |

**Update 5 Dec 2026:** `GET /models` lists only `pplx-decider-v1.3` for decisions; v1.2 returns identical results (probably an alias). The demo uses v1.3.

Borchers measured pplx-decider as matching Jev on accuracy and among the few
models that could automate about half of decisions at a 5% error target (§3b).

## 10. "LLM + Jev or Clef: Pick the right brain" (Rakesh Gohel)
Sources: LinkedIn post https://lnkd.in/p/dMSj2a52, infographic `llm-jev-clef.gif`

- "Big brain for reasoning, fast brain for deciding." From the same agent context
  (ticket, request, tool state), route by question type: **open-ended → LLM**,
  **bounded decision → Jev**, **visual input → Clef**. All three feed
  application code that validates the result, applies thresholds, and routes or
  escalates.
- Jev started the category and is the model Cloudflare benchmarks against. It is
  text-only, yet still beats Clef on a few of Cloudflare's own tasks (When2Call,
  agent trace observability).
- Clef / Clef-flash: Apache-2.0, image input, a "fully Jev-compatible" API.
  Classified a website in about half the time of gpt-oss-120b, which returned
  only two classifications.
- Cloudflare's reported median latency over 43 evals: **Clef-flash 38.8 ms, Clef
  209.3 ms, Jev 524.1 ms**. These are model latency, not end-to-end.
- Advice: list every decision your agent makes, mark the ones with fixed answers,
  pilot a decision model on those, and measure on your own data before trusting
  any vendor benchmark.

## 11. "When the Reranker Becomes the Decision Layer" (Plaban Nayak, 3 Oct 2026)
Source: `Reranker_Becomes_Decision_Layer-Plaban_Nayak_Level_Up_Coding.pdf` (only the first 8 of 71 pages read)

- Every RAG pipeline makes three hidden decisions: *should I retrieve at all?*,
  *which chunks are good?* and *do the citations hold?* Most pipelines skip them
  or never measure them.
- "Vector distances can only measure semantic proximity, not correctness under
  your business logic."
- Cross-encoders (BGE, ColBERT, Cohere) are fast but "frozen in time" and can't
  be steered. LLM-as-reranker can be steered but is expensive and slow. A
  decision model can be steered through its criteria and is cheap.
- Primitives mapped to RAG: **Noul** handles filtering, quality gates and
  citation checks; **Choice** handles in-scope / out-of-scope / unsafe routing
  and picking the authoritative source; **Score** (a 0–4 relevance ladder)
  reorders the top-K. The same expected score of 2.0 can mean "split between
  irrelevant and direct answer" or "confidently supporting", and the
  distribution tells you which.
- **Policy steering:** same chunks, same retriever, two plain-English policies
  ("authoritative v2 only" vs. "fast workaround"), two different rankings. "The
  weights stay still while the business rules move."
- Headline numbers (the author's benchmark): top-1 retrieval accuracy **21% →
  54%** when Jev reranks BM25 output; **87% faster** than Claude-as-reranker on
  the same 0–4 rubric; **about 99% cheaper** per query with the same ranking
  outcome; 64 parallel decision pools ran in **7.6 s instead of 40 s** sequentially.

## 12. Panda Router (AICodeKing video, recap via Gemini)
Source: https://youtu.be/Xa0Zhl8ljPY

- Problem: the lead "architect" agent in a multi-agent coding tool (PandaCode)
  picks models badly. It either overuses the flagship (Opus) or underpowers hard
  tasks.
- **Panda Router:** a 32M-param student encoder (distilled from a 150M teacher)
  running on CPU via ONNX. About 31 MB, **10–25 ms** per decision. It scores task
  category, difficulty (1–10), required skills and flags.
  **Deterministic code** then picks the model from JSON model cards (price,
  latency, context, skills). User tier preferences weigh 70% of the decision.
- **Escalation ladder:** the router produces a ranked list. On a verifiable
  failure (tests, type checks) it steps up to a stronger model and never steps
  down. Also has failover across harnesses and a 10-minute pause for broken models.
- Results: a single pick solved **77/100 tasks at about $1 per 100**, against
  GPT-6.1 Saul at 79/100 for about $111. With one escalation step it reached
  **about 91%**, near the 94% ceiling.
- Lesson for the talk: the decision model **classifies**, code **decides**, and
  a bigger model is the **fallback**.

## 13. Local model choice: Laya via `laya[serve]`
Source: https://pypi.org/project/laya/ (v0.4.30)

- `pip install "laya[serve]"` (Python ≥3.10) gives a `laya-serve` command that
  exposes `POST /v1/systemone`, compatible with TypeSafe's Jev API. A batch
  endpoint is also available. Runs on CPU (`device="cpu"`; auto order is
  CUDA → MPS → XPU → CPU).
- Checkpoints: `convaiinnovations/laya` (English),
  `convaiinnovations/laya-multilingual` (mmBERT, 100+ languages),
  `convaiinnovations/laya-typed-decisions` (fine-tuned, 0.766). The `Router`
  reports which checkpoint answered.
- Expect weak zero-shot accuracy. Borchers placed Laya among the open zero-shot
  models scoring 43.5–80.5%, and Choice sets above 20 options degrade.
- usejev (Bun + ONNX + Docker) is an alternative with a playground UI. It's more
  setup work: a 4 GiB container VM ran out of memory there.

## 14. Contrastive Language Models (CLM), Stanford + NVIDIA Research, 23 Sep 2026
Sources: https://contrastive-lm.notion.site/ (`clm_article.pdf`; only pages 1–6
rendered, and pages 7–13 of the export are blank), `clm_game_race.gif`, `clm.jpg`

- Authors: Jacky Kwok (lead), Hangoo Kang, Tarun Suresh, Jon Saad-Falcon, Marco
  Pavone, Christopher Ré, Azalia Mirhoseini. Code is "CLM on GitHub" (the link
  wasn't captured in the PDF).
- **What it is:** a System One model trained with a **contrastive objective
  (InfoNCE)** connecting states and actions. A state encoder and an action
  encoder map into a shared space, and the score is the **cosine similarity**.
  Each encoder is a **frozen LLM** whose final-token hidden state is
  L2-normalised and passed through an **MLP projection head, the only trainable
  part**. At inference it scores each candidate action against the state and
  picks the best.
- **CLM-8B:** pre-trained on 60M Nemotron Q&A pairs, mid-trained on 30M
  synthetic hard negatives, post-trained on 1M agentic trajectories. It
  disaggregates states and actions, so their embeddings can be **cached and
  reused**, which is where the speed comes from.
- **Zero-shot vs. Jev:**

| Task | CLM-8B latency | Jev latency | CLM success | Jev success |
|---|---|---|---|---|
| T-Rex game | 16.5 ms | 149.8 ms | 5/5 | 5/5 |
| Tool calling (BFCL V4) | 76.8 ms | 125.5 ms | 95.2% | 99.2% |
| WikiRacing | 79.8 ms | 225 ms | 26/30 | 30/30 |
| Super Mario | 33.5 ms | 132.6 ms | 5/5 | 5/5 |

  "Up to 9x faster" refers to T-Rex (16 ms vs. 150 ms on an RTX 4090). **Note:**
  on success rate Jev is equal or *better* on every task, so the authors' "on
  par" is generous.
- **As a verifier** (fine-tuned Qwen3-8B, picking the best of several candidate
  solutions; latency on H100):
  - DeepSWE: **CLM 81.6% vs. Jev 71.1%**; Pass@1 baseline 73.7%; 79 ms vs. 449 ms (5.7x).
  - Terminal-Bench 2.1: **CLM 87.6% vs. Jev 83.1%**; Pass@1 84.0%; 32 ms vs. 131 ms (4.1x).
  - "Jev fails to serve as a verifier for long-horizon tasks, performing below
    the random-selection (Pass@1) baseline."
  - Small samples: 38 DeepSWE and 30 Terminal-Bench held-out tasks. Candidates
    were generated by Opus 5 and Fable 5.
- Also claims scaling laws: contrastive loss falls as a power law in compute,
  model size and data. Details are on the blank pages.
- **For the talk:** CLM is the clearest example of a *different* architecture,
  embedding plus similarity instead of question answering. Faster, especially
  with many reusable candidates. Better as a verifier after fine-tuning, but
  not more accurate zero-shot.
