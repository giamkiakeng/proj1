#!/usr/bin/env python3
"""keep8_sat.py -- the searches of README, Section 15, once more with a SAT solver.

The formula is that of mcopy.py for the lines 2..N (strict: no clause that uses a longer line).  One more clause says
that some cell in view of the line 9 is not in the state p(i).  The solver finds the rules one by one: each of them is
simulated and then excluded on the entries that its lines read.  Nothing of extend.c is used.
usage: keep8_sat.py        (PySAT; about eight minutes on four cores)"""
import itertools, os, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pysat.solvers import Solver
from keep8 import KEPT, NEW8, ONE, RULES13, SEVEN, TWO, name, read
from mcopy import BND, Model
from repair22 import R, check, entries, p
from simlib import ok

STATE = {'L': 0, 'G': 1, 'A': 2, 'B': 3, 'F': 4, '*': BND}
FORMULA = {}                                                     # one for every N in each process
SPLIT = [tuple('ALG'), tuple('BLA')]                             # the entries whose values make the 25 cases of seven()


class Formula:
    """the lines 2..N, with the given entries as clauses"""
    def __init__(self, N, solver, given=()):
        self.N, self.model = N, Model(5, N, copy=False, sym=False, strict=True)
        E = self.model.E
        E.add([-self.model.H(t, i)[STATE[p(i)]] for i in (3, 4, 5) for t in range(3 * i - 6, 17 - i)])
        self.solver = Solver(solver, bootstrap_with=E.cl + [[self.value(e, v)] for e, v in given])

    def value(self, e, v):
        return self.model.E.T[tuple(STATE[x] for x in e)][STATE[v]]

    def rules(self, given=()):
        """all rules that contain these entries as well, each as the set of the entries that its lines read"""
        found = []
        while self.solver.solve(assumptions=[self.value(e, v) for e, v in given]):
            rule = self.model.table(self.solver.get_model())
            assert all(ok(rule, n) for n in range(2, self.N + 1))
            found.append(frozenset((e, rule[e]) for e in read(rule, range(2, self.N + 1))))
            self.solver.add_clause([-self.value(e, v) for e, v in found[-1].union(given)])
        return found


def released(job):
    """the number of rules for 2..N that have these new values and all other values of U"""
    N, new = job
    if N not in FORMULA:
        FORMULA[N] = Formula(N, 'glucose4')
    return job, len(FORMULA[N].rules({**KEPT, **entries(new)}.items()))


def seven(job):
    """the rules for 2..N with these values on SPLIT and the entries of U that the lines 2..7 read"""
    N, *values = job
    given = {e: v for e, v in KEPT.items() if e not in NEW8}
    return N, Formula(N, 'cadical195', {**given, **dict(zip(SPLIT, values))}.items()).rules()


def choices(k):
    """k entries of U other than LLL and LL*, with new values"""
    free = sorted(e for e in KEPT if name(e) not in ('LLL', 'LL*'))
    for chosen in itertools.combinations(free, k):
        for values in itertools.product('LGABF', repeat=k):
            if all(v != KEPT[e] for e, v in zip(chosen, values)):
                yield ' '.join(name(e) + '=' + v for e, v in zip(chosen, values))


if __name__ == '__main__':
    with Pool() as pool:
        def count(jobs):
            return {job: n for job, n in pool.imap_unordered(released, jobs, chunksize=20) if n}

        check('U kept: 838 rules for 2..10, none for 2..11', count([(10, ''), (11, '')]) == {(10, ''): 838})
        one, two = list(choices(1)), list(choices(2))
        check(f'one released entry: {len(one)} choices; for 2..11 {ONE}, for 2..12 none',
              len(one) == 204 and count([(N, c) for N in (11, 12) for c in one]) == {(11, c): n for c, n in ONE.items()})
        last = {tuple(sorted(c.split())): n[-1] for c, n in TWO.items()}
        found = {tuple(sorted(c.split())): n for (_, c), n in count([(12, c) for c in two]).items()}
        check(f'two released entries: {len(two)} choices; for 2..12 {({" ".join(c): n for c, n in found.items()})}', len(two) == 20400 and found == last)
        check('the same choices for 2..13: none', count([(13, c) for c in two]) == {})
        rules = {12: set(), 13: set()}
        for N, found in pool.imap_unordered(seven, itertools.product(rules, 'LGABF', 'LGABF')):
            rules[N].update(found)
        explicit = {frozenset((e, rule[e]) for e in read(rule, range(2, 14))) for rule in ({**R, **new} for new in RULES13)}
        check(f'the lines 2..7 kept: {len(rules[12])} rules for 2..12, and exactly the three explicit ones for 2..13',
              len(rules[12]) == SEVEN[4] and len(explicit) == 3 and rules[13] == explicit)
    print('All checks passed.')
