from stellar_guard import score, mock_account

def test_mock_scores_caution_or_worse():
    pts, flags, native, n = score(mock_account(), {"_embedded": {"records": []}})
    assert native == 42.5 and n == 0 and "no_payment_history" in flags and pts <= 70

def test_healthy_account():
    acct = {"balances": [{"asset_type": "native", "balance": "5000"}], "subentry_count": 3}
    pays = {"_embedded": {"records": [{"amount": "10", "memo": "invoice-1"}] * 5}}
    pts, flags, _, _ = score(acct, pays)
    assert pts == 100 and flags == []

if __name__ == "__main__":
    test_mock_scores_caution_or_worse(); test_healthy_account(); print("2 passed")
