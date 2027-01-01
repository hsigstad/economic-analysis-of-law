/* poll definitions. Loaded after config.js (shared Supabase config,
   vendored from teach/slides/) and before poll.js. Course content lives here;
   the widget/plumbing/config are shared — see slides/vendor.sh.
   Only "** Mentimeter" slots whose org line gives explicit options became live
   polls. Open-ended Mentimeter questions are shown as question slides (their
   option set is not in the org, so inventing options would be authoring).
   A poll with an `image` field shows that figure beside the options; the
   QR sits as a small badge in the top-right corner (the shared widget
   handles the layout). An optional `explain` string is shown when the
   answer is revealed (Reveal-answer button / A key).
   Free-text (type:'text') polls now collect ALL of a student's answers:
   each Send appends a new response so one person can contribute several
   arguments. Set `multi:false` on a text poll for a single editable answer. */
var CONSTRUCT_NOTHING = [{ key: 'A', text: 'Construct' }, { key: 'B', text: 'Nothing' }]
var PAY_NOTPAY = [{ key: 'A', text: 'Pay Hæhre' }, { key: 'B', text: 'Not pay' }]
// The four leaves of the prepaid game tree (why_contract1.svg), in tree order.
// Payoffs are (State, Hæhre). Reused by the "efficient?" and "both better off?" polls.
var PREPAID_OUTCOMES = [
  { key: 'A', text: '(0.2, 0.3)' }, { key: 'B', text: '(-1.8, 1.8)' },
  { key: 'C', text: '(2, -1.5)' }, { key: 'D', text: '(0, 0)' }]

window.POLLS = {
  // ===== corp-gov (Ch.17) — Kari fiskebåt opening (why the corporate form) =====
  // Self-contained opener: the stem carries the scenario + the tax assumption, then
  // collects the case for each side. Neutral colours — the deck argues both honestly.
  boat_form_args: { type: 'choicetext', multi: true,
    question: 'Kari buys a NOK 4m fishing boat with a bank loan secured on it. How should she hold it?',
    desc: 'Assume tax is identical either way.',
    placeholder: 'your argument for this side…',
    options: [{ key: 'A', text: 'Sole proprietorship (ENK)', color: 'bar' },
              { key: 'B', text: 'Limited company (AS)', color: 'accent3' }] },
  // Factory thought experiment, poll 1: the sharpest 'just use contracts' proposal — three
  // owners, one line. Breaks into hold-up (beat 1 -> pool into joint ownership).
  factory_contracts_why_not: { type: 'text',
    question: 'A factory line of three machines, each owned by a different person, run together only by contracts between them. Why don\'t we see businesses built this way?',
    placeholder: 'your reason…' },
  // Factory poll 2: after they pool the machines into joint ownership, why formalise as a
  // company rather than a bare sameie? Answer = the entity shield (beat 2). Phrased 'a company'
  // (not 'AS') so the answer stays asset-shielding; limited liability is deferred to Kari.
  factory_company_vs_sameie: { type: 'text',
    question: 'The three now own the whole line together. Why set it up as a company, rather than just co-owning it (sameie)?',
    placeholder: 'your reason…' },
  // Escalation to a vessel she cannot self-finance — surface the transaction-cost reason.
  boat_big_alone: { type: 'text',
    question: 'Kari has NOK 1m of her own and wants a bank loan to buy the NOK 80m vessel. Why could that be a bad idea?',
    placeholder: 'a reason…' },
  // Daniel structuring: ANS vs AS isolates LIMITED LIABILITY. The factory already settled the
  // entity shield (sameie -> firm); here both forms are firms with that shield, differing only
  // in owner liability -> the passive investor's reason to insist on the AS.
  boat_daniel_form: { type: 'choicetext', multi: true,
    question: 'Kari and Daniel will own the vessel together through a firm. How should they hold it?',
    desc: 'Pick a side and write why — several arguments welcome.',
    options: [{ key: 'A', text: 'An unlimited partnership (ANS)', color: 'bar' },
              { key: 'B', text: 'A limited company (AS)', color: 'accent3' }] },
  // Challenge poll: if ANS + a recourse cap in every contract mimics the AS, why does the AS exist?
  // Answer = statutory LL is automatic/wholesale and binds non-signers (tort victims); the contract
  // route is piecemeal, must be policed (not passive), and a creditor can refuse to release him.
  why_as_exists: { type: 'text',
    question: 'Why does the limited company (AS) exist at all?',
    desc: 'An ANS + a liability cap in every contract seems to give Daniel the same thing.',
    placeholder: 'your reason…' },
  // Partner rung: form choice where one option (sameie) has NO entity shielding.
  boat_partner_form: { type: 'poll',
    question: 'Kari and Jonas each put in NOK 2m to buy a boat they will fish together as partners. How should they hold it?',
    options: [{ key: 'A', text: 'Co-own the boat (sameie)' },
              { key: 'B', text: 'An unlimited partnership (ANS / DA)' },
              { key: 'C', text: 'A limited company (AS)' }] },
  // Investor rung: a passive outsider. No "won't risk more than X" — passivity itself forces LL.
  boat_investor_form: { type: 'poll',
    question: 'An outside investor offers NOK 3m for the next boat, for a share of the profits. She will not fish and will not help run it. How should they take her in?',
    options: [{ key: 'A', text: 'As a partner in the ANS' },
              { key: 'B', text: 'As a limited partner (kommandittist) in a K/S' },
              { key: 'C', text: 'As a shareholder in an AS' }] },
  // Fleet rung: internal partitioning — one AS for the fleet vs one-ship companies.
  boat_fleet_structure: { type: 'poll',
    question: 'Kari\'s company now runs five boats. How should she hold them?',
    options: [{ key: 'A', text: 'One AS owning all five boats' },
              { key: 'B', text: 'A separate AS per boat, under a holding company' }] },

  // ===== Corp Gov I — controller vs minority (invest-in-SFL opener) =====
  // Valuation-stance argument board (multi): the price you'd pay IS your view on
  // controller risk. Binary forces a commitment — "less" = the market pricing in
  // extraction (the "Fredriksen / minority discount"); "more" = his skill/dividends
  // add value. Two columns harvest the reasons. (Flip multi→off for a hard count.)
  invest_sfl: { type: 'choicetext', multi: true,
    question: 'Each SFL share is a claim on about $13 of ships and contracts. Would you pay more or less than $13?',
    desc: 'Pick a side and write why — add as many reasons as you like.',
    options: [{ key: 'A', text: 'More (a premium)', color: 'good' },
              { key: 'B', text: 'Less (a discount)', color: 'bad' }] },
  // Pre-reveal binary for "He Needs Their Money": would the controller VOLUNTARILY
  // constrain his own extraction? Intuition says no (why give up the prize?); the
  // reveal flips it — he needs repeated outside capital, so the distrust discount is
  // his own cost. Students commit a guess, then the next slide pays it off.
  tie_own_hands: { type: 'poll',
    question: 'Fredriksen can shift value from the minority to himself whenever he likes. Would he ever want rules that stop him from doing it?',
    options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }] },
  // Free-text DESIGN poll — the pivot from problem to solutions. The controller
  // NEEDS repeated outside capital, so he has his own incentive to bond himself
  // against expropriation. Student answers generate the governance menu the rest of
  // the deck systematizes: (A) self-bonding · (B) company governance · (C) law/market.
  reassure_minority: { type: 'text',
    question: 'Outside investors worry Fredriksen will shift value to himself at their expense. What can he do to make them want to invest with him?',
    placeholder: 'what would make you comfortable investing…' },
  // Bridge into reputation: which commitments are CREDIBLE? A = cheap talk (he can
  // revoke it); B (co-invest now) + D (repeat-play reputation) are the real bonds —
  // acts, not promises; C (charter veto) only if truly entrenched, which controllers
  // avoid. Sets up the time-consistency point: B is structurally uncommittable, so
  // reputation does the work.
  believe_promise: { type: 'poll', multi: true,
    question: 'Fredriksen wants you to invest. Which of these would you actually believe?',
    options: [{ key: 'A', text: '"I’ll price every deal at arm’s length"' },
              { key: 'B', text: 'He buys half the new shares himself, now' },
              { key: 'C', text: 'A charter veto the minority can’t be stripped of' },
              { key: 'D', text: 'His 30-year record — renege and he pays forever' }] },
  // Example-exam-question poll: which clause to write into SFL's articles to govern the
  // related-party charters. Neutral colours — neither clause dominates; the choice is
  // conditional (market standardization + ownership structure). Full worked solution:
  // book/questions/corporate_governance/related_party_charter_clauses.org.
  charter_clause_choice: { type: 'choicetext', multi: true,
    question: 'Fredriksen must put one clause in SFL’s articles to govern its charters to Frontline. Which?',
    desc: 'Pick a side and write why — several arguments welcome.',
    options: [{ key: 'A', text: 'Peg every charter to a published market index', color: 'bar' },
              { key: 'B', text: 'The shares he doesn’t own must approve each charter', color: 'accent3' }] },

  // ===== Corp Gov II — shareholders/controller vs creditor (lend-to-Fredriksen opener) =====
  lend_fredriksen_vote: { type: 'poll',
    question: "Fredriksen's shipping company asks to borrow NOK 2 billion to order new ships. Would you lend?",
    options: [{ key: 'A', text: 'Yes, lend' }, { key: 'B', text: 'No' }] },
  lend_fredriksen_args: { type: 'choicetext', multi: true,
    question: 'Why, or why not?',
    desc: 'Write one argument, pick a side, send — several on each side welcome.',
    options: [{ key: 'A', text: 'Lend', color: 'bar' },
              { key: 'B', text: "Don't lend", color: 'accent3' }] },

  // ===== Corp Gov II — Debt & Distress opener: Seadrill can't pay. What should happen? =====
  seadrill_distress_vote: { type: 'poll',
    question: "Seadrill owes creditors billions it can't pay. What should happen?",
    options: [{ key: 'A', text: 'Liquidate — sell the rigs' },
              { key: 'B', text: 'Creditors take it over' },
              { key: 'C', text: 'Give shareholders more time' },
              { key: 'D', text: 'A government bailout' }] },
  seadrill_distress_args: { type: 'text', multi: true,
    question: 'Why?',
    desc: 'Write one argument and send — add several if you like.' },
  // Commit step after the framing exam question (A/B/C match the slide); neutral
  // hues (blue/purple/grey) so the distribution doesn't telegraph a "right" letter.
  seadrill_distress_choice: { type: 'choicetext', multi: true,
    question: 'What should happen — and why?',
    desc: 'Pick a side and write one argument — several welcome.',
    options: [{ key: 'A', text: 'Close it', color: 'bar' },
              { key: 'B', text: 'Hand it to the lenders', color: 'accent3' },
              { key: 'C', text: 'Give it time', color: 'muted' }] },
  // Beat 2→3 pivot: who should the law put in charge of the close / hand-over / wait choice?
  // Bare, no telegraph — each option has real trade-offs, so there is no single right bar.
  seadrill_who_decides: { type: 'poll',
    question: 'Who should decide what happens to a failing firm?',
    options: [{ key: 'A', text: 'The shareholders' },
              { key: 'B', text: 'The creditors' },
              { key: 'C', text: 'A court' }] },
  // Q3 reflective debate (cram-down): FOR = holdout / bargaining breakdown; AGAINST = a truly
  // value-creating deal could be split so everyone beats their outside option, so forcing it
  // may just redistribute. Free-text so both sides surface.
  seadrill_cramdown: { type: 'text', multi: true,
    question: 'Should a court be able to impose a restructuring on creditors who refuse it?',
    desc: 'Why, or why not?' },

  // ===== Corp Gov II — Beat 2: gambling for resurrection (warm-stack the idle fleet, or stand down?) =====
  gamble_resurrection_vote: { type: 'poll',
    question: "You run Seadrill, for the shareholders. The rigs sit idle. What do you do?",
    options: [{ key: 'A', text: 'Stand down — wind down the fleet now' },
              { key: 'B', text: 'Stay ready — warm-stack and bet on a spike' }] },

  // ===== Corp Gov II — Beat 3b: cram-down reform (2026 rekonstruksjonslov) — is the rule good? =====
  cramdown_vote: { type: 'poll',
    question: "A failing-but-viable company can be saved if its debts are restructured. Most creditors back a plan; some refuse. A court can impose it on them, so long as no one gets less than in a bankruptcy. Good rule?",
    options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }] },
  cramdown_args: { type: 'text', multi: true,
    question: 'Why?',
    desc: 'Write one argument and send — add several if you like.' },

  // --- No contract, state prepays: reason over the game tree ---
  q_efficient_outcomes: { type: 'poll', multi: true, image: 'assets/why_contract1.svg', correct: ['A', 'C'],
    explain: 'Both build the road, so total surplus is 0.5; leaving it unbuilt gives 0.',
    question: 'Which outcomes are efficient (highest total surplus)?', options: PREPAID_OUTCOMES },
  q_both_better_prepaid: { type: 'poll', multi: true, image: 'assets/why_contract1.svg', correct: ['A'],
    explain: 'Only here is each party better off than (0, 0) — in (2, −1.5) Hæhre loses.',
    question: 'Which outcomes make both parties better off than (0, 0)?', options: PREPAID_OUTCOMES },
  // --- No contract, state prepays (prepaid tree) ---
  q_pay_prepaid:   { type: 'poll', image: 'assets/why_contract1.svg', correct: 'B',
    explain: 'Nothing — already paid, Hæhre keeps the 1.8 and skips the work.',
    question: 'Assume the state pays Hæhre. What will Hæhre do?', options: CONSTRUCT_NOTHING },
  q_nopay_prepaid: { type: 'poll', image: 'assets/why_contract1.svg', correct: 'B',
    explain: 'Nothing — unpaid, building would only cost Hæhre.',
    question: 'Assume the state does not pay Hæhre. What will Hæhre do?', options: CONSTRUCT_NOTHING },
  q_state_prepaid: { type: 'poll', image: 'assets/why_contract1.svg', correct: 'B',
    explain: 'Not pay — Hæhre does nothing either way, so paying just loses money.',
    question: 'What will the state do?', options: PAY_NOTPAY },
  // --- No contract, state pays in the end (pay-in-the-end tree) ---
  q_roads_end:     { type: 'poll', image: 'assets/why_contract3.svg', correct: 'B',
    explain: 'No — the state has no reason to pay once the work is done, so its promise is not credible and Hæhre will not build.',
    question: 'Will the roads be constructed?', options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }] },
  // --- Enforceable contract (Hæhre signs) — with-contract tree ---
  q_pay_contract:   { type: 'poll', image: 'assets/why_contract4.svg', correct: 'A',
    explain: 'Construct — building (1.5) is cheaper than paying 2 in damages for breach.',
    question: 'Assume the state pays Hæhre. What will Hæhre do?', options: CONSTRUCT_NOTHING },
  q_state_contract: { type: 'poll', image: 'assets/why_contract4.svg', correct: 'A',
    explain: 'Pay — the contract makes Hæhre’s promise credible, so the state pays.',
    question: 'What will the state do?', options: PAY_NOTPAY },
  // --- Enforceable contract (state signs, pays in the end) — with-contract tree ---
  q_haehre_end_contract: { type: 'poll', image: 'assets/why_contract6.svg', correct: 'A',
    explain: 'Construct — Hæhre can sue if unpaid, so the state’s payment is credible; building yields 0.3 > 0.',
    question: 'What will Hæhre do?', options: CONSTRUCT_NOTHING },

  // ===== 2clauses.org (Efficient Contracts) — "** Mentimeter" slots =====
  cl_defect_liability: { type: 'choicetext', multi: true,
    question: 'The state wants a clause making Hæhre liable for repairing construction defects for five years. Should Hæhre accept?',
    desc: 'Write one argument, pick a side, send — several on each side welcome.',
    options: [{ key: 'A', text: 'For accepting', color: 'bar' },
              { key: 'B', text: 'Against accepting', color: 'accent3' }] },
  // Open discussion after the least-cost-avoider principle: enumerate repairs
  // whose cheapest avoider is the STATE (design choices, ground it surveyed, etc.).
  cl_repairs_state: { type: 'text',
    question: 'Are there some repairs that the state should pay for?',
    placeholder: 'a repair the state should cover…' },
  cl_delay_penalty: { type: 'choicetext', multi: true,
    question: 'The state wants to include a clause where Hæhre is penalized for late delivery. Should Hæhre accept?',
    desc: 'Write one argument, pick a side, send — several on each side welcome.',
    options: [{ key: 'A', text: 'For accepting', color: 'bar' },
              { key: 'B', text: 'Against accepting', color: 'accent3' }] },
  // Open discussion: delays Hæhre does not control (state-caused, force majeure).
  cl_no_penalty: { type: 'text',
    question: 'Are there instances where Hæhre should not pay penalties for delay?',
    placeholder: 'an instance…' },
  cl_daily_penalty: { type: 'poll',
    question: 'The state must decide the daily delay penalties (dagmulkt). What amount would you recommend?',
    desc: 'Recall the setup: finishing on time costs Hæhre 1,500 million; finishing 100 days late, 1,450 million; traffic congestion from delay costs 2 million per day.',
    options: [{ key: 'A', text: '100,000' }, { key: 'B', text: '1 million' }, { key: 'C', text: '2 million' }, { key: 'D', text: '100 million' }] },
  cl_judge_transport: { type: 'poll',
    question: 'You are the judge. Who should pay for this transportation?',
    options: [{ key: 'A', text: 'State should pay' }, { key: 'B', text: 'Hæhre should pay' }] },
  cl_risks: { type: 'poll', multi: true,
    question: 'Which of the following risks should Hæhre be liable for? You can select more than one.',
    options: [{ key: 'A', text: 'Traffic congestion' }, { key: 'B', text: 'Environmental fines' }, { key: 'C', text: 'Bad weather' }, { key: 'D', text: 'Regulatory changes' }] },

  // ===== 2crime.org (Wirecard / incentives) — "** Mentimeter" slots with explicit options =====
  // Numeric PREDICT for the becker widget: guess the fine that just deters. With
  // B=€1m and p=5%, the deterring fine is S* = B/p = €20m; most guess far lower.
  cr_predict_fine: { type: 'numeric',
    question: 'The fraud yields €1m and is caught 5% of the time. What fine (in €m) would just deter a risk-neutral executive?',
    min: 0, max: 25, step: 0.5, correct: 20, answerLabel: 'S* = 20' },
  cr_fraud_no_cost: { type: 'poll',
    question: 'Does the fraud really have no cost to society?',
    options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }] },
  cr_fraud_costs: { type: 'text',
    question: 'Which costs did I forget?',
    placeholder: 'a cost the calculation missed…' },
  cr_social_cost: { type: 'poll',
    question: 'The executive embezzled €1 million. What is the social cost of the crime?',
    options: [{ key: 'A', text: '€1 million' }, { key: 'B', text: 'More' }, { key: 'C', text: 'Less' }, { key: 'D', text: 'Not possible to say' }] },
  cr_less_willing: { type: 'poll', multi: true,
    question: 'According to the economic theory of crime, which factors should lead us to be less willing to prevent a particular crime?',
    options: [{ key: 'A', text: 'Hard for criminal to spend the stolen money' }, { key: 'B', text: 'The crime is hard to prove in court' }, { key: 'C', text: 'Criminals gain a lot from the crime' }, { key: 'D', text: 'The crime is victimless' }] },
  cr_best_combo: { type: 'quiz',
    question: 'Which combination is best according to the economic theory of crime?',
    options: [{ key: 'A', text: '€100 fine with probability 100%' }, { key: 'B', text: '€200 fine with probability 50%' }, { key: 'C', text: '€400 fine with probability 25%' }, { key: 'D', text: '€1000 fine with probability 10%' }],
    correct: 'D' },   // all give the same expected sanction (100); €1000 at 10% minimises enforcement cost
  // All options deter equally (same expected sanction). The three fines are equal in
  // expectation — €10k×100% = €20k×50% = €40k×25% = €10,000 — a larger fine paired with a
  // lower detection probability (Becker). €40,000 matches the answer slide, where a
  // €40,000 fine is weighed against actually serving 15 days in prison.
  cr_optimal_strategy: { type: 'poll',
    question: 'Which is socially optimal? Assume all options deter crime equally.',
    options: [
      { key: 'A', text: '€10,000 fine with probability 100%' },
      { key: 'B', text: '€20,000 fine with probability 50%' },
      { key: 'C', text: '€40,000 fine with probability 25%' },
      { key: 'D', text: '15 days prison with probability 10%' },
      { key: 'E', text: 'not possible to tell' }] },
  // Intuition-gauge before the CBA of the fraud: most call it "bad", which sets
  // up the puzzle that a pure transfer has zero first-order social cost.
  cr_fraud_good_bad: { type: 'poll',
    question: 'An investor lends €100 to Wirecard; the CEO steals it and Wirecard goes bankrupt. Is this good or bad?',
    options: [{ key: 'A', text: 'Good' }, { key: 'B', text: 'Bad' }, { key: 'C', text: 'Neither' }] },
  // Risk-neutral: expected profit = 1m − 5%·10m = €0.5m > 0, so yes.
  cr_will_embezzle: { type: 'quiz',
    question: 'B = €1m, fine S = €10m, detection p = 5%. Will a risk-neutral executive embezzle the €1 million?',
    options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }],
    correct: 'A' },
  // CBA: benefit €5 < cost €7, so no.
  cr_body_cameras: { type: 'quiz',
    question: 'Body cameras would cut the harm from crime by €5 but raise policing costs by €7. Should we require them (per cost-benefit analysis)?',
    options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }],
    correct: 'B' },
  // Prison only, equal deterrence: total prison-days are equal, so minimise
  // policing cost → detect least often → 10 years at 10%.
  cr_prison_only: { type: 'quiz',
    question: 'Which strategy is socially optimal? Assume each option gives the same deterrence',
    options: [{ key: 'A', text: '1 year at 100%' }, { key: 'B', text: '2 years at 50%' }, { key: 'C', text: '4 years at 25%' }, { key: 'D', text: '10 years at 10%' }],
    correct: 'D' },
  // CBA implements any surplus-raising rule: €7 → €8, so yes.
  cr_rule_implement: { type: 'quiz',
    question: 'A new rule moves A from €1 to €3 and B from €6 to €5. Should it be implemented?',
    options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }],
    correct: 'A' },
  // No correct answer: CBA says yes (€12 → €21) but the poorer party is made
  // worse off and inequality rises. The point is the tension, not a "right" vote.
  cr_rule_inequality: { type: 'poll',
    question: 'Another rule moves A from €2 to €1 and B from €10 to €20. Should it be implemented?',
    options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }] },
  // Efficiency = highest total surplus. Two outcomes tie at 10: (9;1) and (2;8).
  // Multi-select (the next slide reveals both in red); distractors are the next
  // best (two 9s and an 8). Options are self-contained so no matrix is needed.
  cr_efficient_outcomes: { type: 'poll', multi: true,
    question: 'Which of these outcomes are efficient — i.e. maximize total surplus? (Select all that apply.)',
    options: [{ key: 'A', text: '€0 to A, €9 to B' }, { key: 'B', text: '€9 to A, €1 to B' }, { key: 'C', text: '€5 to A, €4 to B' }, { key: 'D', text: '€2 to A, €8 to B' }, { key: 'E', text: '€6 to A, €2 to B' }] },

  // ===== 1tort/3why_criminal_law.org (Tort Law versus Criminal Law) =====
  // The only "** Mentimeter" slot with explicit options (Yes/No). The other
  // Mentimeter prompts are open-ended and stay as question slides.
  wc_ceo_steal: { type: 'poll',
    question: 'Does the CEO steal the 100?',
    options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }] },
  wc_why_crime: { type: 'text',
    question: 'Tort law is sufficient to deter fraud here. Why is fraud also a crime?',
    placeholder: 'your reason…' },
  // Numeric: with detection p=20%, deterrence needs 0.8·100 − 0.2·(20+x) ≤ 0 → x ≥ 380.
  wc_punitive: { type: 'numeric',
    question: 'The CEO steals 100. With probability 80% the fraud goes undetected and the CEO keeps it. With probability 20% it is detected, the investor sues, and the CEO returns the 100, pays 20 in litigation costs, and pays punitive damages x on top. How large must x be to deter the CEO from stealing?',
    min: 0, max: 600, step: 20, correct: 380, answerLabel: 'x* = 380' },
  wc_why_still_crime: { type: 'text',
    question: 'Tort law with punitive damages is enough to deter fraud. Why is fraud still a criminal offense?',
    placeholder: 'your reason…' },
  wc_why_no_sue: { type: 'text',
    question: 'Investors did not sue Wirecard’s management. Why not?',
    placeholder: 'your reason…' },

  // ===== 1tort/6tort.org (Tort Law: Strict Liability) =====
  t6_damages: { type: 'poll',
    question: 'An investor had held 100 shares of Wirecard since 2017. In 2020 the stock price collapsed from €150 per share to €0. How much should the investor receive in damages?',
    options: [{ key: 'A', text: 'Less than €15,000' }, { key: 'B', text: '€15,000' }, { key: 'C', text: 'More than €15,000' }, { key: 'D', text: 'Impossible to know' }] },
  t6_auditor_verify: { type: 'poll',
    question: 'Assume the auditor must compensate the investor for an undetected fraud. How many bank accounts is it optimal for her to verify?',
    options: [{ key: 'A', text: 'Less than 21' }, { key: 'B', text: '21 (the socially optimal)' }, { key: 'C', text: 'More than 21' }] },
  t6_ft_response: { type: 'poll',
    question: 'An auditor of Wirecard learns that the Financial Times has found indications of fraud at Wirecard. Under strict liability, how would the auditor respond?',
    options: [{ key: 'A', text: 'Verifying more accounts' }, { key: 'B', text: 'The same number' }, { key: 'C', text: 'Fewer' }] },

  // ===== 1tort/7negligence.org (Tort Law: Negligence) =====
  t7_investor_10m: { type: 'poll', correct: 'C',
    explain: 'More — with €10 million at stake the expected loss from fraud is larger, so more research hours pay off.',
    question: 'Assume the investor considers to invest €10 million instead of €1 million. How many hours should the investor research the firm?',
    options: [{ key: 'A', text: 'Fewer hours' }, { key: 'B', text: 'The same hours' }, { key: 'C', text: 'More hours' }] },
  t7_investor_strict: { type: 'poll', correct: 'A',
    explain: 'Fewer — in fact zero. Perfect compensation makes the investor whole for any loss, so research is pure cost.',
    question: 'Assume strict liability: the auditor compensates the investor for any undetected fraud. How many hours will the investor research the firm?',
    options: [{ key: 'A', text: 'Fewer than x*<sub>v</sub> hours' }, { key: 'B', text: 'x*<sub>v</sub> hours' }, { key: 'C', text: 'More than x*<sub>v</sub> hours' }] },
  t7_auditor_neg: { type: 'poll', correct: 'B',
    explain: 'x* — verifying x* accounts already avoids liability at least cost, so she has no reason to verify more or fewer.',
    question: 'How many accounts will the auditor verify under this negligence rule?',
    options: [{ key: 'A', text: 'Less than x*' }, { key: 'B', text: 'x*' }, { key: 'C', text: 'More than x*' }] },
  t7_investor_neg: { type: 'poll', correct: 'B',
    explain: 'x*<sub>v</sub> — the auditor meets the standard and is not liable, so the investor bears the full loss A, internalizes it, and picks the efficient x*<sub>v</sub>.',
    question: 'How many hours will the investor research under this negligence rule?',
    options: [{ key: 'A', text: 'Less than x*<sub>v</sub>' }, { key: 'B', text: 'x*<sub>v</sub>' }, { key: 'C', text: 'More than x*<sub>v</sub>' }] },
  t7_strict_liability: { type: 'poll',
    question: 'Should there be strict liability for auditors?',
    options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }] },

  // ===== 1tort/5auditing.org (Auditing) =====
  // Numeric PREDICT for the auditing_sampling widget: how many accounts to get the
  // fraud risk below the 1% standard? With prior 5%, fake 20%, the answer is ~7-8.
  t5_predict_verify: { type: 'numeric',
    question: 'A firm claims €1 billion spread equally across 1,000 bank accounts. You are considering investing €1 million. 5% of firms are frauds, and a fraudulent firm has 20% fake accounts (honest firms have none). Verifying an account costs €100. How many bank accounts should you verify?',
    min: 0, max: 1000, step: 1, correct: 8, answerLabel: 'n* ≈ 8', logScale: true },
  t5_andersen: { type: 'poll',
    question: 'Would this business strategy work? (Arthur Andersen gives unqualified audits as long as the firm spends $1 million on Andersen consultant services)',
    options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }, { key: 'C', text: 'Maybe' }] },
  t5_detect_fraud: { type: 'text',
    question: 'How would you uncover the fraud if you were Wirecard\'s auditor?',
    placeholder: 'which figures would you check, and how…' },
  t5_verify_count: { type: 'poll',
    question: 'Wirecard claims it has €1.4 billion in cash spread equally across 1,000 bank accounts. How many accounts should an auditor verify?',
    options: [{ key: 'A', text: '5' }, { key: 'B', text: '10' }, { key: 'C', text: '50' }, { key: 'D', text: '100' }, { key: 'E', text: '500' }, { key: 'F', text: '1000' }] },
  t5_one_real: { type: 'poll',
    question: 'You verify one bank account which turns out to be real. How sure are you that the firm is not a fraud?',
    options: [{ key: 'A', text: '95%' }, { key: 'B', text: '96%' }, { key: 'C', text: '97%' }, { key: 'D', text: '98%' }, { key: 'E', text: '99%' }, { key: 'F', text: '100%' }] },
  t5_10m: { type: 'poll',
    question: 'Assume investors consider investing €10 million instead of €1 million. How many accounts should you verify?',
    options: [{ key: 'A', text: 'Fewer' }, { key: 'B', text: 'The same number' }, { key: 'C', text: 'More' }] },
  t5_cost50: { type: 'poll',
    question: 'Assume the cost of verifying accounts decrease to €50. How many accounts should you verify?',
    options: [{ key: 'A', text: 'Fewer' }, { key: 'B', text: 'The same' }, { key: 'C', text: 'More' }] },
  t5_1pct: { type: 'poll',
    question: 'Only 1% of firms are fraudulent firms instead of 5%. How many accounts should you verify?',
    options: [{ key: 'A', text: 'Fewer' }, { key: 'B', text: 'The same number' }, { key: 'C', text: 'More' }] },
  t5_25fake: { type: 'poll',
    question: 'Fraudulent firms have 25% of accounts fake instead of 20%. How many accounts should you verify?',
    options: [{ key: 'A', text: 'Fewer' }, { key: 'B', text: 'The same number' }, { key: 'C', text: 'More' }] },
  t5_found_fake: { type: 'poll',
    question: 'You find one fake account among the 21 you tried to verify. What should you do?',
    options: [{ key: 'A', text: 'Write an adverse audit opinion' }, { key: 'B', text: 'Tell firm to remove €1 million from its declared assets and write an unqualified opinion' }, { key: 'C', text: 'Audit more accounts' }] },

  // ===== Damages flip — hold the but-for world explicit (Session 3, tort.html) =====
  t6_damages_butfor: { type: 'poll',
    question: 'Same investor (100 shares, price €150→€0). But suppose that even with a correct EY audit, Wirecard would have fallen to €50 for unrelated business reasons. Now how much should EY pay in damages?',
    options: [{ key: 'A', text: 'Less than before' }, { key: 'B', text: 'The same' }, { key: 'C', text: 'More' }, { key: 'D', text: 'Nothing' }] },

  // ===== Cartel deterrence → leniency race (Session 12, competition.html; anchor: asfaltkartellet) =====
  cmp_cartel_deter: { type: 'poll',
    question: 'Two firms run a cartel earning €200m in extra profit. If caught (probability 30%) each pays a €300m fine. Purely on expected value, does the fine deter the cartel?',
    options: [{ key: 'A', text: 'Yes — expected fine exceeds the gain' }, { key: 'B', text: 'No — expected fine is below the gain' }, { key: 'C', text: 'Impossible to say' }] },
  cmp_leniency_race: { type: 'poll',
    question: 'Now suppose the FIRST firm to confess pays nothing, while the other pays the full fine. You are one of the two firms. What do you do?',
    options: [{ key: 'A', text: 'Stay in the cartel, say nothing' }, { key: 'B', text: 'Confess first' }, { key: 'C', text: 'Depends what I think the other will do' }] },

  // ===== Grocery opener — predict (Session 12, competition.html; anchor: KT-2024-4V). Resolved at the information-exchange slide. =====
  cmp_grocery_fair: { type: 'poll',
    question: 'The three grocery chains were fined ~4.9bn kr for collecting each other’s prices — with no agreement to fix prices. Is the fine fair?',
    options: [{ key: 'A', text: 'Yes — sharing prices lets rivals coordinate and keep prices high' }, { key: 'B', text: 'No — more price information helps consumers; this is harmless' }, { key: 'C', text: 'Only if it can be shown that prices actually rose' }, { key: 'D', text: 'Not sure' }] },

  // ===== Google opener — predict (Session 13, competition2.html; anchor: Google Shopping). Resolved at the self-preferencing slide. =====
  cmp_google_abuse: { type: 'poll',
    question: 'Google put its own shopping box on top of search and demoted rival comparison sites. Abuse of dominance, or just competition?',
    options: [{ key: 'A', text: 'Abuse — it uses its search dominance to squeeze out rivals' }, { key: 'B', text: 'Just competition — every firm promotes its own products' }, { key: 'C', text: 'Only if rivals are actually foreclosed and consumers harmed' }, { key: 'D', text: 'Not sure' }] },

  // ===== Natural-monopoly predict (Session 13, competition2.html; anchor: electricity grid / Statnett). Resolved at the natural-monopoly slide. =====
  cmp_grid_natmon: { type: 'poll',
    question: 'Everywhere else in this lecture, more rivalry disciplines prices. Should we let a competitor build a rival national electricity grid to bring competition to the grid?',
    options: [{ key: 'A', text: 'Yes — a competing grid would discipline prices like any other market' }, { key: 'B', text: 'No — one grid is cheaper than two; a rival just duplicates the cost' }, { key: 'C', text: 'No — but then the single grid must be regulated instead' }, { key: 'D', text: 'Not sure' }] },

  // ===== Opener: why antitrust at all? (asphalt cartel; static-harm motivation — dynamics/leniency → ELE) =====
  cmp_asphalt_why: { type: 'text', multi: true,
    question: 'Two firms secretly agree to carve up the market and stop bidding against each other. Why should the law make this illegal?' },

  // ===== Ski Taxi joint bid (Art 101 restriction by object) — free text =====
  cmp_taxi_joint_bid: { type: 'text', multi: true,
    question: 'Two taxi firms submit a single joint tender through a jointly-owned company. Under which conditions does this reduce competition?' },

  // ===== Ford/VW production JV (Art 101(3) efficiency defence) — free text =====
  cmp_ford_vw_jv: { type: 'text', multi: true,
    question: 'Ford and VW jointly build one car, sold under rival badges. Which factors determine whether this should be allowed?' },

  // ===== Gravel joint venture — the joint-market-power dial (Session 13, competition.html; Art 101 by-effect) =====
  // MC surfaces the "it depends" intuition; the choicetext then extracts the condition (how many other gravel pits = joint market power).
  cmp_gravel_restrict: { type: 'poll',
    question: 'Two gravel pits selling identical gravel form a joint sales venture and sell together at the same price. Does this restrict competition?',
    options: [{ key: 'A', text: 'Yes' },
              { key: 'B', text: 'No' },
              { key: 'C', text: 'It depends' }] },
  cmp_gravel_when: { type: 'choicetext', multi: true,
    question: 'When does the joint venture actually lower competition — and when not?',
    desc: 'Pick a side and give the condition in one line.',
    options: [{ key: 'A', text: 'It lowers competition' },
              { key: 'B', text: 'It does not' }] },
}

// ===== limits_private_ordering.html (ch-14 leietaker) =====
// for-against: collect the case for each side. Neutral colours — the deck argues both honestly.
window.POLLS.lpo_rentcap = { type: 'choicetext', multi: true,
  question: 'Should the state set a maximum rent (makspris)?',
  desc: 'Write one argument, pick a side, send — several on each side welcome.',
  options: [{ key: 'A', text: 'For a cap', color: 'bar' },
            { key: 'B', text: 'Against a cap', color: 'accent3' }] }
window.POLLS.lpo_whatswrong = { type: 'text',
  question: 'That argument sounds airtight — where does it break?',
  placeholder: 'the crack you see…' }
window.POLLS.lpo_whyvote = { type: 'text',
  question: 'One argument — for the cap, or against it?',
  placeholder: 'for or against…' }
window.POLLS.lpo_whyhigh = { type: 'text',
  question: 'Why do you think rents are so high?',
  placeholder: 'your reason…' }
// for-against: the sitting-tenant rule (cap on rent rises for an existing tenant).
window.POLLS.lpo_sitting_args = { type: 'choicetext', multi: true,
  question: 'Should the law limit how much the rent can rise for a sitting tenant?',
  desc: 'Write one argument, pick a side, send — several on each side welcome.',
  options: [{ key: 'A', text: 'For the rule', color: 'bar' },
            { key: 'B', text: 'Against the rule', color: 'accent3' }] }
window.POLLS.lpo_intervene_family = { type: 'poll',
  question: 'A lease lets the landlord raise rent to “market rate” each year. Should the law limit that clause — for a family renting a flat?',
  options: [{ key: 'A', text: 'Intervene' }, { key: 'B', text: 'Leave it' }] }
window.POLLS.lpo_airbnb = { type: 'quiz',
  question: 'A city bans Airbnb-style short lets. The strongest justification is…',
  options: [{ key: 'A', text: 'Too expensive for locals' }, { key: 'B', text: "Neighbours bear noise/turnover they didn't consent to" }, { key: 'C', text: "Tourists don't understand what they're signing" }, { key: 'D', text: 'Landlords earn too much' }],
  correct: 'B',
  explain: 'Host and guest both gain; the <em>neighbours</em> bear noise they never agreed to — a third-party externality, which justifies intervention even between sophisticated parties. Tourists not grasping the terms (C) is a weak concern — short lets are simple, standardized contracts. Higher local rents (A) and landlord profits (D) are transfers, not resource costs — they can still raise distributive concerns, but tax and benefits handle those better than a ban.' }
window.POLLS.lpo_distrib = { type: 'poll',
  question: 'The main reason to cap rents is to transfer money from wealthy landlords to struggling tenants. Agree?',
  options: [{ key: 'A', text: 'Strongly agree' }, { key: 'B', text: 'Agree' }, { key: 'C', text: 'Disagree' }, { key: 'D', text: 'Strongly disagree' }] }
window.POLLS.lpo_cap_vs_cash = { type: 'poll',
  question: 'Same public cost — which helps low-income renters more?',
  options: [{ key: 'A', text: 'Cap rents' }, { key: 'B', text: 'Pay housing benefit (bostøtte) directly' }, { key: 'C', text: 'Not sure' }] }
window.POLLS.lpo_extension = { type: 'choicetext', multi: true,
  question: 'Should tenants have a right to demand their lease be extended (forlengelsesrett)?',
  desc: 'Write one argument, pick a side, send — several on each side welcome.',
  options: [{ key: 'A', text: 'For the right', color: 'bar' },
            { key: 'B', text: 'Against', color: 'accent3' }] }
window.POLLS.lpo_agent = { type: 'poll',
  question: 'A firm fires its sales agent after years building a customer base the firm keeps; the law gives non-waivable goodwill compensation. Justified — even though both are businesses?',
  options: [{ key: 'A', text: 'Yes' }, { key: 'B', text: 'No' }] }
window.POLLS.lpo_discriminate = { type: 'quiz',
  question: 'Which is better justified?',
  options: [{ key: 'A', text: 'A market-wide cap on rents for everyone' }, { key: 'B', text: 'Barring rent hikes on a sitting tenant' }, { key: 'C', text: 'Both' }, { key: 'D', text: 'Neither' }],
  correct: 'B',
  explain: 'A market-wide cap on the level fixes no market failure — it just prices below market, causing shortage and misallocation. Barring hikes on a <em>sitting</em> tenant targets a real hold-up (the tenant is locked in after moving), so it is defensible — weighed against its supply cost.' }
window.POLLS.lpo_rentcap_end = { type: 'poll',
  question: 'Should the state set a maximum rent — e.g. a legal cap per m² (Paris-style), or makspris in pressure areas (Rødt)?',
  options: [{ key: 'A', text: 'Good idea' }, { key: 'B', text: 'Bad idea' }, { key: 'C', text: 'Depends' }] }
window.POLLS.lpo_onequestion = { type: 'quiz',
  question: 'To decide whether to override any contract term, if you could ask ONE question, which?',
  options: [{ key: 'A', text: 'Is it unfair?' }, { key: 'B', text: 'Could the disadvantaged party have protected itself — and is anyone else affected?' }, { key: 'C', text: 'Who makes more money?' }, { key: 'D', text: 'Is it a standard clause?' }],
  correct: 'B',
  explain: 'The two efficiency tests in one: could the disadvantaged party have protected itself (sophistication / meaningful consent), and is anyone else affected (third-party harm)? "Is it unfair?" (A) or "who earns more?" (C) are distribution questions — handle those with taxes and transfers, not by rewriting the contract.' }
window.POLLS.lpo_solution = { type: 'text',
  question: 'The tenant is locked in and can be gouged at renewal. What is the right solution?',
  placeholder: 'your fix…' }
window.POLLS.lpo_why_intervene = { type: 'text',
  question: 'If the parties can write limits on rent increases into the contract themselves — why might the state still need to step in?',
  placeholder: 'an argument to intervene…' }
window.POLLS.lpo_intervene_justification = { type: 'quiz',
  question: 'What is the strongest justification for the state to step into the residential rental market?',
  options: [{ key: 'A', text: 'Renters are locked in once they have moved, and can be squeezed' },
            { key: 'B', text: 'Renters may not fully understand the lease they sign' },
            { key: 'C', text: 'The lease can impose costs on third parties (e.g. neighbours)' },
            { key: 'D', text: 'Market rents are simply too high for many households' }],
  correct: 'B',
  explain: 'If both sides understood the lease, they would write the efficient protections in themselves — as commercial parties do. Lock-in and third-party harms are real, but a sophisticated tenant could bargain around lock-in; only the <em>understanding gap</em> makes a mandatory rule necessary. (High rents are a redistribution concern — better met with bostøtte than by rewriting the contract.)' }

// ===== Problem Set 2 (Contracts I — ArcticAI / NordVentures) in-class hints deck =====
// Free-text polls, one per PS2 question. Each stem carries the FULL question so a
// student reading it on their phone has everything. multi (default) collects every
// Send, so one person can contribute several factors/arguments. Text tracks
// problem_sets/2contract.org; hint arc tracks 2contract_slides_Qs.org.
window.POLLS.ps2_q1 = { type: 'text',
  question: 'Which factors determine how much capital Ingrid should raise?',
  placeholder: 'a factor…' }
window.POLLS.ps2_q2 = { type: 'text',
  question: 'Should Ingrid accept NordVentures’ demand for majority board control?',
  placeholder: 'your argument…' }
window.POLLS.ps2_q3 = { type: 'text',
  question: 'Should the state ban or restrict non-compete clauses?',
  placeholder: 'an argument…' }

// ===== Problem Set 3 (Corporate Governance — ch 17–19) in-class hints deck =====
// Free-text polls, one per PS3 question/subpart. Each stem carries the question so a
// student reading it on their phone has everything. multi (default) collects every
// Send, so one person can contribute several factors/arguments. Text tracks
// problem_sets/3corpgov.org; framework hints track 3corpgov_solution.org.
window.POLLS.ps3_q1 = { type: 'text',
  question: 'Should Sofie build the central kitchen inside Sofies Kaffe, or in a separate company she controls? What determines the answer?',
  placeholder: 'a factor…' }
window.POLLS.ps3_q2a = { type: 'text',
  question: 'Should the board have been allowed to raise capital this way — and why does the law give pre-emption rights?',
  placeholder: 'your argument…' }
window.POLLS.ps3_q2b = { type: 'text',
  question: 'Should the law make a repair offering mandatory after every directed issue, or keep the current regime?',
  placeholder: 'an argument…' }
window.POLLS.ps3_q3a = { type: 'text',
  question: 'Should the bank agree to the debt-for-equity restructuring, or push to liquidate the airline?',
  placeholder: 'a factor…' }
window.POLLS.ps3_q3b = { type: 'text',
  question: 'Which event should trigger the automatic conversion clause — and what determines the answer?',
  placeholder: 'your argument…' }

// ===== Problem Set 4 (Competition — Art 101) in-class hints deck =====
// Free-text polls, one per PS4 question. Each stem carries the question so a student
// reading it on their phone has everything. multi (default) collects every Send, so
// one person can contribute several factors/arguments. Text tracks
// problem_sets/4competition.org; framework hints track the canonical book questions
// book/questions/competition/{price_parity_eq2,shelf_space_eq3}.org.
window.POLLS.ps4_q1 = { type: 'text',
  question: 'Which clause, if either, restricts competition unlawfully — the narrow (A) or the wide (B)? What determines the answer?',
  placeholder: 'a factor…' }
window.POLLS.ps4_q2 = { type: 'text',
  question: 'Should the shelf-space agreement between Tine and Rema be allowed? What determines the answer?',
  placeholder: 'a factor…' }
