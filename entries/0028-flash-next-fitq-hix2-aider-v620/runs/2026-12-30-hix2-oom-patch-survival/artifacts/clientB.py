#!/usr/bin/env python3
"""Recipe B client for hix2 pool-drift repro. stdlib only. Run: python3 -I clientB.py --log X.jsonl [options]"""
import argparse, json, random, threading, time, socket, http.client
W = ("alpha beta gamma delta parser buffer socket thread kernel module config handler request response stream token cache block "
     "index table queue stack vector matrix tensor shader memory device driver signal event timer window layout render paint "
     "river mountain forest meadow harbor island desert glacier canyon valley ocean breeze thunder copper silver golden marble").split()
ap = argparse.ArgumentParser()
ap.add_argument("--log", required=True); ap.add_argument("--rounds", type=int, default=20)
ap.add_argument("--clients", type=int, default=3); ap.add_argument("--tlimit", type=float, default=600)
ap.add_argument("--multiturn", action="store_true"); ap.add_argument("--cancel", type=float, default=0.0)
ap.add_argument("--maxtok", type=int, default=600); ap.add_argument("--seed", type=int, default=1)
ap.add_argument("--cpt0", type=float, default=4.2); ap.add_argument("--port", type=int, default=8410); ap.add_argument("--thinking", default="true")
a = ap.parse_args()
cpt = [a.cpt0]
def text(ntok, r):
    out = []; n = 0
    while n < ntok * cpt[0]:
        w = r.choice(W); out.append(w); n += len(w) + 1
    return " ".join(out)
SA = text(640, random.Random(101)); SB = text(640, random.Random(202))
lock = threading.Lock(); t0 = time.time(); stop = [False]
def post(msgs, maxtok, tag, cancel_after=None):
    body = json.dumps({"model": "flashnext-fitq", "messages": msgs, "max_tokens": maxtok, "temperature": 1.0, "top_p": 0.95,
                       "top_k": 20, "enable_thinking": a.thinking == "true"}).encode()
    st = time.time(); rec = {"tag": tag, "t0": round(st - t0, 1)}
    conn = http.client.HTTPConnection("localhost", a.port, timeout=300)
    try:
        conn.request("POST", "/v1/chat/completions", body, {"Content-Type": "application/json", "Authorization": "Bearer local"})
        if cancel_after:
            conn.sock.settimeout(cancel_after)
            try:
                r = conn.getresponse()
            except (socket.timeout, TimeoutError):
                rec["cancelled"] = True; conn.sock.close(); rec["dt"] = round(time.time() - st, 1); return rec, None
            conn.sock.settimeout(300)
        else:
            r = conn.getresponse()
        d = r.read(); rec["status"] = r.status
        j = json.loads(d); u = j.get("usage", {}); rec.update(pt=u.get("prompt_tokens"), ct=u.get("completion_tokens"))
        m = j["choices"][0]["message"]; rec["fin"] = j["choices"][0].get("finish_reason")
        if u.get("prompt_tokens"):
            with lock: cpt[0] = 0.8 * cpt[0] + 0.2 * (sum(len(x["content"]) for x in msgs) / max(1, u["prompt_tokens"]))
        rec["dt"] = round(time.time() - st, 1); return rec, m.get("content") or ""
    except Exception as e:
        rec["err"] = repr(e)[:200]; rec["dt"] = round(time.time() - st, 1); stop[0] = True; return rec, None
    finally:
        try: conn.close()
        except Exception: pass
def logrec(r):
    with lock, open(a.log, "a") as f: f.write(json.dumps(r) + "\n")
def client(i):
    r = random.Random(a.seed * 100 + i); hist = []
    for rd in range(a.rounds):
        if stop[0] or time.time() - t0 > a.tlimit: return
        time.sleep(0.1 * i if rd == 0 else 0)
        q = text(30, r); k = i % 3
        if k == 0: pre = SA; mt = a.maxtok
        elif k == 1: pre = SB; mt = a.maxtok
        else: pre = None; mt = 32
        if a.multiturn and pre and hist:
            msgs = hist + [{"role": "user", "content": "Continue and expand: " + q}]
        elif pre:
            msgs = [{"role": "user", "content": pre + "\n\nWrite a very long detailed essay about: " + q}]
        else:
            msgs = [{"role": "user", "content": text(900, r)}]
        ca = None
        if a.cancel and r.random() < a.cancel: ca = r.uniform(3, 25)
        rec, out = post(msgs, mt, "c%d-r%d" % (i, rd), ca); rec["round"] = rd; logrec(rec)
        if a.multiturn and pre and out is not None:
            hist = msgs + [{"role": "assistant", "content": out[:1500]}]
            if sum(len(x["content"]) for x in hist) > 1000 * cpt[0]: hist = []
        else: hist = []
ts = [threading.Thread(target=client, args=(i,)) for i in range(a.clients)]
[t.start() for t in ts]; [t.join() for t in ts]
print("done", round(time.time() - t0), "stop", stop[0])
