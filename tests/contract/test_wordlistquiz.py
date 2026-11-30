"""Contract tests for the wordlistquiz component (ARCHITECTURE.md, rows LIB-QUIZ-*)."""
import pytest

from vocabulary import WordList, wordlistquiz
from vocabulary.learningprogress import Progress
from vocabulary.models import Flashcard

RUNS = 20

NEW, RECENT, LEARNED = Progress.NEW, Progress.RECENT, Progress.LEARNED

FINNISH_ENGLISH = [
    ("talo", "house"), ("huone", "room"), ("kissa", "cat"), ("koira", "dog"), ("auto", "car"),
    ("kirja", "book"), ("pöytä", "table"), ("tuoli", "chair"), ("ikkuna", "window"), ("ovi", "door"),
    ("vesi", "water"), ("leipä", "bread"), ("maito", "milk"), ("omena", "apple"), ("kukka", "flower"),
]


def make_word_list(codes=None, words=FINNISH_ENGLISH):
    flashcards = {row: Flashcard(lang1, lang2, "") for row, (lang1, lang2) in enumerate(words)}
    progress = None if codes is None else dict(enumerate(codes))
    return WordList("Finnish", "English", flashcards, progress)


def pool_of(word_list):
    return [flashcard.lang1 for flashcard in word_list.flashcards.values()]


def create_round(word_list, quiz_type="dummy"):
    return [entry.to_dict() for entry in
            wordlistquiz.create_quiz_round(word_list, quiz_type, pool_of(word_list))]


def is_flashcard(entry):
    return entry["question"] is None and entry["flashcard"] is not None


def is_question(entry):
    return entry["question"] is not None and entry["flashcard"] is None


def rows_with(codes, code):
    return {row for row, c in enumerate(codes) if c == code}


def test_lib_quiz_1():
    """10 entries: first 5 flashcards for rows 0-4 in order, with headers Finnish, English, Remarks;
    then 5 questions on rows 0-4 in any order"""
    word_list = make_word_list()

    for _ in range(RUNS):
        entries = create_round(word_list)

        assert len(entries) == 10
        for row, entry in enumerate(entries[:5]):
            assert is_flashcard(entry)
            flashcard = entry["flashcard"]
            assert flashcard["lang1"] == FINNISH_ENGLISH[row][0]
            assert flashcard["lang2"] == FINNISH_ENGLISH[row][1]
            assert flashcard["lang1Header"] == "Finnish"
            assert flashcard["lang2Header"] == "English"
            assert flashcard["remarksHeader"] == "Remarks"
        assert all(is_question(entry) for entry in entries[5:])
        assert sorted(entry["question"]["rowKey"] for entry in entries[5:]) == [0, 1, 2, 3, 4]


def test_lib_quiz_2():
    """instructionHeader = English, instructionContent = the row's lang2, optionsHeader =
    Finnish - How would you translate?; 5 distinct options; the option at correctAnswerIndices[0] is the
    row's lang1 and appears once"""
    word_list = make_word_list()

    for _ in range(RUNS):
        questions = [entry["question"] for entry in create_round(word_list) if is_question(entry)]

        assert len(questions) == 5
        for question in questions:
            lang1, lang2 = FINNISH_ENGLISH[question["rowKey"]]
            assert question["instructionHeader"] == "English"
            assert question["instructionContent"] == lang2
            assert question["optionsHeader"] == "Finnish - How would you translate?"
            options = question["options"]
            assert len(options) == 5
            assert len(set(options)) == 5
            assert set(options) <= set(pool_of(word_list))
            assert options[question["correctAnswerIndices"][0]] == lang1
            assert options.count(lang1) == 1


def test_lib_quiz_3():
    """6 questions, no flashcards: first the 3 recent words, then 3 learned words"""
    codes = [LEARNED] * 12 + [RECENT] * 3
    word_list = make_word_list(codes)

    for _ in range(RUNS):
        entries = create_round(word_list)

        assert len(entries) == 6
        assert all(is_question(entry) for entry in entries)
        row_keys = [entry["question"]["rowKey"] for entry in entries]
        assert set(row_keys[:3]) == rows_with(codes, RECENT)
        assert len(set(row_keys[3:])) == 3
        assert set(row_keys[3:]) <= rows_with(codes, LEARNED)


def test_lib_quiz_4():
    """10 entries (5 flashcards, 5 questions), no question on a learned word"""
    codes = [LEARNED] * 10 + [NEW] * 5
    word_list = make_word_list(codes)

    for _ in range(RUNS):
        entries = create_round(word_list)

        assert len(entries) == 10
        assert sum(is_flashcard(entry) for entry in entries) == 5
        questions = [entry["question"] for entry in entries if is_question(entry)]
        assert len(questions) == 5
        assert not {question["rowKey"] for question in questions} & rows_with(codes, LEARNED)


def test_lib_quiz_5():
    """the recent part has exactly 5 questions, all on recent words"""
    codes = [RECENT] * 7 + [NEW] * 8
    word_list = make_word_list(codes)

    for _ in range(RUNS):
        entries = create_round(word_list)

        # rules 1 and 2: 5 flashcards and 5 questions on new words come first
        recent_part = entries[10:]
        assert len(recent_part) == 5
        assert all(is_question(entry) for entry in recent_part)
        row_keys = [entry["question"]["rowKey"] for entry in recent_part]
        assert len(set(row_keys)) == 5
        assert set(row_keys) <= rows_with(codes, RECENT)


def test_lib_quiz_6():
    """each question has exactly the 2 options a and b"""
    word_list = make_word_list(words=[("a", "x"), ("b", "y")])

    for _ in range(RUNS):
        entries = wordlistquiz.create_quiz_round(word_list, "dummy", ["a", "b"])
        questions = [entry.to_dict()["question"] for entry in entries if entry.question is not None]

        assert len(questions) == 2
        for question in questions:
            assert sorted(question["options"]) == ["a", "b"]


def test_lib_quiz_7():
    """both rounds have the same structure"""
    word_list = make_word_list()

    def structure(entries):
        kinds = ["flashcard" if is_flashcard(entry) else "question" for entry in entries]
        flashcards = [entry["flashcard"] for entry in entries if is_flashcard(entry)]
        question_rows = sorted(entry["question"]["rowKey"] for entry in entries if is_question(entry))
        return kinds, flashcards, question_rows

    for _ in range(RUNS):
        assert structure(create_round(word_list, "dummy")) == structure(create_round(word_list, "anything"))


def test_lib_quiz_8():
    """the returned list has codes recent, learned, learned"""
    word_list = make_word_list([NEW, RECENT, LEARNED], words=FINNISH_ENGLISH[:3])

    result = wordlistquiz.submit_answers(word_list, {0: True, 1: True, 2: True})

    assert result.learning_progress_codes == {0: RECENT, 1: LEARNED, 2: LEARNED}


def test_lib_quiz_9():
    """the returned list has codes new, new, recent"""
    word_list = make_word_list([NEW, RECENT, LEARNED], words=FINNISH_ENGLISH[:3])

    result = wordlistquiz.submit_answers(word_list, {0: False, 1: False, 2: False})

    assert result.learning_progress_codes == {0: NEW, 1: NEW, 2: RECENT}


def test_lib_quiz_10():
    """KeyError"""
    word_list = make_word_list(words=FINNISH_ENGLISH[:1])

    with pytest.raises(KeyError):
        wordlistquiz.submit_answers(word_list, {7: True})


def test_lib_quiz_11():
    """0.5"""
    word_list = make_word_list([LEARNED, RECENT, RECENT, NEW], words=FINNISH_ENGLISH[:4])

    assert wordlistquiz.get_learning_progress(word_list) == 0.5


def test_lib_quiz_12():
    """the returned list has all codes new"""
    word_list = make_word_list([LEARNED, RECENT], words=FINNISH_ENGLISH[:2])

    result = wordlistquiz.reset_learning_progress(word_list)

    assert result.learning_progress_codes == {0: NEW, 1: NEW}
