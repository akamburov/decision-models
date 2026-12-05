# Sources: Decision Models (Jev & alternatives)

> Local files referenced below (PDFs, images, research notes) are in `sources/`, which is git-ignored. They are third-party material kept for local use only.

Reading list on "System One" / decision models: models that choose from options
you supply (multiple choice, scores, confidence) instead of generating free text.

---

## 1. Core concepts & explainers

| Source | Link | Notes |
|---|---|---|
| Jev: an LLM for decisions, not chat (Denis Timonin, LinkedIn article, 22 Sep 2026) | https://www.linkedin.com/pulse/jev-llm-decisions-chat-denis-timonin-nzxue | Introduction: API shape, calibration, cost, Jev vs. LLM. Local copy: [PDF](sources/jev_llm_for_decisions_not_chat_linkedin.pdf). Summary in §8 |
| Jev's architecture unmasked (Archer Hume) | https://archerhume.com/posts/jevs-architecture-unmasked/ | Architecture deep-dive |
| What is Jev? Inside the AI classifier model (MindStudio) | https://www.mindstudio.ai/blog/what-is-jev-classifier-model | Discriminative vs. generative (see Key claims) |
| System One models (Second Brain OS, track "Jev") | https://secondbrainos.dev/#/read/track-jev/system-one-models | Reference only. Site: https://secondbrainos.dev/ (free guides for AI engineers: an agent course, five handbooks, a second-brain project, curated links; plain markdown) |
| On CLMs (LinkedIn post) | https://lnkd.in/p/dD_EQjin | Contrastive Language Models vs. Jev; summary in §7. Project page: https://contrastive-lm.notion.site/ (Stanford + NVIDIA). Local copy: [PDF](sources/clm_article.pdf), race GIF: [clm_game_race.gif](sources/clm_game_race.gif). Summary in research-notes §14 |

## 2. Models & alternatives

| Source | Link | Notes |
|---|---|---|
| Gemini Decisions API (Google blog, 11 Nov 2026) | https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/ | `gemini-decision-1`: Noul / Choice / Score, up to 1,000 questions, multimodal `input` (not SystemOne `state`); $0.10 per 1M input, $0 output; 150–250 ms claimed. Docs: https://aistudio.google.com/docs/decisions-api. Not on Munito |
| Microsoft-Decision-1.1 GA (Microsoft, 17 Nov 2026) | https://commandline.microsoft.com/microsoft-decision-model-ga/ | GA in Foundry, OpenRouter, Vercel; accepts images; >2× faster than Decision-1 at the same cost; 68 on AA Decision Index v2.1. No request schema or regions given |
| Clef: decision models (Cloudflare blog) | https://blog.cloudflare.com/clef-decision-models/ | Zero-shot classification with categories set per request (see Key claims) |
| LLM vs Jev vs Clef: "Pick the right brain" (LinkedIn post, Rakesh Gohel) | https://lnkd.in/p/dMSj2a52 | Infographic: [llm-jev-clef.gif](sources/llm-jev-clef.gif). Summary in research-notes §10 |
| Ollama tev1 vs Nimble: Same Score, Half the Memory (YouTube) | https://www.youtube.com/watch?v=m7D6xJBhp4A | Benchmark / memory footprint. Probably compares Together's Tev1 with Bespoke Labs' Nimble (§6, #3 and #13) |
| Building in the EU and want Jev? 11 open alternatives (LinkedIn post) | https://lnkd.in/p/dPS_3BCQ | Summary in §6 |
| Kev (Jared Palmer, GitHub) | https://github.com/jaredpalmer/kev | "Small Jev-like decision models you can train and run yourself." A family built on Qwen3.5/3.8, sizes 0.8B–27B. Handles yes/no, multiple-choice and rating questions with calibrated probabilities. Its API matches TypeSafe's System One, so the TypeSafe SDK can call a local Kev server. Includes local/hosted serving, a playground and fine-tuning on your own labels. Benchmarked against Jev. Probably the "Jared Palmer" build mentioned in §6 |

## 3. Applications

### Retrieval & reranking
| Source | Link | Notes |
|---|---|---|
| Retriever-Free Retrieval: Navigating Documents with Decision Models (paper, DAIR.AI Academy) | https://academy.dair.ai/papers/retriever-free-retrieval-navigating-documents-with-decision-models-2610.35868 | LinkedIn post about it: https://lnkd.in/p/d929tkxZ |
| When the Reranker Becomes the Decision Layer (Plaban Nayak, Level Up Coding, 3 Oct 2026) | https://nayakpplaban.medium.com/when-the-reranker-becomes-the-decision-layer-de7309e5efd7 | Local copy: [PDF](sources/Reranker_Becomes_Decision_Layer-Plaban_Nayak_Level_Up_Coding.pdf) (71 pages). Summary in research-notes §11 |

### Agent & model routing
| Source | Link | Notes |
|---|---|---|
| Decision models for agent routing (Gemini shared chat) | https://share.gemini.google/VLQWkGwr83Nl | A recap of the video below |
| "I Built a Tiny Local Model That Outperforms Opus! (by using Orchestration)" (AICodeKing, YouTube) | https://youtu.be/Xa0Zhl8ljPY | Panda Router: a 32M-param distilled encoder (ONNX, CPU, about 31 MB, 10–25 ms) that profiles each sub-task; deterministic code then picks a model from model cards. Escalation ladder that only steps up. Summary in research-notes §12 |
| semantic-router: open, programmable decision layer for models and compute (vLLM) | https://github.com/vllm-project/semantic-router | Blog: https://vllm-sr.ai/blog/decision-models/ |

### Evaluation / LLM-as-a-judge
| Source | Link | Notes |
|---|---|---|
| Introducing Jev-as-a-Judge (DeepEval) | https://deepeval.com/blog/introducing-jev-as-a-judge | |
| jeval playground: run 60 evaluators in one Jev call | https://jeval.dev/app?view=keys | |

### Tooling: pi
| Source | Link | Notes |
|---|---|---|
| Use classifier models in pi | https://pi.dev/docs/latest/models#use-classifier-models | |
| Enable code mode (pi CLI) | https://pi.dev/docs/latest/cli#enable-codemode | |

## 4. Critical evaluation

| Source | Link | Notes |
|---|---|---|
| Is Jev Actually Any Good? A Field Test on Fresh Data (Dr. Oliver Borchers) | https://www.drborchers.com/en/blog/jev-field-test/ | |
| Do You Even Need a Decision Model? (Dr. Oliver Borchers) | https://www.drborchers.com/en/blog/do-you-need-a-decision-model/ | |

## 5. Key claims (with sources)

- **Discriminative, not generative.** Jev classifies inputs into predefined
  schemas instead of writing text.
  [MindStudio](https://www.mindstudio.ai/blog/what-is-jev-classifier-model#:~:text=What%20Is%20Jev%3F%20Inside%20the%20AI%20Classifier,from%20Typesafe%20that%20does%20not%20write%20text.)
- **Zero-shot, per-request options.** Classic classifiers need task-specific
  fine-tuning or fixed categories. Jev works as a zero-shot structured
  classifier, so the options can change on every request without retraining.
  [Cloudflare](https://blog.cloudflare.com/clef-decision-models/#:~:text=While%20classifier%20models%20have%20been%20around%20for,the%20model%20to%20incorporate%20new%20classification%20categories.)

## 6. Notes: "Building in the EU and want Jev?" (LinkedIn post)

Source: https://lnkd.in/p/dPS_3BCQ

- TypeSafe AI launched **Jev** about a month before the post. It's their first
  "System One" model: you give it context plus options, and it picks one (or
  returns a score) along with a confidence value. It's hosted in the US, and the
  author found no EU data-residency option.
- About 15 other models do the same job. The author highlights six:

| # | Model | Provider | Highlights |
|---|---|---|---|
| 1 | Clef / Clef-flash | Cloudflare | Open weights (Apache-2.0), also hosted on Workers AI; text + image; accepts Jev-style requests |
| 2 | d1 | Liquid AI | Hosted; text + image; same three result types as Jev (Noul, Choice, Score) |
| 3 | Tev1-4B-experimental | Together AI | Qwen3.5-4B fine-tune; 2–24 options; Together published a guide to training your own |
| 4 | GLiNER2.5-Decide | Fastino | 340M-param encoder; also does span and relation extraction; runs on CPU |
| 5 | Strands Decider 2B | Strands Labs | Open weights, training data and scripts; built for local agent gates |
| 6 | Decisions API | OpenAI | Generally available since 22 Oct 2026 (public beta from 6 Oct, limited preview before that); model `gpt-6-luna` only; $0.10 per 1M input tokens, output free; image input; US and EU (EEA + CH) processing. Docs: https://developers.openai.com/api/docs/guides/decisions |

- Other builds: Perplexity, Standard Thinking, meraGPT, Bespoke Labs, Mapika,
  Convai, plus individual builders such as Jared Palmer.
- **For EU use:** check the licence tags in the post's visual. OpenAI's Decisions
  API offers processing in Europe.

#### The post's visual: "15 alternatives to Jev"

![15 alternatives to Jev](sources/jev_in_eu.jpg)

*Decision models → allowed answers in, a label or score out.* Legend: green tag =
open weights (Apache-2.0), grey tag = hosted.

| # | Model | Provider | Description | Availability |
|---|---|---|---|---|
| 1 | Clef / Clef-flash | Cloudflare | Text + image decisions on Workers AI | Open weights + API |
| 2 | d1 | Liquid AI | Text + images in; Choice, Score or Noul out | Hosted API |
| 3 | Tev1-4B-experimental | Together AI | Qwen3.5-4B fine-tune; picks from 2–24 options | Weights, licence unstated |
| 4 | GLiNER2.5-Decide | Fastino | 340M encoder; decisions, spans and relations | Open weights |
| 5 | Strands Decider 2B | Strands Labs | Local agent gates, with training data and scripts | Open weights |
| 6 | Decisions API | OpenAI | User-defined answers over text or images | API, generally available (22 Oct 2026) |
| 7 | pplx-decider-v1-27b | Perplexity | 27B fine-tune for typed text + image decisions | Open weights + API |
| 8 | Standard One | Standard Thinking | 3B / 8B models with images and a Jev-style API | Open weights |
| 9 | Decider 1 | meraGPT | Choice, Score and Noul; up to 10 Choice labels | Hosted API |
| 10 | Laya | Convai Innovations | ModernBERT family, with multilingual variants | Open weights |
| 11 | Kev-4B | Jared Palmer | 4B adapter with a decision head and the Jev API shape (see §2) | Open weights |
| 12 | Decider family | Mapika | 2B / 4B / 12B / 35B variants that score allowed answers | Open weights |
| 13 | Bespoke-Nimble-9B | Bespoke Labs | 9B adapter for predictions over allowed answers | Open weights |
| 14 | Von | wfzyx | ModernBERT scores options in one bidirectional pass | Open weights |
| 15 | Open-Jev-9B | Zefan Cai | A Jev-style model, separate from server projects | Open weights |

**11 vs. 15:** the visual lists 15 alternatives. Eleven of them carry a green
open-weights (Apache-2.0) tag: Clef, GLiNER2.5-Decide, Strands Decider, pplx-decider,
Standard One, Laya, Kev-4B, Mapika Decider, Bespoke-Nimble, Von and Open-Jev. That
matches the "11 open alternatives" headline. Tev1's licence is unstated, and d1,
Decisions API and Decider 1 are hosted only.

### Which tool for which decision
Comment thread on the post:
https://www.linkedin.com/feed/update/urn:li:activity:7510722792955367424/?dashCommentUrn=urn%3Ali%3Afsd_comment%3A%287510775194274283521%2Curn%3Ali%3Aactivity%3A7510722792955367424%29&dashReplyUrn=urn%3Ali%3Afsd_comment%3A%287511010627918905344%2Curn%3Ali%3Aactivity%3A7510722792955367424%29

![Which tool for which decision](sources/which_tool.png)

Decision tree. The image's caption says it was "derived from the results of this test, not a general rule":

```
Are there labelled examples?
├─ yes → Around 50 or more per category?
│        ├─ yes → Embeddings + LR (logistic regression): cheap, well calibrated
│        └─ no  → Start zero-shot and collect labels
└─ no  → Rationale, long or image inputs?
         ├─ no  → Jev or similar: recalibrate
         └─ yes → Small LLM with Structured Output
```

- **Always:** check the probabilities on your own data before you use them as a threshold.
- **Long documents:** don't use a fixed-window encoder.
- **Scope:** only covers the tested case (English texts, 6 to 8 categories).
- Source given in the image: `decision-model-audit, results/REPORT.md`
- **Origin confirmed:** the chart comes from Borchers' field test (§4), whose companion repo is `decision-model-audit`. Summaries of all fetched sources are in [research-notes.md](research-notes.md).

## 7. Notes: On CLMs (Contrastive Language Models)

Source: https://lnkd.in/p/dD_EQjin

> Pay attention to this new wave of System One models if you are building custom harnesses.
>
> First Jev. Now, Contrastive Language Model (CLM).
>
> CLM is 9x faster than Jev.
>
> CLM seems to be a better verifier than Jev, particularly at long-horizon tasks.
>
> How do Jev and CLM differ?
>
> CLM is contrastive, and Jev is trained with Reinforcement Learning for Calibrated Decisions (RLCD).
>
> Jev receives a situation plus predefined questions, and returns typed decisions with probabilities. CLM embeds the situation and candidate actions, compares their similarity, then ranks or selects the best match.
>
> The point is that there are several ways to attack this problem, which is exciting.

| | Jev | CLM |
|---|---|---|
| Training | Reinforcement Learning for Calibrated Decisions (RLCD) | Contrastive |
| Input | Situation + predefined questions | Situation + candidate actions (each embedded) |
| Output | Typed decisions with probabilities | Ranking / best match by similarity |
| Speed | Baseline | ~9x faster (per the post) |
| As a verifier | — | Reportedly better, especially on long-horizon tasks |

![CLM architecture](sources/clm.jpg)

What the diagram shows (a CLIP-style setup using a platform-game example):
1. **Contrastive state-action pre-training.** A state encoder (game frames) and an
   action encoder (e.g. "right jump") are trained so matching state·action pairs
   score high on the diagonal of the similarity matrix.
2. **Create action candidates.** Each candidate action (left / jump / right run)
   is put into a template ("Mario should {action}.") and encoded.
3. **Zero-shot action classification.** The current state is encoded and scored
   against each candidate. A softmax over the scores gives probabilities
   (left 5%, jump 80%, right run 15%), and the top action is taken in the game.

## 8. Notes: "Jev: an LLM for decisions, not chat" (Denis Timonin)

Source: https://www.linkedin.com/pulse/jev-llm-decisions-chat-denis-timonin-nzxue
(local copy: [jev_llm_for_decisions_not_chat_linkedin.pdf](sources/jev_llm_for_decisions_not_chat_linkedin.pdf)).
The author is CEO of FlyMyAI, and the article routes all examples through
FlyMyAI's hosted Jev endpoint. The author made no authenticated calls and measured
no accuracy, latency or usage, so every number below comes from vendor documentation.

**What it is.** TypeSafe announced Jev in early access on 15 Sep 2026. It turns
text into typed decisions and never writes a reply. TypeSafe calls the
architecture new but hasn't published it. The article's "BERT, is that you?"
joke suggests Jev does the job BERT-style encoders have done for years.

**Request / answer contract**
- `state` is the text or record to inspect. `questions` holds named decisions,
  each with a `type`, `instructions` and, for Choice/Score, `criteria`.
- **Choice** picks an option and returns a probability for each option, plus `confidence`.
- **Score** rates against ordered levels, e.g. `0: routine, 1: today, 2: now`. It
  returns a probability-weighted average (e.g. 1.05), plus `confidence` and a `legend`.
- **Noul** estimates P(yes), e.g. `noul: 0.95`, and has no separate confidence field.
- Questions are answered **independently**: none sees another's answer. If one
  decision depends on another, make a second request.

**Compared with fine-tuned BERT.** In a fine-tuned classifier, the labels are fixed
in the weights, so adding a label means retraining. In Jev, the labels travel
with each request, so adding a label means editing the request. TypeSafe offers
no customer fine-tuning. Caveat: zero-shot NLI classifiers can also take labels
at request time.

**Calibration.** TypeSafe trains with *Reinforcement Learning for Calibrated
Decisions* (RLCD). "0.7" should mean about 70% of such cases turn out true. That
is a training target, not a guarantee for your workload. The `confidence` field
measures how concentrated the probabilities are. It is not an independent
chance of being correct. Validate thresholds on your own data, and set them per
decision, since a wrong refund costs more than a wrong queue.

**When to use Jev vs. a generative LLM**

| Task | Jev | Generative LLM |
|---|---|---|
| Classify, moderate, route | Pick a category / check a condition | Cases needing deeper reasoning |
| Rank or find duplicates | Judge supplied candidates | Investigate ambiguous comparisons |
| Extract a value | Pick from values your code already found | Answers without a fixed candidate list |
| Write, chat, explain | Supply supporting decisions | Produce the text |
| Run an agent | Check conditions, route known cases | Plan, handle unfamiliar cases |

Checklist: (1) Can ordinary code solve it exactly? Start there. (2) Can you list
the answers? Try Jev. (3) Do you need a reply, explanation or plan? Use an LLM.
(4) Have you measured wrong answers and decided who handles them?

**Pattern: Jev first, then escalate.** Jev filters or sorts every item. Clear cases
go to code, unclear ones (low confidence) go to an LLM or a person. Measure what
the filter drops, because losing the only useful document ruins the answer.

**Cost & latency (vendor figures and assumptions)**
- $0.042 per 1M input tokens, output free. The questions count as input. 1M calls
  × 1,000 tokens comes to **$42**, against **$1,300** for a hypothetical LLM at
  $1/$3 per 1M tokens with 100 output tokens (about 31×).
- TypeSafe reports 70–500 ms responses, measured near its US West Coast service.
  Grouping questions into one call avoids repeated calls.

**API details (via FlyMyAI)**
- Endpoint: `POST https://backend.flymy.ai/api/v1/agents/models/typesafe/jev-1.13/decisions/`
  with the `X-API-Key` header.
- The response includes `answers`, `usage.input_tokens`, `charge_usd` and
  `request_id`. Probability and confidence fields may be null.
- `Idempotency-Key`: reusing the same key with the same input returns the cached
  answer at no charge. The same key with different input returns a conflict.
- Agents can call the `make_typed_decision` tool through FlyMyAI's MCP servers.
- FlyMyAI has a 32,000-token context limit. There's no zero-retention guarantee,
  so check its data handling before sending private data.

**Known limits (per TypeSafe).** Jev is weak at arithmetic, counting, dates,
indirect reasoning and resisting hostile instructions inside inputs. Long,
irrelevant context hurts accuracy. It has no embedding endpoint, and it can't
pick a value your code didn't supply.

## 9. Other AI tools

| Tool | Link | Description |
|---|---|---|
| Jev, System One Models (TypeSafe) | https://typesafe.ai/ | TypeSafe's flagship model and the first "System One" model. Send state and typed questions, get structured answers your code can use directly. TypeSafe describes it as a new class of model meant to be used natively by machines, with a new architecture, a new sampler and a new training algorithm: Reinforcement Learning for Calibrated Decisions (RLCD). |
| OpenJev (razorback16) | https://github.com/razorback16/openjev | Open "System One" decision server (Apache-2.0; models keep their own licenses). Implements Jev's `/v1/systemone` API **and** OpenAI's Decisions API. Serves about 10 models: pplx-decider-v1.3 (27B), Clef (27B) / Clef-flash (9B), CLM (8B), d1, Laya (421M, CPU), Verdict (151M, CPU) and more. Its Jev Decision Index (21 Nov 2026): pplx-decider-v1.3 67.7 (80.3% accuracy, ECE 0.042) vs. Jev 1.14 60.2. Not the same project as SemIf (formerly OpenJev) or Open-Jev-9B. On slide "The API became the standard". |
| lev (Interfaze AI) | https://github.com/InterfazeAI/lev | Open decision model: Qwen3.5-4B + LoRA, Apache-2.0, Jev `/v1/systemone` protocol. S1Bench macro accuracy 0.743 vs. Jev 0.761; mean ECE 0.097 vs. 0.091. GPU recommended; CPU works but slowly. Small project (about 30 stars). Not in the slides |
| Julia-1 (SupersonicLabs) | https://huggingface.co/SupersonicLabs/Julia-1 | 144M-parameter decision model on mmBERT-small, Apache-2.0, CPU-friendly, multilingual (MASSIVE 71.5% macro over 52 locales). Choice / score / noul with 2–20 options; no Jev API claim. Not in the slides |
| Kev-4B (Jared Palmer) | https://github.com/jaredpalmer/kev | Qwen3.5-4B-Base + LoRA + pointer head, Apache-2.0. New sources accuracy 0.82–0.84 vs. Jev 0.86; runs on a 32 GB Apple Silicon Mac (721 ms for five questions on an M5). Covered as "Kev" on the landscape slide |
| SemIf (formerly OpenJev) | https://github.com/TheoLeeCJ/SemIf | Most agent decisions are small (route this, retry that, does the evidence support X?). A chat model can answer them, but spends time generating text that software then parses back into an `if`. |
| Jevlike | https://github.com/vinnylarouge/jevlike | Train a small model that chooses among a changing list of text options. |
| Top Jev Open Source Alternatives (Apidog blog) | https://apidog.com/blog/openjev-open-source-jev-alternatives/ | Overview of OpenJev, mini-jev, jevlike and two engines that try to run a Jev-like model locally. |
| jevgrep | https://github.com/dzhng/jevgrep | Find code by asking what it does. A CLI for coding agents that uses Jev to judge relevance across folders, files and declarations. It returns relevant files, reading leads and verbatim source excerpts in one stdout response. |
| usejev | https://github.com/ali-master/usejev | Runs Laya locally with Bun: native ONNX inference, a TypeSafe-compatible API and a bilingual decision playground. |
| Laya AI: open-source decision model | https://laya-ai.com/ | Fast typed decisions for routing, intent classification, urgency scoring, risk detection and probability outputs. Runs locally in a single forward pass without generating text. |
| tev1-4B-experimental (Together AI) | https://github.com/togethercomputer/tev1 | Open-weight, Jev-inspired decision model, fine-tuned from Qwen3.5 4B. |
| Strands Decider (Strands Labs / AWS) | https://github.com/strands-labs/strands-decider | 1.9B decision model that picks between options or rates on a scale. Fast enough to gate a tool call. Right 73% of the time on unseen classification tasks, 96% for versions trained on that task type. "The recipe matters more than the checkpoint": it retrains in about 11 h on one RTX 3090. Fits decisions inside Strands Agents SDK workflows. |
| Clef (Cloudflare Workers AI docs) | https://developers.cloudflare.com/workers-ai/models/clef/ | 27B multimodal decision model. Turns a state (text, JSON, images or video) and a schema of typed questions into decisions, with a probability for every allowed option of every question. |
| Jev-Omni | https://huggingface.co/akhilaaa3/Jev-Omni | Multimodal decision classifier for text, images, audio and video. Supply a question and options, get a probability for each option. |
| imajev-4b | https://huggingface.co/mohit67890/imajev-4b | Small open models that read photos, records and text and answer in the options you set, with a probability on each and an explicit "can't tell". Act when sure, hand the rest to a person. |
| AnyJev (Nokia Applied Research) | https://github.com/nokia-applied-research/AnyJev | Turn any LLM into a Jev-style decision model: typed decisions, real probabilities, no training. |
