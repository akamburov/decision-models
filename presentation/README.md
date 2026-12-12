# SoftUni session: Decision Models, State of the Art

## Session

| | |
|---|---|
| **Title** | **Stop Paying Your LLM to Pick: Decision Models in 2026** ✅ |
| Alternative titles | "The Fast Brain: Decision Models for AI Systems" · "One Ticket, Five Ways: Decision Models, State of the Art" |
| Speaker | Alex Kamburov |
| Date | 7 December 2026 (SoftUni free online seminar, 19:00) |
| Duration | 60 min talk + 15 min Q&A |
| Audience | Mixed technical and business |
| Language | Slides in English, talk in Bulgarian, speaker notes in Bulgarian |
| Links on the closing slide | https://github.com/akamburov/decision-models · https://www.linkedin.com/in/akamburov |
| Tooling | Slidev, default theme (tested with 3 slides in `slides/`; Field Manual was tried and dropped as too busy) |

## Agreed decisions

- Storyline **C, "One ticket, five ways"**: one artificial support ticket runs
  through the whole talk. Each critical finding appears as "the catch" in its
  own section.
- The demo sits **in the middle** of the talk (section 7).
- **No ML internals** (embeddings, logistic regression, encoders, architectures, benchmark metrics): the talk stays at the level of concepts, cost and the demo.
- Third-party charts and infographics are **redrawn** in our own style, with a credit to each source. The originals stay in git-ignored `sources/`.
- The event-page description (BG) is in [description-bg.md](description-bg.md).
- Demo models: **pplx-decider-v1.3** (Munito, EU) and **Laya** running locally, plus a
  Qwen LLM baseline. See [demo/PLAN.md](demo/PLAN.md).

## Storyline (60 min, 30 slides)

| # | Section | Min | Slides | Key message |
|---|---|---|---|---|
| 1 | Hook | 2 | 1 | "I was charged twice, refund me." Three decisions: which team, how urgent, refund? |
| 2 | Until recently → now | 6 | 3 | Until recently: code, a custom-trained model or an LLM, each with a catch. New: the decision model (text + options in, a probability per option out). Where it fits between code and LLMs. |
| 3 | What a decision model is | 5 | 2 | `state` + `questions`; Choice / Score / Noul; the three answer types. |
| 4 | Calibration: the promise | 6 | 4 | What 0.7 means, thresholds, escalation. **Catch:** 51.5% of Jev's answers at confidence 1.0. How to check it on your own data (200 tickets, group by confidence, count). |
| 5 | The landscape | 6 | 4 | Jev + 15 alternatives; Google Gemini Decision 1 and Microsoft Decision 1.1 join in November (18 models), so every big provider now ships one; the API as a standard; the EU angle (run it yourself, Munito, Cloudflare). |
| 6 | Where it's used | 6 | 2 | Search and AI assistants (three hidden decisions), evaluation (jeval), coding agents (jevgrep, Panda Router), agent gates. |
| 7 | **Live demo** | 14 | 1–2 | The same ticket through 2 decision models (EU cloud and laptop) plus an LLM baseline. |
| 8 | Reality check | 7 | 3 | Similar accuracy, very different cost and latency; marketing vs. arithmetic; known limits. |
| 9 | Which tool for which decision | 5 | 2 | Three plain questions: code, decision model or LLM; "decision model first, LLM for the hard cases". |
| 10 | Takeaways + sources | 3 | 2 | Three takeaways; QR code to the repo. |

## Status

- [x] Sources collected: `../sources.md`, `../research-notes.md`
- [x] Munito access verified (pplx-decider v1.3 answers in about 0.3 s)
- [x] Demo built: `demo/` (web page, 5 scenarios, live escalation, replay). Run instructions in `demo/README.md`
- [x] Laya container built and measured (multilingual only; ~195 ms EN / ~220 ms BG on CPU on 5 Dec, 1.8 GB RAM). See `demo/bench/RESULTS.md`
- [x] Full deck: `slides/slides.md`, 30 slides (5 of them memes), Bulgarian speaker notes, teal accent. `npm run dev` / `npm run export:pdf` (writes `slides/Stop_Paying_Your_LLM_to_Pick_Decision_Models_in_2026.pdf`, committed)
- [ ] Rehearse (Qwen worked on 5 Dec; scenario 2 takes 10–18 s on the LLM side, keep Replay ready)
- [x] Commit and push
