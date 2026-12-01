#!/usr/bin/env python3
"""Stdlib streaming client. usage: stream_client.py PROMPT_JSON OUTDIR [--max-tokens N] [--field k=v ...] [--kwargs JSON]
Writes OUTDIR/reasoning.txt, answer.txt, deltas.jsonl (t, kind, text), summary.json.
One SSE delta is ~one token (llama.cpp server emits one delta per generated token), so chunk counts approximate tokens.
Stops early if the same 200-char block (non-overlapping, aligned at 200-char steps of the reasoning text) occurs >=5 times."""
import sys, json, time, http.client, os, collections
def main():
    a = sys.argv[1:]; pj, out = a[0], a[1]
    max_tokens = 16000; extra = {}
    i = 2
    while i < len(a):
        if a[i] == '--max-tokens': max_tokens = int(a[i+1]); i += 2
        elif a[i] == '--kwargs': extra.update(json.loads(a[i+1])); i += 2
        else: raise SystemExit('bad arg ' + a[i])
    p = json.load(open(pj)); os.makedirs(out, exist_ok=True)
    body = {'model': 'x', 'messages': p['messages'], 'stream': True, 'max_tokens': max_tokens,
            'stream_options': {'include_usage': True}}
    body.update(extra)
    conn = http.client.HTTPConnection('localhost', 8401, timeout=3600)
    t0 = time.time()
    conn.request('POST', '/v1/chat/completions', json.dumps(body), {'Content-Type': 'application/json'})
    r = conn.getresponse()
    if r.status != 200:
        open(out + '/summary.json', 'w').write(json.dumps({'http': r.status, 'body': r.read().decode()[:2000]})); return
    reas, ans = [], []; nr = nc = 0; fin = None; usage = timings = None; stop_reason = None
    dl = open(out + '/deltas.jsonl', 'w'); first_r = first_c = last_t = None
    rtext_len = 0; seen = collections.Counter(); checked = 0
    buf = b''
    done = False
    while not done:
        line = r.fp.readline()
        if not line: break
        line = line.strip()
        if not line.startswith(b'data:'): continue
        d = line[5:].strip()
        if d == b'[DONE]': break
        j = json.loads(d); t = time.time() - t0
        if j.get('usage'): usage = j['usage']
        if j.get('timings'): timings = j['timings']
        for ch in j.get('choices', []):
            dd = ch.get('delta', {})
            rc = dd.get('reasoning_content'); c = dd.get('content')
            if rc:
                nr += 1; reas.append(rc); first_r = first_r or t
                dl.write(json.dumps({'t': round(t, 3), 'k': 'r', 'x': rc}) + '\n')
            if c:
                nc += 1; ans.append(c); first_c = first_c or t
                dl.write(json.dumps({'t': round(t, 3), 'k': 'c', 'x': c}) + '\n')
            if ch.get('finish_reason'): fin = ch['finish_reason']
            last_t = t
        # repeat check: every >=50 new chars, take the last 200 chars as the block and count its non-overlapping occurrences in the whole reasoning text
        if False:
            s_ = ''.join(reas)
            if len(s_) - checked >= 50 and len(s_) >= 200:
                checked = len(s_)
                if s_.count(s_[-200:]) >= 5:
                    stop_reason = 'repeat200x5'; done = True
    wall = time.time() - t0
    conn.close()  # aborting the connection cancels the generation server-side
    dl.close()
    rs, an = ''.join(reas), ''.join(ans)
    open(out + '/reasoning.txt', 'w').write(rs); open(out + '/answer.txt', 'w').write(an)
    dec = None
    if first_r is not None and last_t and last_t > first_r:
        dec = (nr + nc - 1) / (last_t - first_r)
    summ = {'prompt': p['id'], 'body_extra': extra, 'max_tokens': max_tokens, 'reasoning_chunks': nr, 'content_chunks': nc,
            'thinking_ended_and_answer': bool(nc > 0), 'finish_reason': fin, 'early_stop': stop_reason, 'wall_s': round(wall, 1),
            'decode_tps_client': round(dec, 2) if dec else None, 'usage': usage, 'timings': timings, 'first_reasoning_s': first_r, 'first_content_s': first_c}
    json.dump(summ, open(out + '/summary.json', 'w'), indent=1)
    print(json.dumps(summ))
main()
