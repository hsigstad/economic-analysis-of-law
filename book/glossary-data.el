;;; glossary-data.el --- Mapping from CUSTOM_IDs to glossary definitions

;; This file maps foundation concept CUSTOM_IDs to short tooltip definitions.
;; Definitions are extracted from book/foundations/glossary.org and condensed
;; to 1-2 sentences suitable for tooltips.

(defvar glossary-definitions
  '(;; Core foundation frameworks
    ("legal-incentives-model"
     "A framework for analyzing how legal rules affect behavior by comparing private benefits against expected sanctions (probability × magnitude).")

    ("self-enforcement"
     "Behavior disciplined through private mechanisms such as reputation and repeated interaction rather than formal legal sanctions.")

    ("self-enforcement-logic"
     "The mechanism by which future interaction value and reputation effects discipline current behavior without formal legal enforcement.")

    ("transaction-costs"
     "The costs of identifying trading partners, negotiating agreements, monitoring performance, and enforcing obligations.")

    ("information-verifiability"
     "Information that can be demonstrated to a court using admissible evidence and applied legal standards, as opposed to merely observable information.")

    ("market-power"
     "The ability of a firm or group of firms to profitably worsen the terms of exchange without losing enough customers to make such behavior unprofitable.")

    ("cba"
     "A structured method for evaluating legal rules by comparing expected benefits to expected costs, accounting for behavioral responses and enforcement costs.")

    ("cost-benefit-analysis"
     "A structured method for evaluating legal rules by comparing expected benefits to expected costs, accounting for behavioral responses and enforcement costs.")

    ;; CBA sub-sections
    ("cba-recipe"
     "A systematic approach for applying cost-benefit analysis: identify affected parties, enumerate outcomes, value consequences, and compare alternatives.")

    ("cba-pitfalls"
     "Common mistakes in cost-benefit analysis including ignoring behavioral responses, double-counting, confusing transfers with social costs, and omitting enforcement costs.")

    ;; Legal Incentives Model components
    ("three-levers"
     "Three mechanisms through which legal rules affect behavior: deterrence (ex ante incentives), compensation (ex post transfers), and screening (information revelation).")

    ("risk-aversion"
     "A preference for certain outcomes over uncertain ones with the same expected value. Risk-averse individuals value avoiding variability in outcomes.")

    ;; Information concepts
    ("adverse-selection-moral-hazard"
     "Information asymmetry about characteristics before a transaction (adverse selection) vs. about actions after a transaction when imperfectly observed (moral hazard).")

    ("asymmetric-information"
     "When one party knows something relevant that another party does not.")

    ("adverse-selection"
     "Information asymmetry about characteristics existing before a transaction, such as sellers knowing product quality better than buyers.")

    ("moral-hazard"
     "Information asymmetry about actions taken after a transaction when those actions are imperfectly observed, such as hidden effort or care.")

    ("observable"
     "Information that relevant parties can see or infer.")

    ("verifiable"
     "Information that can be demonstrated to a court using admissible evidence and applied legal standards.")

    ("disclosure"
     "Requiring one party to reveal information to another.")

    ("screening"
     "Designing choices that induce informed parties to reveal information through their behavior.")

    ("signaling"
     "Voluntarily taking a costly action to convey information. Credible when less costly for high-quality parties.")

    ;; Welfare and efficiency
    ("efficiency"
     "A rule or outcome is efficient if no alternative could generate higher total surplus (sum of benefits minus costs across all affected parties).")

    ("economic-surplus"
     "The sum of benefits minus costs across all affected parties.")

    ("externality"
     "Costs or benefits imposed on others that are not reflected in market prices or private payoffs. Legal rules often aim to internalize externalities.")

    ("internalization"
     "When a legal rule changes private incentives so that decision-makers bear costs they would otherwise impose on others, aligning private decisions with social costs.")

    ("internalize"
     "When a legal rule changes private incentives so that decision-makers bear costs they would otherwise impose on others, aligning private decisions with social costs.")

    ;; Enforcement and incentives
    ("sanction"
     "A legal or institutional consequence that affects an individual's payoff, including damages, fines, imprisonment, loss of employment, or reputational harm.")

    ("deterrence"
     "The influence of legal sanctions on behavior before harmful actions occur. Deterrence depends on both the magnitude of sanctions and the probability they are imposed.")

    ("expected-sanction"
     "The probability of a sanction multiplied by its magnitude: pS.")

    ("enforcement"
     "The process through which legal rules are applied, including detection, litigation, and adjudication.")

    ;; Transaction costs and Coase
    ("coasean-benchmark"
     "If transaction costs were zero, parties would bargain to efficient outcomes regardless of the initial allocation of rights. Used as a diagnostic tool to identify when legal rules matter.")

    ;; Market power concepts
    ("substitution"
     "The extent to which buyers view different products or suppliers as acceptable alternatives. Determines the strength of competitive pressure.")

    ("market-boundaries"
     "Product scope and geographic scope used to identify where competitive constraints come from.")

    ("unilateral-market-power"
     "Market power exercised by a single firm.")

    ("collective-market-power"
     "Market power arising when several firms coordinate behavior to weaken competitive pressure.")

    ("entry"
     "The ability of new firms to enter a market in response to profit opportunities. Limits the persistence of market power.")

    ;; Strategic interaction
    ("strategic-interaction"
     "Situations where each party's optimal action depends on the anticipated behavior of others.")

    ("backward-induction"
     "A method for analyzing sequential games by reasoning from the end backward to the beginning.")

    ("credible-threat"
     "A threat that is optimal to carry out when the time comes. Non-credible threats do not influence behavior.")

    ("nash-bargaining"
     "A framework for analyzing negotiated outcomes based on total surplus and parties' outside options.")

    ("outside-option"
     "The payoff a party receives if bargaining fails. Shapes bargaining power and negotiated terms.")

    ;; Private ordering
    ("reputation"
     "A summary of past behavior that affects access to future transactions.")

    ("relational-contract"
     "Informal agreements sustained by repeated interaction and relationship value, often more flexible than formal contracts.")

    ;; Core concepts
    ("law-and-economics"
     "An approach to legal analysis that uses economic theory to understand how legal rules affect behavior.")

    ("positive-analysis"
     "Understanding and predicting how people respond to legal rules. Example: How does a higher probability of detection affect criminal behavior?")

    ("normative-analysis"
     "Evaluating and designing legal rules. Example: Does a liability rule encourage socially desirable behavior?")
    )
  "Alist mapping CUSTOM_IDs to glossary definitions for tooltips.

Each entry is a cons cell (CUSTOM-ID . DEFINITION) where:
- CUSTOM-ID is the org-mode custom ID used in links (e.g., \"legal-incentives-model\")
- DEFINITION is a concise 1-2 sentence explanation suitable for tooltip display

These definitions are displayed as hover tooltips in HTML (desktop hover, mobile tap)
and PDF (hover annotations) when links to foundation concepts are encountered.")

(provide 'glossary-data)

;;; glossary-data.el ends here
