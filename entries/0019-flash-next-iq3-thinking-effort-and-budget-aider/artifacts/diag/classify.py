#!/usr/bin/env python3
import sys, re, json, collections
def analyse(path):
    s = open(path).read(); n = len(s); W = 200
    out = {'chars': n}
    if n < 2*W: return out
    pos = collections.defaultdict(list)
    for i in range(n - W + 1): pos[s[i:i+W]].append(i)
    cov = bytearray(n)
    for blk, ps in pos.items():
        # a window counts as repeated if it occurs at >=2 NON-overlapping positions
        ok = [ps[0]]
        for p in ps[1:]:
            if p - ok[-1] >= W: ok.append(p)
        if len(ok) >= 2:
            for p in ps:
                cov[p:p+W] = b'\x01' * W
    out['frac_in_repeated_200blocks'] = round(sum(cov) / n, 4)
    # longest verbatim span occurring twice (non-overlapping)
    def has(L):
        first = {}
        for i in range(n - L + 1):
            k = s[i:i+L]
            if k in first:
                if i - first[k] >= L: return True
            else: first[k] = i
        return False
    lo, hi = 1, n // 2
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if has(mid): lo = mid
        else: hi = mid - 1
    out['longest_repeated_span_chars'] = lo
    # fixed period at the tail
    per = None
    for P in range(1, min(6000, n // 3)):
        if s[-P:] == s[-2*P:-P] == s[-3*P:-2*P]: per = P; break
    out['tail_period_chars(3 repeats)'] = per
    if per:
        k = 3
        while (k+1)*per <= n and s[-per:] == s[-(k+1)*per:-k*per]: k += 1
        out['tail_periodic_repeats'] = k
    sents = [re.sub(r'\s+', ' ', x.strip()) for x in re.split(r'(?<=[.!?])\s+|\n+', s)]
    c = collections.Counter(x for x in sents if len(x) > 25)
    out['top_sentences'] = [(x[:120], k) for x, k in c.most_common(5) if k >= 2]
    out['tail1500'] = s[-1500:]; out['mid1500'] = s[n//2 - 750:n//2 + 750]
    return out
if __name__ == '__main__':
    r = analyse(sys.argv[1]); 
    big = {k: r.pop(k) for k in ('tail1500', 'mid1500') if k in r}
    print(json.dumps(r, indent=1, ensure_ascii=False))
    if len(sys.argv) > 2:
        base = sys.argv[2]; open(base + '.tail.txt', 'w').write(big.get('tail1500', '')); open(base + '.mid.txt', 'w').write(big.get('mid1500', ''))
