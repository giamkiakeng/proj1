# Five states: structured searches, second part

This file holds Sections 13 to 15. Sections 1 to 12, with the table of programs, are in [README.md](README.md). There are
two files because GitHub shows only a limited number of formulas on one page.

Conventions. States `L` (quiescent), `G` (general), auxiliary `A`, `B`, firing `F`; `*` is the border. A *line* is the
diagram $C_n$ of the line of length $n$, and $C_n(t,i)$ is the state of its cell $i$ at time $t$. A rule *synchronizes* $n$
if $C_n$ is all `F` at time $2n-2$ and has no `F` before. An *entry* of a rule is a neighbourhood (left neighbour, cell,
right neighbour) with its value: `ALB` = `G` means that a cell in the state `L` between `A` and `B` changes to `G`.

## 13. The line 15 under $\delta_{14}$ and the lines of shorter lengths

$\delta_{14}$ (Table 4 of the paper) synchronizes the lines $2,\dots,14$; on the line 15 the cells 13, 14 and 15 are
`F` at time 22 instead of 28. How much of this failure do the shorter lines already decide? A reader of the preprint
observed that the line 15 uses 47 neighbourhoods up to time 22 and that 11 and 14 are the only two lengths whose lines
use all of them. This section proves that, and then asks which of the shorter lines exclude the length 15 altogether.

```
cd src
python3 traces15.py                 # every number of this section; no solver, under a second
gcc -O2 -o fsdfs fsdfs.c -lm && python3 traces15.py --fsdfs ./fsdfs     # the searches again, by a second program
python3 traces15_sat.py             # writes runs/traces15/witnesses.txt (PySAT)
```

**Traces.** For $2\le n\le14$ let $U_n$ be the set of neighbourhoods that the line $n$ of $\delta_{14}$ reads up to its
firing time, that is, of the triples $(C_n(t,i-1),C_n(t,i),C_n(t,i+1))$ with $1\le i\le n$ and $0\le t\le2n-3$. Let $V$
be the same set for the line 15 with $0\le t\le21$. For a set $K$ of lengths in $2,\dots,14$ let

$$U_K:=\lbrace \texttt{LLL},\texttt{LL*}\rbrace\cup\bigcup_{n\in K}U_n .$$

The first two neighbourhoods are included because every rule has the value `L` there.

> **Lemma 13.1.** Let $\delta'$ be a five-state rule.
> (a) $\delta'$ has the same lines as $\delta_{14}$ on all lengths in $K$ if and only if $\delta'=\delta_{14}$ on $U_K$.
> (b) If $V\subseteq U_K$, then every such $\delta'$ has the same line 15 as $\delta_{14}$ up to time 22, with `F` in
> the cells 13, 14 and 15. If $V\not\subseteq U_K$, then some such $\delta'$ has a different line 15 up to time 22.

Proof. (a) Suppose that $\delta'=\delta_{14}$ on $U_K$, and let $n\in K$. The two lines of length $n$ are equal at time
0. If they are equal at a time $t\le2n-3$, then they have the same neighbourhoods at time $t$. These lie in $U_n$, so
both rules give the same states at time $t+1$. By induction the lines are equal up to time $2n-2$. Conversely, suppose
that the lines are equal for all $n\in K$, and let $x\in U_n$ with $n\in K$. Then $x$ is the neighbourhood of a cell
$(t,i)$ with $t\le2n-3$ in both lines, so $\delta'(x)=C_n(t+1,i)=\delta_{14}(x)$. On `LLL` and `LL*` both rules have
the value `L`.

(b) If $V\subseteq U_K$, then $\delta'=\delta_{14}$ on $V$ by (a), and the induction of (a), for the line 15 and the times
$t\le21$, shows that the two lines 15 are equal up to time 22. If $V\not\subseteq U_K$, choose $x\in V\setminus U_K$ and
let $\delta'$ be the rule that differs from $\delta_{14}$ only in its value at $x$. This is a rule, since $x$ is neither
`LLL` nor `LL*`, and by (a) it has the same lines on $K$. Let $t$ be the first time at which the line 15 of
$\delta_{14}$ reads $x$, and $(t,i)$ a cell where it does. Up to time $t$ the two lines 15 are equal, because no earlier
step reads $x$. At the cell $(t+1,i)$, with $t+1\le22$, they differ, because $\delta'(x)\ne\delta_{14}(x)$. $\square$

> **Observation 13.2.** $V$ has 47 elements, and $\lbrace a,b\rbrace=\lbrace 11,14\rbrace$ is the only pair with
> $2\le a<b\le14$ and $V\subseteq U_{\lbrace a,b\rbrace}$. No single length has this property.

Proof. The sets $U_n$ and $V$ are finite and computed by simulation. The following facts about them can be checked by hand.
Of the sets $U_2,\dots,U_{14}$,

- only $U_{14}$ contains `BGG`, which is in $V$; so the pair contains 14;
- only $U_{11}$ and $U_{12}$ contain `BGL`, which is in $V$; so the other length is 11 or 12;
- neither $U_{12}$ nor $U_{14}$ contains `BG*`, which is in $V$; so the other length is not 12.

This leaves $\lbrace 11,14\rbrace$. Conversely, $V\setminus U_{11}$ has four elements, and all of them are in $U_{14}$:

| neighbourhood, value | first cell $(t,i)$ of the line 15 | first cell $(t,i)$ of the line 14 |
|---|---|---|
| `BLA`, `A` | $(18,10)$ | $(16,10)$ |
| `ABG`, `B` | $(19,11)$ | $(21,11)$ |
| `BGG`, `G` | $(19,12)$ | $(19,10)$ |
| `GGA`, `G` | $(19,13)$ | $(23,12)$ |

$\square$

By Lemma 13.1, every five-state rule with the same lines 11 and 14 as $\delta_{14}$ also has the same line 15 up to time
22 and fails there, and $\lbrace 11,14\rbrace$ is the only pair of lengths that decides the line 15 up to this time.

*Counting.* The number 47 includes `LLL`, which the complexity $c_M$ of the paper leaves out; without it there are 46,
and the pair is the same. It also includes 11 neighbourhoods with a border. They matter: for the 36 others alone,
$\lbrace 12,14\rbrace$ would be a second pair.

**Which lengths exclude the length 15?** A rule with other lines can fail on the line 15 in another way. Say that $K$
*excludes* the length 15 if no five-state rule with the same lines as $\delta_{14}$ on the lengths in $K$ synchronizes
the line 15 at time 28.

> **Observation 13.3.** (a) The length 14 alone excludes the length 15. So does every pair that contains 14.
> (b) A pair in $2,\dots,13$ excludes the length 15 if and only if it is one of
> $\lbrace 6,11\rbrace$, $\lbrace 6,13\rbrace$, $\lbrace 7,12\rbrace$, $\lbrace 8,11\rbrace$, $\lbrace 8,13\rbrace$,
> $\lbrace 9,11\rbrace$, $\lbrace 9,12\rbrace$, $\lbrace 10,11\rbrace$, $\lbrace 10,12\rbrace$, $\lbrace 10,13\rbrace$,
> $\lbrace 11,12\rbrace$, $\lbrace 11,13\rbrace$, $\lbrace 12,13\rbrace$.
> So 25 of the 78 pairs in $2,\dots,14$ exclude it and 53 do not. No single length in $2,\dots,13$ excludes it.

Status: exhaustive enumeration without a solver. By Lemma 13.1 (a) the condition on $K$ fixes the entries of the rule on
$U_K$ and leaves all others free. The program simulates the line 15 and branches over the values of a free entry when
it is first read. For $K=\lbrace 14\rbrace$ there are 5083 failed branches and no solution. `fsdfs.c` repeats all 26
searches with the same result, and for five larger sets $K$ that do not exclude the length 15 both programs find the same numbers of rules
(5, 38, 4, 4 and 1). For the 53 pairs, eight rules in `runs/traces15/witnesses.txt` suffice: each synchronizes the line
15 and has the same lines as $\delta_{14}$ on four to eight lengths. They were found with a solver and are simulated by
`traces15.py`. Every single length in $2,\dots,13$ belongs to one of the 53 pairs.

The pairs do not decide larger sets: $K=\lbrace 2,\dots,10\rbrace$ excludes the length 15, although no pair in it does
(the same search).

**Two related checks.** (i) The rule for $2,\dots,21$ of Section 10: the line 22 reads only one entry that the file leaves
open, `AGG`, and it fails for each of the five values. This confirms without a solver that no choice of the open entries
synchronizes the line 22. (ii) `traces15.py --relay FILE` asks the question of Observation 13.2 for a four-state table that
synchronizes $2,\dots,14$, but not in minimal time (`https://relaymath.com/firing-squad.json`, not copied here). Its line
15 fires at time 33 in the cells $7,\dots,15$ only. Up to then it reads 40 neighbourhoods, and each of the lengths 9, 11
and 13 alone has a line that reads all of them. The table differs from the rule for $2,\dots,21$ in at least 57 of the 75
entries that this rule lists, for both ways to name the two auxiliary states.

## 14. Changing entries of the rule for $2,\dots,21$

Let $\delta_{21}$ be the rule for $2,\dots,21$ of Section 10 (`rules/five_state_2-21.txt`). It fails on the line 22, for
every value of the entries that it leaves open. Which of its entries would have to change so that this line works as
well? A reader of the preprint tried all changes of one and of two entries, without success. This section goes on up to
eight changes, and then asks which changes are at least promising.

```
cd src
python3 repair22.py            # every number of this section but the last two rows of the first table; about a minute
python3 repair22.py --full     # these two rows and the comparison with fsdfs.c as well; about ten minutes on four cores
```

**Changes.** Every rule has the value `L` on `LLL` and `LL*`. The file lists 73 other entries. We say that a five-state rule
has $d$ changes if it differs from $\delta_{21}$ on $d$ of these 73. The 21 entries that the file does not list are free:
they may have any value, and they do not count as changes.

> **Observation 14.1.** No five-state rule with at most eight changes synchronizes the lines $2,\dots,22$. So a rule for
> these lines has at least nine changes.

| $d$ | exactly $d$ changes: starting tables | failed branches | at most $d$ changes: failed branches |
|---|---|---|---|
| 0 | 1 | 5 | 4 |
| 1 | 292 | 2,900 | 2,060 |
| 2 | 42,048 | 292,940 | 58,622 |
| 3 | 3,980,544 | 21,405,536 | 812,364 |
| 4 | 278,638,080 | 1,313,123,596 | 7,852,476 |
| 5 | | | 60,039,855 |
| 6 | | | 398,397,647 |
| 7 | | | 2,499,503,623 |
| 8 | | | 15,621,391,772 |

Status: exhaustive searches without a solver (`repair.c`). They simulate the lines $2,3,\dots,22$ in this order, and when
a cell reads an entry that has no value yet, they try its values one after the other.

- Exactly $d$ changes: one search for each choice of $d$ entries and $d$ new values, so $\binom{73}{d}4^d$ starting
  tables. This is the reader's way to count, and the rows 0, 1 and 2 are the reader's numbers.
- At most $d$ changes: a single search. A listed entry gets its old value, or another one as long as fewer than $d$ are
  changed. It misses nothing: a rule with at most $d$ changes that synchronizes the lines is reached by giving every
  entry the value that it has in this rule.
- The second search was repeated with backjumping (as in `fsdfs2.c`) for all $d\le8$. It finds no rule either.

A branch fails when an entry whose value is known gives a cell a wrong state: `F` too early, or another state than `F` at
time $2n-2$. The second search does not even try a value that is wrong in the cell itself. That is why the row 0 has 5 in
one column and 4 in the other: the line 22 of $\delta_{21}$ reads one free entry, and only the first search tries `F` there.

Section 10 has the case $d\le4$ as a solver answer, for rules that fire from generals only.

**The pattern at the left border.** Let $p(i)$ be `A`, `B`, `L` for $i\equiv2,0,1\pmod3$. By Section 11 the half-line of
$\delta_{21}$ satisfies

$$C_\infty(t,i)=p(i)\qquad\text{for } t\ge1,\ 2\le i\le \tfrac t3+2 .$$

For example, its row at time 12 begins with `LABLAB`: the cells $2,\dots,6$ are `ABLAB`. The next lemma turns such a
pattern into a length on which the rule fails.

> **Lemma 14.2.** Let $s\ge1$, $Y:=3\cdot4^{2s}+s+1$ and $n:=2Y-2$. Suppose that the half-line of a five-state rule has
> the state $p(i)$ in every cell $(t,i)$ with $s\le i\le\frac t3+2$ and $t+i=2n-2$ or $t+i=2n-3$. Then the rule does
> not synchronize the line $n$. This length is $n=98$ for $s=1$, $n=1540$ for $s=2$ and $n=24582$ for $s=3$.

Proof. The words of Lemma 4.1 of the paper are $y\mapsto C_\infty(2n-2-y,y)$ for $s\le y\le Y$ and
$y\mapsto C_\infty(2n-3-y,y)$ for $s\le y\le Y-1$. All their cells satisfy $i\le\frac t3+2$. For the first word this is

$$3(y-2)\le 2n-2-y\iff 4y\le 2n+4=4Y ,$$

which holds for $y\le Y$. For the second word it is

$$3(y-2)\le 2n-3-y\iff 4y\le 2n+3=4Y-1 ,$$

which holds for $y\le Y-1$. So both words are $y\mapsto p(y)$, and they are 3-periodic. Also $s\le Y\le n-s$, because
$n-s-Y=Y-s-2=3\cdot4^{2s}-1>0$. If the rule synchronized the line $n$, then Lemma 4.1 with $k=5$ and $\ell=3$ would give
$Y-s\le3\cdot4^{2s}$. But $Y-s=3\cdot4^{2s}+1$. $\square$

For $\delta_{21}$ and $s=2$ this is Observation 11.1. Besides `LLL`, the half-line of $\delta_{21}$ reads only the 20 entries
listed there, the germ of $\delta_{21}$ (Section 11). So a solution differs from $\delta_{21}$ on at least one entry of this
germ. But such a change does not always remove the pattern:

> **Observation 14.3.** Count rules once if they agree on all entries that the lines $2,\dots,12$ read. Then 67 rules with
> at most three changes synchronize $2,\dots,12$.
>
> (a) To 62 of them Lemma 14.2 applies with $s=2$, and to four with $s=1$. So these 66 fail on the line 1540 or on the
> line 98, for all values of the entries that the lines $2,\dots,12$ do not read.
>
> (b) The last one has the changes `ALB` to `G`, `AGB` to `L`, `GBL` to `L`, and the free entries `GBB` = `G`, `LG*` = `A`.
> Its half-line has the state `F` in the cell $(22,1)$, so it fails on every line $n\ge13$.

Twelve of the 67 rules change one or two entries of the germ. The rule in (b) is one of them, and the other eleven have the
pattern all the same.

In (b) the new value of `ALB` puts a `G` into the cell 6 at time 9, directly to the right of the pattern, which then fills
the cells $2,\dots,5$. The pattern survives this up to the anti-diagonal $t+i=22$, the last one that the line 12 shares with
the half-line. On the next one all cells from $(16,7)$ to $(21,2)$ have other states, and $(22,1)$ is `F`. The line 13 fails
even earlier: at time 16 its cell 9 is `F`, and no other cell is.

**Long ranges come with the pattern.** The lines $2,\dots,N$ show the half-line on the cells with $t+i\le2N-2$. Say that a
rule for these lines *leaves the pattern in view* if $C_\infty(t,i)\ne p(i)$ for a cell with $3\le i\le\frac t3+2$ and
$t+i\le2N-2$. (The cell 2 does not count, because a pattern from the cell 3 on is enough for Lemma 14.2.)

> **Observation 14.4.** For $d\le4$ the longest ranges $2,\dots,N$ of rules with at most $d$ changes that leave the pattern
> in view are the following (rules are counted as in Observation 14.3, with $N$ in place of 12).

| at most $d$ changes | longest range | rules | entry of the germ that they change | one of them |
|---|---|---|---|---|
| 1 | $2,\dots,5$ | 2 | `ABL` | `ABL` to `G` |
| 2 | $2,\dots,6$ | 7 | `ABL` | `ABL`, `GGA` to `G` |
| 3 | $2,\dots,8$ | 14 | `LBL` (7 rules), `LAL` (5) or `BLA` (2) | `ALG`, `GA*` to `G`, `LBL` to `L` |
| 4 | $2,\dots,9$ | 9 | `ALB` | `ALB`, `LLA` to `G`, `BGB` to `L`, `LGL` to `A` |

So every rule with at most four changes for $2,\dots,N$ with $10\le N\le21$ has the pattern in all cells
$3\le i\le\frac t3+2$ that these lines show, and if the pattern goes on, Lemma 14.2 excludes the rule. A longer range alone
is therefore no sign that a rule is closer to a solution. A better measure is the range of the rules that leave the
pattern in view. If one entry has to be chosen, `ALB` has the most in its favour: all nine rules of the last row change it,
and so does the rule in Observation 14.3 (b). This is a heuristic, not a result.

Status: Lemma 14.2 is a proof (from Lemma 4.1 of the paper). Observations 14.1, 14.3 and 14.4 are exhaustive searches and
simulations. In 14.3 (a) the hypotheses of Lemma 4.1 were also checked directly on the simulated half-lines, and
`fsdfs.c`, called once for every choice of at most three entries, finds the same 67 rules. Rules with five or more changes
that leave the pattern in view were not searched; Section 15 finds some with many changes. Such a rule could still have
another periodic pattern at the left border; Theorem 4.2 of the paper excludes every pattern of this kind for a solution.

## 15. Keeping the lines $2,\dots,8$ of a rule and leaving the pattern

Section 14 allows few changes. A reader of the preprint tried the opposite: keep the first lines of one rule, let all other
entries be free, and look for rules that leave the pattern early, however many entries they change. The reader asked two
questions. Does the line 10 exclude every such rule? Which entry should be tested first? This section answers both, and
then asks which of the kept entries have to go.

```
cd src
python3 keep8.py            # all numbers but those of 15.4 (b) and 15.5; about 20 seconds
python3 keep8.py --full     # all numbers; about five minutes on four cores
python3 keep8_sat.py        # the searches with a SAT solver (PySAT); about eight minutes
```

**The starting rule.** Let $\delta_8$ be $\delta_{21}$ with the changes `AAL` = `G`, `ALA` = `G`, `GA*` = `G`, `GLA` = `L`,
`LGG` = `L` and with the free entries `GLG` = `A`, `LG*` = `B`. This is the reader's choice. The rule synchronizes the lines
$2,\dots,8$, and these lines read 53 entries:

    *LA=G *GL=G *GG=F *GA=L
    LLL=L LLA=L LL*=L LGG=L LGA=L LG*=B LAL=A LAG=A LAA=G LAB=A LBL=A LBA=B LBB=G
    GLL=A GLG=A GLA=L GL*=G GGG=F GGA=L GG*=F GAL=A GAB=A GA*=G
    ALL=B ALG=A ALA=G AL*=A AG*=A AAL=G AAA=G AAB=G AA*=G ABL=B ABG=A ABA=B ABB=A AB*=G
    BLL=A BLG=G BLA=L BLB=L BL*=B BGL=A BG*=B BAL=A BAA=B BAB=L BBG=A BB*=A

Let $U$ be the set of these entries. As in Lemma 13.1 (a), a five-state rule has the same lines $2,\dots,8$ as $\delta_8$ if
and only if it has these values on $U$. The other 43 entries are free in this section, also those that $\delta_{21}$ lists.

A rule *leaves the pattern in view of the line 9* if $C_9(t,i)\ne p(i)$ for a cell with $3\le i\le\frac t3+2$ and $t+i\le16$
(Section 14). These are the cells

$$(3,3),\dots,(13,3),\qquad (6,4),\dots,(12,4),\qquad (9,5),(10,5),(11,5).$$

**What the line 9 decides.**

> **Lemma 15.1.** Let a five-state rule have the same lines $2,\dots,8$ as $\delta_8$, and let it synchronize the line 9.
>
> (a) Its value on `ALB` is `G` or `B`.
>
> (b) It leaves the pattern in view of the line 9 if and only if the cell $(10,6)$ is `A`. This happens if `ALB` has the
> value `B`, or if `ALB` has the value `G` and `AGB` the value `A`, and in no other case.
>
> (c) If it leaves the pattern, it does so in three cells: $(11,5)$ and $(12,4)$ are `G`, and $(13,3)$ is `A`.

Proof. The values on $U$ give these rows of the line 9. A question mark is a cell that they do not determine.

    time 0  GLLLLLLLL      time 5  GABLBALLL      time 10  LABL???AB
    time 1  GALLLLLLL      time 6  LABLBABLL      time 11  GAB?????G
    time 2  LABLLLLLL      time 7  GABLBLBAL      time 12  LA???????
    time 3  GABALLLLL      time 8  LABLALBAA      time 13  G????????
    time 4  LABABLLLL      time 9  GABLA?BBG

(a) The cell $(9,6)$ reads `ALB`. The line 9 fires at time 16, but three of the five values give an `F` before that:

| value of `ALB` | rows from time 9 on | first `F` |
|---|---|---|
| `F` | | $(9,6)$ |
| `A` | `GABLAABBG` `LABLGGAAB` `GABGLL?GG` `LAAAA???F` | $(12,9)$ |
| `L` | `GABLALBBG` `LABLALGAB` `GABLAALAG` `LABLGGGAA` `GABGLFL?G` | $(13,6)$ |

(b) and (c) So $(9,6)$ is `G` or `B`. Then $(10,5)$ reads `LAG` or `LAB` and is `A`, $(11,4)$ reads `BLA` and is `L`, and
$(12,3)$ reads `ABL` and is `B`. Together with the rows above, all cells in view with $t+i\le15$ have the pattern.

Three cells in view are left, those with $t+i=16$. Let $x:=C_9(10,6)$. Then

$$C_9(11,5)=\delta(\texttt{L},\texttt{A},x),\qquad C_9(12,4)=\delta(\texttt{B},\texttt{L},C_9(11,5)),\qquad C_9(13,3)=\delta(\texttt{A},\texttt{B},C_9(12,4)).$$

The state $x$ is not `F`, because $10<16$. The other four states give:

| $x$ | $(11,5)$ | $(12,4)$ | $(13,3)$ |
|---|---|---|---|
| `A` | `LAA` = `G` | `BLG` = `G` | `ABG` = `A` |
| `L`, `G`, `B` | `LAL` = `LAG` = `LAB` = `A` | `BLA` = `L` | `ABL` = `B` |
| pattern $p(i)$ | `A` | `L` | `B` |

So the rule leaves the pattern exactly if $x$ is `A`. It remains to see when this happens. If `ALB` has the value `B`, then
$(10,6)$ reads `ABB`, which has the value `A` in $U$. If `ALB` has the value `G`, then $(10,6)$ reads `AGB`. $\square$

**The first new cell of the line 10.**

> **Lemma 15.2.** Let the rule of Lemma 15.1 leave the pattern in view of the line 9, and let it synchronize the line 10 as
> well. Then the cell $(10,7)$ of the line 10 is `L` or `G`. It reads `BBL` if `ALB` has the value `B`, and `GBL` if `ALB`
> has the value `G`.

Proof. At time 9 the line 10 is `GABLABBLBB` or `GABLAGBLBB`, where the cell 6 is the value of `ALB`. So $(10,7)$ reads `BBL`
or `GBL`. Let $y$ be its state. By Lemma 15.1 the cell $(10,6)$ is `A`, and the values on $U$ give `LABLAA?LGA` at time 10,
where the question mark is $y$. The line 10 fires at time 18, but three of the five states give an `F` before that. The rows
after time 10 need only $y$ and the values on $U$:

| $y$ | rows from time 10 on | first `F` |
|---|---|---|
| `F` | | $(10,7)$ |
| `A` | `LABLAAALGA` `GABLGGGALG` `LABGLFLAAB` | $(12,6)$ |
| `B` | `LABLAABLGA` `GABLGGBGLG` `LABGL??AAB` `GAAA????GG` `L?G??????F` | $(14,10)$ |

$\square$

**How many rules are left.**

> **Observation 15.3.** Take the five-state rules with the same lines $2,\dots,8$ as $\delta_8$, and count them once if they
> agree on all entries that their lines read. Their numbers are

| | lines $2,\dots,9$ | lines $2,\dots,10$ | lines $2,\dots,11$ |
|---|---|---|---|
| rules that leave the pattern in view of the line 9 | 34,067 | 838 | 0 |
| rules that have the pattern there | 3,274 | 59,381 | 51,820 |

So the line 10 does not exclude every rule that leaves the pattern, but the line 11 does. The 838 rules are extensions of
110 of the 34,067.

The reader counts the *further* changes: the listed entries, besides the five of $\delta_8$, that differ from $\delta_{21}$.
With at most six of them, 389 rules synchronize $2,\dots,9$. Nine of these leave the pattern, and none of the nine extends to
the line 10. With exactly seven, 95 rules leave the pattern, and one of them extends.

**Which entry first?** By Lemma 15.2 the entry of the cell $(10,7)$: `BBL` or `GBL`. Its effect can be measured. For each of
the 34,067 rules, compute the line 10 as far as the entries with a known value determine it. This already gives a wrong
state (an `F` too early, or no `F` at time 18) for 13,030 rules. Now test one more entry, that is, try its five values one
after the other. If it is the entry of $(10,7)$, then all five values give a wrong state for 30,646 rules, and only 3,421
are left. No other entry excludes more than 13,109. Of the 95 rules with exactly seven further changes the test leaves 7.

**Which of the kept entries have to go?** By Observation 15.3 a rule for $2,\dots,11$ that leaves the pattern in view of the
line 9 differs from $\delta_8$ on $U$. We *release* one or more entries of $U$: they get new values, the others keep theirs,
and the entries outside $U$ stay free. `LLL` and `LL*` have the value `L` in every rule, so 51 entries can be released.

> **Observation 15.4.** Consider the rules that leave the pattern in view of the line 9.
>
> (a) There are 204 ways to release one entry. Only two of them allow rules for $2,\dots,11$: `LBL` = `L` (2 rules) and
> `*LA` = `A` (70 rules). None allows a rule for $2,\dots,12$.
>
> (b) There are 20,400 ways to release two entries. Only the eight in the next table allow rules for $2,\dots,12$. None
> allows a rule for $2,\dots,13$.

| released entries | rules for $2,\dots,9$ | $2,\dots,10$ | $2,\dots,11$ | $2,\dots,12$ |
|---|---|---|---|---|
| `LAL` = `L`, `LLA` = `A` | 21,100 | 58,737 | 2,677 | 2,005 |
| `*GA` = `G`, `LAB` = `B` | 4,375 | 13,512 | 8,300 | 35 |
| `LAL` = `G`, `LBL` = `L` | 17,341 | 47,356 | 1,569 | 13 |
| `LBL` = `L`, `LLA` = `B` | 7,764 | 4,340 | 3,011 | 9 |
| `GA*` = `B`, `LBL` = `L` | 28,168 | 14,434 | 418 | 8 |
| `LAL` = `L`, `LBL` = `L` | 9,943 | 9,595 | 124 | 6 |
| `ALG` = `B`, `LAL` = `L` | 111,293 | 46,501 | 598 | 2 |
| `ALG` = `L`, `LAL` = `G` | 236,203 | 31,347 | 338 | 1 |

One of the two rules with `LBL` = `L` is $\delta_{21}$ with these 28 values (20 changes and 8 free entries):

    LLB=B LGG=L LGL=B LG*=B LBL=L LBG=L GLG=A GLA=L GLB=L GGL=A GGB=G GAA=B GA*=G GBL=G
    GBA=G GBB=B GB*=G ALA=G ALB=B AGG=G AGA=G AAL=G AAG=G BGG=G BGA=B BGB=A BA*=G BBB=B

In six of the eight pairs both entries belong to the seven that the line 8 is the first to read: `ALG`, `BLA`, `GGA`, `LAL`,
`LBL`, `LGG`, `LLA`. The lines $2,\dots,7$ read the other 46 entries of $U$. Releasing any of the seven therefore keeps these
lines. The last search allows all of these releases at once:

> **Observation 15.5.** Consider the five-state rules that have the same lines $2,\dots,7$ as $\delta_8$ and leave the pattern
> in view of the line 9, counted as in Observation 15.3. Of these rules 18,443 synchronize $2,\dots,12$, three synchronize
> $2,\dots,13$, and none synchronizes $2,\dots,14$.

Shorter ranges have 56,242,389 rules ($2,\dots,9$), 49,316,760 ($2,\dots,10$) and 2,735,330 ($2,\dots,11$). The first of the
three rules for $2,\dots,13$ is $\delta_{21}$ with these 35 values:

    LLG=A LLA=B LLB=B LGL=A LGB=L LG*=B LAL=B LBL=L LBG=G GLG=A GLA=L GLB=G
    GGL=A GGA=A GGB=G GAG=G GAA=A GA*=G GBL=A GBG=A GBA=L GBB=L GB*=L ALA=G
    ALB=B AGG=A AGA=L AGB=B AAL=G AAG=G BGG=G BGA=B BGB=A BAG=G BBB=B

The second is the first with `GB*` = `G`. The third is $\delta_{21}$ with these 35 values:

    LLG=A LLA=B LLB=B LGL=L LGG=G LGB=B LG*=B LAL=B LA*=B LBG=A LB*=L GLG=A
    GLA=L GGL=A GGA=G GGB=L GAG=L GAA=A GA*=G GBG=A GBA=L GBB=L GB*=B ALG=B
    ALA=G ALB=G AGG=G AGA=A AAL=G AAG=B BGB=L BA*=G BBL=L BBA=A BBB=A

They have 27, 27 and 26 changes. Their pattern ends in the cell $(9,4)$, $(9,4)$ and $(9,5)$. With at most four changes the
rules that leave the pattern in view reach only $2,\dots,9$ (Observation 14.4).

A solution synchronizes $2,\dots,14$. So a five-state solution with the same lines $2,\dots,7$ as $\delta_8$ would still have
the pattern in all cells in view of the line 9. By Lemma 14.2 it would have to leave it later.

Status: Lemmas 15.1 and 15.2 are proofs by hand. The Observations are exhaustive searches without a solver (`extend.c`). They
compute the lines one after the other, each of them along the anti-diagonals. When a cell reads an entry that has no value
yet, they try all its values. Other programs confirm them:

- The reader found the numbers of Observation 15.3 and of the further changes with other programs. `fsdfs2.c` finds the same
  totals: 37,341 rules for $2,\dots,9$, 60,219 for $2,\dots,10$ and 51,820 for $2,\dots,11$.
- `keep8_sat.py` uses a SAT solver and the formula of `mcopy.py`. In 15.3 it finds the 838 rules and none for
  $2,\dots,11$. In 15.4 it gives the same answer for every choice, and the same last column of the table. In 15.5 it also
  finds 18,443 rules for $2,\dots,12$, and the same three rules for $2,\dots,13$.

The explicit rules were simulated. The effect of the first test is a computation of `keep8.py` alone. Rules with other lines
$2,\dots,7$ and rules that leave the pattern later were not searched.
