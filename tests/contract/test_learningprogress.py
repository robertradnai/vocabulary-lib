"""Contract tests for the learningprogress component (ARCHITECTURE.md, rows LIB-LP-*)."""
from vocabulary.learningprogress import (PickOrder, Progress, calculate_learning_progress, pick_words,
                                         reset_progress, submit_answer)

RUNS = 20


def test_lib_lp_1():
    """they become recent, learned, learned"""
    codes = {0: Progress.NEW, 1: Progress.RECENT, 2: Progress.LEARNED}

    for row in (0, 1, 2):
        codes = submit_answer(codes, row, True)

    assert codes == {0: Progress.RECENT, 1: Progress.LEARNED, 2: Progress.LEARNED}


def test_lib_lp_2():
    """they become new, new, recent"""
    codes = {0: Progress.NEW, 1: Progress.RECENT, 2: Progress.LEARNED}

    for row in (0, 1, 2):
        codes = submit_answer(codes, row, False)

    assert codes == {0: Progress.NEW, 1: Progress.NEW, 2: Progress.RECENT}


def test_lib_lp_3():
    """0.5"""
    codes = {0: Progress.LEARNED, 1: Progress.RECENT, 2: Progress.RECENT, 3: Progress.NEW}

    assert calculate_learning_progress(codes) == 0.5


def test_lib_lp_4():
    """all codes are new"""
    codes = {0: Progress.LEARNED, 1: Progress.RECENT}

    assert reset_progress(codes) == {0: Progress.NEW, 1: Progress.NEW}


def test_lib_lp_5():
    """[0, 1, 2, 3, 4]"""
    codes = {row: Progress.NEW for row in range(7)}

    picked = pick_words(codes, lambda p: p == Progress.NEW, PickOrder.ORIGINAL, lambda size: 5)

    assert picked == [0, 1, 2, 3, 4]


def test_lib_lp_6():
    """5 distinct row keys, all from 0-6"""
    codes = {row: Progress.NEW for row in range(7)}

    for _ in range(RUNS):
        picked = pick_words(codes, lambda p: p == Progress.NEW, PickOrder.SHUFFLED, lambda size: 5)

        assert len(picked) == 5
        assert len(set(picked)) == 5
        assert set(picked) <= set(range(7))
