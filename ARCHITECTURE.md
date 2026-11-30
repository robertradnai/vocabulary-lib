# Architecture: vocabulary-lib

Status: as-is architecture, approved by the user on 2026-11-30 (Step 5).

## Context

The library holds the quiz logic of the vocabulary app: a word list with its
learning progress, the rules for how progress changes, how a quiz round is
put together, how wrong answer options are chosen, and how word lists and
progress are read from and written to text.

- Used by: **vocabulary-srv**. The server doesn't install the library; its
  Docker image contains a copy of the `vocabulary` package (decision Q11).
  The server calls only the `wordlistquiz` and `dataaccess` interfaces and
  the `WordList` class.
- Uses: no other repo. No web framework, no database.
- Data it shares with others: the word-list CSV format (files in
  vocabulary-config and vocabulary-srv test data), the progress JSON format
  (stored by the server in its database), and the quiz-entry JSON format
  (sent by the server to the front end).

## Components

| Component | Module | Responsibility | Used by |
|---|---|---|---|
| wordlist | `vocabulary/models.py` | The data: word list, flashcard, quiz entry | all components, srv |
| learningprogress | `vocabulary/learningprogress.py` | Progress codes and how answers change them; progress percentage | wordlistquiz |
| alternatives | `vocabulary/alternatives.py` | Choosing similar but wrong answer options | wordlistquiz |
| wordlistquiz | `vocabulary/wordlistquiz.py` | Building a quiz round, applying answers, progress of a list | srv |
| dataaccess | `vocabulary/dataaccess.py` | Word list from CSV + progress JSON, progress to JSON | srv |
| legacy | `vocabulary/vocabulary.py`, `vocabulary/stateless.py` | Old `Vocabulary` class API; no contract | lib tests only |

Dependency rules (allow-list: a component may use only what its row lists;
anything not listed is forbidden; tests are not covered):

| Component | Allowed internal | Allowed external |
|---|---|---|
| wordlist | — | `dataclasses-json` |
| learningprogress | — | — |
| alternatives | wordlist | `ngram` |
| wordlistquiz | wordlist, learningprogress, alternatives | — |
| dataaccess | wordlist | `openpyxl` |
| legacy | wordlist, learningprogress, alternatives, dataaccess, legacy | — |
| all components | — | Python standard library |

No row lists legacy except legacy itself, so nothing else may use it. The
package root `vocabulary/__init__.py` belongs to wordlist (it re-exports
`WordList`).

## Data formats

**Word-list CSV** (one file per shared word list):
- Comma-separated, standard CSV quoting (`kummi,"sponsor, godfather",`).
- Column 1: expression in `lang1` (the language being learned); column 2:
  translation in `lang2` (the learner's language); column 3, optional:
  remarks. Further columns are ignored.
- No header line: every line is a flashcard (Q34).
- Blank lines are skipped (Q36; known deviation LIB-DEV-1).
- The row key of a flashcard is its 0-based position among the non-blank
  lines.
- The language names are not in the file; they come from the shared-list
  metadata (vocabulary-srv / vocabulary-config).

**Progress JSON** (stored per user word list by the server):
- A JSON object: row key (as a string) → progress code, e.g.
  `{"0": 5, "1": 8}`.
- Codes: `1` = new, `5` = recent, `8` = learned.
- Its keys must be exactly the row keys of the word list.

**Quiz-entry JSON** (what `QuizEntry.to_dict()` returns; the server sends it
to the front end unchanged):
- Flashcard entry: `{"question": null, "flashcard": {"lang1", "lang2",
  "remarks", "lang1Header", "lang2Header", "remarksHeader"}}`.
- Question entry: `{"question": {"rowKey", "instructionHeader",
  "instructionContent", "optionsHeader", "options", "correctAnswerIndices"},
  "flashcard": null}`.

## wordlist

Responsibility: hold a word list (two language names, flashcards by row key,
one progress code per flashcard) and the data classes of a quiz round.

Interface:
- `WordList(lang1: str, lang2: str, flashcards: Dict[int, Flashcard],
  learning_progress_codes: Dict[int, int] = None, name=None)`; properties
  `lang1`, `lang2`, `name`, `flashcards`, `learning_progress_codes` (read and
  write). Exported as `vocabulary.WordList`.
- `Flashcard(lang1, lang2, remarks)`; `RenderedFlashcard(lang1, lang2,
  remarks, lang1_header, lang2_header, remarks_header)`;
  `MultipleChoiceQuiz(row_key, instruction_header, instruction_content,
  options_header, options, correct_answer_indices)`;
  `QuizEntry(question, flashcard)`. All four have `to_dict()` producing the
  quiz-entry JSON format (camelCase keys).
- Other classes in `models.py` (`Question`, `QuizPackage`, `WordCollection`,
  `LearningProgress`, `LearningProgressEntry`) serve legacy code only and have
  no contract.

Invariants: the keys of `learning_progress_codes` are always exactly the
keys of `flashcards`. A word list has at least one flashcard; the other
components may rely on this (Q35).

| ID | Given | When | Then |
|---|---|---|---|
| LIB-WL-1 | flashcards with row keys 0 and 1, no progress | a `WordList` is created | `learning_progress_codes` is `{0: 1, 1: 1}` (all new) |
| LIB-WL-2 | flashcards with row key 0 | a `WordList` is created with progress `{1: 1}`, or the progress is set to `{1: 1}` later | `ValueError` |
| LIB-WL-3 | a `QuizEntry` with no question and a `RenderedFlashcard` | `to_dict()` | `{"question": None, "flashcard": {"lang1", "lang2", "remarks", "lang1Header", "lang2Header", "remarksHeader"}}` with the given values |
| LIB-WL-4 | a `QuizEntry` with a `MultipleChoiceQuiz` and no flashcard | `to_dict()` | `"question"` has exactly the keys `rowKey`, `instructionHeader`, `instructionContent`, `optionsHeader`, `options`, `correctAnswerIndices`; `"flashcard"` is `None` |

## learningprogress

Responsibility: the meaning of progress codes, how an answer changes a code,
which words to pick by progress, and the progress percentage of a list.

Interface:
- `Progress.NEW = 1`, `Progress.RECENT = 5`, `Progress.LEARNED = 8`;
  `PickOrder.ORIGINAL`, `PickOrder.SHUFFLED`.
- `submit_answer(learning_progress_dict, row_id, correct) -> dict`
- `calculate_learning_progress(learning_status_dict) -> float`
- `reset_progress(learning_status_dict) -> dict`
- `pick_words(learning_progress_dict, filter_by_progress, order,
  max_count_from_size) -> List[int]`
- The other codes and functions (`QUEUE`, `ACTIVE1` … `RECENTQ`,
  `pick_word`, `_fill_groups`) serve legacy code only and have no contract.

Rules:
- Correct answer: new → recent, recent → learned, learned stays learned.
- Wrong answer: new stays new, recent → new, learned → recent.
- Progress of a list = (learned + 0.5 × recent) / number of flashcards.

| ID | Given | When | Then |
|---|---|---|---|
| LIB-LP-1 | codes new, recent, learned | each is answered correctly | they become recent, learned, learned |
| LIB-LP-2 | codes new, recent, learned | each is answered wrongly | they become new, new, recent |
| LIB-LP-3 | 4 flashcards: 1 learned, 2 recent, 1 new | progress is calculated | `0.5` |
| LIB-LP-4 | codes learned and recent | progress is reset | all codes are new |
| LIB-LP-5 | 7 flashcards, all new | `pick_words` with filter "new", order original, at most 5 | `[0, 1, 2, 3, 4]` |
| LIB-LP-6 | 7 flashcards, all new | `pick_words` with filter "new", order shuffled, at most 5 | 5 distinct row keys, all from 0–6 |

## alternatives

Responsibility: for a correct answer, choose wrong answer options that look
similar to it, so that questions aren't trivially easy.

Interface:
- `most_similar(expression: str, pool: List[str], shortlist_count: int,
  picked_count: int, similarity_func) -> List[str]`: takes the
  `shortlist_count` pool entries most similar to `expression` and returns
  `picked_count` of them in random order.
- `calc_similarity(expression_str: str, alternative_list: List[str]) ->
  List[float]`: one score per alternative (n-gram similarity plus word-count,
  character-count and punctuation similarity); higher = more similar.
- `AlternativePoolBuilder` has no users and no contract.

| ID | Given | When | Then |
|---|---|---|---|
| LIB-ALT-1 | expression `talo`, pool `talo, talossa, huone, talot, kissa, koira` | `most_similar(..., shortlist_count=50, picked_count=4, calc_similarity)` | 4 distinct options, all from the pool, none equal to `talo` |
| LIB-ALT-2 | expression `a`, pool `a, a, b` | `most_similar(..., 50, 4, calc_similarity)` | `["b"]` (duplicates and the expression itself are removed; fewer options if the pool is small) |
| LIB-ALT-3 | expression `talo`; pool `talot`, `talon`, `talos` plus 97 long unrelated phrases (`qwertyuiop asdfgh 0` … `96`) | `most_similar(..., shortlist_count=3, picked_count=2, calc_similarity)` | both options are among `talot`, `talon`, `talos` (only the shortlist of most similar entries is used) |
| LIB-ALT-4 | expression `talossa`, alternatives `talossa`, `koira` | `calc_similarity` | 2 scores; the score of `talossa` is higher than the score of `koira` |

## wordlistquiz

Responsibility: the quiz API the server uses: build one quiz round from a
word list, apply the answers of a round, report and reset progress.

Interface:
- `create_quiz_round(word_list: WordList, quiz_type: str,
  alternative_answers: List[str]) -> List[QuizEntry]`
- `submit_answers(word_list: WordList, answers: Dict[int, bool]) -> WordList`
  (returns the updated word list; callers use the returned object)
- `get_learning_progress(word_list: WordList) -> float`
- `reset_learning_progress(word_list: WordList) -> WordList`

Rules of a quiz round, in this order:
1. Flashcards for the first 5 new words (in row-key order).
2. Questions on the same 5 new words, in random order.
3. Questions on up to 5 recent words, in random order.
4. Questions on 3 learned words, only if more than 10 words are learned.

A question shows the `lang2` translation and asks for the `lang1` expression;
its options are the correct expression plus up to 4 wrong ones chosen by
`alternatives` from `alternative_answers`, in random order. `quiz_type` is
accepted but has no effect (Q37). Precondition for all functions: the word
list has at least one flashcard (Q35).

| ID | Given | When | Then |
|---|---|---|---|
| LIB-QUIZ-1 | a Finnish–English list of 15 new words | a quiz round is created | 10 entries: first 5 flashcards for rows 0–4 in order, with headers `Finnish`, `English`, `Remarks`; then 5 questions on rows 0–4 in any order |
| LIB-QUIZ-2 | the round of LIB-QUIZ-1, pool = all `lang1` expressions of the list | each question is inspected | `instructionHeader` = `English`, `instructionContent` = the row's `lang2`, `optionsHeader` = `Finnish - How would you translate?`; 5 distinct options; the option at `correctAnswerIndices[0]` is the row's `lang1` and appears once |
| LIB-QUIZ-3 | 15 words: 12 learned, 3 recent | a quiz round is created | 6 questions, no flashcards: first the 3 recent words, then 3 learned words |
| LIB-QUIZ-4 | 15 words: 10 learned, 5 new | a quiz round is created | 10 entries (5 flashcards, 5 questions), no question on a learned word |
| LIB-QUIZ-5 | 15 words: 7 recent, 8 new | a quiz round is created | the recent part has exactly 5 questions, all on recent words |
| LIB-QUIZ-6 | 2 new words `a`, `b`, pool `a, b` | a quiz round is created | each question has exactly the 2 options `a` and `b` |
| LIB-QUIZ-7 | the list of LIB-QUIZ-1 | rounds are created with `quiz_type` `dummy` and `anything` | both rounds have the same structure |
| LIB-QUIZ-8 | 3 words with codes new, recent, learned | answers `{0: true, 1: true, 2: true}` are submitted | the returned list has codes recent, learned, learned |
| LIB-QUIZ-9 | 3 words with codes new, recent, learned | answers `{0: false, 1: false, 2: false}` are submitted | the returned list has codes new, new, recent |
| LIB-QUIZ-10 | a list of 1 word | an answer for row key 7 is submitted | `KeyError` |
| LIB-QUIZ-11 | 4 words: 1 learned, 2 recent, 1 new | progress is requested | `0.5` |
| LIB-QUIZ-12 | 2 words: learned and recent | progress is reset | the returned list has all codes new |

## dataaccess

Responsibility: build a `WordList` from the word-list CSV and an optional
progress JSON, and turn progress back into JSON.

Interface:
- `build_word_list_csv(lang1, lang2, flashcards_csv_str,
  learning_progress_json_str=None) -> WordList`
- `save_word_list_learning_progress_json(learning_progress: Dict[int, int])
  -> str`
- The Excel and pickle functions (`WordListDaoExcel`, `load_wordlist_book`,
  `save_wordlist_book`, `word_collection_to_pickle`, …) serve legacy code only
  and have no contract. `read_flashcards_from_csv_string` is internal.

| ID | Given | When | Then |
|---|---|---|---|
| LIB-DA-1 | CSV `talo,house,` / `huone,room,big room`, languages Finnish and English | a word list is built without progress | 2 flashcards, row keys 0 and 1, remarks `""` and `big room`; languages Finnish and English; all codes new |
| LIB-DA-2 | CSV lines `a,b` and `c,d,e,1` | a word list is built | remarks `""` for row 0 (missing column) and `e` for row 1 (4th column ignored) |
| LIB-DA-3 | CSV whose first line is `Finnish,English,Description` | a word list is built | that line is flashcard 0 (no header handling, Q34) |
| LIB-DA-4 | CSV `kummi,"sponsor, godfather",` | a word list is built | `lang2` is `sponsor, godfather` |
| LIB-DA-5 | a 2-line CSV and progress `{"0": 5, "1": 8}` | a word list is built | codes `{0: 5, 1: 8}` |
| LIB-DA-6 | a 1-line CSV and progress `{"0": 5, "1": 8}` | a word list is built | `ValueError` |
| LIB-DA-7 | progress `{0: 5, 1: 8}` | it is saved as JSON | `'{"0": 5, "1": 8}'` |
| LIB-DA-8 | CSV `a,b,` / *(blank line)* / `c,d,` | a word list is built | 2 flashcards: row 0 = `a`, row 1 = `c` (known deviation LIB-DEV-1) |

## Known deviations

| ID | Row | Today | Contract |
|---|---|---|---|
| LIB-DEV-1 | LIB-DA-8 | a blank line in the CSV raises `IndexError` | blank lines are skipped |

## Legacy

`vocabulary/vocabulary.py` (`Vocabulary` class) and `vocabulary/stateless.py`
are the API from before the restructuring. They have no contract, are used
only by the library's own tests, and no component may start using them.
They are kept (Q24).

## Decisions

- The server gets the library as copied source, not as an installed package
  (Q11); this contract applies to that copy.
- The library declares minimum dependency versions only, no lock file
  (Step 2).
- Word-list CSV files have no header line (Q34); blank lines are skipped
  (Q36); a word list has at least one flashcard (Q35). `quiz_type` has no
  effect (Q37); the quiz-round rules are the as-is ones (Q38).
- Dependency rules are allow-lists ("Allowed internal", "Allowed external"):
  anything not listed is forbidden (Q45, approved 2026-11-30).
