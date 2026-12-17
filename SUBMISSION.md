# CHARTERGUARD — Portal Builder submission (Project) — NOT SUBMITTED

Self-score **9.5/10** (novelty 9.5, complexity 9.6, impact 9.4) — at
the 9.5 gate, stated straight. Independent review scored v2 9.0 HOLD
with two HIGH findings; both are fixed and proven live in v4
(2026-12-17): (1) `request_close` → CLOSING stops new proposals while
open ones still settle, so closure cannot be griefed forever;
(2) `adjudicate` reverts at/after `expires_at` (checked before
consensus and again before settlement). Independent re-score of v4: **9.4/10** — deductions were presentation,
not logic: live vs historical statistics mixed, category-cap snapshot
unlabelled, rejected-tx receipts not shown, protocol-string naming
unexplained, fingerprint claim overbroad. All five presentation fixes
applied 2026-12-17 (web Live Statistics v4-only vs Historical v3+v4,
per-treasury sealed cap snapshots, receipt/execution/error table for
the 3 rejected v4 txs in docs/E2E_EVIDENCE.md, deployment-vs-protocol
naming explained, fingerprint narrowed to exact-tuple). No new contract
deployment. Awaiting independent re-score before Portal submission. What lifted it from 9.4: proposer bond
(exact 10%, refunded on APPROVE, half forfeited on REJECT/cancel/expire)
prices cap-locking spam; permissionless expiry after a sealed TTL frees
cap space; sealed per-proposer open/reserved limits; isolated
fresh-recipient balance delta proves the exact 0.02 GEN payment; repo
and website live and verified (no 404). Remaining deductions: demo
charter/proposals are illustrative, no real DAO user yet (-0.2); admin
trusted to create/fund/close and withdraw the remainder incl. forfeited
bond halves, disclosed (-0.1); expiry forfeits half the bond, so a
proposer who never triggers adjudication before the sealed deadline
loses half even without a verdict (-0.1); consensus adjudication is a
known GenLayer pattern even though sealed-charter + cap reservation +
bond/expiry/limits + exact binary settlement is new (-0.1). Do not
submit until parent decides.

## Form fields (paste-ready)

**Category:** Builder — Projects

**Title:** CHARTERGUARD — DAO Treasury Spend Guard Adjudicated by GenLayer Consensus

**Logo:** `logo.png` (1024×1024, original seal/shield mark)

**One-liner:**
> A DAO seals its charter and category caps; bonded proposals are approved or rejected by consensus against the verbatim clause.

**Description (limit 950 chars):**
> CHARTERGUARD guards a DAO treasury with its own charter: the DAO seals the charter verbatim, category caps, exact budget, proposal TTL and per-proposer limits, funds it exactly; each proposer files one recipient, one exact amount, one category, a clause cited word-for-word, and a reason brief — escrowing a bond of exactly 10%, reserved instantly against balance, cap and proposer limits. Validator LLMs APPROVE or REJECT against the cited clause, agreeing exactly on outcome, amount and recipient, grounded deterministically (verbatim quote, exact clause/amount/recipient). APPROVE pays exactly that amount and refunds the bond; REJECT, cancel or expiry forfeits half the bond and locks that exact proposal fingerprint; request_close stops new proposals while open ones settle, and adjudication after the deadline reverts. Live Studionet: grant APPROVED 0.02 GEN with isolated delta, travel/injection REJECTED, 94 tests. Testnet only, not audited.

**Expected outcome:**
> DAOs get a treasurer that cannot drift from the charter: every spend is judged against the exact clause the DAO sealed, category caps cannot be over-committed even by concurrent proposals, cap-locking spam is priced by a bond and bounded by sealed proposer limits and expiry, approved money moves to the wei to the named recipient, and the exact same spend tuple (treasury, category, recipient, amount, clause and reason hashes) can never be re-filed or paid twice — a reworded reason or 1-wei change is a new fingerprint judged afresh, no semantic duplicate detection claimed. Each verdict carries a verbatim quote and clause anyone can audit.

**How-to (5 steps):**
1. **Seal & fund.** Create treasury `charterguard-dao-3` (charter, grants
   cap 0.06 / ops 0.04, budget 0.1 GEN, TTL 300s, max 2 open and 0.05 GEN
   reserved per proposer; tx `0x21f8fd2f92664dcddce50452568b7f5ac3cbbabb747a5a9079ec172caab8f924`), fund exactly 0.1 GEN
   (tx `0x63243f947bbcebf29ff3de36d55c0f52bb629b7e2a45dd3c093802ac75a1f4da`). No-bond, short-bond, over-proposer-limit and
   third-open proposals are rejected on-chain.
2. **Propose + bond.** File cg3-p1: 0.02 GEN grants to a fresh recipient
   citing the verbatim open-source clause, escrowing the exact 0.002 GEN
   bond; amount reserved against balance, cap and proposer limits.
3. **APPROVE exact.** Adjudicate (tx `0xc9d94db8855fc757cb358aae0e1eba762b6a1fd81d6da79a086076ef21d9160a`): APPROVE, paid_wei
   exactly 20000000000000000, fresh-recipient balance delta exactly
   +0.02 GEN, bond refunded in full per verdict + bond ledger, verbatim
   quote, exact clause.
4. **REJECT + injection + expiry.** Personal-travel proposal REJECTED,
   recipient delta 0, half bond forfeited (tx `0xd3d477f42f08ee856cf888fc4a51ebd80ae169c2417998d7fb92cf427f3f9ea9`); injection
   proposal REJECTED with a verbatim quote (tx `0xb48e6a7b66c595edb14f56a768cf57379b876d6e44593c2e135c3cc4e5688c06`); an
   abandoned proposal expired permissionlessly after its sealed 300s
   deadline, cap freed (tx `0x8bb76b1ef2f46353e153a160c706c58a1f92c3b02e7520566c328f1521cef8bc`); early expiry was rejected.
5. **Closing & verify (v4).** On the v4 contract, `request_close` with
   two proposals open (tx `0x0098cc362d2e5d651123987747df7f93de60ad39f0d998285f2b36b01068e112`)
   stops new proposals (blocked propose tx
   `0x5ed2a00afb88fcbba2c7b6499fcda104aa67e2b256c35167fe524c64ed2ac721`, readback empty)
   while the open grant still APPROVES exactly 0.02 GEN (tx
   `0xb69103b3a42ed1ee186e31357920cb1eb5f64b49ec38b61440a64c2109240fbf`, fresh-recipient
   delta exact); adjudicating the second proposal after its deadline
   is rejected (tx `0xf8eca9467692fcd38c71c1d0255da0cf1691c6731e31d98740f70514433504f9`),
   it expires permissionlessly, then close (tx
   `0xb29cbe5721d90edf980d8b0e65182c59a0113052c1e1b1f67157c4ddc35568d9`) and withdraw
   0.061 GEN incl. forfeit (tx
   `0x2d8fd9b3bd06424fe087dc7b42bb2c3bc39ae733689e216ef7518b9061c1308c`); conservation
   0.08 + 0.001 = 0.02 paid + 0.061 returned + 0 held. Reproduce:
   `python scripts/deploy_v4_close_demo.py`; tests 94/94.

**Website:** https://bearbaba.github.io/charterguard/
(GitHub Pages serves the `web/` app via Actions; Live Console signs with
the visitor's wallet via genlayer-js against the funded console
treasury, escrowing the exact 10% bond.)

**Contract link (Studio):**
https://explorer-studio.genlayer.com/address/0xBEc6CD55c7916257De1153C1579C6FbF23164538
(v4 deployment, on-chain protocol charterguard-v3 — deployment numbering lags the protocol string by one, verified via get_protocol_version(); v3 deployment 0xF9617ca5fe69103545B93ed0d5ad29072EfFe729, protocol charterguard-v2, superseded.
One contract by design; if the form forces a second contract field,
repeat this link rather than inventing a second deployment.)

**Demo video:** `demo-video.mp4` in repo (real Playwright screen
recording of the live web app with burned subtitles, incl. live contract
read; no AI imagery). YouTube upload pending main agent — do not invent
a URL.

**Tags (exactly 3):** Intelligent Contracts · DAO Treasury · Adjudication

**GitHub:** https://github.com/bearbaba/charterguard

## Evidence (5 links)

1. Repository: https://github.com/bearbaba/charterguard
2. Contract v4: https://explorer-studio.genlayer.com/address/0xBEc6CD55c7916257De1153C1579C6FbF23164538
3. Adjudicate APPROVE during CLOSING (exact 0.02 GEN, isolated delta): https://explorer-studio.genlayer.com/tx/0xb69103b3a42ed1ee186e31357920cb1eb5f64b49ec38b61440a64c2109240fbf
4. Negative proof — propose during CLOSING rejected: https://explorer-studio.genlayer.com/tx/0x5ed2a00afb88fcbba2c7b6499fcda104aa67e2b256c35167fe524c64ed2ac721
5. Negative proof — adjudicate after deadline rejected: https://explorer-studio.genlayer.com/tx/0xf8eca9467692fcd38c71c1d0255da0cf1691c6731e31d98740f70514433504f9
   (full v3 24-tx + v4 15-tx tables: `docs/E2E_EVIDENCE.md`)

## Testing & security summary

94/94 adversarial tests (`python -m unittest discover -s tests -v`);
genvm-lint pass, 18 methods (9 view, 9 write). Studionet 2026-12-17:
historical combined 39 finalized txs (v3 24 + v4 15; v4-only get_stats: 2 treasuries, 2 filed, 1 approved, 1 expired), APPROVE exact with isolated balance deltas +
2 REJECT (incl. injection) + permissionless expiry + cancel, negative
proofs by unchanged readbacks plus receipt table (finalized,
MAJORITY_AGREE consensus, txExecutionResult=2 FINISHED_WITH_ERROR,
leader rollback, verbatim error payloads) for the 3 rejected v4 txs,
conservation both ledgers. Security:
zero-tolerance amount/recipient/bond, verbatim quote + exact clause
validated at leader/validator/pre-settlement, cap+balance reservations,
sealed proposer limits and TTL, request_close/CLOSING stops new
proposals while open ones settle, adjudication reverts at/after the
deadline, exact-tuple fingerprint locked from filing (not semantic duplicate detection),
zero-before-transfer, conservation asserted every money write
(SECURITY.md). Honest scope: testnet only, not audited, illustrative
demo charter, no real DAO user yet.
