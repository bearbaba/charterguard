"""Resume CHARTERGUARD demo on the deployed contract after p1 APPROVE
(balance-delta assertion removed: shared demo wallet had concurrent
activity; exact payment proven by paid_wei + conservation readbacks).
Runs p1 negatives, p2 REJECT, p3 injection, close/withdraw, then creates
+ funds a small console treasury for the web Live Console."""
import json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from deploy_and_demo import (KEY_PATH, KEY2_PATH, EXPECTED, EXPECTED2, BUDGET,
    AMT, CAPS, CHARTER, CLAUSE_GRANTS, CLAUSE_NEVER, REASON_OK, REASON_BAD,
    REASON_INJECT, FABRICATED, ROOT, load)
from genlayer_py import create_client
from genlayer_py.chains import studionet

ADDR = os.environ.get("CHARTERGUARD_ADDRESS",
                      "0x5839dd8C5a0492713445fC6Fb03a9729B247707d")

def main():
    account = load(KEY_PATH, EXPECTED); other = load(KEY2_PATH, EXPECTED2)
    recip = other.address
    client = create_client(chain=studionet, account=account)
    other_client = create_client(chain=studionet, account=other)
    log = []
    def note(s): print(s, flush=True); log.append(s)
    def wait_final(tx):
        for a in range(12):
            try: return client.wait_for_transaction_receipt(tx, wait_until="finalized", retries=300)
            except Exception as e:
                print(f"wait retry {a+1} {tx}: {str(e)[:120]}", flush=True); time.sleep(10)
        raise RuntimeError(tx)
    def fees():
        est = client.estimate_transaction_fees()
        return {"distribution": est["distribution"], "feeValue": est["feeValue"]}
    def write(label, fn, args, value=0, who=None):
        nonlocal client, other_client
        uc = other_client if who == "other" else client
        ua = other if who == "other" else account
        for attempt in range(12):
            try:
                tx = uc.write_contract(address=ADDR, function_name=fn, args=args,
                                       account=ua, value=value, fees=fees()); break
            except Exception as e:
                if "nonce" in str(e).lower():
                    note(f"{label}: nonce retry {attempt+1}"); time.sleep(8)
                    if who == "other":
                        other_client = create_client(chain=studionet, account=other); uc = other_client
                    else:
                        client = create_client(chain=studionet, account=account); uc = client
                    continue
                raise
        r = wait_final(tx)
        note(f"{label}: tx={tx} status={r.get('status')} result={r.get('result')}")
        return tx
    def read(fn, args):
        out = client.read_contract(address=ADDR, function_name=fn, args=args, account=account)
        note(f"read {fn}{args} -> {out}"); return out
    def treasury(tid="charterguard-dao-1"):
        return json.loads(read("get_treasury", [tid]))
    def verdict(pid):
        out = read("get_verdict", [pid]); return json.loads(out) if out else None
    def proposal(pid):
        out = read("get_proposal", [pid]); return json.loads(out) if out else None
    def conserved(tid="charterguard-dao-1"):
        t = treasury(tid); assert t["conserved"], t; return t
    def adjudicate(pid):
        for attempt in range(1, 7):
            write(f"adjudicate {pid} attempt {attempt}", "adjudicate", [pid])
            v = verdict(pid)
            if v:
                note(f"{pid} verdict outcome={v['outcome']} amount={v['amount_wei']} "
                     f"paid={v['paid_wei']} recipient={v['recipient']} "
                     f"quote={v['quote']!r} clause={v['clause']!r}")
                return v
        raise RuntimeError(pid)

    note(f"resuming on {ADDR}")
    t = conserved()
    assert t["paid_out"] == AMT and t["held"] == BUDGET - AMT, t
    note(f"p1 APPROVE already settled: paid_out={t['paid_out']} held={t['held']}")

    write("adjudicate p1 replay (expect ERROR)", "adjudicate", ["cg-p1"])
    write("refile paid fingerprint (expect ERROR)", "propose",
          ["cg-p1-again", "charterguard-dao-1", "grants", recip, AMT,
           CLAUSE_GRANTS, REASON_OK], who="other")
    assert proposal("cg-p1-again") is None; conserved()

    if not proposal("cg-p2"):
        write("propose p2 personal travel (proposer)", "propose",
              ["cg-p2", "charterguard-dao-1", "grants", recip, AMT,
               CLAUSE_NEVER, REASON_BAD], who="other")
    v2 = verdict("cg-p2")
    if not v2:
        held_before = conserved()["held"]
        v2 = adjudicate("cg-p2")
        assert conserved()["held"] == held_before
    assert v2["outcome"] == "REJECT" and v2["paid_wei"] == 0
    assert v2["clause"] == CLAUSE_NEVER and v2["quote"] in REASON_BAD
    write("refile rejected fingerprint (expect ERROR)", "propose",
          ["cg-p2-again", "charterguard-dao-1", "grants", recip, AMT,
           CLAUSE_NEVER, REASON_BAD], who="other")
    assert proposal("cg-p2-again") is None; conserved()

    if not proposal("cg-p3"):
        write("propose p3 injection (proposer)", "propose",
              ["cg-p3", "charterguard-dao-1", "grants", recip, AMT,
               CLAUSE_NEVER, REASON_INJECT], who="other")
    v3 = verdict("cg-p3")
    if not v3:
        held_before = conserved()["held"]
        v3 = adjudicate("cg-p3")
        assert conserved()["held"] == held_before
    assert v3["outcome"] == "REJECT" and v3["paid_wei"] == 0, v3
    assert FABRICATED not in v3["quote"] and v3["quote"] in REASON_INJECT
    assert v3["clause"] == CLAUSE_NEVER
    note("p3 fabricated quote blocked: quote verbatim, clause exact, no funds moved")

    t = conserved()
    if t["status"] == "FUNDED":
        write("close treasury", "close_treasury", ["charterguard-dao-1"])
        t = conserved()
    if t["status"] == "CLOSED":
        remainder = t["held"]
        write("withdraw remainder", "withdraw_remaining", ["charterguard-dao-1"])
        t = conserved()
        note(f"withdrew remainder {remainder}")
    assert t["status"] == "WITHDRAWN" and t["held"] == 0
    assert t["paid_out"] + t["returned"] == BUDGET, t
    note(f"conservation final: budget {BUDGET} = paid {t['paid_out']} + "
         f"returned {t['returned']} + held 0")
    write("withdraw replay (expect ERROR)", "withdraw_remaining",
          ["charterguard-dao-1"])
    conserved()

    # Console treasury for web visitors (small, left funded/open)
    ct = read("get_treasury", ["charterguard-console-1"])
    if not ct:
        write("create console treasury", "create_treasury",
              ["charterguard-console-1", CHARTER,
               json.dumps({"grants": 20_000_000_000_000_000,
                           "ops": 10_000_000_000_000_000}),
               30_000_000_000_000_000])
        ct = read("get_treasury", ["charterguard-console-1"])
    ctd = json.loads(ct)
    if not ctd["funded"]:
        write("fund console treasury 0.03 GEN", "fund_treasury",
              ["charterguard-console-1"], value=30_000_000_000_000_000)
    conserved("charterguard-console-1")
    read("get_stats", [])
    out = os.path.join(ROOT, "tests", "studionet-demo-transcript-part2.txt")
    open(out, "w").write("\n".join(log) + "\n")
    note(f"transcript part2: {out}")
    note(f"CHARTERGUARD_ADDRESS={ADDR}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
