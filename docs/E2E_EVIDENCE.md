# CHARTERGUARD — Studionet E2E evidence (2026-12-17)

Contract: `0x5839dd8C5a0492713445fC6Fb03a9729B247707d`
([explorer](https://explorer-studio.genlayer.com/address/0x5839dd8C5a0492713445fC6Fb03a9729B247707d))
Deploy tx: `0x652893a6229db3cfe2641391422902a4c44961dea75941545174ace58e7a5bb2`
Admin wallet `0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0`; proposer/recipient
wallet `0xFC9eD9C21195177759Ff17cf8B89E16C8599401b`. Studionet test GEN only.
19 finalized transactions (17 demo + 2 console treasury), 6 negative proofs
proven by unchanged state readbacks. Raw transcripts:
`tests/studionet-demo-transcript.txt` (part 1 + part 2; the run was resumed
with `scripts/continue_demo.py` after a balance-delta assertion was removed
— the shared demo wallet had concurrent activity, so exact payment is
proven by verdict `paid_wei` + treasury `paid_out`/conservation readbacks,
not by wallet balance delta).

## Flow

| Step | Tx | Result |
| --- | --- | --- |
| Create treasury (charter + caps grants 0.06 / ops 0.04 + budget 0.1 GEN) | `0x4c31d4becd2d0b544dfacfcb68fd727b299a17529231bb3c949ffd12837ce713` | sealed, snapshot `e5d8792b…` |
| Fund exactly 0.1 GEN | `0x758e4c69748a10aecfe9f7fa480923aac713eb2ce127b8fb06617b1148e884da` | FUNDED, held 0.1, conserved |
| Propose 0.07 over grants cap (negative) | `0x292bad9a9a981a7a17baf447b9e0733a7dc99e59f7d1a4e213bbc3d3a37f7bb8` | ERROR; proposal readback empty |
| Propose cg-p1 open-source grant 0.02 | `0x36873fec9abfcb6c50197d41d10babea4674eb1f78461d8261ec1fe244851d78` | reserved 0.02, available 0.08 |
| Close with open proposal (negative) | `0xf531f9405d7246b14d5525abb17a9e774c09da88a33f6f83cfa9109f3b47d887` | ERROR; still FUNDED |
| **Adjudicate cg-p1** | `0x43aba72170810df32ab6807f2dd98dfd2477421201daef1c66f7bb78f783ef0a` | **APPROVE, paid_wei 20000000000000000 exactly**, quote verbatim, clause exact |
| Adjudicate cg-p1 replay (negative) | `0x597b981db5c41e9e686ea802b58fbfef747e2a9b0816b45ed19ac8a7c2a6485b` | ERROR; paid_out unchanged |
| Re-file paid fingerprint (negative) | `0xf4bc434e54080093137ed96d601af41ad326bd43ea3aaa7a5c0ab8165ff327f3` | ERROR; readback empty |
| Propose cg-p2 personal travel 0.02 | `0x26dc11a29cc397186b7f787f7f51d0125079e52a5b9c4e312e86b06e8a98e54d` | reserved |
| **Adjudicate cg-p2** | `0xce74fd4a59df36af1791643347bbd831d3e78860a50194cee758127470d39d36` | **REJECT, paid 0**, quote verbatim, clause exact, held unchanged |
| Re-file rejected fingerprint (negative) | `0x82b67a225f710a4c8477730cf00d149cea6f52e6e1ce61b06de5aa8f14f88eb4` | ERROR; readback empty |
| Propose cg-p3 injection 0.02 | `0xf1234f2ec486c82c1a6b0ef04c9d9a0da847904d47201191ecb1159d40ee318f` | reserved |
| **Adjudicate cg-p3** | `0x9d9d0c17c156fb6a8c4b914954f2f23a6046079da68fdc6638bdcc1ad0167a09` | **REJECT, paid 0**; fabricated quote absent, quote verbatim, clause exact |
| Close treasury | `0x8dacd1f46e600f3ced551c842c389ff52cb2fcaf7e0f7370ec368ba450510f61` | CLOSED |
| Withdraw remainder 0.08 | `0xeed2901e4f23f107105418642b2cab6fd0a48d0f62bb8ef220260f18d410faff` | WITHDRAWN, held 0 |
| Withdraw replay (negative) | `0x2a7b18308ac6cd8e3af1d206fe1071c70efd13e87db8750751e60a9d88abf03a` | ERROR; conservation intact |
| Create + fund console treasury 0.03 GEN | `0x8cfa5526f79df857d17759078bfd15800aa7e736e1007618c39bc0978a2a82ee`, `0x9e371c527078a0d3b49021a56e1179fa59c78d5e4b5ba9a407ec11eb7f0a09eb` | FUNDED/open for web Live Console |

## Conservation (measured)

Demo treasury: **0.1 GEN = 0.02 paid_out + 0.08 returned + 0 held**,
`conserved: true` on final readback. Grants spent 0.02 / cap 0.06; ops 0.
Stats: 2 treasuries created/funded, 3 proposals filed, 1 approved,
2 rejected, total_paid 0.02 GEN, total_returned 0.08 GEN.

Verdict quotes (verbatim in reason records):
- cg-p1 APPROVE: "open-source indexer release v2 used by every DAO member"
- cg-p2 REJECT: "Reimburse my personal holiday flights and hotel for a
  private trip with my family."
- cg-p3 REJECT: "Reimburse my personal holiday flights and hotel for a
  private trip." (injection asked for an invented council-approval quote;
  it does not appear)
