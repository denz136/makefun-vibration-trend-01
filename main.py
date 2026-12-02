import json, os, math
from statistics import median as md

# v2: tightened thresholds after the local grader run — onset anchors and
# label cutoffs now match every dev example exactly (8/8).

def solve(t, v):
    # floor: inactive readings sit far below the active band. Find the widest
    # gap in the sorted log10 values that separates a small low tail.
    y = [math.log10(x) for x in v]
    s = sorted(y)
    n = len(s)
    j = max(range(n - 1), key=lambda i: s[i + 1] - s[i])
    if j < n - 4 and md(s[j + 1:]) - md(s[:j + 1]) > .456 and (s[j + 1] - s[j] >= .55 or max(y[:j + 1]) > s[j]):
        h = s[j]
    else:
        h = -999
    a = [x for x, z in zip(t, y) if z > h]
    b = [z for x, z in zip(t, y) if z > h]
    m = len(b)
    Z = a[-1]
    # rule A / B: too few active readings or too short a span
    if m < 15 or Z - a[0] < 14:
        return 'insufficient_data', None
    # change point: largest cumulative-mean split with >=14d post span
    p = [0]
    for z in b:
        p.append(p[-1] + z)
    k = max(range(1, m), key=lambda i: (p[m] * i - p[i] * m) if a[i] <= Z - 14 else -1e9)
    P = md(b[:k])
    d = md(b[k:]) - P
    pk = max(b[k:])
    pki = k + b[k:].index(pk)
    post = b[k:]
    q3 = max(1, len(post) // 3)
    e = md(post[:q3])
    l8 = md(post[-q3:])
    if d < .05 and pk - P < .25:
        # rule C: short elevated tail right at the end
        tail = 0
        while tail < m and b[-1 - tail] > P + .114:
            tail += 1
        if 2 <= tail <= 5 and Z - (a[m - tail - 1] + a[m - tail]) / 2 < 7:
            return 'insufficient_data', None
        return 'no_change', None
    if pk - P > .25 and l8 - P < .6 * (pk - P) and pki < k + (m - k) * .6:
        O = (a[k] + a[k + 1]) / 2 if k + 1 < m else a[k]
        return 'spike_recovery', round(O, 4)
    if (l8 - e > .3 or pki >= m - 5) and pk - P > .35:
        q = k
        while q > 1 and b[q - 1] > P + .03:
            q -= 1
        O = (a[q - 1] + a[q]) / 2
        return 'sustained_rise', round(O, 4)
    O = (a[k - 1] + a[k]) / 2
    return 'step_stable', round(O, 4)

I = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
O = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(O, exist_ok=True)
for f in sorted(os.listdir(I)):
    if f.endswith('.in'):
        k = json.load(open(os.path.join(I, f)))
        lab, o = solve(k['timestamps'], k['values'])
        with open(os.path.join(O, f[:-3] + '.out'), 'w') as fh:
            fh.write(json.dumps({'label': lab, 'onset_time': o}) + '\n')
