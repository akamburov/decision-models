"""Decision-models demo backend.

One SystemOne client that sends the same ticket to several decision models in
parallel, plus an LLM baseline that writes JSON. A policy gate acts on the
primary model's confident answers and escalates the rest to the LLM.

Run (inside the container): uvicorn main:app --host 0.0.0.0 --port 8080
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import time
from pathlib import Path
from typing import Any

import httpx
import yaml
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

BASE = Path(__file__).resolve().parent
CONFIG_PATH = Path(os.environ.get("DEMO_CONFIG", BASE / "config.yaml"))
SCENARIOS_DIR = Path(os.environ.get("DEMO_SCENARIOS", BASE / "scenarios"))
RECORDINGS_DIR = Path(os.environ.get("DEMO_RECORDINGS", BASE / "recordings"))

CONFIG: dict[str, Any] = yaml.safe_load(CONFIG_PATH.read_text())
app = FastAPI(title="Decision models demo")


@app.exception_handler(Exception)
async def unhandled(_request, exc: Exception):
    """Return the real error as JSON so the page can show it instead of 'Internal Server Error'."""
    return JSONResponse(status_code=500, content={"detail": f"{type(exc).__name__}: {exc}"})


# ---------------------------------------------------------------- helpers

def endpoint_url(ep: dict) -> str:
    return os.environ.get(ep.get("url_env", ""), "") or ep["url"]


def auth_headers(cfg: dict) -> dict:
    env = cfg.get("auth_env")
    if not env:
        return {}
    key = os.environ.get(env)
    if not key:
        raise HTTPException(500, f"missing environment variable {env}")
    return {"Authorization": f"Bearer {key}"}


def cost(usage_in: int, usage_out: int, price: dict) -> float:
    return (usage_in * price.get("input", 0) + usage_out * price.get("output", 0)) / 1_000_000


def gate_confidence(ans: dict) -> float | None:
    """Confidence the gate uses. Noul has no confidence field, so use max(p, 1-p)."""
    if ans.get("type") == "noul":
        p = ans.get("noul")
        return None if p is None else max(p, 1 - p)
    return ans.get("confidence")


def normalize_answer(q: dict, a: dict) -> dict:
    t = a.get("type", q.get("type"))
    out: dict[str, Any] = {"type": t}
    if t == "choice":
        probs = a.get("probabilities") or {}
        out.update(answer=a.get("choice"), probabilities=probs, confidence=a.get("confidence"))
    elif t == "score":
        levels = q.get("criteria") or []
        raw = a.get("probabilities") or {}
        probs = {levels[int(k)] if int(k) < len(levels) else k: v for k, v in raw.items()}
        score = a.get("score")
        nearest = levels[min(len(levels) - 1, max(0, round(score)))] if score is not None and levels else None
        out.update(answer=nearest, score=score, probabilities=probs, confidence=a.get("confidence"))
    elif t == "noul":
        p = a.get("noul")
        out.update(answer=None if p is None else ("yes" if p >= 0.5 else "no"),
                   probabilities=None if p is None else {"yes": p, "no": 1 - p})
    out["gate_confidence"] = gate_confidence({**a, "type": t, "confidence": out.get("confidence")})
    return out


# ---------------------------------------------------------------- model calls

async def call_systemone(client: httpx.AsyncClient, name: str, ep: dict, state: str, questions: dict) -> dict:
    body = {"model": ep["model"], "state": state, "questions": questions}
    t0 = time.perf_counter()
    try:
        r = await client.post(endpoint_url(ep), json=body, headers=auth_headers(ep), timeout=60)
        ms = (time.perf_counter() - t0) * 1000
        r.raise_for_status()
        data = r.json()
    except Exception as e:  # noqa: BLE001 - shown on the card
        return {"name": name, "label": ep["label"], "where": ep["where"], "model": ep["model"],
                "ok": False, "error": str(e)[:300], "ms": round((time.perf_counter() - t0) * 1000)}
    usage = data.get("usage") or {}
    u_in, u_out = usage.get("input_tokens", 0), usage.get("output_tokens", 0)
    answers = {qid: normalize_answer(questions[qid], a) for qid, a in (data.get("answers") or {}).items()
               if qid in questions}
    return {"name": name, "label": ep["label"], "where": ep["where"], "model": ep["model"], "ok": True,
            "ms": round(ms), "usage": {"input": u_in, "output": u_out},
            "cost_usd": cost(u_in, u_out, ep.get("price_per_m", {})), "answers": answers}


def baseline_prompt(state: str, questions: dict) -> str:
    lines = [f'Support ticket:\n"""{state}"""\n', "Answer every question. Return only a JSON object with these keys:"]
    for qid, q in questions.items():
        instr = q.get("instructions", "")
        if q["type"] == "choice":
            opts = "; ".join(f'"{k}" ({v})' for k, v in q["criteria"].items())
            lines.append(f'- "{qid}": {instr} One of: {opts}.')
        elif q["type"] == "score":
            opts = ", ".join(f'"{lvl}"' for lvl in q["criteria"])
            lines.append(f'- "{qid}": {instr} One of: {opts}.')
        else:
            lines.append(f'- "{qid}": {instr} true or false.')
    return "\n".join(lines)


def escalation_prompt(state: str, questions: dict) -> str:
    lines = [f'Support ticket:\n"""{state}"""\n',
             "A fast classifier was unsure about the questions below. Think about each one carefully.",
             'Return only a JSON object: {"<question>": {"answer": <value>, "reasoning": "<one or two sentences>"}}.',
             "Questions:"]
    for qid, q in questions.items():
        instr = q.get("instructions", "")
        if q["type"] == "choice":
            opts = "; ".join(f'"{k}" ({v})' for k, v in q["criteria"].items())
            lines.append(f'- "{qid}": {instr} One of: {opts}.')
        elif q["type"] == "score":
            lines.append(f'- "{qid}": {instr} One of: ' + ", ".join(f'"{lvl}"' for lvl in q["criteria"]) + ".")
        else:
            lines.append(f'- "{qid}": {instr} true or false.')
    return "\n".join(lines)


def parse_json(text: str) -> dict | None:
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S).strip()
    m = re.search(r"\{.*\}", text, flags=re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        return None


async def call_llm(client: httpx.AsyncClient, prompt: str, max_tokens: int) -> dict:
    """Try each configured LLM in order; fall back on quota or server errors."""
    cfg = CONFIG["llm"]
    attempts = []
    for m in cfg["models"]:
        body = {"model": m["id"], "max_tokens": max_tokens, "temperature": 0,
                "response_format": {"type": "json_object"},
                "messages": [{"role": "system", "content": "You triage customer support tickets. Reply with JSON only."},
                             {"role": "user", "content": prompt}]}
        t0 = time.perf_counter()
        try:
            r = await client.post(cfg["url"], json=body, headers=auth_headers(cfg), timeout=90)
        except Exception as e:  # noqa: BLE001
            attempts.append(f"{m['id']}: {e}")
            continue
        ms = (time.perf_counter() - t0) * 1000
        if r.status_code in (429, 500, 502, 503, 529):
            attempts.append(f"{m['id']}: HTTP {r.status_code}")
            continue
        if r.status_code >= 400:
            return {"ok": False, "error": f"{m['id']}: HTTP {r.status_code} {r.text[:200]}", "fallbacks": attempts}
        data = r.json()
        msg = data["choices"][0]["message"]
        text = msg.get("content") or ""
        usage = data.get("usage") or {}
        u_in, u_out = usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
        return {"ok": True, "model": m["id"], "ms": round(ms), "raw": text, "parsed": parse_json(text),
                "usage": {"input": u_in, "output": u_out,
                          "reasoning": (usage.get("completion_tokens_details") or {}).get("reasoning_tokens", 0)},
                "cost_usd": cost(u_in, u_out, m.get("price_per_m", {})), "fallbacks": attempts}
    return {"ok": False, "error": "all LLMs unavailable", "fallbacks": attempts}


async def call_baseline(client: httpx.AsyncClient, state: str, questions: dict) -> dict:
    res = await call_llm(client, baseline_prompt(state, questions), max_tokens=1500)
    out = {"name": "llm", "label": CONFIG["llm"]["label"], "where": CONFIG["llm"]["where"], **res}
    if res.get("ok"):
        parsed = res.get("parsed") or {}
        answers = {}
        for qid, q in questions.items():
            v = parsed.get(qid)
            if q["type"] == "noul" and isinstance(v, bool):
                v = "yes" if v else "no"
            answers[qid] = {"type": q["type"], "answer": v, "probabilities": None, "gate_confidence": None}
        out["answers"] = answers
        out["parse_ok"] = res.get("parsed") is not None
    return out


# ---------------------------------------------------------------- API

class RunRequest(BaseModel):
    scenario_id: str | None = None
    state: str
    questions: dict
    endpoints: list[str] | None = None
    primary: str | None = None
    threshold: float | None = None
    escalate: bool = True
    baseline: bool = True
    replay: bool = False


@app.get("/api/config")
def get_config():
    return {"endpoints": {k: {"label": v["label"], "where": v["where"], "model": v["model"]}
                          for k, v in CONFIG["endpoints"].items()},
            "llm": {"label": CONFIG["llm"]["label"], "models": [m["id"] for m in CONFIG["llm"]["models"]]},
            "policy": CONFIG["policy"]}


@app.get("/api/scenarios")
def get_scenarios():
    out = []
    for f in sorted(SCENARIOS_DIR.glob("*.json")):
        s = json.loads(f.read_text())
        s["has_recording"] = (RECORDINGS_DIR / f"{s['id']}.json").exists()
        out.append(s)
    return out


@app.post("/api/run")
async def run(req: RunRequest):
    rec_file = RECORDINGS_DIR / f"{req.scenario_id}.json" if req.scenario_id else None
    if req.replay:
        if not rec_file or not rec_file.exists():
            raise HTTPException(404, "no recording for this scenario yet: run it live once")
        data = json.loads(rec_file.read_text())
        data["replayed"] = True
        return data

    names = req.endpoints or list(CONFIG["endpoints"])
    primary = req.primary or CONFIG["policy"]["primary"]
    threshold = req.threshold if req.threshold is not None else CONFIG["policy"]["threshold"]

    async with httpx.AsyncClient() as client:
        tasks = [call_systemone(client, n, CONFIG["endpoints"][n], req.state, req.questions)
                 for n in names if n in CONFIG["endpoints"]]
        if req.baseline:
            tasks.append(call_baseline(client, req.state, req.questions))
        t0 = time.perf_counter()
        results = await asyncio.gather(*tasks)
        wall_ms = round((time.perf_counter() - t0) * 1000)

        # policy gate on the primary model
        prim = next((r for r in results if r["name"] == primary and r.get("ok")), None)
        gate: dict[str, Any] = {"primary": primary, "threshold": threshold, "decisions": {}}
        unsure: dict[str, dict] = {}
        if prim:
            for qid, a in prim["answers"].items():
                c = a.get("gate_confidence")
                act = c is not None and c >= threshold
                gate["decisions"][qid] = {"action": "act" if act else "escalate", "confidence": c,
                                          "answer": a.get("answer")}
                if not act:
                    unsure[qid] = req.questions[qid]

        escalation = None
        if req.escalate and unsure:
            res = await call_llm(client, escalation_prompt(req.state, unsure), max_tokens=2000)
            escalation = {"questions": list(unsure), **res}
            if res.get("ok"):
                escalation["answers"] = res.get("parsed") or {}

    data = {"scenario_id": req.scenario_id, "state": req.state, "questions": req.questions,
            "results": results, "gate": gate, "escalation": escalation, "wall_ms": wall_ms,
            "recorded_at": time.strftime("%Y-%m-%d %H:%M:%S"), "replayed": False}
    if rec_file and all(r.get("ok") for r in results):
        try:  # saving the replay is optional: never fail a live run because of it
            RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
            rec_file.write_text(json.dumps(data, indent=2, ensure_ascii=False))
        except OSError as e:
            data["recording_error"] = f"replay not saved ({e.strerror or e})"
    return data


@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")


app.mount("/static", StaticFiles(directory=BASE / "static"), name="static")
