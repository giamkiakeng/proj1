/* extend.c -- the five-state rules that contain given entries: which of them synchronize the lines N0..N1 in minimal time?
 * Exhaustive search, no SAT solver (README, Section 15).
 *
 * usage: extend ENTRIES N0 N1 [-left V | -kept V] [-release K | -after L] [-part J M] [-print]
 *
 * ENTRIES is one argument, as in "LLL=L LL*=L *GL=G".  These entries have a value from the start, and all others are free.
 * The lines N0, ..., N1 are computed in this order, and each of them along the anti-diagonals t+i = 2, 3, ..., from the
 * right to the left.  When a cell reads an entry without a value, the search branches over its values.  A branch fails
 * when a cell is F before the time 2n-2 or has another state at that time.
 *
 * Output: the numbers of rules for the lines N0..n, for n = N0, ..., N1.  Rules are counted once if they agree on the
 * given entries and on those that these lines read.
 *
 *   -left V      only the rules that leave the pattern in view of the line V, N0 <= V <= N1: in some cell (t,i) with
 *                3 <= i <= t/3+2 and t+i <= 2V-2 the state is not p(i) (A, B, L for i = 2, 0, 1 modulo 3).  The numbers
 *                for n < V count all rules, because this is asked in the line V
 *   -kept V      only the rules that do not leave it
 *   -release K   one search for each choice of K given entries other than LLL and LL* and of K new values for them; the
 *                other given entries keep their values.  Each search prints the new values and its numbers.
 *   -part J M    the part J of M, J = 0..M-1.  With -release: only the choices whose number is J modulo M.  With -after L:
 *                of the rules for the lines N0..L only those whose number is J modulo M are extended to longer lines, and
 *                the numbers for the lines after L add up over the parts
 *   -print       print the rules for the lines N0..N1
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define F 4                                              /* the state F as a value; the border as a neighbour */
#define ID(x, y, z) ((x) * 25 + (y) * 5 + (z))
#define MAXN 30
static const char *S = "LGABF";
static signed char val[125], given[125];                 /* present and given values, -1 = none */
static signed char c[MAXN + 1][2 * MAXN][MAXN + 2];      /* c[n][t][i]: the cell (t,i) of the line n */
static int N0, N1, view, left, print, after, part, parts = 1;
static long long rules[MAXN + 1], choice;

static int code(char x) {
    const char *q = x == '*' ? S + F : strchr(S, x);
    if (!q || !x) { fprintf(stderr, "bad state %c\n", x); exit(2); }
    return (int)(q - S);
}
static void entry(int e) {
    printf("%c%c%c=%c ", e / 25 == F ? '*' : S[e / 25], S[e / 5 % 5], e % 5 == F ? '*' : S[e % 5], S[(int)val[e]]);
}
static int p(int i) { return i % 3 == 2 ? 2 : i % 3 == 0 ? 3 : 0; }

static int leaves(int n) {                               /* asked when the line n is computed on t+i <= 2n-2 */
    for (int t = 1; t < 2 * n - 2; t++)
        for (int i = 3; i <= t / 3 + 2 && t + i <= 2 * n - 2; i++) if (c[n][t][i] != p(i)) return 1;
    return 0;
}
/* the line n from the cell (t, d-t) on: the rest of the anti-diagonal t+i = d, then the next ones, then the next line */
static void search(int n, int d, int t) {
    int end = 2 * n - 2;
    for (; d <= end + n; d++, t = d - n > 1 ? d - n : 1) {
        for (; t <= end && t < d; t++) {
            int i = d - t, e = ID(c[n][t - 1][i - 1], c[n][t - 1][i], c[n][t - 1][i + 1]);
            if (val[e] < 0) {
                for (int v = 0; v <= F; v++) if ((v == F) == (t == end)) { val[e] = (signed char)v; search(n, d, t); }
                val[e] = -1;
                return;
            }
            if ((val[e] == F) != (t == end)) return;
            c[n][t][i] = val[e];
        }
        if (d == end && n == view && leaves(n) != left) return;
    }
    if (rules[n]++ % parts != part && n == after) return;
    if (n < N1) { search(n + 1, 2, 1); return; }
    if (!print) return;
    printf("RULE ");
    for (int e = 0; e < 125; e++) if (val[e] >= 0) entry(e);
    printf("\n");
}
static void run(void) {
    memset(rules, 0, sizeof rules);
    search(N0, 2, 1);
    for (int e = 0; e < 125; e++) if (val[e] != given[e]) entry(e);
    printf(":");
    for (int n = N0; n <= N1; n++) printf(" %lld", rules[n]);
    printf("\n");
}
static void release(int from, int k) {                   /* k more entries, from the entry `from` on */
    if (!k) { if (after || choice++ % parts == part) run(); return; }
    for (int e = from; e < 125; e++) {
        if (given[e] < 0 || e == ID(0, 0, 0) || e == ID(0, 0, F)) continue;
        for (int v = 0; v <= F; v++) if (v != given[e]) { val[e] = (signed char)v; release(e + 1, k - 1); }
        val[e] = given[e];
    }
}

int main(int argc, char **argv) {
    int k = 0;
    if (argc < 4) { fprintf(stderr, "usage: extend ENTRIES N0 N1 [-left V | -kept V] [-release K | -after L] [-part J M] [-print]\n"); return 2; }
    N0 = atoi(argv[2]); N1 = atoi(argv[3]);
    for (int i = 4; i < argc; i++) {
        if ((!strcmp(argv[i], "-left") || !strcmp(argv[i], "-kept")) && i + 1 < argc) { left = argv[i][1] == 'l'; view = atoi(argv[++i]); }
        else if (!strcmp(argv[i], "-release") && i + 1 < argc) k = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-after") && i + 1 < argc) after = atoi(argv[++i]);
        else if (!strcmp(argv[i], "-part") && i + 2 < argc) { part = atoi(argv[i + 1]); parts = atoi(argv[i + 2]); i += 2; }
        else if (!strcmp(argv[i], "-print")) print = 1;
        else { fprintf(stderr, "unknown option %s\n", argv[i]); return 2; }
    }
    if (N0 < 2 || N1 < N0 || N1 > MAXN || (view && (view < N0 || view > N1)) || k < 0 || parts < 1 || part < 0 || part >= parts || (parts > 1 && !k == !after)) { fprintf(stderr, "bad N0, N1, V, K, L or part\n"); return 2; }
    memset(given, -1, sizeof given);
    for (char *w = strtok(argv[1], " "); w; w = strtok(NULL, " ")) {
        if (strlen(w) != 5 || w[3] != '=' || w[0] == 'F' || w[1] == 'F' || w[1] == '*' || w[2] == 'F' || w[4] == '*') { fprintf(stderr, "bad entry %s\n", w); return 2; }
        given[ID(code(w[0]), code(w[1]), code(w[2]))] = (signed char)code(w[4]);
    }
    if (given[ID(0, 0, 0)] || given[ID(0, 0, F)]) { fprintf(stderr, "LLL and LL* must be given as L\n"); return 2; }
    memcpy(val, given, sizeof val);
    for (int n = N0; n <= N1; n++) {
        for (int t = 0; t <= 2 * n - 2; t++) c[n][t][0] = c[n][t][n + 1] = F;
        c[n][0][1] = 1;
    }
    release(0, k);
    return 0;
}
