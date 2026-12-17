# CHARTERGUARD

DAO treasury spend guard adjudicated by GenLayer consensus. A DAO seals
its charter verbatim, per-category spend caps and an exact escrow budget
under a snapshot hash, then funds the escrow with exactly that budget. A
proposer files a spend naming one recipient, one exact amount, one
category, a clause cited verbatim from the sealed charter, and a reason
brief. The amount is reserved against both the treasury balance and the
category cap at filing time, so concurrent proposals cannot over-commit
either bound.

Validator LLMs judge only whether the exact spend complies with the cited
clause: **APPROVE** or **REJECT**, never a partial amount. Every candidate
is grounded deterministically at every stage — leader, each validator
checking the leader, and the agreed result again before settlement: quote
verbatim in the stored reason record, clause exactly the filed clause,
amount exactly the proposal amount to the wei, recipient exactly the
proposal recipient. APPROVE pays exactly that amount to exactly that
recipient in the same transaction; REJECT pays nothing. Both outcomes
lock the proposal fingerprint (treasury + category + recipient + amount +
clause hash + reason hash), locked from filing, so the same invoice can
never be opened twice, re-filed after rejection, or paid twice.
Conservation — `held + paid_out + returned == budget`, and per category
`spent + reserved <= cap` — is asserted on every money write.

## Why GenLayer

Whether a spend complies with a charter clause is a judgment over
unstructured text: grant rationales, invoices, program descriptions. A
deterministic contract cannot weigh that, and a multisig or single
treasurer reintroduces exactly the discretion a charter exists to remove.
GenLayer runs the judgment inside validator consensus against the sealed
charter, while the contract keeps everything that must not be trusted to
an LLM — custody, caps, reservations, exact amount/recipient, replay
locks, conservation — in deterministic code.

## How it works

1. **Create.** Admin seals charter + caps JSON + exact budget (snapshot hash).
2. **Fund.** Admin funds escrow with exactly the sealed budget, once.
3. **Propose.** Anyone files recipient + exact amount + category +
   verbatim clause + reason; amount reserved against balance and cap.
4. **Adjudicate.** Anyone triggers; validator LLMs APPROVE/REJECT against
   the cited clause, agreeing exactly on `(outcome, amount_wei, recipient)`.
5. **Settle.** APPROVE pays exact amount to exact recipient same-tx,
   zero-before-transfer; REJECT releases the reserve, pays zero.
6. **Close & withdraw.** Admin closes with no open proposals, withdraws
   the remainder exactly once.

## Interface

| Method | Caller | Purpose |
| --- | --- | --- |
| `create_treasury(treasury_id, charter_text, caps_json, budget_wei)` | admin | Seal charter, caps, budget |
| `fund_treasury(treasury_id)` *(payable)* | admin | Fund exactly the sealed budget |
| `propose(proposal_id, treasury_id, category, recipient_addr, amount_wei, cited_clause, reason_text)` | proposer | File + reserve an exact spend |
| `adjudicate(proposal_id)` | anyone | Consensus verdict + exact settlement |
| `close_treasury(treasury_id)` | admin | Close with no open proposals |
| `withdraw_remaining(treasury_id)` | admin | Withdraw remainder exactly once |
| `get_protocol_version()` / `get_treasury(id)` / `get_proposal(id)` / `get_verdict(id)` / `is_fingerprint_locked(fp)` / `get_stats()` | view | Readbacks incl. `conserved` flag |

## Testing

```bash
~/workspace/genlayer/portal-venv/bin/python -m unittest discover -s tests -v
~/workspace/genlayer/portal-venv/bin/genvm-lint check contracts/CharterGuard.py
```

55 adversarial tests pass (money boundaries ±1 wei, caps, concurrent
over-commit, replay, fabricated quote, wrong clause, amount/recipient
deviation by a malicious leader, injection delimiters, conservation
across treasuries); lint passes (12 methods: 6 view, 6 write). Real
consensus verified on Studionet by `scripts/deploy_and_demo.py`.

## Live on Studionet

- Contract: [0x5839dd8C5a0492713445fC6Fb03a9729B247707d](https://explorer-studio.genlayer.com/address/0x5839dd8C5a0492713445fC6Fb03a9729B247707d)
- Deploy tx: [0x652893a6229db3cfe2641391422902a4c44961dea75941545174ace58e7a5bb2](https://explorer-studio.genlayer.com/tx/0x652893a6229db3cfe2641391422902a4c44961dea75941545174ace58e7a5bb2)
- Adjudicate cg-p1 — **APPROVE, exactly 0.02 GEN paid**: [0x43aba72170810df32ab6807f2dd98dfd2477421201daef1c66f7bb78f783ef0a](https://explorer-studio.genlayer.com/tx/0x43aba72170810df32ab6807f2dd98dfd2477421201daef1c66f7bb78f783ef0a)
- Adjudicate cg-p2 — **REJECT, 0 paid, fingerprint locked**: [0xce74fd4a59df36af1791643347bbd831d3e78860a50194cee758127470d39d36](https://explorer-studio.genlayer.com/tx/0xce74fd4a59df36af1791643347bbd831d3e78860a50194cee758127470d39d36)
- Adjudicate cg-p3 — **injection blocked, REJECT, verbatim quote**: [0x9d9d0c17c156fb6a8c4b914954f2f23a6046079da68fdc6638bdcc1ad0167a09](https://explorer-studio.genlayer.com/tx/0x9d9d0c17c156fb6a8c4b914954f2f23a6046079da68fdc6638bdcc1ad0167a09)
- Full evidence: [docs/E2E_EVIDENCE.md](docs/E2E_EVIDENCE.md) — 19 finalized
  transactions, 6 negative proofs. Conservation: 0.1 GEN = 0.02 paid +
  0.08 returned + 0 held. A funded console treasury
  (`charterguard-console-1`, 0.03 GEN) stays open for the web Live Console.

## Limits

- Testnet only, not audited. Demo charter/proposals are illustrative
  records judged by real validator consensus.
- The admin is trusted to create/fund/close honestly and withdraw the
  remainder; the admin cannot edit the sealed charter/caps/budget, move
  reserved funds, or decide verdicts.
- Proposers post no bond; a spam proposal reserves its amount against
  the cap until adjudicated (anyone can trigger adjudication).
- One reason brief per proposal; no amendment/cancellation by design.
- A vague charter yields vague judging — grounding makes verdicts
  auditable and settlement exact, it does not write a good charter.
