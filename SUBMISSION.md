# CHARTERGUARD — Portal Builder submission (Project) — NOT SUBMITTED

Self-score **9.4/10** (novelty 9.4, complexity 9.5, impact 9.3) — below
the 9.5 gate, stated straight. Deductions: demo charter/proposals are
illustrative records, no real DAO user yet (-0.2); admin trusted to
create/fund/close and withdraw remainder (-0.1); proposers post no bond,
so a spam proposal can reserve cap space until adjudicated (-0.1);
consensus adjudication is a known GenLayer pattern even though the
sealed-charter + category-cap reservation + exact binary settlement
mechanism is new (-0.1); recipient balance delta not isolated in demo
(shared wallet concurrent activity; exact payment proven by paid_wei +
conservation readbacks) (-0.1). Do not submit until parent decides;
suggested lift: real DAO charter pilot or proposer bond.

## Form fields (paste-ready)

**Category:** Builder — Projects

**Title:** CHARTERGUARD — DAO Treasury Spend Guard Adjudicated by GenLayer Consensus

**Logo:** `logo.png` (1024×1024, original seal/shield mark)

**One-liner:**
> A DAO seals its charter and category caps; consensus approves or rejects each exact spend against the verbatim clause.

**Description (905 chars, limit 950):**
> CHARTERGUARD guards a DAO treasury with its own charter: the DAO seals the charter verbatim, per-category caps and an exact escrow budget, funds it exactly, and each proposer files one recipient, one exact amount, one category, a clause cited word-for-word from the charter, and a reason brief, reserved instantly against balance and cap. GenLayer validator LLMs APPROVE or REJECT against the cited clause, agreeing exactly on outcome, amount and recipient; every verdict is grounded deterministically (verbatim quote, exact clause, exact amount, exact recipient, zero tolerance) before settlement. APPROVE pays exactly that amount to exactly that recipient; REJECT pays zero and locks the fingerprint against replay. Live Studionet: open-source grant APPROVED 0.02 GEN exact, personal travel REJECTED, prompt-injection REJECTED with verbatim quote, 0.1 GEN conserved, 55 tests. Testnet only, not audited.

**Expected outcome:**
> DAOs get a treasurer that cannot drift from the charter: every spend is judged against the exact clause the DAO sealed, category caps cannot be over-committed even by concurrent proposals, approved money moves to the wei to the named recipient, and rejected or paid invoices can never be replayed. Each verdict carries a verbatim quote and clause anyone can audit.

**How-to (5 steps):**
1. **Seal & fund.** Create treasury `charterguard-dao-1` (charter, grants
   cap 0.06 / ops 0.04, budget 0.1 GEN; tx
   `0x4c31d4becd2d0b544dfacfcb68fd727b299a17529231bb3c949ffd12837ce713`),
   fund exactly 0.1 GEN (tx
   `0x758e4c69748a10aecfe9f7fa480923aac713eb2ce127b8fb06617b1148e884da`).
   A 0.07 GEN over-cap proposal is rejected on-chain.
2. **Propose.** File cg-p1: 0.02 GEN grants to the recipient citing the
   verbatim open-source clause; amount reserved against balance and cap.
3. **APPROVE exact.** Adjudicate (tx
   `0x43aba72170810df32ab6807f2dd98dfd2477421201daef1c66f7bb78f783ef0a`):
   APPROVE, paid_wei exactly 20000000000000000, verbatim quote, exact
   clause. Replay and re-filing the paid fingerprint are rejected.
4. **REJECT + injection.** Personal-travel proposal REJECTED 0 paid (tx
   `0xce74fd4a59df36af1791643347bbd831d3e78860a50194cee758127470d39d36`);
   injection proposal instructing an invented quote REJECTED with a
   verbatim quote (tx
   `0x9d9d0c17c156fb6a8c4b914954f2f23a6046079da68fdc6638bdcc1ad0167a09`).
5. **Close & verify.** Close, withdraw 0.08 GEN remainder exactly once;
   conservation 0.1 = 0.02 paid + 0.08 returned + 0 held. Reproduce:
   `python scripts/deploy_and_demo.py`; tests 55/55.

**Website:** https://bearbaba.github.io/charterguard/
(Vercel connector not connected in this workspace; GitHub Pages serves
the same `web/` app. Live Console signs with the visitor's wallet via
genlayer-js against the funded console treasury.)

**Contract link (Studio):**
https://explorer-studio.genlayer.com/address/0x5839dd8C5a0492713445fC6Fb03a9729B247707d
(One contract by design; if the form forces a second contract field,
repeat this link rather than inventing a second deployment.)

**Demo video:** `demo-video.mp4` in repo (98s real Playwright screen
recording of the live web app with burned subtitles, incl. live contract
read; no AI imagery). YouTube upload pending main agent — do not invent
a URL.

**Tags (exactly 3):** Intelligent Contracts · DAO Treasury · Adjudication

**GitHub:** https://github.com/bearbaba/charterguard

## Evidence (5 links)

1. Repository: https://github.com/bearbaba/charterguard
2. Contract: https://explorer-studio.genlayer.com/address/0x5839dd8C5a0492713445fC6Fb03a9729B247707d
3. Adjudicate APPROVE (exact 0.02 GEN): https://explorer-studio.genlayer.com/tx/0x43aba72170810df32ab6807f2dd98dfd2477421201daef1c66f7bb78f783ef0a
4. Adjudicate REJECT (personal travel, 0 paid): https://explorer-studio.genlayer.com/tx/0xce74fd4a59df36af1791643347bbd831d3e78860a50194cee758127470d39d36
5. Negative proof — over-cap proposal rejected: https://explorer-studio.genlayer.com/tx/0x292bad9a9a981a7a17baf447b9e0733a7dc99e59f7d1a4e213bbc3d3a37f7bb8
   (full 19-tx table: `docs/E2E_EVIDENCE.md`)

## Testing & security summary

55/55 adversarial tests (`python -m unittest discover -s tests -v`);
genvm-lint pass, 12 methods (6 view, 6 write). Studionet 2026-12-17:
19 finalized txs, APPROVE exact + 2 REJECT (incl. injection), 6 negative
proofs by unchanged readbacks, conservation 0.1 = 0.02 + 0.08 + 0 GEN.
Security: zero-tolerance amount/recipient, verbatim quote + exact clause
validated at leader/validator/pre-settlement, cap+balance reservations,
fingerprint locked from filing, zero-before-transfer, conservation
asserted every money write (SECURITY.md). Honest scope: testnet only,
not audited, illustrative demo charter.
