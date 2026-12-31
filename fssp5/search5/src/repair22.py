#!/usr/bin/env python3
"""repair22.py -- changing entries of the rule for the lines 2..21: every number of README, Section 14.

Compiles repair.c, runs its searches on all processors, and examines the rules that they find.  Stops at the first
number that is wrong.  No solver.
usage: repair22.py [--full]      (--full: the searches with seven and eight changes and the comparison with fsdfs.c as well)"""
import itertools, math, os, re, subprocess, sys, tempfile
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simlib import load, ok, sim

SRC = os.path.dirname(os.path.abspath(__file__))
FILE = os.path.join(SRC, '..', 'rules', 'five_state_2-21.txt')
R = load(FILE)[1]
LISTED = set(R) - {('L', 'L', 'L'), ('L', 'L', '*')}
# the germ: the entries that the half-line of R reads, besides LLL (Observation 11.1)
GERM = set('*GA *GL *LA ABA ABL ALA ALB ALL BAB BAL BLA BLB BLL GAB GAL GLL LAB LAL LBA LBL'.split())

# failed branches for the lines 2..22: exactly k changes, and at most D changes
EXACTLY = {0: 5, 1: 2900, 2: 292940, 3: 21405536, 4: 1313123596}
AT_MOST = {0: 4, 1: 2060, 2: 58622, 3: 812364, 4: 7852476, 5: 60039855, 6: 398397647, 7: 2499503623, 8: 15621391772}
# at most D changes and the pattern left in view: the longest range 2..N, the number of rules by the entry of the
# germ that they change, and one of them
IN_VIEW = {1: (5, {'ABL': 2}, 'ABL=G'), 2: (6, {'ABL': 7}, 'ABL=G GGA=G'),
           3: (8, {'LBL': 7, 'LAL': 5, 'BLA': 2}, 'ALG=G GA*=G LBL=L'), 4: (9, {'ALB': 9}, 'ALB=G BGB=L LGL=A LLA=G')}


def check(what, good):
    if not good:
        sys.exit('WRONG: ' + what)
    print('ok  ' + what, flush=True)


def entries(text):
    """'ALB=G AGB=L' as a table"""
    return {tuple(x[:3]): x[4] for x in text.split()}


def repair(n, d, *options, parts=1):
    """repair.c for the lines 2..n and d changes: (starts, failed branches, rules), and the rules if they are printed"""
    def one(j):
        return subprocess.run([EXE, FILE, str(n), str(d), '-part', str(j), str(parts), *options],
                              capture_output=True, text=True, check=True).stdout
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        out = '\n'.join(pool.map(one, range(parts)))
    numbers = tuple(sum(map(int, re.findall(w + r' (\d+)', out))) for w in ('starts', 'failed', 'rules'))
    return numbers, [entries(line[5:]) for line in out.splitlines() if line.startswith('RULE')]


def by_fsdfs(n, d):
    """the rules with at most d changes for the lines 2..n, by fsdfs.c: one call for every choice of the changed entries"""
    def one(chosen):
        keep = ','.join(''.join(e) + '=' + R[e] for e in LISTED if e not in chosen)
        change = ['-neq', ','.join(''.join(e) + '=' + R[e] for e in chosen)] if chosen else []
        out = subprocess.run([EXE + '_fsdfs', '5', str(n), '-nmin', '2', '-nosym', '-print', '100000', '-set', keep, *change],
                             capture_output=True, text=True, check=True).stdout
        return [entries(line[5:]) for line in out.splitlines() if line.startswith('RULE')]
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        return [r for k in range(d + 1) for found in pool.map(one, itertools.combinations(sorted(LISTED), k)) for r in found]


def same_rules(a, b):
    return {frozenset(r.items()) for r in a} == {frozenset(r.items()) for r in b}


def changes(rule):
    return {e: v for e, v in rule.items() if e in LISTED and v != R[e]}


def germ(rule):
    """the entries of the germ that the rule changes"""
    return [''.join(e) for e in changes(rule) if ''.join(e) in GERM]


def p(i):
    """the pattern: A, B, L in the cells i = 2, 0, 1 modulo 3"""
    return 'LAB'[(i - 1) % 3]


def leaves(rows, m, s=3):
    """the first cell (t,i), by t+i and then t, with t >= 1, s <= i <= t/3+2 and t+i <= m that is not in the state p(i)"""
    cells = [(t + i, t, i) for t in range(1, len(rows)) for i in range(s, min(t // 3 + 2, m - t) + 1)
             if rows[t][i - 1] != p(i)]
    return min(cells)[1:] if cells else None


def halfline(rule, m):
    """the half-line on t+i <= m, rows[t][i-1], and the entries that it reads; KeyError if one of them has no value"""
    table = {''.join(e): v for e, v in rule.items()}
    rows, read = ['G' + 'L' * (m - 1)], set()
    for t in range(1, m):
        above = '*' + rows[-1]
        triples = [above[i - 1:i + 2] for i in range(1, m - t + 1)]
        read.update(triples)
        rows.append(''.join([table[x] for x in triples]))
    return rows, read


def excluded(rule):
    """Lemma 14.2: the length n_s for the least s <= 2 that fits, and the entries that the half-line reads on t+i <= 3078;
    None if these entries are not all in the rule, or if neither s fits"""
    try:
        rows, read = halfline(rule, 3078)
    except KeyError:
        return None
    for s in (1, 2):
        Y = 3 * 4 ** (2 * s) + s + 1
        n = 2 * Y - 2
        upper = [rows[2 * n - 2 - y][y - 1] for y in range(s, Y + 1)]
        lower = [rows[2 * n - 3 - y][y - 1] for y in range(s, Y)]
        pattern = upper == [p(y) for y in range(s, Y + 1)] and lower == [p(y) for y in range(s, Y)]
        periodic = all(w[j] == w[j + 3] for w in (upper, lower) for j in range(len(w) - 3))
        if pattern and periodic and s <= Y <= n - s and Y - s > 4 ** (2 * s) * 3:      # the last three: Lemma 4.1
            return n, read
    return None


def searches(full):
    check('the rule lists 75 entries, 73 without LLL and LL*, and synchronizes 2..21',
          len(R) == 75 and len(LISTED) == 73 and all(ok(R, n) for n in range(2, 22)))
    for k, failed in EXACTLY.items():
        starts = math.comb(73, k) * 4 ** k
        check(f'exactly {k} changes: {starts:,} starts, {failed:,} failed branches, no rule for 2..22',
              repair(22, k, '-count', parts=4 ** k)[0] == (starts, failed, 0))
    for d, failed in AT_MOST.items():
        if d <= 6 or full:
            parts = 4 ** max(d - 3, 0)
            check(f'at most {d} changes: {failed:,} failed branches, no rule for 2..22',
                  repair(22, d, parts=parts)[0] == (0, failed, 0))
            check(f'at most {d} changes, with backjumping: no rule for 2..22', repair(22, d, '-jump', parts=parts)[0][2] == 0)
    # with -count a rule is found once for every choice of the changes that its lines do not read
    for n in (9, 12, 17, 21):
        found, jump = (repair(n, 3, '-print', *o, parts=4)[1] for o in ((), ('-jump',)))
        number = [sum(math.comb(len(LISTED - set(r)), k - c) * 4 ** (k - c) for r in found for c in [len(changes(r))] if c <= k)
                  for k in (1, 2, 3)]
        check(f'2..{n}: the searches find the same {len(found)} rules with at most 3 changes; exactly 1, 2, 3 changes: {number}',
              same_rules(found, jump) and len(found) == len(jump) and number == [repair(n, k, '-count', parts=16)[0][2] for k in (1, 2, 3)])


def three_changes():
    n, read = excluded(R) or (None, set())
    check('the half-line of the rule reads the 20 entries of the germ and has the pattern from the cell 2 on; n = 1540',
          n == 1540 and read - {'LLL'} == GERM and len(GERM) == 20 and leaves(halfline(R, 3078)[0], 3078, 2) is None)
    found = repair(12, 3, '-print', parts=4)[1]
    groups = defaultdict(list)                       # rules with the same half-line on t+i <= 60 (or without one)
    for r in found:
        try:
            groups[frozenset((x, r[tuple(x)]) for x in halfline(r, 60)[1])].append(r)
        except KeyError:
            groups[None].append(r)
    other = groups.pop(None, [])
    number, same = Counter(), True
    with ProcessPoolExecutor() as pool:
        for rules, result in zip(groups.values(), pool.map(excluded, [g[0] for g in groups.values()])):
            n, read = result or (None, ())
            same = same and all(r.get(tuple(x)) == rules[0][tuple(x)] for r in rules for x in read)     # one half-line
            number[n] += len(rules)
    check(f'2..12, at most 3 changes: {len(found)} rules; Lemma 14.2 excludes n = 1540 for {number[1540]} and n = 98 for {number[98]}',
          len(found) == 67 and same and number == {1540: 62, 98: 4} and len(other) == 1)
    changed = [len(germ(r)) for r in found]
    check('55 of the 67 keep the germ, 12 change one or two of its entries (one of these 12 is the 67th rule)',
          changed.count(0) == 55 and changed.count(1) + changed.count(2) == 12 and len(germ(other[0])) == 1)
    e = other[0]
    rule = {**R, **e}                                # its three changes are used up: the other listed entries are those of R
    rows, line = halfline(rule, 23)[0], sim(rule, 13)
    check('the 67th rule: ALB=G AGB=L GBL=L with GBB=G LG*=A; pattern on t+i <= 22, left at (16,7); half-line F at (22,1)',
          changes(e) == entries('ALB=G AGB=L GBL=L') and {x: v for x, v in e.items() if x not in R} == entries('GBB=G LG*=A')
          and all(ok(e, n) for n in range(2, 13)) and leaves(rows, 22, 2) is None and leaves(rows, 23, 2) == (16, 7) and rows[22] == 'F')
    check('its half-line reads ALB at (8,6) and has G at (9,6); all cells from (16,7) to (21,2) are off the pattern',
          rows[8][4:7] == 'ALB' and rows[9][:6] == 'GABLAG' and all(rows[23 - i][i - 1] != p(i) for i in range(2, 8)))
    check('its line 13: F first at time 16, in the cell 9 only', len(line) == 17 and [i for i, x in enumerate(line[16], 1) if x == 'F'] == [9])


def in_view():
    for d, (top, number, example) in IN_VIEW.items():
        left = {n: [r for r in repair(n, d, '-print', parts=8)[1] if leaves(sim(r, n), 2 * n - 2)] for n in range(top, 22)}
        check(f'at most {d} changes, pattern left in view: longest range 2..{top}, rules by their entry of the germ {number}, one with {example}',
              all(len(germ(r)) == 1 for r in left[top]) and Counter(germ(r)[0] for r in left[top]) == number
              and not any(left[n] for n in range(top + 1, 22)) and any(changes(r) == entries(example) for r in left[top]))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        EXE = os.path.join(tmp, 'repair')
        subprocess.run(['gcc', '-O2', '-o', EXE, os.path.join(SRC, 'repair.c')], check=True)
        subprocess.run(['gcc', '-O2', '-o', EXE + '_fsdfs', os.path.join(SRC, 'fsdfs.c'), '-lm'], check=True)
        full = '--full' in sys.argv[1:]
        searches(full)
        if full:
            check('fsdfs.c finds the same 67 rules with at most 3 changes for 2..12', same_rules(by_fsdfs(12, 3), repair(12, 3, '-print')[1]))
        three_changes()
        in_view()
    print('All checks passed.')
