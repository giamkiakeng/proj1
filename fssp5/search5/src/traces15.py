#!/usr/bin/env python3
"""traces15.py -- the line 15 under delta14, and what the lines 2..14 already decide about it (README, Section 13).

delta14 (Table 4 of the paper) synchronizes the lines 2..14; on the line 15 the cells 13, 14 and 15 are F at time 22
instead of 28.  The trace of a length n <= 14 is the set of neighbourhoods that the line n reads up to its firing time
2n-2.  A rule has the same line n as delta14 exactly if it agrees with delta14 on the trace of n.  Without a solver:

  1. The line 15 reads 47 neighbourhoods up to time 22, and {11,14} is the only pair of lengths in 2..14 whose
     traces contain all of them.
  2. A set of lengths excludes the length 15 if no five-state rule with the same lines as delta14 on these lengths
     synchronizes the line 15 at time 28.  The length 14 alone does, and so do 25 of the 78 pairs (exhaustive search).
     The other 53 pairs do not: the rules in runs/traces15/witnesses.txt show it, and they are simulated here.
  3. rules/five_state_2-21.txt synchronizes 2..21, and no choice of its unused entries synchronizes 22.
  4. With --relay FILE: the count of part 1 for the four-state table of https://relaymath.com/firing-squad.json, which
     synchronizes 2..14 but not in minimal time, and the distance of that table from the rule of part 3.

Every number is compared with the README; the program stops with an error at the first difference.
usage: traces15.py [--fsdfs BINARY] [--relay FILE]        (a few seconds; Python 3, no other package)
  --fsdfs BINARY   repeat the searches of part 2 with fsdfs.c (gcc -O2 -o fsdfs fsdfs.c -lm), and compare the numbers of
                   solutions for five sets of lengths that do not exclude 15"""
import argparse, itertools, json, os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from simlib import load, sim, ok, SUPP

FIGURE = os.path.join(SUPP, '..', 'figures', 'cells_delta14_line15.tex')
RULE21 = os.path.join(HERE, '..', 'rules', 'five_state_2-21.txt')
WITNESSES = os.path.join(HERE, '..', 'runs', 'traces15', 'witnesses.txt')
LENGTHS = range(2, 15)
PAIRS = list(itertools.combinations(LENGTHS, 2))


def read(rows):
    """{neighbourhood: the first (t, i) at which it is read} for the steps rows[0] -> ... -> rows[-1]"""
    first = {}
    for t, row in enumerate(rows[:-1]):
        r = '*' + ''.join(row) + '*'
        for i in range(1, len(row) + 1):
            first.setdefault(r[i - 1:i + 2], (t, i))
    return first


def traces(tab):
    """{n: the trace of n} for the lengths 2..14"""
    return {n: read(sim(tab, n)) for n in LENGTHS}


def restrict(tab, tr, lengths):
    """the entries of tab on the traces of the given lengths"""
    return {tuple(x): tab[tuple(x)] for n in lengths for x in tr[n]}


def search(tab, n):
    """All completions of the partial table tab that synchronize the line n at time 2n-2.  The line is simulated, and
    an entry that tab leaves open is branched over its values when it is first read.  A branch fails when a cell is F
    before time 2n-2 or is not F at time 2n-2 (F as the value of an open entry before that time fails at once and is
    not counted).  Returns the numbers of solutions and of failed branches, and the open entries that were read."""
    tab, end, count, asked = dict(tab), 2 * n - 2, [0, 0], set()

    def run(row, t, new):                      # row: the line at time t; new: its cells 1..len(new) at time t+1
        while t < end:
            r = ['*'] + row + ['*']
            while len(new) < n:
                e = tuple(r[len(new):len(new) + 3])
                if e not in tab:
                    asked.add(''.join(e))
                    for v in 'F' if t + 1 == end else 'LGAB':
                        tab[e] = v
                        run(row, t, new + [v])
                    del tab[e]
                    return
                if (tab[e] == 'F') != (t + 1 == end):
                    count[1] += 1
                    return
                new = new + [tab[e]]
            row, new, t = new, [], t + 1
        count[0] += 1

    run(['G'] + ['L'] * (n - 1), 0, [])
    return count[0], count[1], sorted(asked)


def fsdfs(binary, tab, n):
    """the number of solutions of search(tab, n), by fsdfs.c"""
    fixed = ','.join('%s%s%s=%s' % (*e, v) for e, v in tab.items())
    out = subprocess.run([binary, '5', str(n), '-nmin', str(n), '-nosym', '-set', fixed], capture_output=True, text=True, check=True).stdout
    return int(re.search(r'solutions (\d+)', out).group(1))


def figure_rows(path, n, tmax):
    """the diagram that the paper prints: rows 0..tmax of the line n, read from the TikZ rectangles"""
    rows = [['L'] * n for _ in range(tmax + 1)]
    for s, x1, y1, x2, y2 in re.findall(r'\\fill\[st([GABF])\] \((\d+),-?(\d+)\) rectangle \((\d+),-(\d+)\);', open(path).read()):
        for t in range(int(y1), int(y2)):
            for i in range(int(x1), int(x2)):
                rows[t][i] = s
    return rows


def load_witnesses(order):
    """[(lengths, rule)]; the file gives the values of a rule in the given order of the entries"""
    lines = [ln.split('|') for ln in open(WITNESSES) if ln.strip() and ln[0] != '#']
    return [(tuple(map(int, K.split())), dict(zip(order, values.strip(), strict=True))) for K, values in lines]


def check(what, got, want):
    print('%-4s %s: %s' % ('ok' if got == want else 'FAIL', what, got), flush=True)
    if got != want:
        sys.exit('expected %s' % (want,))


def covering(need, tr):
    return [p for p in PAIRS if need <= set(tr[p[0]]) | set(tr[p[1]])]


def main():
    ap = argparse.ArgumentParser(usage='traces15.py [--fsdfs BINARY] [--relay FILE]')
    ap.add_argument('--fsdfs')
    ap.add_argument('--relay')
    a = ap.parse_args()
    d = load('delta14.txt')[1]
    tr = traces(d)

    print('1. The line 15 up to time 22 and the traces of 2..14')
    check('delta14 synchronizes 2..14', all(ok(d, n) for n in LENGTHS), True)
    rows = sim(d, 15)
    need = read(rows)
    check('first F on the line 15: time, cells', (len(rows) - 1, [i for i, s in enumerate(rows[-1], 1) if s == 'F']), (22, [13, 14, 15]))
    check('the same diagram as in the paper (Figure "The rule delta14")', figure_rows(FIGURE, 15, 22) == rows, True)
    check('neighbourhoods read, and those without a border', (len(need), sum('*' not in x for x in need)), (47, 36))
    check('pairs whose traces contain them', covering(set(need), tr), [(11, 14)])
    check('single lengths', [n for n in LENGTHS if set(need) <= set(tr[n])], [])
    check('pairs, without LLL (46 neighbourhoods)', covering(set(need) - {'LLL'}, tr), [(11, 14)])
    check('pairs, neighbourhoods without a border only', covering({x for x in need if '*' not in x}, tr), [(11, 14), (12, 14)])
    for x, want in (('BGG', [14]), ('BGL', [11, 12]), ('BG*', [3, 7, 9, 11, 13])):
        check('lengths whose trace contains %s' % x, [n for n in LENGTHS if x in tr[n]], want)
    check('not in the trace of 11: first (t,i) on the line 15 and on the line 14', {x: (need[x], tr[14][x]) for x in need if x not in tr[11]},
          {'BLA': ((18, 10), (16, 10)), 'ABG': ((19, 11), (21, 11)), 'BGG': ((19, 12), (19, 10)), 'GGA': ((19, 13), (23, 12))})

    print('2. Which lengths exclude the length 15 at time 28')
    check('the length 14 alone: solutions, failed branches', search(restrict(d, tr, [14]), 15)[:2], (0, 5083))
    rules = load_witnesses(list(d))
    check('rules in witnesses.txt; all synchronize 15 and have the same lines as delta14 on their lengths',
          (len(rules), all(r['L', 'L', 'L'] == r['L', 'L', '*'] == 'L' and ok(r, 15) and all(sim(r, n) == sim(d, n) for n in K) for K, r in rules)), (8, True))
    found = {p for K, _ in rules for p in itertools.combinations(K, 2)}
    check('pairs that do not exclude 15, by these rules', len(found), 53)
    excluded = [p for p in PAIRS if p not in found]
    check('the other pairs', (len(excluded), [p for p in excluded if 14 not in p]),
          (25, [(6, 11), (6, 13), (7, 12), (8, 11), (8, 13), (9, 11), (9, 12), (10, 11), (10, 12), (10, 13), (11, 12), (11, 13), (12, 13)]))
    check('solutions for these pairs', sum(search(restrict(d, tr, p), 15)[0] for p in excluded), 0)
    check('solutions for the lengths 2..10 together, where no pair excludes 15', (search(restrict(d, tr, range(2, 11)), 15)[0], any(p[1] <= 10 for p in excluded)), (0, False))
    if a.fsdfs:
        check('solutions by fsdfs.c for the 25 pairs and for the length 14 alone', sum(fsdfs(a.fsdfs, restrict(d, tr, K), 15) for K in excluded + [(14,)]), 0)
        some = [restrict(d, tr, K) for K in ((2, 3, 4, 5, 6, 7, 8, 10), (2, 3, 4, 5, 7, 11), (2, 3, 4, 5, 7, 13), (2, 4, 5, 6, 8, 12), (3, 4, 9, 13))]
        check('solutions for five sets of lengths of witnesses.txt, here and by fsdfs.c', [(search(t, 15)[0], fsdfs(a.fsdfs, t, 15)) for t in some],
              [(5, 5), (38, 38), (4, 4), (4, 4), (1, 1)])

    print('3. The rule rules/five_state_2-21.txt')
    r21 = load(RULE21)[1]
    check('entries listed', len(r21), 75)
    check('synchronizes 2..21', all(ok(r21, n) for n in range(2, 22)), True)
    check('the line 22: solutions, failed branches, unused entries that it reads', search(r21, 22), (0, 4, ['AGG']))

    if a.relay:
        print('4. The four-state table of the Relay page')
        table = json.load(open(a.relay))['defaults']                # states Q G W X F, border #; X is unused here
        name = dict(zip('QGWXF#', 'LGABF*'))
        four = {tuple(name[s] for s in x): name[v] for x, v in table.items()}
        lines = {n: sim(four, n, 256) for n in LENGTHS}
        check('2..14: all cells fire together, not before 2n-2', all(set(r[-1]) == {'F'} and len(r) - 1 >= 2 * n - 2 for n, r in lines.items()), True)
        rows = sim(four, 15, 256)
        need = set(read(rows))
        check('first F on the line 15: time, cells', (len(rows) - 1, [i for i, s in enumerate(rows[-1], 1) if s == 'F']), (33, list(range(7, 16))))
        check('neighbourhoods read', len(need), 40)
        check('single lengths whose traces contain them', [n for n in LENGTHS if need <= set(read(lines[n]))], [9, 11, 13])
        swap = {'A': 'B', 'B': 'A'}
        other = {tuple(swap.get(s, s) for s in x): swap.get(v, v) for x, v in four.items()}
        check('listed entries of five_state_2-21.txt that differ from it (either naming of A and B)',
              [sum(t[x] != v for x, v in r21.items()) for t in (four, other)], [57, 60])
    print('All checks passed.')


if __name__ == '__main__':
    main()
