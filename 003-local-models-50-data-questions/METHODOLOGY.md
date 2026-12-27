# Method for test 003

The repo-wide rules are in [../METHODOLOGY.md](../METHODOLOGY.md). This file adds the rules for grading model answers.

## Questions and gold answers

- 50 questions, 25 on TAXI and 25 on SO. Per dataset: 10 easy (one table, one filter or total), 10 medium (joins, groups, percentages, ranked lists), 5 hard (window functions, first answer times, month over month change).
- Each gold query was checked three ways: it was run and read by hand; the hard ones were written a second way (self join instead of window function, IN instead of a join) and gave the same result; and ranked lists were checked for ties at the cut-off (none). One tie inside a list (S25, places 3 and 4 both 3,647) is handled by the order rule below.
- Data quirks the gold answers handle: 5 answers are the accepted answer of two questions each (S17 uses IN, not a join); 6 questions from 2022 show a first answer a few seconds before the question (merged questions), kept as they are; 11.6 million 2025 taxi trips have payment type 0 (Flex Fare) with no passenger count or rate code, kept as they are.
- The glossary in the prompt fixes the words a question depends on, so a right answer needs SQL skill, not a guess about what "revenue" or "answered" means.

## Prompt

Same text for every model: a short system line, the tables for that question's dataset with comments, the glossary, three output rules (percentages 0 to 100, months as 1 to 12, only the asked columns), and the question. No examples. The model answers with one query in a ```sql block. Thinking models keep their default thinking mode; their thinking tokens count in time and tokens.

## Running

- Ollama on one Mac, models at Q4 as published in the Ollama library, tag and digest recorded.
- temperature 0, seed = try number (1, 2, 3), context 8,192 tokens, at most 8,192 new tokens per answer.
- Each model is loaded once before its first question, so "seconds per answer" never includes loading. It is unloaded after its last question.
- The runner waits for a quiet Mac before each model (1-minute load under 4, at least 30% memory available, no render or transcription running). The machine state after each reply is saved with it.
- The SQL is not run during the model run. `grade.py` runs it afterwards, so the database never competes with the model.

## Grading

1. **Find the query:** the last ```sql block in the reply (else the last ``` block, else text starting with SELECT or WITH). Thinking text is ignored.
2. **Run it:** DuckDB, read-only, no file or network access, 60 second limit.
3. **Compare results, not SQL:**
   - The row count must match.
   - Every gold column must match a different returned column, so that the rows match as a multiset. Extra returned columns are allowed. Column names do not matter.
   - Whole numbers in the gold must match exactly. Decimal numbers match within 0.05 or 0.1%, whichever is larger, so rounding to 2 decimals is fine. Text matches ignoring case and outer spaces.
   - When the question asks for a ranked list ("busiest first", "top 5"), the returned rows must follow the gold order of the ranking column. Ties may come in any order.
4. **Status of each try:** right; wrong but sure (ran, wrong answer); SQL error (failed or over 60 s); no query; ran out of tokens (hit the 8,192 token limit).

`test_grade.py` checks the grader: every gold query grades right against itself, and hand-made right variants (rounded, extra column, swapped columns, other tie order) and wrong variants (0 to 1 instead of percent, wrong order, wrong borough, wrong table) grade as expected.

## Known limits

- One prompt style. A different prompt, examples, or a schema tool would change the scores.
- 50 questions is a small set; one question is 2 points of the score. Results per tier rest on 10 or fewer questions.
- Temperature 0 makes tries nearly the same; the 3 tries mostly show stability, not luck.
- Memory on Apple silicon: the loaded size from Ollama is the main figure. Process memory alone misses GPU memory.
