#!/usr/bin/env python3
"""traces15_sat.py -- the rules of runs/traces15/witnesses.txt (README, Section 13).

For every pair {a,b} of lengths in 2..14: is there a five-state rule that has the same lines a and b as delta14 and
synchronizes the line 15 at time 28?  The formula says that the rule synchronizes the line 15; the entries of delta14
on the traces of a and b are assumptions of one incremental solver.  When there is a rule, lengths are added to {a,b}
as long as there still is one, so that a few rules answer all pairs.  Every rule is simulated.  Its entries that the
line 15 and the lines of its set of lengths do not use are those of delta14.  The pairs without a rule are refuted
again by the exhaustive search of traces15.py.
usage: traces15_sat.py        (PySAT; a few seconds)"""
import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pysat.solvers import Solver
from simlib import load, sim, ok
from traces15 import LENGTHS, PAIRS, WITNESSES, read, restrict, search, traces

N, END = 15, 28
DELTA = load('delta14.txt')[1]
TRACES = traces(DELTA)
ENTRIES = list(DELTA)
number = {}


def var(*key):
    return number.setdefault(key, len(number) + 1)


def cell(t, i, s):
    """the cell (t,i) is in state s: True, False or a variable"""
    if i in (0, N + 1):
        return s == '*'
    if s == '*':
        return False
    if t < i - 1 or t == 0:                    # quiescent before the front arrives; the general at time 0
        return s == ('G' if t == 0 and i == 1 else 'L')
    return var(t, i, s)


def exactly_one(xs):
    return [xs] + [[-x, -y] for x, y in itertools.combinations(xs, 2)]


def formula():
    """the rule synchronizes the line 15 at time 28"""
    cl = []
    for e in ENTRIES:
        cl += exactly_one([var(e, v) for v in 'LGABF'])
    for t in range(1, END):
        for i in range(1, min(N, t + 1) + 1):
            cl += exactly_one([var(t, i, s) for s in 'LGAB'])
    for t in range(END):
        for i in range(1, N + 1):
            for e in ENTRIES:
                above = [cell(t, i + j - 1, e[j]) for j in range(3)]
                if False in above:
                    continue
                pre = [-x for x in above if x is not True]
                if t + 1 == END:
                    cl.append(pre + [var(e, 'F')])
                    continue
                cl.append(pre + [-var(e, 'F')])
                for v in 'LGAB':
                    x = cell(t + 1, i, v)
                    if x is not True:
                        cl.append(pre + [-var(e, v)] + ([] if x is False else [x]))
    return cl


def main():
    solver = Solver(name='cadical195', bootstrap_with=formula())

    def fixed(K):
        return restrict(DELTA, TRACES, K)

    def rule(K):
        """a rule with the same lines as delta14 on the lengths K that synchronizes the line 15, or None"""
        if not solver.solve(assumptions=[var(e, v) for e, v in fixed(K).items()]):
            return None
        true = {x for x in solver.get_model() if x > 0}
        r = {e: next(v for v in 'LGABF' if var(e, v) in true) for e in ENTRIES}
        keep = {tuple(x) for x in read(sim(r, N))} | set(fixed(K))
        r = {e: r[e] if e in keep else DELTA[e] for e in ENTRIES}
        assert ok(r, N) and all(sim(r, n) == sim(DELTA, n) for n in K), K
        return r

    answered, rules, excluded = set(), {}, []
    for p in sorted(PAIRS, key=lambda p: -len(fixed(p))):
        if p in answered:
            continue
        r = rule(p)
        if r is None:
            assert search(fixed(p), N)[0] == 0, p
            excluded.append(p)
            continue
        K = p
        for n in LENGTHS:
            if n not in K:
                more = rule(K + (n,))
                if more:
                    K, r = K + (n,), more
        rules[tuple(sorted(K))] = r
        answered |= set(itertools.combinations(sorted(K), 2))
    assert len(answered) + len(excluded) == len(PAIRS)
    os.makedirs(os.path.dirname(WITNESSES), exist_ok=True)
    with open(WITNESSES, 'w') as f:
        f.write('# Five-state rules that synchronize the line 15 at time 28 and have the same lines as delta14 on the lengths before the bar\n'
                '# (README, Section 13).  After the bar: the 96 values of the rule, in the order of the entries in delta14.txt of the\n'
                '# supplement (*LL *LG *LA *LB *GL ... BBG BBA BBB).  Written by src/traces15_sat.py, checked by src/traces15.py.\n')
        for K, r in sorted(rules.items()):
            f.write('%s | %s\n' % (' '.join(map(str, K)), ''.join(r[e] for e in ENTRIES)))
    print('%d rules answer %d pairs; %d pairs without a rule: %s' % (len(rules), len(answered), len(excluded), sorted(excluded)))


if __name__ == '__main__':
    main()
