#!/usr/bin/env python3
"""Run one arm of the Cardenio experiment against the SubQ API.

  python3 harness/run_arm.py --arm a --task tasks/plan-scene-map.md
  python3 harness/run_arm.py --arm b --task tasks/plan-scene-map.md --rounds 2
  python3 harness/run_arm.py --arm c --task tasks/plan-scene-map.md

Arms (same kernel, same task, same model)
  a  memory in mind   : the whole corpus in one request (cached prefix)
  b  memory outside   : same kernel, corpus reachable only through search
                        (the model writes the queries; every call logged)
  c  no memory        : the kernel alone, and nothing else

Every request and response is written to runs/<arm>-<task>-<stamp>.json.
"""
import argparse
import hashlib
import json
import math
import pathlib
import re
import sys
import time
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
API = "https://api.subq.ai/v1/chat/completions"
MODEL = "subq-savant-1.4"
CORPUS = ROOT / "corpus" / "cardenio.corpus.txt"
CORPUSDIR = ROOT / "corpus"
KERNEL = ROOT / "kernel" / "cardenio.room.txt"
KEYFILE = ROOT / "subq-api-key.txt"
RUNS = ROOT / "runs"
CHUNK, K1, B_, TOPK = 1200, 1.5, 0.75, 24
EFFORT = "high"
TIMEOUT = 3600


def key():
    return KEYFILE.read_text().strip()


def post(body, timeout=None, tries=8):
    timeout = timeout or TIMEOUT
    last = None
    for attempt in range(tries):
        req = urllib.request.Request(API, data=json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {key()}",
                                              "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                return json.load(res)
        except urllib.error.HTTPError as e:
            last = e
            detail = e.read()[:600].decode(errors="replace")
            if e.code not in (429, 500, 502, 503, 504, 529):
                raise SystemExit(f"HTTP {e.code}: {detail}")
            wait = min(300, 15 * (attempt + 1))
            print(f"  {e.code} - retry in {wait}s: {detail[:200]}", file=sys.stderr)
            time.sleep(wait)
    raise last


def ask(messages, max_tokens=32768, effort=EFFORT, cache_key=None, temperature=1, top_p=1):
    body = {"model": MODEL, "messages": messages, "max_tokens": max_tokens,
            "reasoning_effort": effort, "temperature": temperature, "top_p": top_p}
    if cache_key:
        body["prompt_cache_key"] = cache_key
    t0 = time.time()
    data = post(body)
    data["_elapsed_s"] = round(time.time() - t0, 1)
    ch = data["choices"][0]["message"]
    if not (ch.get("content") or "").strip() and data["choices"][0].get("finish_reason") == "length":
        # the reasoning ate the budget and left no answer: ask again with room to answer
        body["max_tokens"] = min(4_000_000, max_tokens * 2)
        print(f"  empty content at max_tokens={max_tokens} (reasoning ate it) - retry with {body['max_tokens']}",
              file=sys.stderr)
        t0 = time.time()
        data = post(body)
        data["_elapsed_s"] = round(time.time() - t0, 1)
    return data


# ---------- arm b: BM25 over the corpus ----------
_CHUNKS = None


def chunk_files():
    for p in sorted(CORPUSDIR.rglob("*.txt")):
        if p == CORPUS:
            continue
        yield p


def chunks():
    global _CHUNKS
    if _CHUNKS is None:
        _CHUNKS = []
        for p in chunk_files():
            text = p.read_text(errors="replace")
            rel = p.relative_to(CORPUSDIR).with_suffix("")
            for start in range(0, len(text), CHUNK):
                seg = text[start:start + CHUNK]
                _CHUNKS.append({"id": f"{rel}:{start}", "text": seg,
                                "toks": re.findall(r"[a-z0-9']+", seg.lower())})
        df = {}
        for c in _CHUNKS:
            for t in set(c["toks"]):
                df[t] = df.get(t, 0) + 1
        avg = sum(len(c["toks"]) for c in _CHUNKS) / max(1, len(_CHUNKS))
        for c in _CHUNKS:
            c["len"] = len(c["toks"])
        _CHUNKS.append({"_df": df, "_avg": avg, "_n": len(_CHUNKS)})
    return _CHUNKS


SNAP = "https://api.subq.ai/v1/systemone"
SNAP_MODEL = "subq-snap-1.3"


def snap_rank(query, cands, k=TOPK):
    """Rerank candidate chunks by meaning with the Snap decision model."""
    opts = {c["id"]: c["text"][:300].replace("\n", " ") for c in cands}
    body = {"model": SNAP_MODEL,
            "state": f"QUESTION: {query}",
            "questions": {"pick": {"type": "choice",
                                   "instructions": "Which passage is most likely to hold the answer?",
                                   "criteria": opts}}}
    try:
        req = urllib.request.Request(SNAP, data=json.dumps(body).encode(),
                                     headers={"Authorization": f"Bearer {key()}",
                                              "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=300) as res:
            probs = json.load(res)["answers"]["pick"].get("probabilities") or {}
        order = sorted(probs.items(), key=lambda kv: -kv[1])
        by = {c["id"]: c for c in cands}
        return [by[i] for i, _ in order if i in by][:k]
    except Exception as e:  # never lose the run to the reranker
        print("snap rerank failed:", e, file=sys.stderr)
        return cands[:k]


def search(query, k=TOPK, snap=True):
    idx = chunks()
    meta = idx[-1]
    terms = re.findall(r"[a-z0-9']+", query.lower())
    scored = []
    for c in idx[:-1]:
        tf = {}
        for t in c["toks"]:
            tf[t] = tf.get(t, 0) + 1
        s = 0.0
        for t in terms:
            if t not in tf:
                continue
            f = meta["_df"].get(t, 0)
            idf = math.log(1 + (meta["_n"] - f + .5) / (f + .5))
            s += idf * tf[t] * (K1 + 1) / (tf[t] + K1 * (1 - B_ + B_ * c["len"] / meta["_avg"]))
        if s:
            scored.append((s, c))
    scored.sort(key=lambda x: -x[0])
    cands = [c for _, c in scored[:200]]
    return snap_rank(query, cands, k) if snap else cands[:k]


# ---------- arms ----------
def kernel():
    return KERNEL.read_text()


def arm_a(task, tmp=1, top_p=1):
    memory = CORPUS.read_text()
    sysmsg = kernel() + "\n\n<memory>\n" + memory + "\n</memory>\n"
    ck = "cardenio-a-" + hashlib.sha256(sysmsg.encode()).hexdigest()[:16]
    return [{"role": "system", "content": sysmsg}, {"role": "user", "content": task}], ck, tmp, top_p


def arm_c(task, tmp=1, top_p=1):
    return [{"role": "system", "content": kernel()}, {"role": "user", "content": task}], None, tmp, top_p


def run_b(task, rounds, log, tmp=1, top_p=1):
    sysmsg = (kernel() + "\n\nYour memory is NOT in this message. It is a corpus - all of Shakespeare, "
              "the Beaumont and Fletcher canon, Shelton's Don Quixote and Double Falshood - reachable only "
              "by search. To read it you must write search queries: reply with a JSON list of strings, "
              "nothing else, and the matching passages will be returned to you.")
    msgs = [{"role": "system", "content": sysmsg}, {"role": "user", "content": task}]
    for r in range(rounds):
        q = ask(msgs, max_tokens=4000, effort="low", temperature=tmp, top_p=top_p)
        log.append({"round": r, "queries_raw": {k: v for k, v in q.items() if k != "_elapsed_s"},
                    "elapsed_s": q.get("_elapsed_s")})
        raw = q["choices"][0]["message"].get("content") or ""
        try:
            queries = json.loads(re.search(r"\[.*\]", raw, re.S).group(0))[:8]
        except Exception:
            queries = [task[:300]]
        seen, got = set(), []
        for query in queries:
            for c in search(str(query)):
                if c["id"] not in seen:
                    seen.add(c["id"])
                    got.append(c)
        block = "\n\n".join(f"[{c['id']}]\n{c['text']}" for c in got)
        msgs.append({"role": "assistant", "content": raw})
        msgs.append({"role": "user", "content":
                     f"Search results ({len(got)} passages, {len(block)//4} tokens):\n\n{block}\n\n"
                     f"Round {r+1} of {rounds}. " +
                     ("If you need more, reply with another JSON list of queries. "
                      if r + 1 < rounds else "Now do the task, following its rules exactly. Do not reply in JSON.")})
        log[-1]["returned"] = [c["id"] for c in got]
    return msgs, None, tmp, top_p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, choices="abc")
    ap.add_argument("--task", required=True)
    ap.add_argument("--rounds", type=int, default=4)
    ap.add_argument("--max-tokens", type=int, default=32768)
    ap.add_argument("--effort", default=EFFORT)
    ap.add_argument("--temperature", type=float, default=1)
    ap.add_argument("--top-p", type=float, default=1)
    ap.add_argument("--timeout", type=int, default=3600, help="seconds to wait for one request")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    global TIMEOUT
    TIMEOUT = a.timeout
    task = pathlib.Path(a.task).read_text()
    RUNS.mkdir(exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    out = RUNS / f"{a.arm}-{pathlib.Path(a.task).stem}-{stamp}.json"
    log = []

    if a.arm == "b":
        msgs, ck, tmp, tp = run_b(task, a.rounds, log, a.temperature, a.top_p)
        if a.dry_run:
            print(json.dumps(log, indent=1)[:4000])
            return
        resp = ask(msgs, a.max_tokens, a.effort, temperature=tmp, top_p=tp)
    else:
        msgs, ck, tmp, tp = arm_a(task, a.temperature, a.top_p) if a.arm == "a" else arm_c(task, a.temperature, a.top_p)
        if a.dry_run:
            print(f"arm {a.arm}: {len(json.dumps(msgs))} chars, cache_key={ck}")
            return
        resp = ask(msgs, a.max_tokens, a.effort, cache_key=ck, temperature=tmp, top_p=tp)

    out.write_text(json.dumps({"arm": a.arm, "task": a.task, "model": MODEL,
                               "effort": a.effort, "temperature": tmp, "top_p": tp,
                               "response": resp, "log": log}, indent=1))
    ch = resp["choices"][0]["message"]
    print("=" * 70)
    print(ch.get("content"))
    print("=" * 70)
    print("usage:", resp.get("usage"), "elapsed:", resp.get("_elapsed_s"), "s")
    print("saved:", out)


if __name__ == "__main__":
    main()
