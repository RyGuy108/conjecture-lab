# Lower bounds for cyclic Ramsey numbers of nested matchings versus complete graphs

**Status.** Written on 2026-12-24 and read against the definitions, line by line, by a second session on the
same model (`claude-opus-5-6`). Reviewed by account D on another model (`claude-fable-5-2`, 2026-12-24; Review in RESULT.md), no error
found. No person has reviewed it. Section 5 says what a program tests from the definitions. What each part rests on:

| Part | Rests on |
| --- | --- |
| Theorem 1, Lemmas 2 to 4, Corollaries 5 and 6 | the written proofs below, by hand |
| Corollary 7 | the same, plus the words of `result.json` for l = 7 to 13 (checked by `verify.py`) |
| Corollary 8 | the same, plus Theorem 4.1 of arXiv:2611.08375, which is cited |
| Theorem 9 | a written reduction, plus a finite check done by `verify_lowgroup.py` |
| Section 4, the period 3r + 2 pattern for even r | computation for 4 <= r <= 16 only; no proof for other r |

**What was known.** That $R_{cyc}(NM_{2k},K_l)=kl$ (Conjecture 4.36 of arXiv:2604.16188) fails for every fixed
$l\ge3$ and arbitrarily large $k$ is Theorem 4.1 of Kucheriya, Petr and Yan, arXiv:2611.08375. They name no
explicit $k$. Colourings by circular words and their blow-ups are also in Csóka, Blázsik, Király and Lenger,
arXiv:2005.12603 (Remark 4, two letters), and circular words over more letters are in Müllner and Ryzhikov,
arXiv:1901.07502 (Theorem 13).

## 0. Conventions

The vertices of $K_n$ are the points $0,1,\dots,n-1$ of a circle; we identify them with $\mathbb Z/n\mathbb Z$ and use integers as representatives.
A *nested system* of size $m$ is a sequence of integers
$$x_1<x_2<\dots<x_m<y_m<\dots<y_2<y_1<x_1+n ,\tag{1}$$
and its *chords* are the pairs $x_iy_i$ (mod $n$). A cyclic copy of $NM_{2k}$ is exactly the set of chords of a nested system of size $k$.
For a red/blue colouring $\chi$ of $E(K_n)$ let $M(\chi)$ be the largest size of a nested system all of whose chords are red. Write
$$R_l(k)=R_{cyc}(NM_{2k},K_l).$$
So $R_l(k)>n$ if and only if some colouring $\chi$ of $E(K_n)$ has $M(\chi)\le k-1$ and no blue $K_l$. Clearly $R_l(k)\le R_l(k+1)$.

A word $w:\mathbb Z/n\mathbb Z\to\{0,\dots,r-1\}$ gives the colouring $\chi_w$: $ij$ is red iff $w(i)=w(j)$. The blue graph is $r$-partite, so it has no
$K_{r+1}$. We write $M(w)=M(\chi_w)$.

## 1. The explicit family

**Theorem 1.** Let $r\ge 4$ and $n=r(r+11)$. There is a word $w$ of length $n$ over $r$ letters with $M(w)\le r+8$. Consequently, for every $l\ge5$,
$$R_{cyc}(NM_{2(l+8)},K_l)\ \ge\ (l-1)(l+10)+1\ =\ l^2+9l-9 .$$
This exceeds $kl=l^2+8l$ (where $k=l+8$) exactly when $l\ge10$. In particular $R_{cyc}(NM_{36},K_{10})\ge181>180$.

**Construction.** Define $c:\mathbb Z/(r+1)\mathbb Z\to\mathbb N$ by $c(0)=7$, $c(1)=2$, $c(-1)=4$ and $c(a)=1$ for all other $a$ (as $r+1\ge5$, the classes $0,1,-1$ are
different). Then $\sum_a c(a)=13+(r-2)=r+11$. Cut $\mathbb Z$ into consecutive intervals (*runs*) $I_s$, $s\in\mathbb Z$, with $|I_s|=c(s \bmod (r+1))$, and give every
point of $I_s$ the letter $s \bmod r$. Put $N=r(r+1)$. Letters and lengths of runs are $N$-periodic in $s$, and $N$ consecutive runs have
$r(r+11)=n$ points, so this defines a word $w$ of length $n$; $I_{s+N}=I_s+n$. The *type* of $I_s$ is $s \bmod (r+1)$.

**Set-up.** Let (1) be a nested system with $m$ red chords, $x_i\in I_{X_i}$, $y_i\in I_{Y_i}$. By (1)
$$X_1\le X_2\le\dots\le X_m\le Y_m\le\dots\le Y_1\le X_1+N .\tag{2}$$
As $w(x_i)=w(y_i)$, $Y_i-X_i$ is a multiple of $r$, say $Y_i-X_i=rq_i$, and by (2) $r+1\ge q_1\ge q_2\ge\dots\ge q_m\ge0$. If $q_i=q_j$ with $i<j$, then
$X_i\le X_j$, $Y_i\ge Y_j$ and $Y_i-X_i=Y_j-X_j$ give $X_i=X_j$, $Y_i=Y_j$. Hence all chords with $q_i=q$ join the same two runs, whose indices we call $X^q$ and $Y^q=X^q+rq$.
Let $g_q$ be the number of these chords, so $m=\sum_{q=0}^{r+1}g_q$. By (2), for $q<q'$ with $g_q,g_{q'}>0$,
$$X^{q'}\le X^{q}\le Y^{q}\le Y^{q'} .\tag{3}$$
All $2m$ end points are different points of the circle, since by (1) they lie in $[x_1,x_1+n)$. So a run contains at most as many end points as its length. We call this *counting in a run*.

**Bounds for single $q$.** Since $r\equiv-1 \pmod{r+1}$, the type of $Y^q$ is the type of $X^q$ minus $q$.

* $q=0$ and $q=r+1$: both ends of each chord lie in one run (for $q=r+1$, $Y^q=X^q+N$ is the same run of the circle), so $2g_q\le7$ and $g_q\le3$; more precisely $2g_q\le c(a)$ if $a$ is the type of this run.
* $1\le q\le r$: the two runs have different types $a$ and $a-q$, so $g_q\le\min(c(a),c(a-q))$.
  * $q\in\{1,r\}$: types differ by $1$. The minimum is $4$ for the types $\{0,-1\}$, $2$ for $\{0,1\}$ and $1$ otherwise.
  * $q\in\{2,r-1\}$: types differ by $2$. The minimum is $2$ for $\{1,-1\}$ and $1$ otherwise. (A pair of types with minimum $\ge2$ is contained in $\{0,1,-1\}$, and
    $0$ differs from $\pm1$ by $\pm1\ne\pm2$ because $r+1\ge5$.)
  * $3\le q\le r-2$: $q\not\equiv0,\pm1,\pm2$, so the two types are not both in $\{0,1,-1\}$ and $g_q\le1$.

**Lemma 2.** In every nested system of red chords $g_0+g_1+g_2\le6$.

*Proof.* If $g_1=0$ the sum is at most $3+2$. Let $g_1\ge1$ and let $a$ be the type of $X^1$. The run $Y^1=X^1+r$ has type $a-1$. The runs $X^1,X^1+1,\dots,X^1+r=Y^1$ have pairwise
different types. If $g_0>0$, let $z=X^0=Y^0$; by (3) $X^1\le z\le Y^1$.

*Case A: $g_1\ge3$.* Then $a=0$, i.e. $X^1$ has type $0$ and $Y^1$ has type $-1$, and $g_1\le4$; the run $X^1+j$ has type $j$ for $0\le j\le r$. We first show $g_0+g_1\le5$. This is clear if $g_0=0$. Otherwise let
$z=X^1+j$.
 - $j=0$: run $z$ contains the $g_1$ left ends of the chords with $q=1$ and both ends of the $g_0$ chords with $q=0$, so $2g_0+g_1\le7$ and $g_0+g_1\le\lfloor(7+g_1)/2\rfloor\le5$.
 - $j=r$: in the same way $2g_0+g_1\le4$, so $g_0+g_1\le4$.
 - $j=1$: $2g_0\le2$, so $g_0+g_1\le5$.
 - $2\le j\le r-1$: the run has one point, so $g_0=0$, a contradiction.

It remains to show $g_2\le1$. Suppose $g_2=2$. Then $X^2$ and $Y^2=X^2+2r$ have types $1$ and $-1$ in some order, and the type of $Y^2$ is the type of $X^2$ minus $2$. If $X^2$ had type $-1$, $Y^2$ would have type
$-3$, and $-3\equiv1 \pmod{r+1}$ is impossible for $r\ge4$. So $X^2$ has type $1$. By (3), $X^2\le X^1$ and $X^2+2r\ge X^1+r$, so $X^2=X^1-b$ with $0\le b\le r$. Types give $-b\equiv1 \pmod{r+1}$, so $b=r$ and
$Y^2=X^1+r=Y^1$. This run has $4$ points and contains the $g_1+g_2\ge5$ right ends of these chords, a contradiction. Hence $g_0+g_1+g_2\le5+1$.

*Case B: $g_1\le2$.* If the sum were at least $7$, then $g_0=3$, $g_1=2$, $g_2=2$. From $g_0=3$ the run $z$ has at least $6$ points, so it has type $0$. From $g_1=2$ the types of $X^1,Y^1$ are $\{0,-1\}$ or $\{1,0\}$, so one of the runs $X^1,Y^1$
has type $0$. As $X^1,\dots,Y^1$ have different types and $z$ is among them, $z$ is this run. It contains $2g_0+g_1=8>7$ end points, a contradiction. $\square$

**Lemma 3.** In every nested system of red chords $g_{r+1}+g_r+g_{r-1}\le6$.

*Proof.* Look at the same chords from the other side: put $x'_j=y_{m+1-j}$ and $y'_j=x_{m+1-j}+n$. Then $x'_1<\dots<x'_m=y_1<x_1+n=y'_m<\dots<y'_1=x_m+n<y_m+n=x'_1+n$, so this is again a nested system of red chords of the *same* word (no
reflection takes place, so the types are unchanged). A chord joining the runs $X,Y=X+rq$ now joins $Y$ and $X+N$, so its new value is $q'=(N-rq)/r=r+1-q$. Lemma 2 for the new system is the claim. $\square$

*Proof of Theorem 1.* For $r\ge4$ the sets $\{0,1,2\}$, $\{r-1,r,r+1\}$ and $\{3,\dots,r-2\}$ are disjoint and cover $\{0,\dots,r+1\}$. The last one has $r-4$ elements $q$, each with $g_q\le1$. So $m\le6+6+(r-4)=r+8$.
For the consequence take $r=l-1$ and $k=r+9=l+8$: $M(w)\le k-1$, there is no blue $K_l$, and $n=(l-1)(l+10)$. Finally $l^2+9l-9>l^2+8l$ iff $l>9$. $\square$

(Computed, not needed: $M(w)=r+8$ exactly for $4\le r\le12$; `test_problem.py`. Theorem 9 below gives two further families, which are better for small $l$.)

## 2. Blow-ups

(The idea of blowing up a circular word is Remark 4 of arXiv:2005.12603; Lemma 4 is the form used here.)

Let $\chi$ be a colouring of $E(K_n)$ and $t\ge1$. The blow-up $\chi^{t}$ is the colouring of $E(K_{tn})$ obtained by replacing each point $b$ by a *bead* of $t$ consecutive points $tb,\dots,tb+t-1$; pairs inside a bead are red,
and pairs in different beads $b,b'$ get the colour $\chi(bb')$. For words this repeats each letter $t$ times. If $\chi$ has no blue $K_l$ then neither has $\chi^t$, because the vertices of a blue clique lie in different beads.

**Lemma 4.** $M(\chi^t)\le t\,M(\chi)+2\lfloor t/2\rfloor$.

*Proof.* Take a nested system (1) of $m$ red chords in $\chi^t$ (with $tn$ in place of $n$) and let $X_i=\lfloor x_i/t\rfloor$, $Y_i=\lfloor y_i/t\rfloor$. Then
$$X_1\le\dots\le X_m\le Y_m\le\dots\le Y_1\le X_1+n .\tag{4}$$
Call chord $i$ *inner* if $Y_i=X_i$, *outer* if $Y_i=X_i+n$, and *proper* otherwise; proper means $X_i<Y_i<X_i+n$.

*Inner and outer chords.* If $i$ is inner, (4) gives $X_i=X_m=Y_m=Y_i$. So all inner chords have both ends in one bead and there are at most $\lfloor t/2\rfloor$ of them. If $i$ is outer, then $X_i+n=Y_i\le Y_1\le X_1+n\le X_i+n$, so $X_i=X_1$ and all
outer chords have both ends in the bead $X_1$ mod $n$. Again there are at most $\lfloor t/2\rfloor$ of them.

*No bead contains a left end of a proper chord and a right end of a proper chord.* Let $i,j$ be proper with $X_i\equiv Y_j \pmod n$. By (4) $0\le Y_j-X_i\le n$, so $Y_j-X_i\in\{0,n\}$. Suppose $Y_j=X_i$. If $i\ge j$ then $Y_i\le Y_j=X_i\le Y_i$ and $i$ is inner;
if $i<j$ then $X_j\ge X_i=Y_j\ge X_j$ and $j$ is inner. Suppose $Y_j=X_i+n$. By (4) $Y_j\le Y_1\le X_1+n\le X_i+n$, so $X_i=X_1$ and $Y_j=Y_1=X_1+n$. If $i\le j$ then $Y_i\ge Y_j=X_i+n$ and $i$ is outer; if $i>j$ then $X_j\le X_i=X_1$, so $X_j=X_1$,
$Y_j=X_j+n$ and $j$ is outer. All four are contradictions.

*Proper chords.* Let $G$ be the multigraph whose vertices are the beads and whose edges are the proper chords, each joining the beads of its ends. By the last step $G$ is bipartite (beads with left ends against beads with right ends), and every bead has degree at most $t$. By König's edge-colouring theorem
$E(G)$ is a union of $t$ matchings. Let $i_1<\dots<i_s$ be the chords of one of them. Their beads are pairwise different, so with (4) $X_{i_1}<\dots<X_{i_s}<Y_{i_s}<\dots<Y_{i_1}<X_{i_1}+n$ (the middle and the last inequality are strict because these chords are proper). The pairs $X_{i_a}Y_{i_a}$ are red
in $\chi$. So this is a red nested system for $\chi$ and $s\le M(\chi)$. Hence there are at most $tM(\chi)$ proper chords. $\square$

**Corollary 5.** For all $l\ge2$ and $k,t\ge1$:
$R_l(tk)-1\ge t\,(R_l(k)-1)$ if $t$ is odd, and $R_l(tk+1)-1\ge t\,(R_l(k)-1)$ for every $t$.

*Proof.* Let $n=R_l(k)-1$ and take $\chi$ on $n$ points with $M(\chi)\le k-1$ and no blue $K_l$ (if $n=0$ there is nothing to prove). Then $M(\chi^t)\le t(k-1)+2\lfloor t/2\rfloor$, which is $tk-1$ for odd $t$ and $tk$ for even $t$. For odd $t$ use monotonicity in $k$ for the second claim. $\square$

**Corollary 6.** Suppose $R_l(k_0)>n_0$ with $\delta=n_0-lk_0\ge1$. Then $R_l(k)>kl$ for **every** $k\ge Tk_0+1$, where $T=\lceil lk_0/\delta\rceil$.

*Proof.* Let $k\ge Tk_0+1$ and choose the integer $t\ge T$ with $tk_0+1\le k\le(t+1)k_0$. By Corollary 5 and monotonicity $R_l(k)\ge tn_0+1=tlk_0+t\delta+1\ge tlk_0+lk_0+1=(t+1)k_0l+1>kl$. $\square$

**Corollary 7.** (i) For $l\ge5$ and odd $t$: $R_{cyc}(NM_{2t(l+8)},K_l)\ge t(l-1)(l+10)+1$, which is $kl+t(l-10)+1$ for $k=t(l+8)$. For $l=10$ this gives $R_{cyc}(NM_{36t},K_{10})>180t$ for all odd $t$.
(ii) For every $l\ge7$, $R_{cyc}(NM_{2k},K_l)>kl$ for **all** $k\ge k_0(l)$, where one may take

| $l$ | 7 | 8 | 9 | 10 | 11 | 12 | 13 | $\ge14$ |
|---|---|---|---|---|---|---|---|---|
| $k_0(l)$ | 6299 | 50143 | 2206 | 3631 | 1761 | 2369 | 1756 | $(l+8)\lceil l(l+8)/(l-10)\rceil+1$ |
| from $(k_0,n_0)$ | (67, 474) | (137, 1099) | (35, 320) | (33, 333) | (40, 450) | (37, 451) | (45, 600) | $(l+8,(l-1)(l+10))$ |

*Proof.* (i) is Corollary 5 with Theorem 1. (ii) is Corollary 6 with Theorem 1, Theorem 9 and the explicit words of Section 4 (`result.json`); e.g. for $l=9$: $\delta=320-315=5$, $T=315/5=63$, $Tk_0+1=2206$. (Without any computer word, Theorem 1 alone gives the formula of the last column for every $l\ge11$, and Theorem 9 gives $k_0(9)=6076$, $k_0(10)=3631$.) $\square$

**Corollary 8 (a consequence of a published theorem, not independent of it).** For every $l\ge2$ the limit $\lambda_l=\lim_{k\to\infty}R_l(k)/k$ exists and equals $\sup_k (R_l(k)-1)/k$; moreover $\lambda_l\le2(l-1)$. By Kucheriya, Petr and Yan (arXiv:2611.08375, Theorem 4.1)
$\lambda_l\ge l-1+\sqrt{l-1}$ for $l\ge3$. Hence for every $l\ge3$ the equality $R_{cyc}(NM_{2k},K_l)=kl$ fails for all sufficiently large $k$ (their theorem states it for arbitrarily large $k$).

*Proof.* Put $a_k=R_l(k)-1$. For the upper bound let $l\ge3$ ($l=2$ is trivial, $R_2(k)=2k$) and $N=(2k-1)(l-1)+1$. A colouring of $K_N$ without red $NM_{2k}$ has at most $(k-1)N$ red edges (the classes $\{ij:i+j\equiv s \bmod N\}$ are nested matchings, $N$ of them cover all pairs). So the red graph has average degree at most $2k-2$, and
by Turán an independent set of size at least $N/(2k-1)>l-1$, a blue $K_l$. Thus $a_k\le(2k-1)(l-1)$. Now fix $k$. For $K>k$ let $t=\lfloor(K-1)/k\rfloor$; then $K\ge tk+1$ and $a_K\ge ta_k\ge\left(\frac{K-1}{k}-1\right)a_k$, so $\liminf a_K/K\ge a_k/k$. Taking the supremum over $k$ gives
$\liminf a_K/K\ge\sup_k a_k/k\ge\limsup a_K/K$. The rest is immediate, as $l-1+\sqrt{l-1}>l$ for $l\ge3$. $\square$


## 3. Two more families (with a finite machine check)

For $j\in\{1,2,3\}$ and $r\ge4$ let $p=jr+1$, $N=rp$. As in Section 1 take runs $I_s$ ($s\in\mathbb Z$) with letter $s\bmod r$ and length $c_j(s\bmod p)$, where $c_j=1$ except

* $j=1$: $c(0)=7,\ c(1)=2,\ c(r)=4$ (the word of Theorem 1);
* $j=2$: $c(0)=3,\ c(1)=6,\ c(2)=8,\ c(r+2)=5$;
* $j=3$: $c(0)=8,\ c(1)=15,\ c(2)=3,\ c(r+1)=c(2r+1)=c(2r+2)=2$.

**Theorem 9.** These words have length $n$ and largest red nested system $M(w)\le k-1$ with

| $j$ | $n$ | $k$ | with $l=r+1\ge5$ | $n+1>kl$ iff |
|---|---|---|---|---|
| 1 | $r(r+11)$ | $r+9$ | $R_l(l+8)\ge(l-1)(l+10)+1=kl+(l-9)$ | $l\ge10$ |
| 2 | $r(2r+19)$ | $2r+15$ | $R_l(2l+13)\ge(l-1)(2l+17)+1=kl+2(l-8)$ | $l\ge9$ |
| 3 | $r(3r+27)$ | $3r+21$ | $R_l(3l+18)\ge3(l-1)(l+8)+1=kl+(3l-23)$ | $l\ge8$ |

In particular $R_{cyc}(NM_{62},K_9)\ge281>279$ and $R_{cyc}(NM_{84},K_8)\ge337>336$.

*Proof.* The set-up of Section 1 is unchanged except that types are taken mod $p$, $N=rp$ and $0\le q\le p$. Call a run *heavy* if its length is at least $2$. Since $-jr\equiv1\pmod p$, the map $\varphi(t)=-jt$ on $\mathbb Z/p$ satisfies
$\varphi(rq)=q$, so $\varphi(\mathrm{type}\,Y^q)=\varphi(\mathrm{type}\,X^q)+q$; and $\varphi(ar+b)=a-jb$. The $\varphi$-values of the heavy types are $\{0,-1,1\}$ for $j=1$, $\{0,-2,-4,-3\}$ for $j=2$ and $\{0,-3,-6,-2,-1,-4\}$ for $j=3$. They lie in an interval of length
$D=2,4,6$ respectively. For $D<q<p-D$ the two runs are therefore different and not both heavy, so $g_q\le1$; there are $p-1-2D$ such $q$ (note $p>2D$ for $r\ge4$).

*Claim.* $g_0+\dots+g_D\le L$ with $L=6,11,16$ for $j=1,2,3$. Given the claim, the argument of Lemma 3 ($q'=p-q$) gives the same bound for $q\ge p-D$, so $M(w)\le2L+p-1-2D$, which is $r+8$, $2r+14$, $3r+20$. The lengths are $n=r\sum c_j=r(p+10),\ r(p+18),\ r(p+26)$.

*Proof of the claim.* For $j=1$ this is Lemma 2. In general it is a finite check (`verify_lowgroup.py`, run in CI on `families.json`), as follows. Call a level $q\le D$ *placed* if $g_q\ge2$; then both runs $X^q$, $X^q+rq$ are heavy (for $q=0$ the one run $X^0$). A level that is not placed contributes at most $1$. For placed levels $q<q'$, (3) says
$X^{q'}\le X^q$ and $X^q+rq\le X^{q'}+rq'$. If two consecutive placed levels have the same left run, then by (3) all chords of the levels between them have their left end in this run, and similarly for right runs. The program enumerates all choices of placed levels, heavy runs and numbers $g_q$ that satisfy these order conditions and the counting condition in each heavy run
(the first placed run may be taken in the period $0\le s<p$, because everything is $p$-periodic up to a change of letters), and maximises $\sum g_q$. The result is $L$.
It remains to see that this covers all $r\ge4$. A heavy run index has the form $(a+jm)r+(b+m)$ with $0\le a\le2$, $0\le b\le2$, and only $|m|\le D/j+2$ can occur, since all runs are within $Dr$ of the first one. The program uses only comparisons and equalities of numbers $\alpha r+\beta$ with integers $\alpha$ and $|\beta|\le B$, where $B=18$ for $j=1$ and $B=20$ for $j=2,3$. For $r>B$ these agree with
the lexicographic order of $(\alpha,\beta)$, so one run with pairs $(\alpha,\beta)$ settles all $r>B$, and the cases $4\le r\le B$ are run with ordinary integers. $\square$

(Independent test, not needed for the proof: `test_problem.py` computes the exact maxima of the low group, of the high group and of each level between by dynamic programming on the words themselves for $4\le r\le7$, and $M(w)$ for
$r\le12$, $11$ and $9$ in the three families; the bounds are attained.)

## 4. Explicit words for small $l$

`result.json` holds one word for each row; the pairs $(k,l)$ satisfy $M(w)=k-1$ and the word has $l-1$ letters, so $R_{cyc}(NM_{2k},K_l)\ge n+1$. `verify.py` checks each word from the definition, and `test_problem.py` recomputes
$M(w)$ by a second method (common subsequences of the cut word and its reverse).

| $l$ | $k$ | $n$ | $kl$ | source of the word |
|---|---|---|---|---|
| 7 | 30 | 210 | 210 | pattern below, $r=6$ |
| 7 | 67 | 474 | 469 | annealing |
| 8 | 42 | 336 | 336 | Theorem 9, $j=3$, $r=7$ |
| 8 | 137 | 1099 | 1096 | annealing |
| 9 | 31 | 280 | 279 | Theorem 9, $j=2$, $r=8$ |
| 9 | 35 | 320 | 315 | pattern below, $r=8$ |
| 10 | 18 | 180 | 180 | Theorem 1, $r=9$ |
| 10 | 33 | 333 | 330 | Theorem 9, $j=2$, $r=9$ |
| 11 | 40 | 450 | 440 | pattern below, $r=10$ |
| 12 | 37 | 451 | 444 | Theorem 9, $j=2$, $r=11$ |
| 13 | 45 | 600 | 585 | pattern below, $r=12$ |

The pattern: runs with letters $s \bmod r$ and lengths of period $3r+2$: $15,15,4,2^{r-2},4,5,2^{r-2},4,1^{r-1},2$. **Computed only, not proved:** for even $r$ with $4\le r\le16$ this gives $n=5r(r+8)/2$ and
$M(w)=5r/2+14$, i.e. $n-kl=5(r-6)/2$ with $k=5r/2+15$, $l=r+1$ (for odd $r\le15$ the pattern gives $n<kl$). No word with $n\ge kl$ was found for $l=5,6$ (smallest $kl/n$ reached: 1.012 for $l=5$, 1.009 for $l=6$); this was a heuristic search and
says nothing about existence. For $3\le l\le6$ only Corollary 8 applies.

## 5. What a program tests, and what it does not

`check_lemmas.py` (added by the reviewer, account D, on 2026-12-25; run by `test_problem.py`) computes both sides of the statements
below from the definitions of Section 0 on small cases. It uses no formula of this text and no code of `verify.py`,
`verify_lowgroup.py` or `search.py`. Such a test can refute a statement; it does not check an argument.

- Section 0: the largest nested system, against a literal enumeration of all sequences (1) on circles with at most 8 points.
- Section 1: the construction and its length; (2), (3), the order of the $q_i$, "equal $q$, same two runs", counting in a run and the
  rule for types, on random nested systems; the bounds for single $q$, Lemma 2, Lemma 3 with the change $q'=r+1-q$, and Theorem 1 with
  equality, for $4\le r\le12$; the arithmetic of Theorem 1 for $5\le l\le300$.
- Section 2: the blue cliques of a blow-up; Lemma 4 and the three parts of its proof on 300 random colourings with $n\le7$, $t\le4$;
  the colouring built in Corollary 5 on every extremal colouring for $(l,k)=(3,1),(3,2),(4,1)$; the arithmetic of Corollaries 5, 6
  and 7 and every $k_0(l)$ of the table; in Corollary 8, $R_2(k)=2k$, the $N$ nested matchings, and the upper bound on the exact
  values $R_3(1)=3$, $R_3(2)=6$, $R_4(1)=4$.
- Section 3: the lengths, the map $\varphi$ and the heavy types for $4\le r\le60$; $g_q\le1$ between the groups, the Claim for the low
  and the high group, and $M(w)\le k-1$, all with equality, for $j=2$, $4\le r\le8$ and $j=3$, $4\le r\le7$; the table of Theorem 9.
- Section 4: every row of the table against `result.json` with $M(w)$ computed again, and the pattern for even $r\le16$ and odd $r\le15$.

Not reached by a program that works from the definitions: the case analysis inside the proof of Lemma 2 (only its statement is
tested); Lemmas 2 and 3, Theorem 1 and the Claim of Theorem 9 for larger $r$ (for all $r$ the Claim rests on `verify_lowgroup.py` and
on the reduction to one run for $r>B$, which was read, not tested); König's theorem, Turán's theorem, the existence of the limit in
Corollary 8 and Theorem 4.1 of arXiv:2611.08375; Corollaries 5 and 6 as statements about the numbers $R_l(k)$ beyond the four exact
values above.
