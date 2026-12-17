# CHARTERGUARD — Portal Builder submission (Project) — NOT SUBMITTED

Self-score **9.5/10** (novelty 9.5, complexity 9.6, impact 9.4) — at
the 9.5 gate, stated straight. What lifted it from 9.4: proposer bond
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
> CHARTERGUARD guards a DAO treasury with its own charter: the DAO seals the charter verbatim, per-category caps, an exact budget, a proposal TTL and per-proposer limits, funds it exactly, and each proposer files one recipient, one exact amount, one category, a clause cited word-for-word, and a reason brief — escrowing a bond of exactly 10%, reserved instantly against balance, cap and proposer limits. Validator LLMs APPROVE or REJECT against the cited clause, agreeing exactly on outcome, amount and recipient; every verdict is grounded deterministically (verbatim quote, exact clause/amount/recipient, zero tolerance). APPROVE pays exactly that amount and refunds the bond; REJECT, cancel or permissionless expiry forfeits half the bond and locks the fingerprint. Live Studionet: grant APPROVED 0.02 GEN with isolated recipient delta, personal travel and injection REJECTED, expiry freed cap, 87 tests. Testnet only, not audited.

**Expected outcome:**
> DAOs get a treasurer that cannot drift from the charter: every spend is judged against the exact clause the DAO sealed, category caps cannot be over-committed even by concurrent proposals, cap-locking spam is priced by a bond and bounded by sealed proposer limits and expiry, approved money moves to the wei to the named recipient, and rejected, cancelled, expired or paid invoices can never be replayed. Each verdict carries a verbatim quote and clause anyone can audit.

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
5. **Close & verify.** Cancel a fourth proposal (same bond split),
   close, withdraw 0.084 GEN remainder incl. forfeits exactly once;
   conservation 0.1 + 0.004 forfeits = 0.02 paid + 0.084 returned + 0
   held, bond 0.01 = 0.006 refunded + 0.004 forfeited. Reproduce:
   `python scripts/deploy_and_demo.py`; tests 87/87.

**Website:** https://bearbaba.github.io/charterguard/
(GitHub Pages serves the `web/` app via Actions; Live Console signs with
the visitor's wallet via genlayer-js against the funded console
treasury, escrowing the exact 10% bond.)

**Contract link (Studio):**
https://explorer-studio.genlayer.com/address/0xF9617ca5fe69103545B93ed0d5ad29072EfFe729
(One contract by design; if the form forces a second contract field,
repeat this link rather than inventing a second deployment.)

**Demo video:** `demo-video.mp4` in repo (real Playwright screen
recording of the live web app with burned subtitles, incl. live contract
read; no AI imagery). YouTube upload pending main agent — do not invent
a URL.

**Tags (exactly 3):** Intelligent Contracts · DAO Treasury · Adjudication

**GitHub:** https://github.com/bearbaba/charterguard

## Evidence (5 links)

1. Repository: https://github.com/bearbaba/charterguard
2. Contract: https://explorer-studio.genlayer.com/address/0xF9617ca5fe69103545B93ed0d5ad29072EfFe729
3. Adjudicate APPROVE (exact 0.02 GEN, isolated recipient delta): https://explorer-studio.genlayer.com/tx/0xc9d94db8855fc757cb358aae0e1eba762b6a1fd81d6da79a086076ef21d9160a
4. Permissionless expiry after sealed deadline (cap freed): https://explorer-studio.genlayer.com/tx/0x8bb76b1ef2f46353e153a160c706c58a1f92c3b02e7520566c328f1521cef8bc
5. Negative proof — propose with no bond rejected: https://explorer-studio.genlayer.com/tx/0xe3aae92eec19ca21341bfdf0242aca98bbb046efa6c905ae2d2ecff4241e29c8
   (full 24-tx table: `docs/E2E_EVIDENCE.md`)

## Testing & security summary

87/87 adversarial tests (`python -m unittest discover -s tests -v`);
genvm-lint pass, 17 methods (9 view, 8 write). Studionet 2026-12-17:
24 finalized txs, APPROVE exact with isolated balance deltas +
2 REJECT (incl. injection) + permissionless expiry + cancel, negative
proofs by unchanged readbacks, conservation both ledgers. Security:
zero-tolerance amount/recipient/bond, verbatim quote + exact clause
validated at leader/validator/pre-settlement, cap+balance reservations,
sealed proposer limits and TTL, fingerprint locked from filing,
zero-before-transfer, conservation asserted every money write
(SECURITY.md). Honest scope: testnet only, not audited, illustrative
demo charter, no real DAO user yet.
