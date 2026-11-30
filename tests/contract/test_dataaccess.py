"""Contract tests for the dataaccess component (ARCHITECTURE.md, rows LIB-DA-*)."""
import pytest

from vocabulary.dataaccess import build_word_list_csv, save_word_list_learning_progress_json


def test_lib_da_1():
    """2 flashcards, row keys 0 and 1, remarks "" and big room; languages Finnish and English; all codes new"""
    word_list = build_word_list_csv("Finnish", "English", "talo,house,\nhuone,room,big room\n")

    assert sorted(word_list.flashcards.keys()) == [0, 1]
    assert (word_list.flashcards[0].lang1, word_list.flashcards[0].lang2) == ("talo", "house")
    assert (word_list.flashcards[1].lang1, word_list.flashcards[1].lang2) == ("huone", "room")
    assert word_list.flashcards[0].remarks == ""
    assert word_list.flashcards[1].remarks == "big room"
    assert word_list.lang1 == "Finnish"
    assert word_list.lang2 == "English"
    assert word_list.learning_progress_codes == {0: 1, 1: 1}


def test_lib_da_2():
    """remarks "" for row 0 (missing column) and e for row 1 (4th column ignored)"""
    word_list = build_word_list_csv("Finnish", "English", "a,b\nc,d,e,1\n")

    assert word_list.flashcards[0].remarks == ""
    assert word_list.flashcards[1].remarks == "e"


def test_lib_da_3():
    """that line is flashcard 0 (no header handling, Q34)"""
    word_list = build_word_list_csv("Finnish", "English", "Finnish,English,Description\ntalo,house,\n")

    assert len(word_list.flashcards) == 2
    flashcard = word_list.flashcards[0]
    assert (flashcard.lang1, flashcard.lang2, flashcard.remarks) == ("Finnish", "English", "Description")


def test_lib_da_4():
    """lang2 is sponsor, godfather"""
    word_list = build_word_list_csv("Finnish", "English", 'kummi,"sponsor, godfather",\n')

    assert word_list.flashcards[0].lang2 == "sponsor, godfather"


def test_lib_da_5():
    """codes {0: 5, 1: 8}"""
    word_list = build_word_list_csv("Finnish", "English", "talo,house,\nhuone,room,\n", '{"0": 5, "1": 8}')

    assert word_list.learning_progress_codes == {0: 5, 1: 8}


def test_lib_da_6():
    """ValueError"""
    with pytest.raises(ValueError):
        build_word_list_csv("Finnish", "English", "talo,house,\n", '{"0": 5, "1": 8}')


def test_lib_da_7():
    """'{"0": 5, "1": 8}'"""
    assert save_word_list_learning_progress_json({0: 5, 1: 8}) == '{"0": 5, "1": 8}'


@pytest.mark.xfail(strict=True, reason="LIB-DEV-1: a blank line in the CSV raises IndexError")
def test_lib_da_8():
    """2 flashcards: row 0 = a, row 1 = c (known deviation LIB-DEV-1)"""
    word_list = build_word_list_csv("Finnish", "English", "a,b,\n\nc,d,\n")

    assert sorted(word_list.flashcards.keys()) == [0, 1]
    assert word_list.flashcards[0].lang1 == "a"
    assert word_list.flashcards[1].lang1 == "c"
