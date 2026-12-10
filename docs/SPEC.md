# VerbatimIQ: Product and Build Specification

This is the secondary README. It records what VerbatimIQ does, why each rule exists, and how the code is organized. For installation, the user manual, and known risks, see the main [README](../README.md).

**Working name history:** the project was specified under the working name *InsightSynth* and renamed **VerbatimIQ** before the first release. The interactive screen catalog (every terminal screen, including errors, edge cases, going back, undo, and exit) was produced under the working name and is available on request.

---

## Contents

1. [What it is](#1-what-it-is)
2. [The PM story](#2-the-pm-story)
3. [Data model](#3-data-model)
4. [Business rules](#4-business-rules)
5. [Algorithms](#5-algorithms)
6. [Modules and functions](#6-modules-and-functions)
7. [Navigation rules](#7-navigation-rules)
8. [Error handling](#8-error-handling)
9. [How it meets the Rush criteria](#9-how-it-meets-the-rush-criteria)
10. [Changes from the first specification](#10-changes-from-the-first-specification)
11. [Out of scope](#11-out-of-scope)

---

## 1. What it is

VerbatimIQ is a terminal application for anyone who runs user interviews: product managers, designers, founders, and researchers. The user imports an interview transcript (.txt, .md, or .docx) or types a short answer, marks who each speaker is, and reviews the topics that the keyword tagger suggests. VerbatimIQ then:

- **Ranks pain points** by how many different people mention them, multiplied by how severe they are.
- **Labels each topic's signal** as STRONG, MODERATE, or WEAK, based on the share of participants.
- **Breaks topics down by segment**, for example buyers and sellers.
- **Keeps every sentence**: sentences that match no topic are saved as "unmatched" for later review.
- **Exports** quotes and the report to CSV or Markdown.

It runs offline, uses only the Python standard library, and works for any product: segments and starter topics are set in `data.py`.

---

## 2. The PM story

### 2.1 Problem

After eight to ten interviews, notes are spread across documents and sticky notes. Synthesis is driven by memory, so the loudest participant or the most recent interview carries the most weight. Teams build for one frustrated user or miss a pain that five people mentioned quietly.

### 2.2 What VerbatimIQ does differently

1. **It counts people instead of quotes.** A participant who repeats a complaint five times still counts as one person.
2. **Severity has a fixed scale** from 1 (minor annoyance) to 5 (blocker or would switch products), so ratings are comparable.
3. **Weak signals are labeled instead of hidden.** A topic from one person is always WEAK and a cue to interview more people instead of building something.
4. **Every number traces back to evidence.** The report shows reach, segment split, and the highest-severity quote for any topic.
5. **Suggestions are easy to check.** Each suggested topic shows the keywords that triggered it, [v] view all shows every sentence, and random spot checks measure how often the tagger is wrong.
6. **Built for real transcripts.** Only the participants' lines are tagged, so interviewer questions never count as pain points. Group interviews are supported, and each person is counted separately.
7. **Product-agnostic.** Segments and topics are data, not code.

### 2.3 Built to be cloned and used at work

- **Standard library only:** no installation, so it runs on company laptops that block package installs.
- **Try it in 30 seconds:** the fictional sample study loads on the first run.
- **Data stays on the laptop:** no AI and no API calls; `insights.json`, `transcripts/`, `exports/`, `backups/`, and `errors.log` are kept out of git.
- **One configuration file:** `data.py`.
- **MIT license:** teams can use and adapt it.

---

## 3. Data model

All data is saved in `insights.json`. Lists and dictionaries map directly to JSON.

```python
SEVERITY = {1: "minor annoyance", 2: "easy workaround", 3: "slows me down every week",
            4: "costs real time or money", 5: "blocker / would switch products"}

SEGMENTS = ["buyers", "sellers"]          # set once in data.py

participants = {                          # dict: participant ID -> record
    "P02": {"id": "P02", "name": "Ben Carter", "segment": "buyers"},
}

interviews = {                            # dict: interview ID -> record
    "I07": {"id": "I07", "date": "2026-11-02", "source": "transcript",
            "files": ["interview_p04_2026-11-02.txt"], "hashes": ["<sha256 of the text>"]},
}

answers = [                               # list: one per participant per interview
    {"id": "A03", "pid": "P02", "interview": "I07", "speakers": ["Speaker 2"],
     "text": "The app froze at payment ..."},
]

quotes = [                                # list: one per accepted topic, or one per "unmatched" sentence
    {"id": "Q04", "pid": "P02", "answer_id": "A03", "interview": "I07",
     "topic": "speed-reliability", "severity": 5, "added_at": "2026-11-02 15:20",
     "text": "The app froze at payment and I didn't know if my order went through."},
    {"id": "Q05", "pid": "P02", "answer_id": "A03", "interview": "I07",
     "topic": "unmatched", "severity": None, "added_at": "2026-11-02 15:20",
     "text": "I usually shop on my phone during lunch."},
]

topics = {                                # dict: topic name -> keywords
    "speed-reliability": {"keywords": ["slow", "crash", "load", ...], "created": "", "order": 4},
    "returns": {"keywords": ["return", "refund"], "created": "2026-11-07 15:31:02.000000", "order": 0},
}
```

### 3.1 Field rules

| Field | Format | Notes |
|---|---|---|
| Participant ID | P01, P02, ... | Created by the system; typed exactly when referenced. |
| Participant name | 2 to 40 characters | Stored as typed; pseudonyms are recommended. |
| Segment | One value from `SEGMENTS` | Exact match. Segment names in `data.py` must be lowercase, without spaces, and at least 2 characters. |
| Interview date | YYYY-MM-DD | Belongs to the interview, not the participant. Cannot be in the future. Enter = today. |
| Quote ID | Q01, Q02, ... | Created by the system. |
| Quote text | One or more sentences | A tagged quote holds all sentences of one topic from one answer; an "unmatched" quote holds one sentence. |
| Topic | A key of `topics`, or "unmatched" | Topic names: at least 3 characters; lowercase letters, numbers, and hyphens only; "unmatched" is reserved. |
| Keyword | 2 to 40 characters | Stored in lowercase. A keyword may belong to more than one topic after a warning. |
| Severity | Whole number 1 to 5, or None | None only for "unmatched". |
| Transcript text | .txt, .md, or .docx | Up to 1 MB of text per interview session. |
| Typed answer | 10 to 1,000 characters | One paragraph. |

**Calculated, never stored:** reach, common segment, average severity, score, and signal (see A1).

---

## 4. Business rules

The Rush brief requires at least three rules written with if/elif/else. VerbatimIQ has twelve.

| # | Rule | What happens |
|---|---|---|
| R1 | Severity must be a whole number from 1 to 5. | Rejected; asks again. |
| R2 | Each speaker kept for tagging must be linked to a participant. | Pick an existing ID (`e`) or create a new participant on the spot (`n`). |
| R3 | No duplicate typed answers (same participant and same text, ignoring case and spacing). | Rejected; shows the existing answer ID. |
| R4 | Deleting a participant who has quotes. | Warns how many quotes and interviews go with them; asks to confirm; offers undo. |
| R5 | A topic must exist. | Pick from the list, create a new topic (`c`), or choose "unmatched". |
| R6 | A topic mentioned by only one person. | Labeled WEAK, whatever its percentage. |
| R7 | The interview date cannot be in the future. | Rejected. |
| R8 | Topic names must be unique and use lowercase letters, numbers, and hyphens. | Rejected with an example of the format. |
| R9 | Transcript files must be .txt, .md, or .docx, with 1 MB of text or less per session. | Unsupported files are skipped in the list; oversized selections are rejected. |
| R10 | Only speakers marked as participants are tagged. | Interviewer lines and skipped speakers are never counted. |
| R11 | Every text field needs at least 2 characters (topic names 3). | Rejected; guarantees that `b` and `m` are never valid data. |
| R12 | A file whose text matches an imported file. | Warns and asks whether to import it again. |

---

## 5. Algorithms

The brief requires at least two data-processing operations. VerbatimIQ has six.

### A1: Topic ranking and signal

- *people* = number of different participants with a quote on the topic, in the current view (overall or one segment).
- For each person, take their highest severity on the topic; *average severity* = the mean of those values.
- *score* = people × average severity.
- *reach* = people / participants in the view, shown as `x/X (aa.a%)`.
- *common segment* = the segment with the most of those people (overall view only).
- Sort by score, then average severity, then people (all highest first), then topic name.
- *Signal:* WEAK if only one person; otherwise STRONG at 50% or more, MODERATE at 25% to 49.9%, and WEAK below 25%.

### A2: Sentence splitting and keyword tagging

- Split at `.`, `!`, or `?` followed by a space, so `3.5` and `$4.99` stay whole. A piece that ends with a known abbreviation (e.g., i.e., etc., Mr., Ms., Mrs., Dr., vs., approx.) is joined to the next piece; only the whole last word is checked.
- For each sentence, count the keyword matches of every topic. Single words match whole words only; phrases and Thai keywords match as text.
- The topic with the most matches is suggested. A tie goes to the topic that appears first in the topic list.
- No match: the sentence is saved as "unmatched" (not scored; reviewable in menu 2).
- Sentences with the same topic are grouped, so each participant gets at most one quote per topic per interview.

### A3: View and search

- Filters: keyword (case-insensitive text search), segment, topic, participant, date or date range, and minimum severity, combined with AND.
- Sort: newest interview date, highest severity, or topic A to Z (newest first within each).
- "unmatched" sentences are listed with pain words first (words in `PAIN_WORDS` such as "but", "never", and "wish").
- Pages of 10: page count = (results + 9) // 10; each page is a slice of the result list.

### A4: Segment breakdown

- For each topic, count people per segment. Used for the Common segment column and the segment split in a topic search.
- The by-segment report recalculates A1 for the participants of one segment.

### A5: Transcript parsing

- Markdown cleanup (bold, quotes, bullets, tables), timestamps removed.
- A line that starts with a name (one to three words, capitalized or Thai) and a colon begins a new turn; lines without a name continue the current speaker.
- A short capitalized line that repeats at least three times is treated as a name on its own line.
- A heading starts a "(no speaker)" block, so summaries and action items are not credited to a participant.
- Fewer than two named speakers: the whole text is assigned to one participant, with a warning.
- .docx: paragraphs read from `word/document.xml` with `zipfile` and `xml.etree.ElementTree`; heading styles become headings.

### A6: Spot checks

- After each transcript import, accepted sentences are shuffled and shown five at a time (`random.shuffle`). Each answer is `y` (right topic) or `n` (pick the right topic or "unmatched"). The result is shown as correct out of checked, with the number fixed.

---

## 6. Modules and functions

| Module | Main functions |
|---|---|
| `main.py` | `check_config()`, `print_header(store)`, `print_menu()`, `reset_all(store)`, `main()` |
| `data.py` | Settings only: `SEGMENTS`, `SEVERITY`, `STARTER_TOPICS`, `PAIN_WORDS`, limits |
| `utils.py` | `ask()`, `BackToMenu`, `GoBack`, `run_steps()`, `get_int()`, `get_text()`, `get_yes_no()`, `get_date()`, `check_date()`, `parse_numbers()`, `page_bounds()`, `shorten()`, `plural()`, `end_sentence()` |
| `storage.py` | `Store` (`save()`, `load()`, `load_sample()`, `backup()`, `reset()`, `tagged_quotes()`, `unmatched()`, `find_quote()`, `next_id()`, `topic_names()`, `review_order()`), `starter_topics()`, `log_error()` |
| `transcripts.py` | `list_pending()`, `read_file()`, `read_docx()`, `text_hash()`, `clean_line()`, `match_label()`, `name_lines()`, `parse_turns()`, `find_speakers()`, `has_names()`, `participant_text()` |
| `tagger.py` | `split_sentences()`, `keyword_hits()`, `tag_sentence()`, `pain_words_in()` |
| `interview.py` | `add_interview()`, `pick_files()`, `check_picked()`, `import_transcript()`, `mark_speakers()`, `review_interview()`, `review_steps()`, `view_all()`, `edit_topic_sentences()`, `spot_check()`, `save_interview()`, `typed_answer()` |
| `quotes.py` | `view_interview()`, `ask_filters()`, `parse_range()`, `search_quotes()`, `show_results()`, `show_unmatched()`, `edit_delete()`, `quote_editor()`, `change_topic()`, `change_severity()`, `change_date()`, `delete_quote()`, `participant_menu()` |
| `participants.py` | `participant_form()` (shared by adding and editing), `ask_segment()`, `ask_participant_id()`, `edit_participant()`, `delete_participant()`, `restore()` |
| `analysis.py` | `topic_stats()`, `rank_topics()`, `signal()`, `synthesis_report()`, `report_screen()`, `search_topic()`, `shared_keywords()`, `show_shared()`, `export_report()` |
| `topics.py` | `manage_topics()`, `add_topic()`, `edit_topic()`, `prefilled()`, `pick_topic()`, `resolve_topic()`, `check_name()`, `parse_keywords()`, `confirm_shared()` |
| `export.py` | `export_menu()`, `quote_rows()`, `save_table()`, `write_table()` |

---

## 7. Navigation rules

- Every prompt goes through `ask()`. Typing `m` raises `BackToMenu`, which `main()` catches to return to the main menu from any depth. Typing `b` raises `GoBack`, which the current flow catches to return one step.
- Forms are built as a list of steps run by `run_steps()`: `GoBack` in a step reruns the previous step; `GoBack` in the first step is passed to the caller.
- `b` and `u` are different: back moves one step and never restores data; undo appears only right after a delete and restores it.
- During an interview review, `m` asks for confirmation, because the interview and any new participants are saved together at the end.
- On a menu opened from the main menu, `b` and `m` do the same thing.
- Any list longer than ten items is shown in pages. Where numbers pick items (file lists, sentence lists, topic lists), there is no page jump by number.
- Optional fields state what Enter means: `press Enter = all`, `press Enter = keep`, `press Enter = today`, or `press Enter = skip`.
- Spot-check answers accept only `y` or `n`, and the RESET confirmation cancels on any input other than `RESET`.

---

## 8. Error handling

| Type of problem | Example | How VerbatimIQ handles it |
|---|---|---|
| Wrong type | "abc" for severity or a menu option | Compared as text against the valid options; asks again. |
| Symbols | `%$#!~` at any prompt | Treated as plain text; never run as code or used as a search pattern. |
| Out of range | severity 0 or 6; menu 15 | Message with the valid range; asks again. |
| Empty input | Enter on a required field | Message ("Please type a segment."); asks again. |
| Too short or too long | typed answer "ok"; a 1,240-character paste | 10 to 1,000 characters for typed answers; longer text goes through transcript import. |
| Different case | `p04`, `Sellers` | Exact matching: "p04 not found. Please check your spelling." |
| ID not found | P99, Q99 | "P99 not found. Please check your spelling." |
| Invalid date | `02/11/2026`, `2026-02-30`, a future date, "today" | Format, calendar, and future-date checks; asks again. |
| Invalid date range | `2026-08-01,`, `, 2026-08-08`, a dash instead of a comma, three dates, the later date first | A specific message for each case; asks again. |
| Invalid number list | `7, x`; 20 when there are 12 sentences | "Please type only numbers from 1 to 12, separated by commas (e.g., 7, 9)." |
| Duplicates | the same typed answer twice; a topic name that exists; a file with the same text as an imported one | Rejected or confirmed, with the existing record named. |
| Leftover records | deleting a participant with quotes | Confirmation; quotes, answers, and empty interviews are removed together; undo restores them. |
| Dividing by zero | a report with no tagged quotes | "No tagged quotes yet. Please add an interview or tag a quote." |
| Keyword false positives | "bug" in "debug"; "late" in "chocolate" | Whole-word matching for single words. |
| Sentence-splitting mistakes | `3.5`, `$4.99`, "e.g. the fee" | Split only at punctuation followed by a space; known abbreviations rejoined. |
| Unsupported file | .pdf, .pages | Listed as skipped. |
| Unreadable file | not UTF-8; damaged or password-protected .docx; a .docx with only images | A specific message; asks again. |
| Too much text | 1.4 MB of text in one session | Rejected; suggests picking fewer files. |
| No speaker names | a transcript without labels | Warning with the expected format; the whole text is treated as one participant's words. |
| Summary inside a transcript | "## Action items" | Grouped as "(no speaker)" to be skipped. |
| Same person under two labels | "Speaker 2" and "Somchai" | Confirmation, then their lines are merged. |
| No participant marked | every speaker marked `i` or `s` | "Please mark at least one speaker as a participant (e or n)." |
| Leaving an interview halfway | `m` or Ctrl+C during the review | Confirmation; nothing is saved, including new participants. |
| Deleted by mistake | the wrong quote or participant | `u` undo right after the delete. |
| Ctrl+C or Ctrl+D | at any prompt | Caught in `main`; "Stopped. Every change is already saved. Goodbye!" |
| Save file missing or broken | first run; a hand-edited JSON; thousands of nested brackets | First run: the sample study loads. Missing later: the last working save in backups/ loads. Unreadable: renamed to insights.broken.json (then .2, .3, ...), and VerbatimIQ continues from the last working save, or starts with no data; the sample study is never loaded over real data. |
| Damaged records in a readable save file | a quote without a severity; a bad ID; a topic without keywords | Each record is checked on load: broken records are skipped, tagged quotes without a valid severity move to "unmatched", and the original file is copied to insights.broken.json. |
| Segments renamed in data.py | participants saved as "buyers" after SEGMENTS changes | A warning at start-up names the missing segments and how to fix them. |
| transcripts is not a folder | a file named transcripts | "transcripts is a file, not a folder." Back to ADD INTERVIEW. |
| Empty transcript file | a 0-byte .txt; a .md with only blank lines | "... is empty." Asks again. |
| Unusual digits or huge numbers | "²", a 5,000-digit number | Only the digits 0 to 9, up to 6 digits, count as a number; anything else gets the normal message. |
| Mistake in data.py | a missing bracket; a deleted setting; a number among keywords | Checked at start-up; a message names the line or setting, and the app stops before anything else runs. |
| Terminal not set to UTF-8 | Thai typed in an ASCII terminal | "Some characters could not be read..."; asks again; nothing garbled is saved. |
| Very large file | a 300 MB log saved as .txt | The size of .txt and .md files is checked before reading, so it is rejected at once. |
| Repeated partial topic names | "spe" typed 1,000 times at "Did you mean" | The question repeats in a loop with no limit. |
| Transcript without punctuation | raw auto-captions | Warning; sentences shortened to 200 characters in the review and spot check. |
| Narrow or wide window | any terminal size | A line never breaks inside a sentence: a message that fits the window stays on one line, and a longer one starts each sentence on a new line. Every sentence fits 80 columns. |
| Save fails | disk full; no permission | Message; the change is kept in memory and saved with the next successful change. |
| Crash during a save | power cut | Write to insights.tmp, then `os.replace()`; a leftover .tmp is removed on the next start. |
| Unexpected error | a bug inside a menu | "Something went wrong while ..."; details are written to errors.log; back to the main menu. |
| Invalid configuration | a segment named "B" in data.py | VerbatimIQ stops at start-up with a clear message. |
| Export fails | no permission for exports/ | "Couldn't write to exports/ (permission denied)." Data remains safe. |
| Reset backup fails | disk full | Nothing is deleted. |

---

## 9. How it meets the Rush criteria

| # | Criterion | Where it is |
|---|---|---|
| 1 | Menu with at least 4 options, input and output, runs until exit | Seven options plus Exit, in a `while True` loop in `main()`. |
| 2 | List and dictionary; add, view, update, and remove | `answers` and `quotes` lists; `participants`, `interviews`, and `topics` dictionaries; menus 1, 2, 3, 5, and 7. |
| 3 | if/elif/else with at least 3 rules | R1 to R12. |
| 4 | for and while loops | `for` over quotes, sentences, turns, and topics; `while` for menus, input retries, and paging. |
| 5 | At least 4 functions, 2 with parameters, 1 with a return value | More than 100 functions; for example, `split_sentences()`, `rank_topics()`, and `parse_range()` return values. |
| 6 | At least 2 data-processing operations | A1 to A6. |
| 7 | Validation and error handling | Section 8. |
| 8 | Full start-to-finish workflow | Import an interview, mark speakers, review topics, view the report, and export it; editing a severity changes the ranking. |

**Beyond the brief:** crash-safe autosave with load on start; multiple filters, sorting, date ranges, and paging; a ranked report with segment views and export; transcript parsing for group interviews; spot checks; undo; and a complete [b]/[m] navigation model.

---

## 10. Changes from the first specification

The specification changed through several review rounds. The main changes:

- **Renamed** from InsightSynth to VerbatimIQ.
- **"How might we" questions and the Opportunities section were removed.** The report focuses on evidence; framing opportunities is left to the team.
- **The Improve tagger menu (accuracy check, learning keywords from tags) was removed,** as was the later **Review low confidence menu and all confidence levels**, to keep the code simple. Spot checks and visible keyword matches remain.
- **PDF support was removed.** Only .txt, .md, and .docx are read, because they need no extra packages.
- **"untagged" was merged into "unmatched".**
- **Participant aliases became participant names,** and the **interview date moved from the participant to the interview,** so one participant can be interviewed on different days.
- **Exact matching** replaced case-insensitive ID matching; partial topic names get "Did you mean" suggestions.
- **The report** gained the overall and by-segment views, the Common segment column, reach as `x/X (%)`, percentage-based signals, topic search, shared keywords, and report export.
- **Navigation** gained `b` back at every prompt, `u` undo after deletes, [v] view all, [t] tag from the "unmatched" list, and paging for every list longer than ten items.
- **Menu 1** lists only new files, newest first; editing picks sentences by number; spot checks run in batches of five; group reviews can go back across participants.
- **Menu 2** gained the date or date range filter.
- **Menu 5** lists topics newest first and edits one field at a time.
- **Menu 6** exports the same columns to CSV and Markdown.
- **Menu 7, Reset all data,** was added, with two confirmations and an automatic backup.
- **Wording rules** were defined (see the README's UX writing guidelines).
- **Unexpected errors** are logged to errors.log instead of being shown on screen.

---

## 11. Out of scope

- Reading .vtt or .pdf files, and removing timestamps from text.
- Comparing tags between two researchers.
- Pushing top topics into a prioritized backlog.
- Several people working on the same data at once.
- AI-assisted tagging.
