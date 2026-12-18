"""Checks that the published numbers can be recomputed from data/derived.
Run:  python -m pytest tests        (or: python tests/test_results.py)"""
import json, math, pathlib, statistics as st

D = pathlib.Path(__file__).resolve().parents[1] / "data" / "derived"
BTC = json.load(open(D / "trades_btc.json"))
ETH = json.load(open(D / "trades_eth.json"))


def kalshi_fee(n, p):
    """Kalshi taker fee for n contracts at price p (dollars): fee on top of cost, rounded up to 0.01 cent."""
    cost = n * p
    return math.ceil((cost + 0.07 * n * p * (1 - p)) * 10000 - 1e-8) / 10000 - cost


def test_kalshi_fee_peaks_at_175_cents_per_contract():
    assert abs(kalshi_fee(1, 0.50) - 0.0175) < 5e-4
    assert kalshi_fee(1, 0.50) > kalshi_fee(1, 0.10) > kalshi_fee(1, 0.01)


def test_btc_headline():
    pnl = [t["pnl"] for t in BTC]
    assert len(pnl) == 97
    assert round(sum(pnl), 0) == -1831
    assert round(st.mean(pnl), 2) == -18.88
    assert round(sum(x > 0 for x in pnl) / len(pnl), 2) == 0.59


def test_eth_headline():
    pnl = [t["pnl"] for t in ETH]
    assert len(pnl) == 56
    assert round(sum(pnl), 0) == -1873
    assert round(st.mean(pnl), 2) == -33.45
    assert round(sum(x > 0 for x in pnl) / len(pnl), 2) == 0.54


def test_per_trade_accounting_identity():
    """pnl = (gross - Kalshi fee - Deribit fee) + settlement difference - delivery fee - $1 extra cost."""
    for t in BTC + ETH:
        edge = t["gross"] - t["fk"] - t["fd"]
        assert abs(edge - t["edge"]) < 0.01
        assert abs(edge + t["settle"] - t["delfee"] - 1 - t["pnl"]) < 0.02


def test_decomposition_matches_report():
    m = lambda T, k: st.mean(t[k] for t in T)
    assert round(m(BTC, "gross"), 2) == 20.02
    assert round(m(BTC, "fk") + m(BTC, "fd"), 2) == 4.88
    assert round(m(BTC, "settle"), 2) == -31.70
    assert round(m(ETH, "settle"), 2) == -44.14


def test_opposite_side_settlements_by_ladder():
    def opposite(t):
        return (t["S"] > t["K"]) != (t["yes"] == 1)
    for T, early_n, late_n, late_k in ((BTC, 30, 67, 14), (ETH, 18, 38, 14)):
        early = [t for t in T if t["ladder"] == "early"]
        late = [t for t in T if t["ladder"] == "late"]
        assert len(early) == early_n and len(late) == late_n
        assert sum(map(opposite, late)) == late_k


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)
