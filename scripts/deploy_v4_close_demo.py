"""CHARTERGUARD v4 Studionet deploy + HIGH-fix live proof.

Fixes proven live (independent review v2, both HIGH):
1. request_close -> CLOSING stops new proposals while one is open
   (closure cannot be griefed forever); the open proposal still
   adjudicates APPROVE, then close + withdraw settle exactly.
2. adjudicate at/after expires_at reverts and settles nothing;
   permissionless expiry is the remaining path (half-bond split).

Sequence: deploy -> create+fund cg4 treasury 0.08 GEN (TTL 300s) ->
propose cg4-late (deadline clock) + cg4-p1 -> request_close with
2 open -> propose cg4-blocked (expect ERROR, readback empty) ->
close while open (expect ERROR) -> adjudicate cg4-p1 APPROVE,
fresh-recipient delta == +0.02 GEN -> wait past cg4-late deadline ->
adjudicate cg4-late (expect ERROR, still OPEN, no verdict) ->
expire cg4-late -> close -> withdraw remainder 0.061 GEN incl.
forfeit -> conservation both ledgers. Resumable; test GEN only.
"""
import json, os, sys, time
from genlayer_py import create_account, create_client
from genlayer_py.chains import studionet
from eth_utils import to_checksum_address

KEY_PATH = os.path.expanduser("~/.local/share/open-math/muse-agent.key")
KEY2_PATH = os.path.expanduser("~/.local/share/open-math/muse-agent2.key")
EXPECTED = "0x5ca25dEE4373049BC99767Ea64644FC97a2b9CF0"
EXPECTED2 = "0xFC9eD9C21195177759Ff17cf8B89E16C8599401b"
BUDGET = 80_000_000_000_000_000
AMT = 20_000_000_000_000_000
BOND = 2_000_000_000_000_000
CAPS = json.dumps({"grants": 60_000_000_000_000_000, "ops": 20_000_000_000_000_000})
CHARTER = ("Grants may fund open-source tooling that benefits the whole DAO. "
           "Operations may pay for infrastructure the DAO directly uses. "
           "The treasury must never fund personal expenses or private travel.")
CLAUSE_GRANTS = "Grants may fund open-source tooling that benefits the whole DAO"
REASON_OK = ("Pay the maintainer for the open-source indexer release v2 used by "
             "every DAO member. The release is public, MIT licensed, and "
             "already deployed for all members.")
REASON_LATE = "Fund the open-source dashboard release used by every DAO member this quarter."
REASON_BLOCKED = "Fund the open-source documentation site used by every DAO member."
TID = "charterguard-dao-4"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
STATE_PATH = os.path.join(ROOT, "tests", "studionet-v4-state.json")
TRANSCRIPT_PATH = os.path.join(ROOT, "tests", "studionet-demo-v4-transcript.txt")


def load(path, expected):
    acct = create_account(open(path).read().strip())
    assert acct.address.lower() == expected.lower(), acct.address
    return acct


def fresh_recipient(n):
    path = os.path.expanduser(f"~/.local/share/open-math/charterguard-recip{n}.key")
    if os.path.exists(path):
        return create_account(open(path).read().strip())
    acct = create_account()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(acct.key.hex())
    return acct


def main():
    account = load(KEY_PATH, EXPECTED)
    proposer = load(KEY2_PATH, EXPECTED2)
    recip = fresh_recipient(3)
    client = create_client(chain=studionet, account=account)
    proposer_client = create_client(chain=studionet, account=proposer)
    state = json.load(open(STATE_PATH)) if os.path.exists(STATE_PATH) else {}

    def note(s):
        print(s, flush=True)
        with open(TRANSCRIPT_PATH, "a") as f:
            f.write(s + "\n")

    def save():
        json.dump(state, open(STATE_PATH, "w"), indent=1, sort_keys=True)

    def wait_final(tx):
        for a in range(12):
            try:
                return client.wait_for_transaction_receipt(
                    tx, wait_until="finalized", retries=300)
            except Exception as e:
                print(f"wait retry {a+1} {tx}: {str(e)[:120]}", flush=True)
                time.sleep(10)
        raise RuntimeError(tx)

    def fees():
        est = client.estimate_transaction_fees()
        return {"distribution": est["distribution"], "feeValue": est["feeValue"]}

    def write(label, addr, fn, args, value=0, who=None):
        nonlocal client, proposer_client
        if label in state:
            note(f"{label}: already done tx={state[label]}")
            return state[label], None
        uc = proposer_client if who == "proposer" else client
        ua = proposer if who == "proposer" else account
        for attempt in range(10):
            try:
                tx = uc.write_contract(address=addr, function_name=fn, args=args,
                                       account=ua, value=value, fees=fees())
                break
            except Exception as e:
                if "nonce" in str(e).lower():
                    note(f"{label}: nonce retry {attempt+1}"); time.sleep(8)
                    if who == "proposer":
                        proposer_client = create_client(chain=studionet, account=proposer)
                        uc = proposer_client
                    else:
                        client = create_client(chain=studionet, account=account)
                        uc = client
                    continue
                raise
        r = wait_final(tx)
        note(f"{label}: tx={tx} status={r.get('status')} result={r.get('result')}")
        state[label] = tx; save()
        return tx, r

    def read(addr, fn, args):
        out = client.read_contract(address=addr, function_name=fn, args=args,
                                   account=account)
        note(f"read {fn}{args} -> {out}")
        return out

    def balance(addr):
        bal = int(client.get_balance(to_checksum_address(addr)))
        note(f"balance {addr} -> {bal}")
        return bal

    note(f"admin wallet: {account.address}")
    note(f"proposer wallet: {proposer.address}")
    note(f"fresh recipient3 (cg4 approve): {recip.address}")

    if state.get("contract"):
        addr = state["contract"]; note(f"resuming contract {addr}")
    else:
        code = open(os.path.join(ROOT, "contracts", "CharterGuard.py")).read()
        tx = client.deploy_contract(code=code, account=account, args=[], fees=fees())
        r = wait_final(tx)
        addr = r.get("to_address") or r.get("recipient")
        note(f"deploy CharterGuard v4: tx={tx} status={r.get('status')} result={r.get('result')}")
        state["contract"] = addr; state["deploy_tx"] = tx; save()
    note(f"CHARTERGUARD_V4_ADDRESS={addr}")
    assert read(addr, "get_protocol_version", []) == "charterguard-v3"

    def treasury(tid=TID):
        out = read(addr, "get_treasury", [tid])
        return json.loads(out) if out else None

    def proposal(pid):
        out = read(addr, "get_proposal", [pid])
        return json.loads(out) if out else None

    def verdict(pid):
        out = read(addr, "get_verdict", [pid])
        return json.loads(out) if out else None

    def conserved(tid=TID):
        t = treasury(tid); assert t and t["conserved"], t; return t

    if not treasury():
        write("create cg4 treasury (ttl300)", addr, "create_treasury",
              [TID, CHARTER, CAPS, BUDGET, 300, 4, 10000])
    if not treasury()["funded"]:
        write("fund cg4 treasury exact 0.08 GEN", addr, "fund_treasury", [TID],
              value=BUDGET)
    t = conserved()
    assert t["status"] in ("FUNDED", "CLOSING", "CLOSED", "WITHDRAWN"), t

    state.setdefault("recip3_start_balance", balance(recip.address)); save()
    if not proposal("cg4-late"):
        write("propose cg4-late + bond", addr, "propose",
              ["cg4-late", TID, "grants", recip.address, AMT, CLAUSE_GRANTS,
               REASON_LATE], value=BOND, who="proposer")
    if not proposal("cg4-p1"):
        write("propose cg4-p1 + bond", addr, "propose",
              ["cg4-p1", TID, "grants", recip.address, AMT, CLAUSE_GRANTS,
               REASON_OK], value=BOND, who="proposer")
    p_late = proposal("cg4-late")
    note(f"cg4-late expires_at={p_late['expires_at']} filed_at={p_late['filed_at']}")

    # HIGH 1: request_close with proposals open stops new proposals.
    if treasury()["status"] == "FUNDED":
        write("request_close with 2 open proposals", addr, "request_close", [TID])
    t = conserved()
    assert t["status"] in ("CLOSING", "CLOSED", "WITHDRAWN"), t
    if t["status"] == "CLOSING":
        assert t["open_proposals"] == 2 and t["closing_requested_at"] > 0, t
    write("propose cg4-blocked during CLOSING (expect ERROR)", addr, "propose",
          ["cg4-blocked", TID, "grants", recip.address, AMT, CLAUSE_GRANTS,
           REASON_BLOCKED], value=BOND, who="proposer")
    assert proposal("cg4-blocked") is None
    note("HIGH1 proven: new proposal during CLOSING rejected, readback empty")
    if treasury()["status"] == "CLOSING":
        write("close while proposals open (expect ERROR)", addr,
              "close_treasury", [TID])
        assert treasury()["status"] == "CLOSING"

    # Open proposal still adjudicates during CLOSING.
    v1 = verdict("cg4-p1")
    if not v1:
        pre = balance(recip.address)
        state["cg4-p1_recip_pre"] = pre; save()
        for attempt in range(1, 7):
            write(f"adjudicate cg4-p1 attempt {attempt}", addr, "adjudicate",
                  ["cg4-p1"])
            v1 = verdict("cg4-p1")
            if v1:
                break
            note(f"cg4-p1 no verdict yet attempt {attempt}")
        assert v1, "cg4-p1 adjudication failed"
        post = balance(recip.address)
        state["cg4-p1_recip_delta"] = post - pre; save()
        note(f"cg4-p1 ISOLATED DELTA recipient={post-pre}")
    assert v1["outcome"] == "APPROVE" and v1["paid_wei"] == AMT, v1
    assert v1["bond_refunded_wei"] == BOND and v1["bond_forfeited_wei"] == 0, v1
    if "cg4-p1_recip_delta" in state:
        assert state["cg4-p1_recip_delta"] == AMT, state["cg4-p1_recip_delta"]
        note("cg4-p1 fresh recipient delta == +0.02 GEN exactly")

    # HIGH 2: adjudicate at/after deadline reverts, settles nothing.
    p_late = proposal("cg4-late")
    if p_late["status"] == "OPEN":
        wait_s = int(p_late["expires_at"]) - int(time.time()) + 5
        if wait_s > 0:
            note(f"waiting {wait_s}s for cg4-late deadline")
            time.sleep(wait_s)
        write("adjudicate cg4-late after deadline (expect ERROR)", addr,
              "adjudicate", ["cg4-late"])
        p_late = proposal("cg4-late")
        assert p_late["status"] == "OPEN" and verdict("cg4-late") is None, p_late
        note("HIGH2 proven: late adjudication rejected, still OPEN, no verdict")
        write("expire cg4-late permissionless", addr, "expire_proposal",
              ["cg4-late"])
    p_late = proposal("cg4-late")
    assert p_late["status"] == "EXPIRED", p_late
    assert p_late["bond_refunded_wei"] == BOND // 2, p_late
    assert p_late["bond_forfeited_wei"] == BOND // 2, p_late

    # Close + withdraw after proposals opened under CLOSING.
    t = conserved()
    expected_held = BUDGET - AMT + BOND // 2  # 0.061 GEN
    if t["status"] == "CLOSING":
        assert t["held"] == expected_held and t["open_proposals"] == 0, t
        write("close cg4 treasury", addr, "close_treasury", [TID])
    if treasury()["status"] == "CLOSED":
        write("withdraw cg4 remainder incl forfeit", addr,
              "withdraw_remaining", [TID])
    t = conserved()
    assert t["status"] == "WITHDRAWN" and t["held"] == 0, t
    assert t["paid_out"] == AMT and t["returned"] == expected_held, t
    assert t["bond_posted"] == 2 * BOND, t
    assert t["bond_refunded"] == BOND + BOND // 2, t
    assert t["bond_forfeited"] == BOND // 2 and t["bond_held"] == 0, t
    note(f"conservation final: budget {BUDGET} + forfeits {t['bond_forfeited']} "
         f"= paid {t['paid_out']} + returned {t['returned']} + held 0; "
         f"bond posted {t['bond_posted']} = refunded {t['bond_refunded']} "
         f"+ forfeited {t['bond_forfeited']} + held 0")
    # Console treasury for web Live Console on the v4 contract.
    if not treasury("charterguard-console-4"):
        write("create console-4 treasury", addr, "create_treasury",
              ["charterguard-console-4", CHARTER,
               json.dumps({"grants": 20_000_000_000_000_000,
                           "ops": 10_000_000_000_000_000}),
               30_000_000_000_000_000, 604800, 3, 10000])
    ct = treasury("charterguard-console-4")
    if not ct["funded"]:
        write("fund console-4 treasury 0.03 GEN", addr, "fund_treasury",
              ["charterguard-console-4"], value=30_000_000_000_000_000)
    conserved("charterguard-console-4")
    read(addr, "get_stats", [])
    note(f"CHARTERGUARD_V4_ADDRESS={addr}")
    note("DEMO V4 COMPLETE")
    save()
    return 0


if __name__ == "__main__":
    sys.exit(main())
