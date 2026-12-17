# CHARTERGUARD — Security

Threat model: a proposer (or a malicious consensus leader) tries to move
treasury funds outside the sealed charter — wrong amount, wrong
recipient, invented justification, over-cap spend, or the same invoice
twice. The admin is trusted only to create/fund/close a treasury and
withdraw the remainder after closing; the admin cannot edit the charter,
caps or budget after sealing, cannot adjudicate alone (anyone may
trigger, consensus decides), and cannot touch reserved or paid funds.

| Attack | Deterministic defence | Test |
| --- | --- | --- |
| Verdict amount ±1 wei | `_validate_candidate` requires `amount_wei == proposal amount` exactly, at leader, validator and pre-settlement stages | `test_malicious_leader_amount_plus_one_wei_blocked`, `..._minus_one_wei_blocked` |
| Recipient swap | verdict recipient must equal proposal recipient exactly (case-insensitive hex) | `test_malicious_leader_recipient_swap_blocked` |
| Fabricated quote | quote must be a nonempty exact substring of the stored reason record | `test_malicious_leader_fabricated_quote_blocked`, `test_honest_leader_fabricated_quote_never_settles` |
| Wrong/paraphrased clause | cited clause must be verbatim in sealed charter at filing; verdict clause must equal filed clause exactly | `test_clause_not_verbatim_rejected`, `test_clause_case_changed_rejected`, `test_malicious_leader_wrong_clause_blocked` |
| Over category cap | `spent + reserved <= cap` asserted on every save; filing reserves instantly | `test_amount_over_category_cap`, `test_concurrent_proposals_cannot_overcommit_cap`, `test_spent_counts_toward_cap_after_approve` |
| Over-commit balance | amount must fit `held - reserved` at filing | `test_concurrent_proposals_cannot_overcommit_balance` |
| Double-spend same invoice | fingerprint (treasury+category+recipient+amount+clause hash+reason hash) locked from filing, through REJECT and APPROVE | `test_duplicate_open_fingerprint_double_spend_blocked`, `test_rejected_fingerprint_cannot_refile`, `test_paid_fingerprint_cannot_be_paid_twice` |
| Replay adjudication/withdraw | status gates (`OPEN` once, `CLOSED` → `WITHDRAWN` once) | `test_adjudicate_replay_rejected`, `test_close_and_withdraw_exact_remainder_once` |
| Prompt injection | reason/charter wrapped in reserved delimiters; submissions containing them rejected; judge instructed to treat as data | `test_reason_delimiter_injection_rejected`, `test_charter_delimiter_injection_rejected`; live injection proposal in demo |
| Partial-amount drift | binary APPROVE/REJECT only; `PARTIAL` is an invalid outcome | `test_partial_outcome_not_a_thing` |
| Type confusion | bool/float/string amounts and caps rejected (`isinstance int`, not bool) | `test_cap_float_rejected`, `test_cap_bool_rejected`, `test_amount_as_string_rejected`, `test_amount_as_bool_rejected` |
| Validator disagreement | no settlement, proposal stays OPEN, reserve intact | `test_validator_disagreement_no_settlement` |
| Conservation break | `held + paid_out + returned == budget` and per-category cap conservation asserted in `_save_treasury` on every money write; zero-before-transfer | `test_full_conservation_across_treasuries` |

Honest limits: testnet only, not audited. The charter judgment itself is
an LLM consensus judgment — grounding makes verdicts auditable and
amount/recipient exact, but a vague charter still yields vague judging.
Proposers post no bond; spam resistance is the fingerprint lock plus
reservation (a spam proposal locks its own amount against the cap until
adjudicated, which anyone can trigger). One reason brief per proposal;
no amendment or cancellation path by design.
