from aiseval.metrics import hhi, max_share, pct, relative_ranks, spearman


def test_pct():
    assert pct(67, 250) == 26.8
    assert pct(1, 0) is None


def test_max_share():
    top, share, total = max_share({"saladday": 781, "other": 94})
    assert top == "saladday"
    assert total == 875
    assert share == 0.8926


def test_hhi_uniform():
    assert hhi([0.5, 0.5]) == 0.5


def test_spearman_perfect():
    xs = {"a": 1, "b": 2, "c": 3}
    ys = {"a": 10, "b": 20, "c": 30}
    assert spearman(xs, ys) == 1.0


def test_spearman_inverse():
    xs = {"a": 1, "b": 2, "c": 3}
    ys = {"a": 30, "b": 20, "c": 10}
    assert spearman(xs, ys) == -1.0


def test_relative_ranks_ties():
    r = relative_ranks({"x": 1, "y": 1, "z": 0}, higher_is_better=True)
    assert r["x"] == r["y"]
    assert r["z"] < r["x"]
