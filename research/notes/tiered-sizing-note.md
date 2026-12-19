# A note on tiered position sizing frameworks

> Research note · concept level only. This repository implements **no strategy**; this
> note describes a widely studied portfolio-construction idea and deliberately contains
> **no parameters, no backtest results, no signals, and no rules** tied to any specific
> implementation.

## The idea

Tiered position sizing is the practice of varying a portfolio's exposure in **discrete
steps** rather than continuously, as some state variable — commonly realized or implied
volatility, drawdown depth, or a valuation metric — crosses pre-specified bands. Instead
of a smooth functional mapping from state to exposure, the exposure curve is a staircase:
robust to small measurement noise in the state variable, and easy to audit after the fact
(you can always point at the tier table).

## Why practitioners care

- **Volatility targeting** has a long public literature: scaling exposure inversely to
  recent volatility has been shown, across many markets and periods, to change the
  *shape* of the return distribution (fewer extreme variance episodes) even when it does
  not reliably change the mean (Moreira & Muir, 2017, "Volatility-Managed Portfolios",
  *Journal of Finance*; earlier antecedents in risk-parity and CTA literature).
- **Discretization** trades a little responsiveness for a lot of robustness: fewer
  whipsaw transitions, and every historical decision is reproducible from a small table.
- **Regime awareness** — grouping states into a handful of labeled tiers makes it
  possible to *describe* what a system would have done, and to study false-positive
  costs with random-control methods, before anything touches real money.

## What honest evaluation requires

Any claim that a sizing framework "works" must be evaluated with the same negative space
as any other historical claim:

1. **Density** — how often does the system actually change tier? A rule that is always
   changing is indistinguishable from noise.
2. **Precision against a baseline** — do tier changes land where they would have mattered,
   or everywhere? Compare against random controls at matched frequency.
3. **The confirmation lag you cannot avoid** — states are measured with delay; a map
   drawn in hindsight flatters any rule. Report the lag.
4. **Costs** — turnover from tier changes is real money.

A framework that cannot clear these bars honestly is not a framework; it is a story.

## Boundary of this note

This repository's author maintains private research on such frameworks. The private work
is **not** included here or anywhere public: no parameters, no backtest results, no
signals, and no rules. Public questions about private results will be politely declined;
what *is* for hire is the engineering — building auditable backtest and reporting
infrastructure for strategies that clients already own. See the
[honest report format demo](../docs/qqq_report.html) for that deliverable's shape.

## References (public literature)

- Moreira, A., & Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance*, 72(4).
- Fleming, Kirby & Ostdiek (2001). The Economic Value of Volatility Timing. *Journal of Finance*.
- Perold (1988). Constant Proportion Portfolio Insurance. *Harvard Business School working paper*.
- General regime-description literature: Hamilton (1989), Markov-switching models.
