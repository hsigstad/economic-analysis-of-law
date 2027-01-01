# Why an *uncertain* negligence standard causes over-deterrence

**Instructor note — not student-facing, not published.** Backs the
"Excessive Precaution" slide in `slides/reveal/negligence.html` (the auditor
who says "I have no idea what a judge will consider negligent, so I verify all
1,000 accounts"). The claim there is informal; this note shows it is a genuine
result: uncertainty about where the court will draw the line pushes the firm
*above* efficient care **even when the court is right on average** (no bias).
The force is the classic Craswell & Calfee (1986) one; the derivation below is
the stripped-down version.

## Setup

- Firm picks care `x ≥ 0`. Cost of care is `x` (marginal cost normalised to 1).
- Expected harm is `D(x)`, decreasing and convex: `D'(x) < 0`, `D''(x) > 0`.
- **Social optimum** `x*` minimises `x + D(x)`:

  ```
  1 + D'(x*) = 0        ⇒   D'(x*) = −1.
  ```

  (Marginal NOK of care buys one NOK of avoided expected harm.)

- Under **negligence** the court's due-care threshold is a *random variable*
  `S`, realised only at trial, with cdf `F`, density `f`, and `E[S] = x*`. So
  the court aims at the efficient level **in expectation** — there is no bias,
  only noise. The firm must choose `x` *before* `S` is known.
- Liability: the firm pays for the harm iff it is found negligent, i.e. iff
  `x < S`. So

  ```
  Pr(found negligent) = Pr(S > x) = 1 − F(x).
  ```

## The firm's problem

Expected private cost:

```
C(x) = x + [1 − F(x)]·D(x).
            ^^^^^^^^^   pay the harm only when found negligent
```

First-order condition `C'(x) = 0`:

```
C'(x) = 1 + [1 − F(x)]·D'(x)  −  f(x)·D(x)  = 0.
        ^^^^^^^^^^^^^^^^^^^^^     ^^^^^^^^^^
        (a) cheaper damages      (b) lower chance of liability
            when liable              at all
```

Two benefits of extra care, versus the social calculus which has only term (a)
(scaled by the full probability 1, not `1 − F`):

- **(a)** reduces the damages owed *conditional on* being liable;
- **(b)** reduces the *probability* of being liable — and the thing avoided is
  the **whole** harm `D(x)`. This term has **no counterpart** in the social
  problem. It is the mathematical image of "buying a margin of safety."

## Evaluate at the efficient level `x*`

Using `D'(x*) = −1`:

```
1 + [1 − F(x*)]·D'(x*) = 1 + D'(x*) − F(x*)·D'(x*)
                       = 0 − F(x*)·(−1)
                       = F(x*).
```

Therefore

```
C'(x*) = F(x*) − f(x*)·D(x*).
```

The firm wants **more** care than `x*` (i.e. over-deters) exactly when
`C'(x*) < 0`:

```
          f(x*)·D(x*)  >  F(x*).
```

With `S` symmetric around `x*` we have `F(x*) = 1/2`, so the condition is simply

```
          f(x*)·D(x*)  >  1/2,
```

which holds whenever the harm `D` is large relative to the spread of the
standard — the normal case (here `D ≈ NOK 1 billion`). So `C'(x*) < 0`: starting
from efficient care the firm strictly prefers to add more. **Over-deterrence,
with no bias in the standard.**

## Why it happens (one line)

Liability is a **step function**: fall a hair short of the (unseen) line and you
owe the *entire* harm; clear it and you owe nothing. Facing an uncertain line,
the firm insures against landing on the wrong side by taking extra care — worth
`f·D`, the density of the line times the whole harm it escapes. Noise alone,
not bias, drives this.

## Why strict liability avoids it

Under strict liability there is no threshold: the firm always pays `D(x)`, so it
minimises `x + D(x)` directly and lands on `x*`. No step, no margin-of-safety
term, no distortion. This is the precise sense in which the uncertain-standard
cost is a cost of **negligence only** — the point made in the Q1 sensorveiledning.

## Caveat (honest scope)

The *local* result at `x*` is unambiguous over-deterrence once `f·D` clears the
small threshold above. For *very large* uncertainty the global picture can flip
(if the standard is nearly unpredictable, compliance can feel hopeless and care
may fall) — Craswell & Calfee catalogue both. For the empirically relevant case
of modest noise around a large harm, over-deterrence is the robust prediction,
which is all the slide claims.

*Ref: Craswell & Calfee, "Deterrence and Uncertain Legal Standards," JLEO 1986.*
