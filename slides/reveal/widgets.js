/* widget definitions (course-specific content; the ENGINE is the shared
   widget.js, vendored from teach/slides/). Mirrors polls.js : poll.js.

   Mount in a deck:  <div class="widgetmount" data-widget="care_curve"></div>
   Notation follows the negligence lecture: precaution x, cost per unit w,
   probability of undetected fraud p(x) = e^(-x/tau), harm A. Social cost is
   wx + p(x)A, minimised at x*. Under a negligence rule the injurer is liable
   only when x < x̃ (the legal standard), which puts a cliff in the injurer's
   PRIVATE cost at x̃ — drag x̃ and watch the injurer's chosen x jump to it. */
window.WIDGETS = {

  // Flagship: the U-shaped social-cost curve + the negligence discontinuity.
  care_curve: {
    xAxis:  { label: 'Precaution  x  (accounts verified)', min: 0, max: 25 },
    cursor: { label: 'Chosen precaution  x', value: 6, step: 0.25 },
    poll:   't7_predict_xstar',   // overlay the class's live guesses on the x-axis (poll -> widget)
    consts: { w: 2, tau: 5 },
    sliders: [
      { key: 'A',    label: 'Harm from undetected fraud  A', min: 40, max: 160, step: 5,  value: 100 },
      { key: 'xstd', label: 'Legal standard of care  x&#771;', min: 2,  max: 24,  step: 0.5, value: 12,
        modes: ['negligence'] },
    ],
    modes: [
      { key: 'planner',    label: 'Social planner' },
      { key: 'negligence', label: 'Negligence rule' },
    ],
    curves: [
      { key: 'care',   label: 'Cost of care  wx',     color: 'good',  f: function (x, P) { return P.w * x; } },
      { key: 'harm',   label: 'Expected harm  p(x)A', color: 'muted', dash: true,
        f: function (x, P) { return P.A * Math.exp(-x / P.tau); } },
      { key: 'social', label: 'Total social cost',     color: 'accent', width: 3.5, optimum: true,
        f: function (x, P) { return P.w * x + P.A * Math.exp(-x / P.tau); } },
      { key: 'private', label: "Injurer's private cost", color: 'bad', width: 3.5,
        modes: ['negligence'], choose: true,
        f: function (x, P) { return x >= P.xstd ? P.w * x : P.w * x + P.A * Math.exp(-x / P.tau); } },
    ],
  },

  // Becker deterrence: the executive commits the fraud iff B > pS. x-axis is the
  // fine S; the p slider tilts the expected-sanction line, so the deterring fine
  // S* = B/p shoots up as detection p falls — Becker's "raise S, lower p" trade-off.
  // Deck example: p=0.05, S=10, B=1 → profit €0.5m > 0 (commits); S* = B/p = €20m.
  becker: {
    xAxis:  { label: 'Fine if caught  S  (€m)', min: 0, max: 25 },
    yAxis:  { min: 0, max: 3.5 },   // fixed: dragging p flattens the pS line instead of rescaling the frame

    cursor: { label: 'Fine  S  (€m)', value: 10, step: 0.5 },
    poll:   'cr_predict_fine',    // overlay the class's live guesses for the deterring fine
    sliders: [
      { key: 'p', label: 'Detection probability  p', min: 0.01, max: 0.5, step: 0.01, value: 0.05 },
      { key: 'B', label: 'Private benefit of fraud  B  (€m)', min: 0.2, max: 3, step: 0.1, value: 1 },
    ],
    curves: [
      { key: 'sanction', label: 'Expected sanction  pS', color: 'accent', width: 3.5, f: function (x, P) { return P.p * x; } },
      { key: 'benefit',  label: 'Private benefit  B',     color: 'bad', width: 2.5, dash: true, f: function (x, P) { return P.B; } },
    ],
    crossing: { of: ['sanction', 'benefit'], label: 'S*' },   // deterring fine: pS = B
    verdict: function (S, P) {
      var profit = P.B - P.p * S, Sstar = P.B / P.p;
      return profit > 0
        ? { ok: false, text: 'Commits: expected profit B − pS = €' + profit.toFixed(2) + 'm > 0. To deter needs S ≥ B/p = €' + Sstar.toFixed(1) + 'm.' }
        : { ok: true,  text: 'Deterred: expected profit B − pS = €' + profit.toFixed(2) + 'm ≤ 0. Threshold fine S* = B/p = €' + Sstar.toFixed(1) + 'm.' };
    },
  },

  // Auditing: the OPTIMAL number of checks (auditing deck — end synthesis). The
  // marginal benefit of one more check is the investors' loss A times the fall in
  // fraud probability it buys, MB(x) = A·(p(x)−p(x+1)), where p(x) is the deck's
  // posterior ((1-fake)^x·prior)/((1-fake)^x·prior + (1-prior)). MB declines in x;
  // the marginal cost w is flat. There is NO exogenous "acceptable risk" — you
  // verify while MB ≥ w, so the optimum x* is where the declining MB curve crosses
  // the flat MC line (the tolerated risk is whatever MB = w implies). Deck base
  // case: A €1m, w €100, prior 5%, fake 20% → x* ≈ 21. Raise A or cut w → verify
  // more; lower the fraud base rate → verify fewer. Mirrors slides 60/64 (A €10m,
  // w €50) and margplot.png.
  auditing_optimal: {
    layout: 'side',                                           // sliders in a right column → squarer plot
    plot:   { w: 560, h: 470, l: 70, r: 18, t: 20, b: 52 },
    xAxis:  { label: 'Bank accounts verified  x', min: 0, max: 40, ticks: [0, 10, 20, 30, 40] },
    // Fixed y-domain (not auto-fit): the frame stays put as sliders move. Capped at
    // €1,000 so the flat €100 marginal-cost line sits clearly off the x-axis — the
    // steep top of the marginal-benefit curve runs off the top, which is fine.
    yAxis:  { min: 0, max: 1000, ticks: [0, 250, 500, 750, 1000], tickFmt: function (v) { return '€' + v; } },
    cursor: { label: 'Accounts verified  x', value: 0, step: 1 },
    sliders: [
      { key: 'A',     label: "Investors' loss from fraud  (€m)", min: 1, max: 10, step: 1, value: 1 },
      { key: 'w',     label: 'Cost of verifying an account  (€)', min: 50, max: 200, step: 10, value: 100 },
      { key: 'prior', label: 'Share of firms that are frauds', min: 0.01, max: 0.2, step: 0.01, value: 0.05 },
      { key: 'fake',  label: 'Fake accounts at a fraud (share)', min: 0.05, max: 0.6, step: 0.05, value: 0.2 },
    ],
    curves: [
      { key: 'mb', label: 'Marginal benefit of one more check  (€)', color: 'accent', width: 3.5,
        f: function (x, P) {
          function p(n) { var a = Math.pow(1 - P.fake, n) * P.prior; return a / (a + (1 - P.prior)); }
          return P.A * 1e6 * (p(x) - p(x + 1));
        } },
      { key: 'mc', label: 'Marginal cost of a check  (€)', color: 'bad', width: 2.5, dash: true,
        f: function (x, P) { return P.w; } },
    ],
    crossing: { of: ['mb', 'mc'], label: 'x*' },
    verdict: function (n, P) {
      function p(k) { var a = Math.pow(1 - P.fake, k) * P.prior; return a / (a + (1 - P.prior)); }
      var mb = P.A * 1e6 * (p(n) - p(n + 1));
      return mb >= P.w
        ? { ok: true,  text: 'At ' + Math.round(n) + ' checks the next check still buys €' + Math.round(mb) + ' > €' + P.w + ' cost — keep verifying.' }
        : { ok: false, text: 'At ' + Math.round(n) + ' checks the next check buys only €' + Math.round(mb) + ' < €' + P.w + ' cost — stop.' };
    },
  },

  // Settlement vs trial (process pillar — deck not yet ported, so gallery-only for now).
  // Plaintiff settles for at least pₚJ − c_p; defendant pays at most p_dJ + c_d. A
  // settlement zone exists where the defendant's max ≥ the plaintiff's min. Mutual
  // optimism (pₚ > p_d) makes the lines cross at J* = (c_p+c_d)/(pₚ−p_d): beyond that
  // stake, the case goes to trial. Legal costs widen the zone.
  settlement: {
    xAxis:  { label: 'Amount at stake in court  J  (€m)', min: 0, max: 20 },
    cursor: { label: 'Stake  J  (€m)', value: 8, step: 0.5 },
    sliders: [
      { key: 'pp', label: "Plaintiff's estimated win chance", min: 0, max: 1, step: 0.05, value: 0.6 },
      { key: 'pd', label: "Defendant's estimate of plaintiff's win chance", min: 0, max: 1, step: 0.05, value: 0.4 },
      { key: 'cp', label: "Plaintiff's legal cost  (€m)", min: 0, max: 4, step: 0.25, value: 1 },
      { key: 'cd', label: "Defendant's legal cost  (€m)", min: 0, max: 4, step: 0.25, value: 1 },
    ],
    curves: [
      { key: 'pmin', label: "Plaintiff's minimum  pₚJ − c_p", color: 'accent', width: 3, f: function (x, P) { return P.pp * x - P.cp; } },
      { key: 'dmax', label: "Defendant's maximum  p_dJ + c_d", color: 'good', width: 3, f: function (x, P) { return P.pd * x + P.cd; } },
    ],
    crossing: { of: ['dmax', 'pmin'], label: 'J*' },
    verdict: function (J, P) {
      var pmin = P.pp * J - P.cp, dmax = P.pd * J + P.cd, wdt = dmax - pmin;
      return wdt >= 0
        ? { ok: true,  text: 'Settlement zone open: any figure between €' + pmin.toFixed(1) + 'm and €' + dmax.toFixed(1) + 'm settles (width €' + wdt.toFixed(1) + 'm).' }
        : { ok: false, text: 'No settlement: plaintiff wants ≥ €' + pmin.toFixed(1) + 'm, defendant pays ≤ €' + dmax.toFixed(1) + 'm — they go to trial.' };
    },
  },

};
