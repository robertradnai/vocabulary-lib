# Purpose

- To create quiz rounds based on the word lists
  and on the alternative expression repositories, 
  taking the user's learning progress into consideration.
  - A quiz round consists of a batch of flashcards and quizzes
    in a fixed order.
  - A flashcard consists of an expression in one language, 
    its translation to another language and additional remarks.
  - A word list consists of flashcards, language information
    and the learning progress.
- To show the learning progress to the user as a percentage.
- To reset the learning progress of the word list on request.
- To update the learning progress of the user after they 
  answer the multiple-choice quizzes.
- To list all expressions (in only one language) from a collection of
  word lists, these help in generating alternative (incorrect) answers
  for the multiple-choice quizzes.
- To read flashcards from CSV files so that existing Excel
  tables can be easily used. The CSV files don't contain the 
  learning progress.
- To add the learning progress to the word list
  by reading it from a human- and machine-readable
  file. Saving the learning progress to such a file 
  shall also be possible.

# How to install
```shell
pip install .
```
Requires Python 3.10 or newer. Dependencies (`openpyxl`, `ngram>=4`,
`dataclasses-json`) are installed automatically.

# How to use
```python
from vocabulary.dataaccess import build_word_list_csv, save_word_list_learning_progress_json
from vocabulary.wordlistquiz import create_quiz_round, submit_answers, get_learning_progress

# Flashcards from CSV text: lang1, lang2, remarks (optional) per line
csv_str = "Finnish,English,Description\ntalo,house,\nhuone,room,\nkissa,cat,\n"
word_list = build_word_list_csv("Finnish", "English", csv_str)
# Optional second form: restore saved progress (JSON text, row key -> code)
# word_list = build_word_list_csv("Finnish", "English", csv_str, progress_json)

# Create a quiz round; the last argument is the pool of expressions
# from which incorrect answer options are picked
quiz_round = create_quiz_round(word_list, "", ["koira", "auto", "puu", "lintu"])
for entry in quiz_round:
    if entry.flashcard is not None:   # flashcard to show first
        print(entry.flashcard.lang1, entry.flashcard.lang2)
    else:                             # multiple-choice question
        print(entry.question.instruction_content, entry.question.options)

# Submit answers (row key -> correct or not); returns the updated word list
answers = {e.question.row_key: True for e in quiz_round if e.question is not None}
word_list = submit_answers(word_list, answers)

print(get_learning_progress(word_list))  # 0.0 .. 1.0
progress_json = save_word_list_learning_progress_json(word_list.learning_progress_codes)
```
The legacy modules `vocabulary.vocabulary` and `vocabulary.stateless` are
kept for now but are not documented and should not get new users.

# How to run the tests
```shell
make setup   # creates venv/ with Python 3.10 and installs the package with dev tools
make check   # flake8 + pytest, run from the repository root
make check PYTHON=python3.12 VENV=venv312   # the same on Python 3.12
```

# How to create a binary package and source distribution
```shell
pip install build
python -m build
```
