#!/usr/bin/env python3
"""Latency + answer benchmark for SystemOne-compatible decision endpoints.

Stdlib only. Usage:
    python3 bench/bench.py --runs 20            # all endpoints, EN + BG tickets
    python3 bench/bench.py --only laya --runs 5

Reads MUNITO_API_KEY from presentation/demo/.env. Results go to bench/results/.
"""
import argparse
import json
import os
import statistics
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent.parent

ENDPOINTS = {
    "laya": {
        "url": "http://127.0.0.1:8000/v1/systemone",
        "model": "multilingual",
        "auth": None,
    },
    "pplx": {
        "url": "https://api.eu.munito.ai/inference/v1/systemone",
        "model": "perplexity-ai/pplx-decider-v1.3",
        "auth": "MUNITO_API_KEY",
    },
}

QUESTIONS = {
    "team": {
        "type": "choice",
        "instructions": "Which team should handle this ticket?",
        "criteria": {
            "billing": "Payments, invoices and refunds",
            "technical": "Bugs and outages",
            "sales": "Questions before buying",
        },
    },
    "urgency": {
        "type": "score",
        "instructions": "How urgent is this ticket?",
        "criteria": ["routine", "today", "now"],
    },
    "refund": {
        "type": "noul",
        "instructions": "Does the customer ask for a refund?",
    },
}

TICKETS = {
    "en": "I was charged twice. Please refund the extra charge today.",
    "bg": "Таксуваха ме два пъти. Моля, върнете ми допълнителната сума още днес.",
}


def load_env():
    env_file = DEMO_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def call(ep, state):
    body = json.dumps({"model": ep["model"], "state": state, "questions": QUESTIONS}).encode()
    headers = {"Content-Type": "application/json"}
    if ep["auth"]:
        headers["Authorization"] = f"Bearer {os.environ[ep['auth']]}"
    req = urllib.request.Request(ep["url"], data=body, headers=headers, method="POST")
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    return (time.perf_counter() - t0) * 1000, data


def summarize(answers):
    out = {}
    for qid, a in answers.items():
        if a.get("type") == "choice":
            out[qid] = f"{a.get('choice')} p={max(a.get('probabilities', {0: 0}).values()):.2f} conf={a.get('confidence', 0):.2f}"
        elif a.get("type") == "score":
            out[qid] = f"{a.get('score', 0):.2f} conf={a.get('confidence', 0):.2f}"
        elif a.get("type") == "noul":
            out[qid] = f"{a.get('noul', 0):.2f}"
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=20)
    ap.add_argument("--only", nargs="*", choices=list(ENDPOINTS))
    ap.add_argument("--lang", nargs="*", choices=list(TICKETS), default=list(TICKETS))
    args = ap.parse_args()
    load_env()

    results = {"started": datetime.now().isoformat(timespec="seconds"), "runs": args.runs, "data": {}}
    for name in args.only or ENDPOINTS:
        ep = ENDPOINTS[name]
        for lang in args.lang:
            state = TICKETS[lang]
            try:
                warm_ms, first = call(ep, state)  # warm-up (not counted)
                times = []
                for _ in range(args.runs):
                    ms, last = call(ep, state)
                    times.append(ms)
            except (urllib.error.URLError, KeyError) as e:
                print(f"{name:7} {lang}  ERROR {e}")
                continue
            times.sort()
            p95 = times[max(0, int(round(0.95 * len(times))) - 1)]
            row = {
                "warmup_ms": round(warm_ms),
                "median_ms": round(statistics.median(times)),
                "p95_ms": round(p95),
                "min_ms": round(times[0]),
                "answers": summarize(last.get("answers", {})),
                "routing": last.get("routing"),
                "usage": last.get("usage"),
                "raw": last,
            }
            results["data"][f"{name}/{lang}"] = row
            print(f"{name:7} {lang}  warm-up {row['warmup_ms']:>6} ms | median {row['median_ms']:>5} ms | "
                  f"p95 {row['p95_ms']:>5} ms | {row['answers']}")

    out_dir = Path(__file__).resolve().parent / "results"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"bench-{datetime.now():%Y%m%d-%H%M%S}.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False))
    print(f"saved {out.relative_to(DEMO_DIR)}")


if __name__ == "__main__":
    main()
