# StellarGuard — pre-payment counterparty check for Stellar

Before you pay a Stellar account, run one command and get a risk score with
named flags (low balance, no payment history, memo discipline, large-payment
velocity). Read-only against Horizon; no keys, no signing, no custody.

## Run
```bash
python3 stellar_guard.py <G...account> --network testnet   # live Horizon testnet
python3 stellar_guard.py GMOCK --mock                       # offline demo, labelled mock
python3 -m pytest -q test_stellar_guard.py                  # or: python3 test_stellar_guard.py
```
Stdlib only (Python 3.9+). Testnet proof account + transaction hash: see
`TESTNET-PROOF.md` (filled after friendbot funding; secret never in repo).

## Honest status
- Live: Horizon account + payments fetch, scoring, verdict.
- Mock: only the explicit `--mock` demo path, labelled `"mode": "mock"`.
- Not yet: Soroban contract, mainnet alerts, UI. Roadmap, not claimed.
