;;; book-config.el --- per-book config for the shared book toolkit

;; Per-question solution gating: when on, a question carrying
;; `#+PROPERTY: release YYYY-MM-DD' shows its prompt but omits the
;; good-answer/example-solution from the HTML until that date. Questions
;; without a release date always show their solution.
(setq exam-solution-gate t)

(setq exam-chapter-number-map
      '(("^criminal-law"        . "11")
        ("^tort-law"            . "12")
        ("^why-contracts"       . "13")
        ("^limits"              . "14")
        ("^designing-contracts" . "15")
        ("^why-corporations"    . "16")
        ("^controlling-owner"   . "17")
        ("^debt-distress"       . "18")
        ("^competition"         . "19")))
