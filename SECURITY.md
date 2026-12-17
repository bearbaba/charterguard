# CHARTERGUARD — Security

Threat model: a proposer (or a malicious consensus leader) tries to move
treasury funds outside the sealed charter — wrong amount, wrong
recipient, invented justification, over-cap spend, or the exact same spend tuple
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
| Exact-tuple replay | fingerprint (treasury+category+recipient+amount+clause hash+reason hash) locked from filing, through REJECT and APPROVE. Narrow scope: changing any field (reason wording, amount by 1 wei, category, clause, recipient, treasury) is a different fingerprint — not semantic duplicate-invoice detection | `test_duplicate_open_fingerprint_double_spend_blocked`, `test_rejected_fingerprint_cannot_refile`, `test_paid_fingerprint_cannot_be_paid_twice` |
| Replay adjudication/withdraw | status gates (`OPEN` once, `CLOSED` → `WITHDRAWN` once) | `test_adjudicate_replay_rejected`, `test_close_and_withdraw_exact_remainder_once` |
| Prompt injection | reason/charter wrapped in reserved delimiters; submissions containing them rejected; judge instructed to treat as data | `test_reason_delimiter_injection_rejected`, `test_charter_delimiter_injection_rejected`; live injection proposal in demo |
| Partial-amount drift | binary APPROVE/REJECT only; `PARTIAL` is an invalid outcome | `test_partial_outcome_not_a_thing` |
| Type confusion | bool/float/string amounts and caps rejected (`isinstance int`, not bool) | `test_cap_float_rejected`, `test_cap_bool_rejected`, `test_amount_as_string_rejected`, `test_amount_as_bool_rejected` |
| Validator disagreement | no settlement, proposal stays OPEN, reserve intact | `test_validator_disagreement_no_settlement` |
| Conservation break | `held + paid_out + returned == budget + bond_forfeited`, bond ledger `bond_held + bond_refunded + bond_forfeited == bond_posted`, and per-category cap conservation asserted in `_save_treasury` on every money write; zero-before-transfer | `test_full_conservation_across_treasuries`, `test_mixed_bond_ledger_conservation` |
| Spam proposal locks cap space for free | proposer bond of exactly 10% of the amount (rounded up, ≥1 wei) escrowed at filing in a separate ledger that never inflates held/cap room; APPROVE refunds it in full, REJECT/cancel forfeits half to the treasury and refunds half | `test_spam_locking_full_cap_costs_bond_at_risk`, `test_propose_without_bond_rejected_no_reserve` |
| Bond under/overpayment | exact-bond zero tolerance: bond−1 wei and bond+1 wei both revert, no reserve and no bond posted | `test_bond_minus_one_wei_rejected`, `test_bond_plus_one_wei_rejected_not_trapped` |
| Cancel-and-refile griefing | cancel uses the same half-forfeit split as REJECT and the fingerprint stays locked; only the proposer may cancel, only while OPEN | `test_cancelled_fingerprint_locked_and_no_adjudicate_or_recancel`, `test_cancel_only_by_proposer` |
| Abandoned proposal locks cap forever | sealed proposal TTL (300s–30d); after the deadline anyone may `expire_proposal` permissionlessly — reserve/cap freed, bond half forfeited / half refunded, fingerprint locked; early expiry reverts | `test_expire_permissionless_frees_cap_and_splits_bond`, `test_expire_before_deadline_rejected_nothing_changes` |
| Waiting out the clock to dodge a REJECT forfeit | expiry uses the same half-forfeit split as REJECT/cancel; the proposer can always trigger adjudication themselves before the deadline | `test_expired_fingerprint_locked_no_replay_paths` |
| One proposer monopolises the cap | sealed per-proposer limits in the snapshot: max concurrently open proposals (1–16) and max total reserved (100–10000 bps of budget), tracked per treasury and released on every terminal path | `test_max_open_per_proposer_enforced`, `test_max_reserved_per_proposer_single_and_cumulative`, `test_proposer_limit_is_per_treasury` |
| Closure griefed by fresh proposals | `request_close` → CLOSING stops new proposals immediately; open proposals still adjudicate/cancel/expire, then close/withdraw | `test_request_close_stops_new_proposals_open_one_still_settles`, `test_closing_then_expiry_then_close_withdraw` |
| Late adjudication dodging expiry split | `adjudicate` reverts at/after `expires_at`, checked before consensus and again before settlement | `test_adjudicate_at_expires_at_rejected_nothing_changes`, `test_adjudicate_after_expires_at_rejected`, `test_adjudicate_one_second_before_deadline_succeeds` |
| Bond trapped at closure | close/withdraw require `open_proposals == 0` and `bond_held == 0`; forfeited halves join held and leave only via the one-time remainder withdrawal | `test_withdraw_remainder_includes_forfeited_halves` |

Honest limits: testnet only, not audited. The charter judgment itself is
an LLM consensus judgment — grounding makes verdicts auditable and
amount/recipient exact, but a vague charter still yields vague judging.
Spam resistance is priced and bounded, not free: reserving cap space
requires a 10% bond at risk (half forfeited on REJECT/cancel/expire), on
top of the fingerprint lock, sealed per-proposer open/reserved limits,
and a sealed proposal TTL after which anyone can expire the proposal and
free the cap. Sybil identities still each need their own bond and gas,
and every terminal path except APPROVE burns half a bond. The forfeited half compensates the treasury and is withdrawable
by the admin as part of the remainder, which is disclosed rather than
hidden: the admin profits at most 5% of a rejected amount, while the
proposer always recovers at least half the bond. One reason brief per
proposal; no amendment path by design.
