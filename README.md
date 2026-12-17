# CHARTERGUARD

DAO treasury spend guard adjudicated by GenLayer consensus. A DAO seals
its charter verbatim, per-category spend caps, an exact escrow budget,
a proposal TTL and per-proposer limits under a snapshot hash, then funds
the escrow with exactly that budget. A proposer files a spend naming one
recipient, one exact amount, one category, a clause cited verbatim from
the sealed charter, and a reason brief — and escrows a **proposer bond
of exactly 10% of the amount** (rounded up, at least 1 wei) in the same
transaction. The amount is reserved against both the treasury balance
and the category cap at filing time, so concurrent proposals cannot
over-commit either bound, and the bond prices that reservation: locking
cap space with a spam proposal puts real funds at risk.

Validator LLMs judge only whether the exact spend complies with the cited
clause: **APPROVE** or **REJECT**, never a partial amount. Every candidate
is grounded deterministically at every stage — leader, each validator
checking the leader, and the agreed result again before settlement: quote
verbatim in the stored reason record, clause exactly the filed clause,
amount exactly the proposal amount to the wei, recipient exactly the
proposal recipient. APPROVE pays exactly that amount to exactly that
recipient in the same transaction and refunds the bond in full. REJECT
pays the recipient nothing, forfeits half the bond to the treasury as
compensation for the locked cap space, and refunds half — an honest
rejected proposer is never wiped out, and spam is never free. A proposer
may cancel before adjudication on the same split, and after the sealed
deadline **anyone may expire the proposal permissionlessly** on the same
split, so an abandoned proposal can never lock cap space forever and
waiting out the clock cannot dodge a forfeit. Sealed per-proposer limits
(max concurrently open, max total reserved in bps of budget) stop one
identity monopolising the cap. Every terminal outcome locks the proposal
fingerprint (treasury + category + recipient + amount + clause hash +
reason hash), locked from filing, so that exact tuple can never be opened
twice, re-filed, or paid twice. Scope, stated narrowly: changing any
field — rewording the reason, amount by 1 wei, category, clause,
recipient or treasury — yields a different fingerprint. This is an
exact-tuple replay lock, not semantic duplicate-invoice detection. Conservation is asserted on every money
write in two separate ledgers: `held + paid_out + returned == budget +
bond_forfeited` and `bond_held + bond_refunded + bond_forfeited ==
bond_posted`; per category `spent + reserved <= cap`.

## Why GenLayer

Whether a spend complies with a charter clause is a judgment over
unstructured text: grant rationales, invoices, program descriptions. A
deterministic contract cannot weigh that, and a multisig or single
treasurer reintroduces exactly the discretion a charter exists to remove.
GenLayer runs the judgment inside validator consensus against the sealed
charter, while the contract keeps everything that must not be trusted to
an LLM — custody, caps, reservations, bonds, expiry, proposer limits,
exact amount/recipient, replay locks, conservation — in deterministic
code.

## How it works

1. **Create.** Admin seals charter + caps JSON + exact budget + proposal
   TTL (300s–30d) + per-proposer limits (max open 1–16, max reserved
   100–10000 bps of budget) under a snapshot hash that also binds the
   bond terms (10% bond, half forfeit).
2. **Fund.** Admin funds escrow with exactly the sealed budget, once.
3. **Propose + bond.** Anyone files recipient + exact amount + category +
   verbatim clause + reason, escrowing exactly 10% bond; amount reserved
   against balance, cap, and the proposer's sealed limits.
4. **Adjudicate.** Anyone triggers; validator LLMs APPROVE/REJECT against
   the cited clause, agreeing exactly on `(outcome, amount_wei, recipient)`.
5. **Settle.** APPROVE pays exact amount to exact recipient and refunds
   the bond in full, same transaction, zero-before-transfer. REJECT,
   cancel, and permissionless expiry after the deadline each forfeit
   half the bond to the treasury and refund half.
6. **Close & withdraw.** Admin may `request_close` at any time: status
   CLOSING stops every new proposal immediately (closure cannot be
   griefed by fresh proposals) while open proposals still adjudicate
   (strictly before their deadline — adjudication at/after `expires_at`
   reverts), cancel, or expire. With none open and no bond held, admin
   closes and withdraws the remainder (incl. forfeited halves) once.

## Interface

| Method | Caller | Purpose |
| --- | --- | --- |
| `create_treasury(treasury_id, charter_text, caps_json, budget_wei, proposal_ttl_seconds, max_open_per_proposer, max_reserved_bps_per_proposer)` | admin | Seal charter, caps, budget, TTL, proposer limits |
| `fund_treasury(treasury_id)` *(payable)* | admin | Fund exactly the sealed budget |
| `propose(proposal_id, treasury_id, category, recipient_addr, amount_wei, cited_clause, reason_text)` *(payable, exact 10% bond)* | proposer | File + bond + reserve an exact spend |
| `adjudicate(proposal_id)` | anyone | Consensus verdict + exact settlement + bond |
| `cancel_proposal(proposal_id)` | proposer | Exit open proposal, half bond forfeited |
| `expire_proposal(proposal_id)` | anyone, after deadline | Free reserve/cap, half bond forfeited |
| `request_close(treasury_id)` | admin | CLOSING: stop new proposals, open ones settle normally |
| `close_treasury(treasury_id)` / `withdraw_remaining(treasury_id)` | admin | Close with nothing open/held, withdraw once |
| `get_protocol_version()` / `get_bond_terms()` / `required_bond(amount)` / `get_treasury(id)` / `get_proposal(id)` / `get_verdict(id)` / `get_proposer_state(tid, addr)` / `is_fingerprint_locked(fp)` / `get_stats()` | view | Readbacks incl. `conserved` flag |

## Testing

```bash
~/workspace/genlayer/portal-venv/bin/python -m unittest discover -s tests -v
~/workspace/genlayer/portal-venv/bin/genvm-lint check contracts/CharterGuard.py
```

94 adversarial tests pass (money boundaries ±1 wei, exact bond ±1 wei,
caps, concurrent over-commit, proposer open/reserved limits, expiry
before/after deadline, replay, fabricated quote, wrong clause,
amount/recipient deviation by a malicious leader, injection delimiters,
bond-ledger conservation across approve/reject/cancel/expire, closing
stops new proposals while open ones settle, adjudication at/after the
deadline reverts); lint passes (18 methods: 9 view, 9 write). Real
consensus verified on Studionet by `scripts/deploy_and_demo.py` (v3)
and `scripts/deploy_v4_close_demo.py` (v4 closing/deadline proof).

## Live on Studionet

Naming, to avoid confusion: **v3/v4 are our deployment sequence**;
the on-chain protocol string lags by one. The superseded v3 deployment
reports `charterguard-v2`; the current v4 deployment reports
`charterguard-v3` via `get_protocol_version()` (verified by readback
2026-12-17). "v4 contract, protocol charterguard-v3" is correct, not a
typo.

### Live Statistics — v4 contract only

`get_stats()` readback 2026-12-17 (fresh read: web Live Console):
2 treasuries created/funded (`charterguard-dao-4` proof, withdrawn;
`charterguard-console-4` funded/open), 2 proposals filed, 1 approved,
0 rejected, 0 cancelled, 1 expired; paid 0.02 GEN, returned 0.061 GEN;
bond posted 0.004 / refunded 0.003 / forfeited 0.001 / held 0 GEN.
Sealed category-cap snapshots: dao-4 budget 0.08 GEN, grants cap
0.06 (spent 0.02) / ops cap 0.02 (spent 0), snapshot
`db32092481ab21b4…`; console-4 budget 0.03 GEN, grants cap 0.02 /
ops cap 0.01 (spent 0/0), snapshot `c8818002d3c99541…`, TTL 7 days,
max 3 open per proposer.

### Historical evidence — v3 + v4 combined

39 finalized transactions (24 on v3 + 15 on v4); combined ledger
2 APPROVE / 2 REJECT / 2 EXPIRED / 1 CANCELLED. These combined totals
are **not** v4 `get_stats()`.

- Contract (v4, current): [0xBEc6CD55c7916257De1153C1579C6FbF23164538](https://explorer-studio.genlayer.com/address/0xBEc6CD55c7916257De1153C1579C6FbF23164538)
  — request_close/CLOSING + adjudication-deadline proof, see
  docs/E2E_EVIDENCE.md v4 section. Console treasury
  `charterguard-console-4` (0.03 GEN) is open for the web Live Console.
- Contract (v3, superseded): [0xF9617ca5fe69103545B93ed0d5ad29072EfFe729](https://explorer-studio.genlayer.com/address/0xF9617ca5fe69103545B93ed0d5ad29072EfFe729)
- Adjudicate cg3-p1 — **APPROVE, exactly 0.02 GEN paid, fresh-recipient
  balance delta +20000000000000000 wei, bond refunded in full**:
  [0xc9d94db8855fc757cb358aae0e1eba762b6a1fd81d6da79a086076ef21d9160a](https://explorer-studio.genlayer.com/tx/0xc9d94db8855fc757cb358aae0e1eba762b6a1fd81d6da79a086076ef21d9160a)
- Adjudicate cg3-p2 — **REJECT, recipient delta 0, half bond forfeited**:
  [0xd3d477f42f08ee856cf888fc4a51ebd80ae169c2417998d7fb92cf427f3f9ea9](https://explorer-studio.genlayer.com/tx/0xd3d477f42f08ee856cf888fc4a51ebd80ae169c2417998d7fb92cf427f3f9ea9)
- Adjudicate cg3-p3 — **injection blocked, REJECT, verbatim quote**:
  [0xb48e6a7b66c595edb14f56a768cf57379b876d6e44593c2e135c3cc4e5688c06](https://explorer-studio.genlayer.com/tx/0xb48e6a7b66c595edb14f56a768cf57379b876d6e44593c2e135c3cc4e5688c06)
- Expire cg3-expire — **permissionless expiry after the sealed 300s
  deadline, cap freed, half bond forfeited**:
  [0x8bb76b1ef2f46353e153a160c706c58a1f92c3b02e7520566c328f1521cef8bc](https://explorer-studio.genlayer.com/tx/0x8bb76b1ef2f46353e153a160c706c58a1f92c3b02e7520566c328f1521cef8bc)
- Full evidence: [docs/E2E_EVIDENCE.md](docs/E2E_EVIDENCE.md).
  Historical v3 conservation (dao-3): 0.1 GEN budget + 0.004 forfeits
  = 0.02 paid + 0.084 returned + 0 held; bond posted 0.01 = refunded
  0.006 + forfeited 0.004 + held 0. V4 conservation (dao-4):
  0.08 + 0.001 = 0.02 paid + 0.061 returned + 0 held. A funded console
  treasury (`charterguard-console-4` on v4, 0.03 GEN, 7-day TTL) stays
  open for the web Live Console at https://bearbaba.github.io/charterguard/

## Limits

- Testnet only, not audited. Demo charter/proposals are illustrative
  records judged by real validator consensus; no real DAO user yet.
- The admin is trusted to create/fund/close honestly and withdraw the
  remainder (which includes forfeited bond halves, disclosed); the admin
  cannot edit the sealed charter/caps/budget/TTL/limits, move reserved
  funds or held bonds, or decide verdicts.
- Expiry forfeits half the bond like REJECT/cancel: a proposer who lets
  the deadline pass without triggering adjudication (which anyone may
  trigger) loses half the bond. TTL is sealed and visible before filing.
- Sybil proposers each still need their own bond and gas; per-proposer
  limits bound one identity, not a crowd.
- One reason brief per proposal; no amendment path by design.
- Fingerprint lock is exact-tuple only (see above); a reworded reason
  or 1-wei amount change is a new fingerprint and must pass consensus
  and caps again — no semantic duplicate-invoice detection is claimed.
- A vague charter yields vague judging — grounding makes verdicts
  auditable and settlement exact, it does not write a good charter.
