/* repair.c -- the five-state rules near a given rule: which of them synchronize the lines 2..N in minimal time?
 * Exhaustive search, no SAT solver (README, Section 14).
 *
 * usage: repair RULE N D [-jump | -count] [-part J M] [-print]
 *
 * RULE is a rule file (rules/five_state_2-21.txt) that lists some of the 96 entries.  LLL and LL* have the value L.
 * A rule has d changes if it differs from RULE in d of the other listed entries.  The entries that RULE does not list
 * are free: any value, not counted as a change.
 *
 * All searches simulate the lines 2, ..., N in this order, row by row, with the entries that have a value so far.  If
 * one of them gives F before the time 2n-2, or another state at that time, the branch has failed.  Otherwise the
 * leftmost cell that reads an entry without a value decides which entry is branched next.
 *
 *   default  at most D changes.  At the start only LLL and LL* have a value.  A listed entry gets its old value, or
 *            another one while fewer than D are changed.  A value that fails at the cell itself is left out.
 *   -jump    the same question with backjumping (as in fsdfs2.c), as an independent check: every cell carries the set
 *            of entries on which it depends, and a failed subtree returns a set C of entries such that no rule with at
 *            most D changes that agrees with the present values on C works.  Where D entries are changed already, the
 *            reason for "no other value" is the set of these D entries.  A branching whose entry is not in C is left.
 *   -count   exactly D changes, one search for each choice of D entries and D new values.  The other listed entries
 *            have their old values from the start, and a free entry is branched over all five values.
 *
 * -part J M: the part J of M, J = 0..M-1.  The numbers of the M parts add up; the sums do not depend on M, except for the
 * failed branches with -jump.  -print: print the rules found, that is, the entries that the lines 2..N read; two
 * printed rules differ in one of these entries.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define F 4                                              /* the state F as a value; the border as a neighbour */
#define ID(x, y, z) ((x) * 25 + (y) * 5 + (z))
#define MAXN 30
#define SPLIT 3                                          /* the parts are separated at the third change */
static const char *S = "LGABF";
static signed char val[125], old[125];                   /* present and listed values, -1 = none */
static int N, D, part, parts = 1, print;
static long long failed, rules, starts;
static unsigned long long path = 1469598103934665603ULL;

static int code(char c) {
    const char *p = c == '*' ? S + F : strchr(S, c);
    if (!p || !c) { fprintf(stderr, "bad state %c\n", c); exit(2); }
    return (int)(p - S);
}
static void found(void) {
    rules++;
    if (!print) return;
    printf("RULE");
    for (int e = 0; e < 125; e++) if (val[e] >= 0) printf(" %c%c%c=%c", e / 25 == F ? '*' : S[e / 25], S[e / 5 % 5], e % 5 == F ? '*' : S[e % 5], S[(int)val[e]]);
    printf("\n");
}
/* A branch that makes the change number SPLIT belongs to the part given by a hash of its choices, with all that follows.
 * What fails or is found with fewer changes is seen by all parts and counted by the part 0. */
static int elsewhere(void) {
    unsigned long long h = path;
    h ^= h >> 31; h *= 0x9E3779B97F4A7C15ULL; h ^= h >> 29;
    return (int)(h % (unsigned)parts) != part;
}
static int mine(int changes) { return changes >= SPLIT || part == 0; }
static void start(signed char *row, int n) { memset(row, 0, MAXN + 2); row[0] = row[n + 1] = F; row[1] = 1; }

/* ---- default and -count: plain backtracking.  row[0..n+1] is the line n at the time t. */
static void search(int n, int t, const signed char *row, int changes, int all) {
    signed char a[MAXN + 2], b[MAXN + 2];
    memcpy(a, row, sizeof a);
    while (n <= N) {
        int due = t + 1 == 2 * n - 2, open = -1;
        for (int i = 1; i <= n; i++) {
            int e = ID(a[i - 1], a[i], a[i + 1]);
            if (val[e] < 0) { if (open < 0) open = e; continue; }
            if ((val[e] == F) != due) { if (all || mine(changes)) failed++; return; }
            b[i] = val[e];
        }
        if (open >= 0) {
            unsigned long long p = path;
            for (int v = 0; v <= F; v++) {
                int cost = old[open] >= 0 && old[open] != v;
                if (!all && (changes + cost > D || (v == F) != due)) continue;
                val[open] = (signed char)v; path = p * 1099511628211ULL + (unsigned)(open * 8 + v + 1);
                if (cost && changes + 1 == SPLIT && elsewhere()) continue;
                search(n, t, a, changes + cost, all);
            }
            val[open] = -1; path = p;
            return;
        }
        if (due) { n++; t = 0; if (n <= N) start(a, n); }
        else { b[0] = b[n + 1] = F; memcpy(a, b, (size_t)n + 2); t++; }
    }
    if (all || mine(changes)) found();
}
static int entry[125], entries, chosen[125]; static long long subsets;
static void values(int j) {
    if (j == D) { signed char a[MAXN + 2]; starts++; start(a, 2); search(2, 0, a, D, 1); return; }
    int e = chosen[j];
    for (int v = 0; v <= F; v++) if (v != old[e]) { val[e] = (signed char)v; values(j + 1); }
    val[e] = old[e];
}
static void choose(int from, int j) {
    if (j == D) { if (subsets++ % parts == part) values(0); return; }
    for (int k = from; k <= entries - (D - j); k++) { chosen[j] = entry[k]; choose(k + 1, j + 1); }
}

/* ---- -jump: backtracking with conflict sets; nothing but val, old and the parts is shared with search() */
typedef struct { unsigned long long lo, hi; } set;
static const set NONE = {0, 0}, ALL = {~0ULL, ~0ULL};    /* ALL: a rule was found below, or another part searches there */
static set or(set p, set q) { p.lo |= q.lo; p.hi |= q.hi; return p; }
static set one(int e) { set p = NONE; if (e < 64) p.lo = 1ULL << e; else p.hi = 1ULL << (e - 64); return p; }
static set minus(set p, int e) { set q = one(e); p.lo &= ~q.lo; p.hi &= ~q.hi; return p; }
static int in(set p, int e) { set q = one(e); return (p.lo & q.lo) || (p.hi & q.hi); }
static signed char c[MAXN + 2][2 * MAXN][MAXN + 2]; static set dep[MAXN + 2][2 * MAXN][MAXN + 2]; static set changed; static int changes_now;
static set jump(int n, int t);
static set jump_line(int n) {
    if (n > N) { if (mine(changes_now)) found(); return ALL; }
    for (int s = 0; s <= 2 * n - 2; s++) { c[n][s][0] = c[n][s][n + 1] = F; dep[n][s][0] = dep[n][s][n + 1] = NONE; }
    for (int i = 1; i <= n; i++) { c[n][0][i] = i == 1; dep[n][0][i] = NONE; }
    return jump(n, 0);
}
static set jump(int n, int t) {
    for (;; t++) {
        int due = t + 1 == 2 * n - 2, at = 0;
        for (int i = 1; i <= n; i++) {
            int e = ID(c[n][t][i - 1], c[n][t][i], c[n][t][i + 1]);
            if (val[e] < 0) { if (!at) at = i; continue; }
            set p = or(or(or(dep[n][t][i - 1], dep[n][t][i]), dep[n][t][i + 1]), one(e));
            if ((val[e] == F) != due) { if (mine(changes_now)) failed++; return p; }
            c[n][t + 1][i] = val[e]; dep[n][t + 1][i] = p;
        }
        if (at) {
            int e = ID(c[n][t][at - 1], c[n][t][at], c[n][t][at + 1]);
            set why = or(or(dep[n][t][at - 1], dep[n][t][at]), dep[n][t][at + 1]);      /* why e is read here: it excludes F, or all but F */
            unsigned long long p = path;
            for (int k = 0; k <= F; k++) {
                int v = (k + (old[e] >= 0 ? old[e] : 0)) % 5, cost = old[e] >= 0 && old[e] != v;
                if ((v == F) != due) continue;
                if (cost && changes_now == D) { why = or(why, changed); continue; }
                set before = changed;
                val[e] = (signed char)v; path = p * 1099511628211ULL + (unsigned)(e * 8 + v + 1);
                if (cost) { changes_now++; changed = or(changed, one(e)); }
                set r = cost && changes_now == SPLIT && elsewhere() ? ALL : jump(n, t);
                val[e] = -1; path = p; changed = before; changes_now -= cost;
                if (!in(r, e)) return r;                  /* the failure does not depend on e */
                why = or(why, r);
            }
            return minus(why, e);
        }
        if (due) return jump_line(n + 1);
    }
}

int main(int argc, char **argv) {
    int mode = 0; char ln[1000];
    if (argc < 4) { fprintf(stderr, "usage: repair RULE N D [-jump | -count] [-part J M] [-print]\n"); return 2; }
    N = atoi(argv[2]); D = atoi(argv[3]);
    for (int i = 4; i < argc; i++) {
        if (!strcmp(argv[i], "-jump")) mode = 1; else if (!strcmp(argv[i], "-count")) mode = 2;
        else if (!strcmp(argv[i], "-print")) print = 1;
        else if (!strcmp(argv[i], "-part") && i + 2 < argc) { part = atoi(argv[i + 1]); parts = atoi(argv[i + 2]); i += 2; }
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    FILE *f = fopen(argv[1], "r");
    if (!f || N < 2 || N > MAXN - 1 || D < 0 || parts < 1 || part < 0 || part >= parts) { fprintf(stderr, "no such file, or bad N, D or part\n"); return 2; }
    memset(old, -1, sizeof old); memset(val, -1, sizeof val);
    while (fgets(ln, sizeof ln, f)) {
        char x[3], y[3], z[3], v[3], rest[3], *hash = strchr(ln, '#');
        if (hash) *hash = 0;
        if (sscanf(ln, "%2s %2s %2s %2s %2s", x, y, z, v, rest) != 4) continue;
        if (x[1] || y[1] || z[1] || v[1] || *y == '*' || *y == 'F' || *x == 'F' || *z == 'F' || *v == '*') { fprintf(stderr, "bad entry: %s\n", ln); return 2; }
        old[ID(code(*x), code(*y), code(*z))] = (signed char)code(*v);
    }
    fclose(f);
    if (old[ID(0, 0, 0)] > 0 || old[ID(0, 0, F)] > 0) { fprintf(stderr, "LLL and LL* must be L\n"); return 2; }
    old[ID(0, 0, 0)] = old[ID(0, 0, F)] = -1; val[ID(0, 0, 0)] = val[ID(0, 0, F)] = 0;
    for (int e = 0; e < 125; e++) if (old[e] >= 0) entry[entries++] = e;
    if (mode == 2) {
        for (int k = 0; k < entries; k++) val[entry[k]] = old[entry[k]];
        if (D <= entries) choose(0, 0);
        printf("exactly %d of %d entries changed, lines 2..%d, part %d of %d: starts %lld, failed %lld, rules %lld\n", D, entries, N, part, parts, starts, failed, rules);
    } else {
        signed char a[MAXN + 2]; start(a, 2);
        if (mode) jump_line(2); else search(2, 0, a, 0, 0);
        printf("at most %d of %d entries changed, lines 2..%d%s, part %d of %d: failed %lld, rules %lld\n", D, entries, N, mode ? ", backjumping" : "", part, parts, failed, rules);
    }
    return 0;
}
