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
Conservation `held + paid_out + returned == budget` is asserted on every
money write, zero-before-transfer.
