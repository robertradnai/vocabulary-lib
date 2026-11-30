"""Contract tests for the alternatives component (ARCHITECTURE.md, rows LIB-ALT-*)."""
from vocabulary import alternatives

RUNS = 20


def test_lib_alt_1():
    """4 distinct options, all from the pool, none equal to talo"""
    pool = ["talo", "talossa", "huone", "talot", "kissa", "koira"]

    for _ in range(RUNS):
        options = alternatives.most_similar("talo", pool, shortlist_count=50, picked_count=4,
                                            similarity_func=alternatives.calc_similarity)

        assert len(options) == 4
        assert len(set(options)) == 4
        assert set(options) <= set(pool)
        assert "talo" not in options


def test_lib_alt_2():
    """["b"] (duplicates and the expression itself are removed; fewer options if the pool is small)"""
    for _ in range(RUNS):
        options = alternatives.most_similar("a", ["a", "a", "b"], 50, 4, alternatives.calc_similarity)

        assert options == ["b"]


def test_lib_alt_3():
    """both options are among talot, talon, talos (only the shortlist of most similar entries is used)"""
    similar = ["talot", "talon", "talos"]
    pool = similar + [f"qwertyuiop asdfgh {i}" for i in range(97)]

    for _ in range(RUNS):
        options = alternatives.most_similar("talo", pool, shortlist_count=3, picked_count=2,
                                            similarity_func=alternatives.calc_similarity)

        assert len(options) == 2
        assert set(options) <= set(similar)


def test_lib_alt_4():
    """2 scores; the score of talossa is higher than the score of koira"""
    scores = alternatives.calc_similarity("talossa", ["talossa", "koira"])

    assert len(scores) == 2
    assert scores[0] > scores[1]
