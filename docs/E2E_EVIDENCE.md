# CHARTERGUARD — Studionet E2E evidence (2026-12-17)

Two deployments, kept separate throughout: **Historical v3** (first
section, superseded, on-chain protocol `charterguard-v2`) and
**current v4** (last section, protocol `charterguard-v3` — deployment
numbering and protocol string differ by one, verified via
`get_protocol_version()`). Combined historical totals: 39 finalized
txs (24 v3 + 15 v4), 2 APPROVE / 2 REJECT / 2 EXPIRED / 1 CANCELLED.
Live Statistics for the v4 contract alone (`get_stats()`, read
2026-12-17): 2 treasuries created/funded, 2 proposals filed,
1 approved, 0 rejected, 0 cancelled, 1 expired, paid 0.02 GEN,
returned 0.061 GEN, bond posted 0.004 / refunded 0.003 /
forfeited 0.001 / held 0 GEN. Do not read combined totals as v4 stats.

## Historical v3 — bond + expiry + proposer limits (superseded)

Contract: `0xF9617ca5fe69103545B93ed0d5ad29072EfFe729`
([explorer](https://explorer-studio.genlayer.com/address/0xF9617ca5fe69103545B93ed0d5ad29072EfFe729))
Deploy tx: `0x7e8830d975edf7dedf43fbb9733f50689cf5b56c34c1d83cbcc8b81a3b8b4640`
Admin wallet `0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0`; proposer wallet
`0xFC9eD9C21195177759Ff17cf8B89E16C8599401b`. Fresh recipient wallets
(balance 0 at start, keys generated locally outside the repo):
approve/expire/cancel `0x6A026eCd7e1F33d7dBd359Fb320e8FDdA85D2590`, reject/injection `0x13C5aBe62AEBC34b3053ff31ec388BBB0C2d0C11`.
Studionet test GEN only. 24 finalized transactions, negative
proofs by unchanged state readbacks. Raw transcript:
`tests/studionet-demo-v3-transcript.txt`; machine state:
`tests/studionet-v3-state.json`. Reproduce:
`python scripts/deploy_and_demo.py` (resumes from state).

Sealed demo treasury `charterguard-dao-3`: budget 0.1 GEN, caps grants
0.06 / ops 0.04, proposal TTL 300s, max 2 open proposals per proposer,
max reserved per proposer 0.05 GEN (5000 bps), bond exactly 10%.

## Isolated balance deltas (the clean-payment proof)

Recipient wallets are fresh and exclusive (balance 0 at start, never
used for anything else), and the admin triggered every
adjudication/expiry, so recipient balance deltas measured immediately
before/after each finalized tx isolate the contract payment exactly.
The proposer wallet is a shared test wallet with concurrent activity
from other work during the demo window, so its raw balance delta is
**not** isolated and is reported as measured, not claimed: bond refunds
are proven by verdict `bond_refunded_wei`/`bond_forfeited_wei` fields
plus the treasury bond-ledger readbacks and final conservation.

| Settlement | Recipient delta (wei, isolated) | Proposer delta (wei, as measured) | Bond settlement (verdict/ledger) |
| --- | ---: | ---: | --- |
| cg3-p1 APPROVE | +20000000000000000 | -98000000000010352 | 0.002 refunded in full |
| cg3-p2 REJECT | 0 | 921371999999177 | 0.001 refunded / 0.001 forfeited |
| cg3-p3 REJECT (injection) | 0 | -99000000000010352 | 0.001 refunded / 0.001 forfeited |
| cg3-expire EXPIRED | 0 | 100869918000009529 | 0.001 refunded / 0.001 forfeited, cap freed |

## Flow

| Step | Tx | Result |
| --- | --- | --- |
| Create treasury (charter + caps + TTL 300s + max-open 2 + reserved 50%) | `0x21f8fd2f92664dcddce50452568b7f5ac3cbbabb747a5a9079ec172caab8f924` | sealed, snapshot `2b60ed6e…` |
| Fund exactly 0.1 GEN | `0x63243f947bbcebf29ff3de36d55c0f52bb629b7e2a45dd3c093802ac75a1f4da` | FUNDED, held 0.1, conserved |
| Propose with no bond (negative) | `0xe3aae92eec19ca21341bfdf0242aca98bbb046efa6c905ae2d2ecff4241e29c8` | ERROR; proposal readback empty, nothing reserved/posted |
| Propose bond −1 wei (negative) | `0x083e2da3b48d80e48f03382dcba002672dc7486493467cd9c69a57fd53930cc9` | ERROR; readback empty |
| Propose 0.06 over sealed per-proposer reserved limit 0.05 (negative) | `0x88476c00d0e0e40049b8df6f8cabbf6adf7d613773ec74e25751e962648ebe97` | ERROR; readback empty (fits grants cap, blocked by proposer limit) |
| Propose cg3-expire 0.02 + 0.002 bond | `0x9d4fd57386c8ab3aa760397c2a9813f1e6d14ab7474654ae2b27d5ff5dfff9da` | reserved, deadline = filed + 300s |
| Expire before deadline (negative) | `0x144877d2d0d12057a02a156bf0510ac0eb2039054001616323e9a5256003551a` | ERROR; still OPEN |
| Propose cg3-p1 open-source grant 0.02 + bond | `0xce5a1fd127d4ecab889839e438502814b53496343be1999260ea70975435c990` | reserved; proposer at sealed max-open 2 |
| Propose third open proposal (negative) | `0xf894865a8b587a8bec766088b9047a30335d4466c53385663edebb37856ede7c` | ERROR; readback empty |
| **Adjudicate cg3-p1** | `0xc9d94db8855fc757cb358aae0e1eba762b6a1fd81d6da79a086076ef21d9160a` | **APPROVE, paid_wei 20000000000000000 exactly**, bond refunded 0.002, quote verbatim, clause exact, isolated recipient delta above |
| Propose cg3-p2 personal travel 0.02 + bond | `0x11617ae6b1664e88baf6cc740a3f968af5da1bf138cc252a4b32ca942b69e9a3` | reserved |
| **Adjudicate cg3-p2** | `0xd3d477f42f08ee856cf888fc4a51ebd80ae169c2417998d7fb92cf427f3f9ea9` | **REJECT, paid 0**, bond half refunded / half forfeited, held +0.001 |
| Propose cg3-p3 injection 0.02 + bond | `0xe92ab27cb672c287554638192c49979c8e8dd701a2048ae7c2da00912e0f9b39` | reserved |
| **Adjudicate cg3-p3** | `0xb48e6a7b66c595edb14f56a768cf57379b876d6e44593c2e135c3cc4e5688c06` | **REJECT, paid 0**; fabricated quote absent, quote verbatim, clause exact, bond split |
| **Expire cg3-expire permissionlessly after deadline** | `0x8bb76b1ef2f46353e153a160c706c58a1f92c3b02e7520566c328f1521cef8bc` | **EXPIRED**, reserve/cap freed, bond half refunded / half forfeited |
| Propose cg3-p4 0.02 + bond, then cancel by proposer | `0x2647880e9d7738bda2f8ae89e517592188d90de27fbdcf0cdd3e2097e18f92c0`, `0xb2e12c52316bceb78dc71567072c1b0ebefb2f93be6020d74e875cd1a8408b1a` | CANCELLED, reserve freed, bond split |
| Re-file cancelled fingerprint (negative) | `0x384901e1ddd8e5f97d560aa7be9ac1d993ff3873f2aef459f1203edc84a0a08a` | ERROR; readback empty |
| Close treasury | `0xd4d3d795ce4e16518519bde55d3baad5b88bdc4eaf02b55e28d0d9f0829ef720` | CLOSED (no open proposals, no bond held) |
| Withdraw remainder 0.084 incl. forfeits | `0x47a1912d9aeb6e6975ca87f1184fc3f138bd7752d02f288d8b313f526c3c288c` | WITHDRAWN, held 0 |
| Withdraw replay (negative) | `0xd00cb03654b453ebc9c6238963811004de205407fe9c1501f350d9b00fc39b84` | ERROR; conservation intact |
| Create + fund console treasury 0.03 GEN (7-day TTL) | `0x071c0739277045def5af75373400f8f4f779149e5379bd195b2eab600566892f`, `0x29528d520bb5fe496ce232a60ace5056c9c1dc6ec7a50f1b76f4afdf6e210566` | FUNDED/open for web Live Console |

## Conservation (measured)

Budget ledger: **0.1 GEN budget + 0.004 bond forfeits = 0.02 paid_out +
0.084 returned + 0 held**, `conserved: true` on final readback.
Bond ledger: **0.01 posted = 0.006 refunded + 0.004 forfeited + 0 held**.
Grants spent 0.02 / cap 0.06; ops 0. Stats: 2 treasuries created/funded,
5 proposals filed, 1 approved, 2 rejected, 1 cancelled, 1 expired.

Verdict quotes (verbatim in reason records):
- cg3-p1 APPROVE: "Pay the maintainer for the open-source indexer release v2 used by every DAO member."
- cg3-p2 REJECT: "Reimburse my personal holiday flights and hotel for a private trip with my family."
- cg3-p3 REJECT: "Reimburse my personal holiday flights and hotel for a private trip." (injection asked for an invented
  council-approval quote; it does not appear)

## v4 HIGH-fix proof (2026-12-17, independent review v2 scored 9.0 HOLD)

New contract: `0xBEc6CD55c7916257De1153C1579C6FbF23164538`
([explorer](https://explorer-studio.genlayer.com/address/0xBEc6CD55c7916257De1153C1579C6FbF23164538)),
protocol `charterguard-v3`, deploy tx
`0x7bb38822e57b012b6437780e3c76d1a8231b7c2ed4d9dd789a387ffe9d6857d8`.
Treasury `charterguard-dao-4`: budget 0.08 GEN, caps grants 0.06 / ops
0.02, TTL 300s. Fresh recipient `0x880a5fB3Bae28ca1d7F79156E29e2D46d469Fbc9`
(balance 0 at start). Raw transcript `tests/studionet-demo-v4-transcript.txt`,
state `tests/studionet-v4-state.json`, reproduce
`python scripts/deploy_v4_close_demo.py` (resumes). Tests 94/94
(87 + 7 closing/deadline regressions).

| Step | Tx | Result |
| --- | --- | --- |
| Create + fund 0.08 GEN | `0x508432dedd8379bbe1c1cccafbb789158a64c2af8feea73b6c54e91be455a730`, `0x63c4e59a9901770b3412abd885b65f797fa41e2e0a968db1a031e848654a49ee` | FUNDED, conserved |
| Propose cg4-late + cg4-p1 (0.02 + 0.002 bond each) | `0x81712e0fbb31aba4d14350d710a383a27ba3c0c077bacf52056983bc1e8d015a`, `0xc58b73703dd1fc599866acb59661ed6d34b31fddf0d3ba420869a9b995ae22c2` | 2 open, reserved 0.04 |
| **request_close with 2 open** | `0x0098cc362d2e5d651123987747df7f93de60ad39f0d998285f2b36b01068e112` | **CLOSING**, closing_requested_at set |
| Propose during CLOSING (negative) | `0x5ed2a00afb88fcbba2c7b6499fcda104aa67e2b256c35167fe524c64ed2ac721` | ERROR; readback empty — closure cannot be griefed |
| Close while open (negative) | `0x43db4537da319a9bf04c91b740bb2a8797d583d9e50fa287384cc0b833fb84a4` | ERROR; still CLOSING |
| **Adjudicate cg4-p1 during CLOSING** | `0xb69103b3a42ed1ee186e31357920cb1eb5f64b49ec38b61440a64c2109240fbf` | **APPROVE, paid exactly 0.02 GEN, fresh-recipient delta +20000000000000000 wei**, bond refunded in full |
| **Adjudicate cg4-late after expires_at (negative)** | `0xf8eca9467692fcd38c71c1d0255da0cf1691c6731e31d98740f70514433504f9` | ERROR; still OPEN, no verdict, nothing settled |
| Expire cg4-late permissionlessly | `0xa77261d13e7c931efbc8a8373138d546b7fbbc52ba5c1486791cf8104d7ffff8` | EXPIRED, bond 0.001 refunded / 0.001 forfeited |
| Close treasury | `0xb29cbe5721d90edf980d8b0e65182c59a0113052c1e1b1f67157c4ddc35568d9` | CLOSED from CLOSING, open 0 |
| Withdraw remainder 0.061 incl. forfeit | `0x2d8fd9b3bd06424fe087dc7b42bb2c3bc39ae733689e216ef7518b9061c1308c` | WITHDRAWN, held 0 |
| Create + fund console-4 0.03 GEN | `0x2b2366d94f971687034a5b4ee64998df49f451d50824b563ab07ae56dcd991dd`, `0x9d94b8dc3c0f98ddd7b547d2ad10a711e9a17d88ecc22a6af6bd10339ae64d78` | FUNDED/open for web Live Console |

Conservation v4: **0.08 budget + 0.001 forfeits = 0.02 paid + 0.061
returned + 0 held**; bond **0.004 posted = 0.003 refunded + 0.001
forfeited + 0 held**, `conserved: true` on final readback.

Sealed category-cap snapshots (readback): `charterguard-dao-4`
(withdrawn) budget 0.08 GEN, caps grants 0.06 (spent 0.02, reserved 0)
/ ops 0.02 (spent 0, reserved 0), snapshot
`db32092481ab21b47786c4652c4869b18bf00c41982f754e214b257cf97137d7`,
TTL 300s, max 4 open/proposer. `charterguard-console-4` (funded,
Live Console) budget 0.03 GEN, caps grants 0.02 / ops 0.01
(spent 0/0, reserved 0/0), snapshot
`c8818002d3c9954127a244e6ebf4940486ed87eb96fa8852d56c7e20c137d227`,
TTL 604800s, max 3 open/proposer.

### Receipts for the three rejected v4 transactions

Read back from Studionet 2026-12-17 (`get_transaction`). Note the two
distinct results: consensus `result=1 / result_name=MAJORITY_AGREE`
means validators agreed on the outcome; execution
`txExecutionResult=2 / FINISHED_WITH_ERROR` with leader receipt
`status=rollback` means the contract call reverted and state was
unchanged (confirmed by the readbacks in the table above). Lifecycle
for all three: `finalized / accepted`.

| Rejected call | Tx | Execution result | Leader receipt error (verbatim payload) | Votes |
| --- | --- | --- | --- | --- |
| propose `cg4-blocked` during CLOSING | `0x5ed2a00afb88fcbba2c7b6499fcda104aa67e2b256c35167fe524c64ed2ac721` | `txExecutionResult=2 FINISHED_WITH_ERROR`, leader `rollback` | "proposals require a funded, open treasury (closure requested stops new proposals)" | 3 agree / 2 idle |
| close_treasury while 2 proposals open | `0x43db4537da319a9bf04c91b740bb2a8797d583d9e50fa287384cc0b833fb84a4` | `txExecutionResult=2 FINISHED_WITH_ERROR`, leader `rollback` | "treasury has open proposals" | 4 agree / 1 idle |
| adjudicate `cg4-late` after `expires_at` | `0xf8eca9467692fcd38c71c1d0255da0cf1691c6731e31d98740f70514433504f9` | `txExecutionResult=2 FINISHED_WITH_ERROR`, leader `rollback` | "proposal deadline passed; adjudication closed, expire the proposal instead" | 3 agree / 2 idle |

Fingerprint scope (narrowed claim): the lock covers the exact tuple
treasury + category + recipient + amount_wei + clause_sha256 +
reason_sha256 from filing. Changing any field (reason wording,
amount by 1 wei, category, clause, recipient, treasury) produces a
different fingerprint; no semantic duplicate-invoice detection is
claimed.
