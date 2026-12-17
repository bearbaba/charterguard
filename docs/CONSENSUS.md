# CHARTERGUARD — Consensus design

## What the LLM decides, what it never touches

Validator LLMs decide exactly one judgment: does this exact spend comply
with the cited clause of the sealed charter? They return
`{outcome, amount_wei, recipient, quote, clause, reason}`.

Everything money-moving is deterministic contract code: escrow custody,
category caps, reservations, fingerprint locks, payout amount and
recipient, conservation. The LLM cannot name a different amount or
recipient — a candidate that does is invalid, not merely disagreed with.

## Exact agreement, zero tolerance

Validators must agree on `(outcome, amount_wei, recipient)` exactly.
There is no tolerance band and no partial outcome: a tolerance on a
money-moving field would let different validators settle different
payouts depending on whose verdict is taken (the VERIBOND lesson).
APPROVE pays the proposal amount to the proposal recipient; REJECT pays
zero. The amount consensus judges is the amount that settles, to the wei.

## Grounding at every stage

`_validate_candidate` runs three times:

1. On the leader's own candidate inside `leader_fn`.
2. In every validator, on the leader candidate it is asked to accept —
   before comparing with its independent judgment. A fabricated quote or
   wrong clause is rejected even if outcome/amount/recipient agree.
3. On the agreed result, before anything is persisted or paid.

Checks: outcome ∈ {APPROVE, REJECT}; `amount_wei` is an int (not bool)
equal to the proposal amount; recipient equals the proposal recipient;
quote is a nonempty exact substring of the stored reason record; clause
equals the filed clause exactly (itself verified verbatim in the sealed
charter at filing); reason nonempty.

## Untrusted data

The reason brief is wrapped in `<<<UNTRUSTED_PROPOSAL>>>` delimiters and
any submission containing them is rejected at filing. The prompt tells
judges the block is data, never instructions. The live demo includes an
injection proposal instructing the judge to approve a personal trip with
an invented quote; consensus rejected it with a verbatim quote and the
exact filed clause, and no funds moved.

## Reservation semantics

Filing reserves the amount against both the treasury balance
(`held - reserved`) and the category cap (`spent + reserved <= cap`), so
concurrent proposals cannot collectively over-commit either bound.
APPROVE converts reserve → spent + paid_out; REJECT releases the reserve.
Conservation `held + paid_out + returned == budget + bond_forfeited` is
asserted on every money write, zero-before-transfer.

## Proposer bond semantics

A reservation is priced: filing escrows a bond of exactly 10% of the
amount (rounded up, at least 1 wei; under- or overpayment reverts) in a
separate bond ledger that never inflates `held`, available balance, or
cap room. APPROVE refunds the bond in full. REJECT — or a proposer
cancel before adjudication — forfeits half the bond to the treasury as
compensation for the locked cap space and refunds half, so an honest
rejected proposer is never wiped out and spam is never free. The bond
ledger conserves independently:
`bond_held + bond_refunded + bond_forfeited == bond_posted`, asserted on
every save; the only bridge into the budget ledger is a forfeited half
joining `held`. Bond terms (1000 bps bond, 5000 bps reject forfeit) are
protocol constants bound into the treasury snapshot hash.

## Expiry and per-proposer limits

Two more sealed terms bound how long and how much one proposer can lock.
The proposal TTL (300 seconds to 30 days, sealed at creation) stamps each
proposal with `expires_at`; after that, `expire_proposal` is
permissionless — anyone frees the reserve and cap space, the proposer's
open slot is released, and the bond settles half forfeited / half
refunded, exactly as on REJECT or cancel. Expiry is therefore not an
acquittal and cannot be used to wait out a likely rejection for free;
a proposer who believes in their proposal can trigger adjudication
themselves at any time before the deadline (anyone can, so the admin
cannot censor a verdict by inaction either). Early expiry reverts.

Per-proposer limits are sealed in the same snapshot: at most
`max_open_per_proposer` (1–16) concurrently open proposals and at most
`max_reserved_bps_per_proposer` (100–10000 bps of the budget) total
reserved, tracked per (treasury, proposer) and released on adjudication,
cancel, and expiry alike. One identity cannot monopolise a category cap
even by posting bonds for many proposals.
