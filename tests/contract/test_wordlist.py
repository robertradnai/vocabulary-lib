"""Contract tests for the wordlist component (ARCHITECTURE.md, rows LIB-WL-*)."""
import pytest

from vocabulary import WordList
from vocabulary.models import Flashcard, MultipleChoiceQuiz, QuizEntry, RenderedFlashcard


def test_lib_wl_1():
    """learning_progress_codes is {0: 1, 1: 1} (all new)"""
    word_list = WordList("Finnish", "English", {
        0: Flashcard("talo", "house", ""),
        1: Flashcard("huone", "room", ""),
    })

    assert word_list.learning_progress_codes == {0: 1, 1: 1}


def test_lib_wl_2():
    """ValueError"""
    with pytest.raises(ValueError):
        WordList("Finnish", "English", {0: Flashcard("talo", "house", "")}, {1: 1})

    word_list = WordList("Finnish", "English", {0: Flashcard("talo", "house", "")})
    with pytest.raises(ValueError):
        word_list.learning_progress_codes = {1: 1}


def test_lib_wl_3():
    """{"question": None, "flashcard": {"lang1", "lang2", "remarks", "lang1Header", "lang2Header",
    "remarksHeader"}} with the given values"""
    entry = QuizEntry(question=None, flashcard=RenderedFlashcard(
        lang1="talo", lang2="house", remarks="a building",
        lang1_header="Finnish", lang2_header="English", remarks_header="Remarks"))

    assert entry.to_dict() == {
        "question": None,
        "flashcard": {
            "lang1": "talo",
            "lang2": "house",
            "remarks": "a building",
            "lang1Header": "Finnish",
            "lang2Header": "English",
            "remarksHeader": "Remarks",
        },
    }


def test_lib_wl_4():
    """"question" has exactly the keys rowKey, instructionHeader, instructionContent, optionsHeader, options,
    correctAnswerIndices; "flashcard" is None"""
    entry = QuizEntry(question=MultipleChoiceQuiz(
        row_key=3, instruction_header="English", instruction_content="house",
        options_header="Finnish - How would you translate?", options=["talo", "talot"],
        correct_answer_indices=[0]), flashcard=None)

    result = entry.to_dict()

    assert set(result["question"].keys()) == {
        "rowKey", "instructionHeader", "instructionContent", "optionsHeader", "options", "correctAnswerIndices"}
    assert result["flashcard"] is None
