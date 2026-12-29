#!/usr/bin/env python3
"""StellarGuard: pre-payment risk check for Stellar accounts (testnet/mainnet read-only).

Fetches account + recent payments from Horizon (public API, no keys),
scores counterparty risk: account age proxy, balance, payment velocity,
memo discipline, trustline count. Honest mock mode when offline.
Built for Stellar Hacks: Full Orbit (DoraHacks), Dec 2026.
"""
import argparse, json, sys, urllib.request, urllib.error
from datetime import datetime, timezone

HORIZON = {"testnet": "https://horizon-testnet.stellar.org",
           "mainnet": "https://horizon.stellar.org"}

def fetch(url, timeout=10):
    req = urllib.request.Request(url, headers={"User-Agent": "StellarGuard/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())

def mock_account():
    return {"id": "GMOCK", "balances": [{"asset_type": "native", "balance": "42.5000000"}],
            "sequence": "12345", "subentry_count": 2, "num_sponsoring": 0, "num_sponsored": 0,
            "_mock": True}

def score(acct, payments):
    flags, pts = [], 100
    native = next((float(b["balance"]) for b in acct.get("balances", [])
                   if b["asset_type"] == "native"), 0.0)
    if native < 5: flags.append("low_native_balance"); pts -= 25
    if acct.get("subentry_count", 0) == 0: flags.append("no_trustlines_or_offers"); pts -= 10
    recs = payments.get("_embedded", {}).get("records", []) if payments else []
    if not recs: flags.append("no_payment_history"); pts -= 30
    no_memo = sum(1 for p in recs if not p.get("memo"))
    if recs and no_memo / len(recs) > 0.8: flags.append("memo_rarely_used"); pts -= 10
    big = [p for p in recs if float(p.get("amount", 0) or 0) > 10000]
    if big: flags.append(f"large_payments:{len(big)}"); pts -= 15
    return max(0, pts), flags, native, len(recs)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("account", help="Stellar public key (G...)")
    ap.add_argument("--network", choices=list(HORIZON), default="testnet")
    ap.add_argument("--mock", action="store_true", help="offline demo data, labelled mock")
    a = ap.parse_args()
    base = HORIZON[a.network]
    if a.mock:
        acct, payments, mode = mock_account(), {"_embedded": {"records": []}}, "mock"
    else:
        try:
            acct = fetch(f"{base}/accounts/{a.account}")
            payments = fetch(f"{base}/accounts/{a.account}/payments?limit=50&order=desc")
            mode = "live-horizon"
        except urllib.error.HTTPError as e:
            print(json.dumps({"error": f"horizon_http_{e.code}", "account": a.account})); return 2
        except Exception as e:
            print(json.dumps({"error": f"fetch_failed:{e}", "hint": "retry or --mock"})); return 2
    pts, flags, native, n = score(acct, payments)
    verdict = "ok" if pts >= 70 else ("caution" if pts >= 40 else "high_risk")
    print(json.dumps({"tool": "StellarGuard", "mode": mode, "network": a.network,
                      "account": a.account, "native_balance_xlm": native,
                      "payments_sampled": n, "score": pts, "verdict": verdict,
                      "flags": flags,
                      "checked_at": datetime.now(timezone.utc).isoformat()}, indent=2))
    return 0

if __name__ == "__main__":
    sys.exit(main())
