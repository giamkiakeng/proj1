#!/usr/bin/env python3
"""keep8.py -- keeping the lines 2..8 of a rule and leaving the pattern: every number of README, Section 15.

Compiles extend.c, runs its searches on all processors, and examines the rules that they find.  Stops at the first
number that is wrong.  No solver.
usage: keep8.py [--full]      (--full: the releases of two entries, and of all seven that the line 8 is the first to read)"""
import os, re, subprocess, sys, tempfile
from collections import Counter
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from repair22 import LISTED, R, SRC, check, entries, p
from simlib import ok, sim

START = {**R, **entries('AAL=G ALA=G GA*=G GLA=L LGG=L GLG=A LG*=B')}      # the rule for 2..8


def name(e):
    return ''.join(e)


def read(rule, lines):
    """the entries that these lines read"""
    return {('*', *r, '*')[i:i + 3] for n in lines for r in sim(rule, n)[:-1] for i in range(n)}


KEPT = {e: START[e] for e in read(START, range(2, 9))}                         # U, the entries that the lines 2..8 read
NEW8 = set(KEPT) - read(START, range(2, 8))                                    # those that the lines 2..7 do not read

# the rows from time 9 on that KEPT and the entries in the first column give; ? = not determined (Lemmas 15.1 and 15.2)
ROWS = [('', 9, 'GABLA?BBG LABL???AB GAB?????G LA??????? G????????'),
        ('ALB=L', 9, 'GABLALBBG LABLALGAB GABLAALAG LABLGGGAA GABGLFL?G'),
        ('ALB=A', 9, 'GABLAABBG LABLGGAAB GABGLL?GG LAAAA???F'),
        ('ALB=B', 9, 'GABLABBBG LABLAA?AB GABLG???G LABG????? GAA??????'),
        ('ALB=G AGB=A', 9, 'GABLAGBBG LABLAA?AB GABLG???G LABG????? GAA??????'),
        ('ALB=G AGB=L', 9, 'GABLAGBBG LABLAL?AB GABLA???G LABL????? GAB??????'),
        ('ALB=G AGB=G', 9, 'GABLAGBBG LABLAG?AB GABLA???G LABL????? GAB??????'),
        ('ALB=G AGB=B', 9, 'GABLAGBBG LABLAB?AB GABLA???G LABL????? GAB??????'),
        ('ALB=B BBL=A', 10, 'GABLABBLBB LABLAAALGA GABLGGGALG LABGLFLAAB'),
        ('ALB=B BBL=B', 10, 'GABLABBLBB LABLAABLGA GABLGGBGLG LABGL??AAB GAAA????GG L?G??????F'),
        ('ALB=G AGB=A GBL=A', 10, 'GABLAGBLBB LABLAAALGA GABLGGGALG LABGLFLAAB'),
        ('ALB=G AGB=A GBL=B', 10, 'GABLAGBLBB LABLAABLGA GABLGGBGLG LABGL??AAB GAAA????GG L?G??????F')]
# one released entry of U: the choices with rules for 2..11, and the numbers of these rules
ONE = {'LBL=L': 2, '*LA=A': 70}
# two released entries: the choices with rules for 2..12, and the numbers of rules for 2..9, ..., 2..12
TWO = {'LAL=L LLA=A': (21100, 58737, 2677, 2005), '*GA=G LAB=B': (4375, 13512, 8300, 35), 'LAL=G LBL=L': (17341, 47356, 1569, 13),
       'LBL=L LLA=B': (7764, 4340, 3011, 9), 'GA*=B LBL=L': (28168, 14434, 418, 8), 'LAL=L LBL=L': (9943, 9595, 124, 6),
       'ALG=B LAL=L': (111293, 46501, 598, 2), 'ALG=L LAL=G': (236203, 31347, 338, 1)}
# the lines 2..7 kept: the numbers of rules for 2..8, ..., 2..13
SEVEN = [612577, 56242389, 49316760, 2735330, 18443, 3]
# explicit rules: the values that differ from those of the rule for 2..21 or are not listed there
RULE11 = entries('LLB=B LGG=L LGL=B LG*=B LBL=L LBG=L GLG=A GLA=L GLB=L GGL=A GGB=G GAA=B GA*=G GBL=G GBA=G GBB=B GB*=G '
                 'ALA=G ALB=B AGG=G AGA=G AAL=G AAG=G BGG=G BGA=B BGB=A BA*=G BBB=B')
RULE13 = entries('LLG=A LLA=B LLB=B LGL=A LGB=L LG*=B LAL=B LBL=L LBG=G GLG=A GLA=L GLB=G GGL=A GGA=A GGB=G GAG=G GAA=A GA*=G '
                 'GBL=A GBG=A GBA=L GBB=L GB*=L ALA=G ALB=B AGG=A AGA=L AGB=B AAL=G AAG=G BGG=G BGA=B BGB=A BAG=G BBB=B')
THIRD = entries('LLG=A LLA=B LLB=B LGL=L LGG=G LGB=B LG*=B LAL=B LA*=B LBG=A LB*=L GLG=A GLA=L GGL=A GGA=G GGB=L GAG=L GAA=A '
                'GA*=G GBG=A GBA=L GBB=L GB*=B ALG=B ALA=G ALB=G AGG=G AGA=A AAL=G AAG=B BGB=L BA*=G BBL=L BBA=A BBB=A')
RULES13 = [RULE13, {**RULE13, ('G', 'B', '*'): 'G'}, THIRD]


def extend(given, n0, n1, *options, parts=1):
    """extend.c on all processors: for every search the new values and the numbers of rules, and the rules that are printed"""
    def one(j):
        part = ['-part', str(j), str(parts)] if parts > 1 else []
        return subprocess.run([EXE, ' '.join(name(e) + '=' + v for e, v in given.items()), str(n0), str(n1), *options, *part],
                              capture_output=True, text=True, check=True).stdout.splitlines()
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        lines = [x for out in pool.map(one, range(parts)) for x in out]
    searches = [(a.strip(), list(map(int, b.split()))) for a, b in (x.split(':') for x in lines if not x.startswith('RULE'))]
    return searches, [entries(x[5:]) for x in lines if x.startswith('RULE')]


def partial(table, n, rows=None):
    """the line n as strings, '?' where an entry has no value (the keys of the table are strings), from the given rows on"""
    rows = list(rows or ['G' + 'L' * (n - 1)])
    while len(rows) < 2 * n - 1:
        above = '*' + rows[-1] + '*'
        rows.append(''.join([table.get(above[i:i + 3], '?') for i in range(n)]))
    return rows


def fails(rows):
    """a known cell is F too early, or not F at the time 2n-2"""
    return any('F' in r for r in rows[:-1]) or bool(set(rows[-1]) - {'F', '?'})


def strings(rule):
    return {name(e): v for e, v in rule.items()}


def split(rule):
    """the line 10 under the entries that the rule has: None if it fails, else the open entries of which every value makes it fail"""
    table = strings(rule)
    rows = partial(table, 10)
    if fails(rows):
        return None
    known = rows[:next(t for t, r in enumerate(rows) if '?' in r)]
    opened = {x for r in rows[:-1] for i in range(10) for x in [('*' + r + '*')[i:i + 3]] if '?' not in x and x not in table}
    return [x for x in opened if all(fails(partial({**table, x: v}, 10, known)) for v in 'LGABF')]


def off(rule, n):
    """the cells in which the rule leaves the pattern in view of the line n, by t+i"""
    rows = sim(rule, n)
    cells = [(t + i, t, i) for t in range(1, 2 * n - 2) for i in range(3, min(t // 3 + 2, 2 * n - 2 - t) + 1) if rows[t][i - 1] != p(i)]
    return [(t, i, rows[t][i - 1]) for _, t, i in sorted(cells)]


def further(rule):
    """the number of changes besides those of START"""
    return sum(e in LISTED and e not in KEPT and v != R[e] for e, v in rule.items())


def starting_rule():
    check('the starting rule: 5 changes and 2 free entries; it synchronizes 2..8, and the line 9 has an F in the cell (13,6)',
          sum(START[e] != R[e] for e in R) == 5 and len(START) == 77 and all(ok(START, n) for n in range(2, 9))
          and partial(strings(START), 9)[13][5] == 'F')
    check(f'its lines 2..8 read {len(KEPT)} entries; the line 8 is the first to read {" ".join(sorted(map(name, NEW8)))}',
          len(KEPT) == 53 and set(map(name, NEW8)) == set('ALG BLA GGA LAL LBL LGG LLA'.split()))


def lemmas():
    for given, n, rows in ROWS:
        rows = rows.split()
        known = partial(strings({**KEPT, **entries(given)}), n)
        early = next((t for t, r in enumerate(known) if 'F' in r), None)
        check(f'line {n}, {given or "U alone"}: the rows from time 9 on are {" ".join(rows)}',
              known[9:9 + len(rows)] == rows and early == (8 + len(rows) if 'F' in rows[-1] else None))


def by_fsdfs2(n):
    """the number of rules for 2..n with the entries of U, by fsdfs2.c"""
    out = subprocess.run([EXE + '_fsdfs2', '5', str(n), '-nmin', '2', '-nosym', '-set', ','.join(name(e) + '=' + v for e, v in KEPT.items())],
                         capture_output=True, text=True, check=True).stdout
    return int(re.search(r'solutions (\d+)', out)[1])


def extensions():
    left, kept = (extend(KEPT, 9, 11, o, '9')[0][0][1] for o in ('-left', '-kept'))
    check(f'rules for 2..9, 2..10, 2..11: {left} leave the pattern in view of the line 9, {kept} do not',
          (left, kept) == ([34067, 838, 0], [3274, 59381, 51820]))
    parts = [x for _, x in extend(KEPT, 9, 11, '-left', '9', '-after', '9', parts=7)[0]]
    check('the same search in 7 parts: every part finds the rules for 2..9, and the numbers for 2..10 and 2..11 add up',
          [x[0] for x in parts] == [34067] * 7 and [sum(x) for x in zip(*parts)][1:] == [838, 0])
    with ThreadPoolExecutor() as pool:
        total = list(pool.map(by_fsdfs2, (9, 10, 11)))
    check(f'fsdfs2.c finds the same totals: {total}', total == [a + b for a, b in zip(left, kept)])
    nine, rest = (extend(KEPT, 9, 9, o, '9', '-print')[1] for o in ('-left', '-kept'))
    check('all 34,067 leave it in (11,5), (12,4), (13,3) with G, G, A and have A in (10,6); the 3,274 have B there',
          len(nine) == 34067 and all(off(r, 9) == [(11, 5, 'G'), (12, 4, 'G'), (13, 3, 'A')] and sim(r, 9)[10][5] == 'A' for r in nine)
          and len(rest) == 3274 and all(not off(r, 9) and sim(r, 9)[10][5] == 'B' for r in rest))
    a, b = (Counter(map(further, x)) for x in (nine, rest))
    ten = extend(KEPT, 9, 10, '-left', '9', '-print')[1]
    extended = {frozenset((e, r[e]) for e in set(KEPT) | read(r, [9])) for r in ten}
    c = Counter(further(dict(r)) for r in extended)
    check(f'at most six further changes: {sum(a[k] + b[k] for k in range(7))} rules for 2..9, {sum(a[k] for k in range(7))} of them leave the pattern;'
          f' {len(extended)} rules extend to 10; with seven further changes {c[7]} of {a[7]}, with fewer {sum(c[k] for k in range(7))}',
          sum(a[k] + b[k] for k in range(7)) == 389 and sum(a[k] for k in range(7)) == 9 and len(extended) == 110
          and (c[7], a[7]) == (1, 95) and sum(c[k] for k in range(7)) == 0)
    check('the cell (10,7) is L or G in all 838 rules for 2..10', len(ten) == 838 and {sim(r, 10)[10][6] for r in ten} == {'L', 'G'})
    with ProcessPoolExecutor() as pool:
        result = list(pool.map(split, nine, chunksize=200))
    first = ['BBL' if r[('A', 'L', 'B')] == 'B' else 'GBL' for r in nine]
    direct = result.count(None)
    tested = [x is None or e in x for x, e in zip(result, first)]
    other, number = Counter(x for good in result for x in good or () if x not in ('BBL', 'GBL')).most_common(1)[0]
    check(f'the line 10 fails for {direct} of the 34,067 rules without another value, for {sum(tested)} after a test of BBL or GBL,'
          f' and for at most {direct + number} after a test of another entry ({other})',
          (direct, sum(tested), direct + number) == (13030, 30646, 13109))
    check('with seven further changes the test leaves 7 of the 95 rules',
          sum(not good for r, good in zip(nine, tested) if further(r) == 7) == 7)


def explicit():
    def values(rule):
        """the numbers of changes and of free entries; both only where the rule differs from R"""
        assert all(R.get(e) != v for e, v in rule.items())
        return sum(e in R for e in rule), sum(e not in R for e in rule)

    rule = {**R, **RULE11}
    check('the rule for 2..11: 20 changes, 8 free entries; LBL is the only entry of U with a new value; the pattern ends at (9,4)',
          values(RULE11) == (20, 8) and [(name(e), rule[e]) for e in KEPT if rule[e] != KEPT[e]] == [('LBL', 'L')]
          and [n for n in range(2, 13) if ok(rule, n)] == list(range(2, 12)) and off(rule, 9)[0] == (9, 4, 'A'))
    for k, (new, numbers, cell) in enumerate(zip(RULES13, ((27, 8), (27, 8), (26, 9)), ((9, 4, 'A'), (9, 4, 'A'), (9, 5, 'B')))):
        rule = {**R, **new}
        used = {e: rule[e] for e in read(rule, range(2, 14))}
        check(f'rule {k + 1} for 2..13: {numbers[0]} changes, {numbers[1]} free entries, the lines 2..7 of the starting rule; the pattern'
              f' ends at {cell[:2]}; no value of the entries that these lines do not read gives a rule for 2..14',
              values(new) == numbers and [n for n in range(2, 14) if ok(rule, n)] == list(range(2, 14))
              and all(sim(rule, n) == sim(START, n) for n in range(2, 8)) and off(rule, 9)[0] == cell
              and extend(used, 2, 14, '-left', '9')[0][0][1][-2:] == [1, 0])


def releases(full):
    found = dict(extend(KEPT, 2, 12, '-left', '9', '-release', '1', parts=51)[0])
    reach = {c: x[9] for c, x in found.items() if x[9]}
    check(f'one released entry: {len(found)} choices; with rules for 2..11: {reach}; for 2..12: none',
          len(found) == 204 and reach == ONE and not any(x[10] for x in found.values()))
    check('six of the eight pairs of the table consist of entries that the line 8 is the first to read',
          sum(set(entries(c)) <= NEW8 for c in TWO) == 6)
    if not full:
        return
    found = dict(extend(KEPT, 2, 13, '-left', '9', '-release', '2', parts=400)[0])
    reach = {' '.join(sorted(c.split())): tuple(x[7:11]) for c, x in found.items() if x[10]}
    check(f'two released entries: {len(found)} choices; with rules for 2..12: {len(reach)}, and the numbers for 2..9, ..., 2..12 are {reach};'
          ' for 2..13: none', len(found) == 20400 and reach == TWO and not any(x[11] for x in found.values()))
    parts, rules = extend({e: v for e, v in KEPT.items() if e not in NEW8}, 2, 13, '-left', '9', '-after', '8', '-print', parts=160)
    numbers = [x for _, x in parts]
    total = [sum(x) for x in zip(*numbers)][7:]
    check(f'the lines 2..7 kept: {numbers[0][6]} rules for 2..8; {total} rules for 2..9, ..., 2..13 leave the pattern in view of the line 9;'
          ' the last three are the explicit ones',
          len(parts) == 160 and all(x[:7] == [1] * 6 + SEVEN[:1] for x in numbers) and total == SEVEN[1:]
          and sorted(sorted(r.items()) for r in rules)
          == sorted(sorted((e, rule[e]) for e in read(rule, range(2, 14))) for rule in ({**R, **new} for new in RULES13)))


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        EXE = os.path.join(tmp, 'extend')
        for program, exe in (('extend.c', EXE), ('fsdfs2.c', EXE + '_fsdfs2')):
            subprocess.run(['gcc', '-O2', '-DNW=2', '-o', exe, os.path.join(SRC, program)], check=True)
        starting_rule()
        lemmas()
        extensions()
        explicit()
        releases('--full' in sys.argv[1:])
    print('All checks passed.')
