# VerbatimIQ

**From interview notes to product bets.**

VerbatimIQ is a terminal application that turns user interview transcripts into a ranked list of pain points. It counts people rather than quotes, scores each topic by how widely and how severely it is felt, and flags signals that rest on a single participant. It runs entirely on your own computer, uses only the Python standard library, and requires no installation, account, AI service, or internet connection.

The detailed product and build specification is in [docs/SPEC.md](docs/SPEC.md).

---

## Contents

1. [Introduction](#1-introduction)
2. [Requirements](#2-requirements)
3. [Starting the program](#3-starting-the-program)
4. [Your first session: a 10-minute guided tour](#4-your-first-session-a-10-minute-guided-tour)
5. [Setting up for your own research](#5-setting-up-for-your-own-research)
6. [Product decisions](#6-product-decisions)
7. [How it works](#7-how-it-works)
8. [User manual](#8-user-manual)
9. [UX writing guidelines](#9-ux-writing-guidelines)
10. [Files, data, and privacy](#10-files-data-and-privacy)
11. [Adapting VerbatimIQ to your product](#11-adapting-verbatimiq-to-your-product)
12. [Project structure](#12-project-structure)
13. [Risk and caution](#13-risk-and-caution)

---

## 1. Introduction

VerbatimIQ began at the **42 Bangkok KMITL Discovery Piscine: Core Python Programming**, an intensive coding camp in which participants learn Python by building small programs under strict rules.

The camp closed with a **Rush**: a one-day team project in which each team designed and built a complete terminal application **using only the Python standard library**. The brief required a menu-driven workflow, lists and dictionaries, business rules written with conditional logic, loops, functions, at least two data-processing operations, input validation, and a full start-to-finish workflow. The Rush showed how much a small, well-scoped terminal program can do, and it left me wanting to apply the same constraints to a problem closer to my own work. 

### 1.1 Inpiration and goal

In my product work, I synthesize user interviews regularly, and I have seen how easily that synthesis drifts toward the loudest participant or the most recent conversation. VerbatimIQ is a personal challenge to build a tool for that problem: one that meets the same Rush criteria, goes further on design and error handling, and documents every product decision along the way. It is intended both as a working tool and as a portfolio piece that shows the *what* and *why* of a product as well as the *how*.

### 1.2 Project timeline

VerbatimIQ was developed over approximately one month as a part-time project, alongside my other work commitments. This time covered the full product cycle: defining the problem, writing the specification, designing every screen, building the app, testing it, and documenting it.

### 1.3 Use of AI tools

This project was developed with the assistance of AI coding tools, which 42 Bangkok permits. However, its main purpose remains self-directed learning. Following the 42 learning model, I combined several sources to learn and solve problems:

- **Guidance from 42 Bangkok staff**: feedback on approach and scope.
- **Peer-to-peer learning**: discussing ideas and reviewing approaches with other learners.
- **Online research**: reading documentation, guides, and examples.
- **AI assistance**: generating and explaining code, suggesting fixes, and testing edge cases.

AI was one learning resource among several, not a replacement for understanding. I made the product and design decisions, reviewed and tested the code, and revised it until I understood how each part works and why it was built that way.

This approach was also intentional. Software development increasingly involves working alongside AI tools, so learning to guide them, question their output, and verify their results is now part of learning to code.

---

## 2. Requirements

- **Python 3.8 or later.** Python is preinstalled on most macOS and Linux computers; Windows users can install it from [python.org](https://www.python.org/downloads/).
- **A terminal:** Terminal on macOS, any terminal on Linux, or Command Prompt or PowerShell on Windows.
- **No extra libraries.** VerbatimIQ uses only the Python standard library, so there is nothing to install with `pip`.
- **No internet connection** is needed to run it. Your data never leaves your computer.
- **Optional: Git,** to download the project with `git clone`. You can also download it as a ZIP file instead.

---

## 3. Starting the program

### Step 1: Check that Python 3 is installed

Open a terminal and type:

```
python3 --version
```

You should see something like `Python 3.11.4`. On Windows, type `python --version` or `py --version` instead.

If you see `command not found` (or `'python3' is not recognized` on Windows), install Python 3 from [python.org](https://www.python.org/downloads/) first, then open a new terminal window and try again.

### Step 2: Get the project (skip this step if you already have it)

```
git clone https://github.com/claire-pornchanokhongth/verbatimiq.git
```

This creates a folder named `verbatimiq` in the folder your terminal is currently in.

Without Git, download the project as a ZIP file, unzip it, and note where the `verbatimiq` folder is saved (for example, your Desktop or Downloads folder).

### Step 3: Go to the `verbatimiq` folder

First, check where you are:

```
pwd
```

`pwd` prints the folder your terminal is currently in (on Windows, type `cd` with nothing after it). Then use the matching command:

| `pwd` ends with... | Command to type |
|---|---|
| `/verbatimiq` | Nothing; you are already in the right folder. |
| The folder that contains `verbatimiq` | `cd verbatimiq` |
| Anything else (for example, your home folder) | `cd <path-to>/verbatimiq`, replacing `<path-to>` with where you saved the project |

For example, if you saved the project on your Desktop:

```
cd ~/Desktop/verbatimiq
```

**Tip:** if you are unsure of the path, type `cd ` (with a space), drag the `verbatimiq` folder from Finder or File Explorer into the terminal window, and press **Enter**. The full path is filled in for you.

### Step 4: Check that you are in the right folder

```
ls
```

On Windows, type `dir` instead. You should see these files and folders, among others:

```
README.md   data.py   docs   main.py   samples   transcripts
```

If you do not see `main.py`, you are in the wrong folder; go back to Step 3.

### Step 5: Run the program

```
python3 main.py
```

On Windows, type `python main.py` or `py main.py`. If you see `No such file or directory` or `can't open file`, the terminal is not in the `verbatimiq` folder; go back to Step 3.

### What you see the first time

On the first run, VerbatimIQ loads a fictional sample study, so every menu has data to show:

```
[i] No saved data yet. Loaded the sample study (8 participants, 21 quotes).
    Your changes will be saved to insights.json.
    To start clean with your own data, use 7. Reset all data.

====================================================
  VERBATIM IQ - from interview notes to product bets
====================================================
Segments: buyers, sellers
8 participants | 21 quotes
[!] 12 "unmatched" sentences to review (menu 2. View interview)
1. Add interview
2. View interview
3. Edit / delete
4. Synthesis report
5. Manage topics
6. Export CSV / Markdown
7. Reset all data
0. Exit (changes save automatically)
Choose:
```

- **Header:** the program name, your segments (user groups), the number of participants and tagged quotes, and a reminder when sentences are waiting for review.
- **Menu:** type the number of an option and press **Enter**. After each action, you return to this menu until you choose **0. Exit**.
- **Saving:** every change is saved immediately. You can close the program at any time with **0**, **Ctrl+C**, or **Ctrl+D**.

From the second run onward, VerbatimIQ opens your saved data directly.

### Stopping and restarting

- To stop: choose **0. Exit**, or press **Ctrl+C**.
- To restart: repeat Step 3 and Step 5 (`cd` into the folder, then `python3 main.py`).

---

## 4. Your first session: a 10-minute guided tour

This tour uses the sample study, so nothing you do affects real data. In the examples below, what you type is shown after each prompt.

### Step A: Read the report (menu 4)

```
Choose: 4
SYNTHESIS REPORT
1 overall  2 by segment  (press Enter = 1):          <- press Enter
Top 7 of 7 topics (8 participants, 21 quotes)
Rank  Topic              Reach         Common segment  Average severity  Score  Signal
1     speed-reliability  6/8 (75.0%)   buyers          4.0               24.0   STRONG
2     pricing-value      5/8 (62.5%)   buyers          3.4               17.0   STRONG
...
```

Read the first row as: "6 of 8 participants (75%) mentioned speed or reliability, mostly buyers; on average, it hurts them at level 4 of 5; it is a STRONG signal." Press `r` and type `pricing` to see one topic in detail, or `b` to go back. Press `m` to return to the main menu.

### Step B: Read the quotes behind the numbers (menu 2)

```
Choose: 2
VIEW INTERVIEW
(You can press [b] back one step, [m] main menu, at any prompt)
Keyword (press Enter = all):                         <- press Enter at every filter
...
```

Press **Enter** at every filter to see all quotes, newest first. Press `n` for the next page, `b` to change the filters, or `m` for the main menu. To try a filter, type `fee` at the Keyword prompt.

### Step C: Import a transcript (menu 1)

1. Copy the sample transcript into the `transcripts/` folder. Open a **second** terminal window in the `verbatimiq` folder and type:

   ```
   cp samples/sample_transcript.txt transcripts/
   ```

   On Windows, type `copy samples\sample_transcript.txt transcripts\`. You can also copy the file with Finder or File Explorer.

2. In VerbatimIQ, choose `1` (Add interview), then `1` (Import transcript files). The file appears in the list; type `1` and press **Enter**.
3. At `Interview date`, press **Enter** to use today's date.
4. Mark the speakers:

   ```
   Speakers found:
     1 Claire  (4 lines)
     2 Tom     (7 lines)
     3 Kanya   (5 lines)
   Speaker 1 "Claire": i                    <- the interviewer
   Speaker 2 "Tom": n                       <- a new participant
     Participant Name: Tom Hughes
     Segment (buyers/sellers): sellers
     [ok] New participant P09 - Tom Hughes, sellers
   Speaker 3 "Kanya": n
     Participant Name: Kanya Lim
     Segment (buyers/sellers): sellers
     [ok] New participant P10 - Kanya Lim, sellers
   ```

5. Review each suggested topic. Type `y` and a severity to accept it. One suggestion is a deliberate trap:

   ```
   P10 - 1/2 trust-safety - 1 sentence (matched: review)
       "The buyer gets angry and leaves a bad review."
       [v] view all  [y] accept all  [e] edit  [n] skip  [b] back  [m] main menu
   > n                                      <- not a trust problem, so skip it
   ```

   The word "review" matched, but the sentence is about slow support, not trust. Skipping saves the sentence as "unmatched", where you can tag it correctly later. This is why every suggestion shows the keywords that matched.
6. Answer the spot check with `y` or `n`, and type `n` when asked to check five more.
7. The interview is saved. Press `m` to return to the main menu.

### Step D: See the report change (menu 4)

Open the report again. Tom and Kanya now count in the ranking, and the participant count has risen from 8 to 10.

### Step E: Export (menu 6)

Choose `6`, then `1` for CSV. Open the file in the new `exports/` folder with Google Sheets or Excel.

---

## 5. Setting up for your own research

When you are ready to use your own interviews, follow these steps once.

1. **Name your user groups.** Open `data.py` in any text editor and change the segments:

   ```python
   SEGMENTS = ["buyers", "sellers"]          # before (sample study)
   SEGMENTS = ["admins", "members"]          # after (your product)
   ```

   Each name must be lowercase, have no spaces, and contain at least 2 characters. If you only have one user group, use one name, for example `["customers"]`.
2. **Optionally adjust the starter topics** and their keywords in `STARTER_TOPICS` in the same file.
3. **Remove the sample study.** Run `python3 main.py`, choose **7. Reset all data**, type `y`, then type `RESET`.
4. **Add the topics you expect** from your research question in **5. Manage topics** (for example, `order-accuracy` with the keywords `wrong item, damaged, missing`). New topics you discover later can be added at any time.
5. **Prepare each transcript:**
   - Export it from your transcription tool as .txt, .md, or .docx.
   - Make sure each turn starts with the speaker's name: `Name: text`.
   - Remove summaries, notes, and action items, so the file contains only the transcript.
   - Use a clear file name, for example `interview_p01_2026-11-02.txt`.
   - Save it in the `transcripts/` folder.
6. **Import each interview session** in **1. Add interview**.
7. **Review "unmatched" sentences** in **2. View interview** (Topic = `unmatched`), and tag the ones that matter with `t`.
8. **Read the report** in **4. Synthesis report**, and export it with `e` to share with your team.

Your data is saved in `insights.json` in the project folder. Keep a copy of that file if you want a manual backup.

---

## 6. Product decisions

### 6.1 The problem

After eight to ten user interviews, notes are usually spread across documents, recordings, and sticky notes. Synthesis then depends on memory and judgment, which introduces predictable biases:

- **The loudest voice wins.** One participant who repeats a complaint five times appears more important than five participants who each mention a different, quieter pain.
- **Recency bias.** The most recent interview carries more weight than earlier ones.
- **Unclear evidence.** Teams cannot trace a priority back to who said what, and how strongly.
- **Single-person signals become roadmap items.** A memorable story from one participant is treated as a validated need.

### 6.2 Who it is for

Product managers, designers, founders, and researchers who run user interviews and want a repeatable, evidence-based synthesis without sending interview data to an external service.

### 6.3 Major decisions and the reasons behind them

| # | Decision | Reason |
|---|---|---|
| 1 | **Count people, not quotes.** Each topic's reach is the number of different participants who mentioned it. | One participant who repeats a point should count once, so the ranking reflects breadth of evidence. |
| 2 | **A fixed severity scale from 1 to 5.** | A shared definition (1 = minor annoyance, 5 = blocker or would switch products) makes two people's ratings comparable. |
| 3 | **Signal strength is based on the share of participants.** STRONG = 50% or more, MODERATE = 25% to 49.9%, WEAK = under 25%, or any topic from only one person. | Percentages scale with study size. The one-person rule prevents a small study (for example, 1 of 2 people = 50%) from showing a false STRONG signal. |
| 4 | **One review decision per topic, not per sentence.** | A 90-minute interview can contain more than a hundred sentences. Reviewing topic by topic keeps the work to a handful of decisions while still allowing sentence-level edits. |
| 5 | **Visible evidence for every suggestion.** Each topic shows the keywords that matched, and [v] view all shows every sentence. | Users can verify a suggestion in seconds, which reduces rubber-stamping. |
| 6 | **Random spot checks, five at a time.** | Small batches keep attention on each sentence; the share of correct tags is measured rather than assumed. |
| 7 | **Only participants' words are tagged.** Speakers are marked once per interview as interviewer, existing participant, new participant, or skip. | An interviewer's question ("Was the price too high?") must never count as a participant's pain point. |
| 8 | **Group interviews are supported.** Several participants can be marked in one transcript, and each is counted separately. | Group sessions are common, and counting people requires separating them. |
| 9 | **Transcript-only files from a fixed folder.** Files are saved in `transcripts/` before import; dragging files into the terminal is not supported. | A single, predictable location prevents files from being lost or read from the wrong place, and keeps the import list clean. |
| 10 | **Only .txt, .md, and .docx files.** PDF is not supported in this version. | These formats can be read reliably with the Python standard library. Reading PDF text reliably would require an external package or a large custom parser. |
| 11 | **No confidence scoring in this version.** | An earlier design rated each suggestion's confidence. It was removed to keep the code simple; spot checks and the visible keyword matches cover the same need. |
| 12 | **Exact matching everywhere.** `P04` is not `p04`, `P4`, or `p4`; "Sellers" is not "sellers". Only spaces at the start or end are removed. | Exact rules are predictable and easy to explain. Partial topic names receive "Did you mean" suggestions instead of silent guesses. Searching inside quote text is the one exception: it ignores capital letters. |
| 13 | **Three navigation keys at every prompt:** `b` goes back one step, `m` returns to the main menu, and `u` undoes a delete. | Users can correct an input without restarting a flow. Back and undo are separate on purpose: going back never restores deleted data, and undo never changes the current step. |
| 14 | **Every text field requires at least two characters** (topic names require three). This includes participant names, keywords, search keywords, and segment names in `data.py`. | Because `b` and `m` are single characters, they can never be valid data. A topic or keyword can therefore never be named "b" or "m" and conflict with navigation. |
| 15 | **Automatic, crash-safe saving.** Every change is written to `insights.tmp` and then swapped into `insights.json` in one step. | A power cut or forced quit can never leave a half-written save file. There is no separate "save" command to forget. |
| 16 | **An interview is saved in one step at the end of the review.** | Leaving halfway never leaves half an interview behind, including participants created during that import. |
| 17 | **Keyword changes apply only to future interviews.** | Saved quotes were approved by a person during review. Re-tagging them automatically would silently override human decisions. |
| 18 | **No AI and no API calls.** | Interview notes never leave the computer, results are reproducible (the same input always gives the same output), and the tool runs on company laptops with strict policies. |
| 19 | **Standard library only.** | The tool runs anywhere Python runs, with no installation step that IT policies could block. |
| 20 | **Configuration in one file.** The product's segments and starter topics are set in `data.py`. | Anyone can adapt the tool to a different product without changing code. |
| 21 | **A line never breaks inside a sentence.** A message that fits the terminal window stays on one line; a longer message starts each sentence on a new line. Every sentence is written to fit an 80-column window. | Messages read naturally on a narrow laptop window and on a wide monitor alike, and no sentence is cut at a fixed place. |
| 22 | **A broken save file never brings back the sample study.** VerbatimIQ keeps a copy of the last save that worked and continues from it. | Users who already have their own data expect to continue where they left off, not to see fictional data. |

### 6.4 How the system handles errors and edge cases

VerbatimIQ follows four principles for problems:

1. **Validate at the prompt and ask again.** Wrong types, out-of-range numbers, invalid dates, unknown IDs, and malformed lists are rejected with a message that names the problem and the expected format. The user stays on the same prompt.
2. **Never lose data.** Saves are atomic. After every successful save, a copy is kept in `backups/insights_last_working.json`. If `insights.json` becomes unreadable, it is renamed (`insights.broken.json`, then `insights.broken.2.json`, and so on, so older copies are never overwritten), and VerbatimIQ continues from the last working save. Deletes offer undo. Reset saves a backup first. If saving fails, the change stays in memory and is saved with the next successful change.
3. **Never crash in front of the user.** Every menu action runs inside an error handler. An unexpected error shows a short message, writes the technical details to `errors.log`, and returns to the main menu. Ctrl+C and Ctrl+D end the program with a clear message instead of a Python error.
4. **Name what was typed instead of listing every option.** Messages such as `"admin" segment not found. Please check your spelling.` stay short even when a study has many segments or topics.

The full list of handled cases is in [docs/SPEC.md, section 8](docs/SPEC.md#8-error-handling), and the remaining risks are in [section 13](#13-risk-and-caution) of this README.

---

## 7. How it works

### 7.1 Reading files

- **.txt and .md** files are read as UTF-8 text.
- **.docx** files are ZIP archives that contain the document text as XML. VerbatimIQ opens the archive with the `zipfile` module and reads each paragraph with `xml.etree.ElementTree`. Paragraphs with a Heading or Title style are treated as headings.
- **File list.** The import screen reads only file names, sizes, and save times. File contents are read only after the user picks them.
- **Duplicate check.** Each imported file's text is stored as a fingerprint (a SHA-256 hash of the text, ignoring spacing and capital letters). If a new file has the same text as an imported file, even under a different name, the user is warned.

### 7.2 Separating speakers

VerbatimIQ expects one turn per line, starting with the speaker's name:

```
Claire: How do you usually pay?
Somchai: Mostly by card, but the fee...
```

The parser applies these rules, in order, to each line:

1. **Markdown cleanup.** Bold markers (`**`, `__`), quote markers (`>`), bullets (`-`, `*`, `1.`), and table borders are removed, so `**Nina:** text` is read as `Nina: text`.
2. **Headings.** A line that starts with `#` (or a heading paragraph in a .docx) begins a block with no speaker. Text under a heading is grouped as **"(no speaker)"** instead of being added to the previous speaker. This keeps AI-generated summaries and action items from being credited to a participant.
3. **Timestamps.** A time at the start of a line, such as `[00:01:23]`, is ignored.
4. **Speaker labels.** A line that starts with a name of one to three words followed by a colon (for example, `Speaker 2:` or `Dr. Lee:`) begins a new turn. The name must start with a capital letter or a Thai character.
5. **Names on their own line.** A short line of one to three capitalized words that repeats at least three times is treated as a speaker name, for transcripts that put the name above each turn.
6. **Continuation lines.** Any other line belongs to the current speaker, so a long answer over several lines stays together.

If fewer than two different speaker names are found, the file is treated as having no speaker names. The whole text is then assigned to one participant, and the user is warned that interviewer questions will be included.

### 7.3 Splitting sentences

Text is split at `.`, `!`, or `?` followed by a space. Decimal numbers and prices such as `3.5` and `$4.99` therefore stay whole. A piece that ends with a known abbreviation (e.g., i.e., etc., Mr., Ms., Mrs., Dr., vs., approx.) is joined to the next piece.

If a transcript has little or no punctuation (for example, raw auto-captions), each speaker's turn can become one very long sentence. VerbatimIQ then shows a warning, and the topic review and spot check show only the first 200 characters of each sentence, followed by "...". [v] view all always shows the full text.

### 7.4 Suggesting topics

Each topic has a list of keywords. For every sentence, VerbatimIQ counts how many keywords of each topic appear:

- **Single words** match whole words only, so "bug" does not match "debug" and "late" does not match "chocolate".
- **Phrases** (keywords that contain a space, such as "can't find") and **Thai keywords** match as text.
- The topic with the **most matches** is suggested. If two topics have the same number of matches, the topic that appears first in the topic list is suggested; the user can move the sentence during review.
- A sentence with no matches is saved as **"unmatched"**. It is kept for later review and is not scored.

### 7.5 Calculating the report

All figures are calculated from the saved quotes each time the report opens; none are stored.

| Column | Calculation |
|---|---|
| **Rank** | Topics sorted by Score, then Average severity, then number of people (all highest first), then topic name (A to Z). |
| **Reach** | `people / participants (percentage)`, where *people* is the number of different participants with at least one quote on the topic, and *participants* is the number of participants in the current view (all participants, or one segment). |
| **Common segment** | The segment with the most of those people. A tie shows both, for example `buyers/sellers`. Shown in the overall view only. |
| **Average severity** | For each person, take their highest severity on the topic; then average those values. A person who rated the topic 2 and 5 counts as 5, once. |
| **Score** | `people × average severity`. |
| **Signal** | STRONG = 50% or more of participants; MODERATE = 25% to 49.9%; WEAK = under 25%, or any topic mentioned by only one person. |

---

## 8. User manual

### 8.1 Keys that work everywhere

| Key | Meaning |
|---|---|
| `b` | **Back** one step. At a form, it returns to the previous field; on a list, it returns to the previous screen; on a menu opened from the main menu, it returns to the main menu. Two prompts are exceptions: spot-check answers accept only `y` or `n`, and at the RESET confirmation any input other than `RESET` cancels the reset. |
| `m` | **Main menu.** Returns to the main menu from any prompt. During an interview review, you are asked to confirm first, because nothing from that interview has been saved yet. |
| `u` | **Undo.** Appears only after a delete and restores what was deleted. It works until you leave that screen. |
| `Enter` | Confirms the current entry. In optional fields, the prompt states what Enter means, for example `press Enter = all` or `press Enter = keep`. |
| `n` / `p` | **Next** / **previous** page on any list longer than ten items. |
| Ctrl+C or Ctrl+D | Ends the program. Every finished change is already saved. |

**Message prefixes:** `[ok]` the action succeeded; `[x]` the input was rejected and you are asked again; `[!]` a warning; `[i]` information.

### 8.2 Main menu

```
====================================================
  VERBATIM IQ - from interview notes to product bets
====================================================
Segments: buyers, sellers
9 participants | 26 quotes
[!] 106 "unmatched" sentences to review (menu 2. View interview)
1. Add interview
2. View interview
3. Edit / delete
4. Synthesis report
5. Manage topics
6. Export CSV / Markdown
7. Reset all data
0. Exit (changes save automatically)
Choose:
```

- Type a number from 0 to 7. Any other input, including symbols and decimals, is rejected without affecting your data.
- The `[!]` line appears only when there are "unmatched" sentences to review.

### 8.3 Menu 0. Exit

Ends the program. Every change is already saved to `insights.json`, so there is no separate save step.

### 8.4 Menu 1. Add interview

**Before you start:** save your transcript-only files in the `transcripts/` folder inside the project folder. Each file should contain only the transcript, not notes, summaries, or action items.

**Option 1: Import transcript file(s)** (.txt, .md, or .docx)

1. **Pick files.** VerbatimIQ lists files that have not been imported yet, newest first. The five newest are shown; press `a` to see all new files in pages of ten. Type one or more numbers separated by commas (for example, `1, 2`). Files are read in the order you type them and are treated as one interview session.
   - `r` refreshes the list after you add a file.
   - Unsupported files (for example, .pdf or .pages) are listed as skipped.
   - **Limit:** up to 1 MB of text per session, which is about 20 hours of conversation. For .docx files, only the text inside counts. Several files from one session may be picked together, up to 1 MB combined.
2. **Interview date.** Type the date as `YYYY-MM-DD`, or press Enter for today. The date cannot be in the future. Typing a word such as "today" is not accepted.
3. **Mark each speaker** once:
   - `i` interviewer (not tagged)
   - `e` existing participant (then type the participant ID exactly, for example `P04`)
   - `n` new participant (then type a name of 2 to 40 characters and a segment)
   - `s` skip (for example, a "Note" label or a "(no speaker)" summary block)

   `b` returns to the previous speaker. When you move forward again, speakers you already marked show their answer, and Enter keeps it. At least one speaker must be marked as a participant. If you mark two labels as the same participant (for example, "Speaker 2" and "Somchai"), you are asked to confirm, and their lines are merged.
4. **Review topics.** For each participant, VerbatimIQ shows each suggested topic with its matched keywords and the first two sentences:
   - `v` **view all** sentences in the topic. Press Enter for the next page, `n` / `p` to read the next or previous topic, and `b` to return to the topic you are reviewing. Viewing does not change anything.
   - `y` **accept all** sentences in the topic, then type a severity from 1 to 5.
   - `e` **edit:** type the sentence numbers to change (for example, `7, 9`), then choose `1 Remove sentences` or `2 Move sentences to another topic`. Removed sentences are saved as "unmatched". When moving, you can type `c` to create a new topic.
   - `n` **skip** the topic; its sentences are saved as "unmatched".
   - `b` **back** to the previous topic (in a group interview, back to the previous participant's last topic). On the very first topic, `b` returns to speaker marking (for a typed answer, to the answer form). Earlier answers are shown and can be changed.
   - `m` leaves the interview after confirmation; nothing from it is saved.
5. **Spot check.** Up to five random accepted sentences are shown at a time. Type `y` if the topic is right, or `n` to pick the right topic (or "unmatched"). You can check five more or stop after any batch.
6. **Save.** The interview, its new participants, and all quotes are saved in one step. A summary shows the number of quotes and "unmatched" sentences per participant.

**Note on corrections:** if you notice during [v] view all that a sentence belongs to a different topic, you can either use `e` to move it, or continue reviewing and correct it later in **menu 3. Edit / delete**. Reviews are saved in one batch for convenience, and such corrections are expected to be rare.

**Option 2: Type a single answer** (for quick notes from a call)

1. Type an existing participant ID, or `n` to create a new participant.
2. Type the interview date (Enter = today).
3. Type one paragraph of 10 to 1,000 characters. For longer text, use a transcript file, or split the text into several answers.
4. Review topics as described above. Typed answers do not have a spot check.

**Edge cases**

- **No speaker names in the file:** the whole text is treated as one participant's words, including any interviewer questions. Add names in the `Name: text` format for accurate results.
- **Transcript without punctuation** (for example, raw auto-captions): a warning appears, because each turn may become one very long sentence and topics may be less precise. Long sentences are shortened to 200 characters in the review and spot check. Use a transcript with punctuation where possible.
- **Same text as an imported file:** you are warned and asked whether to import it again.
- **No topics found:** you can save every sentence as "unmatched" or add topics in menu 5 first and import again.
- **The same typed answer twice for one participant** is rejected.

### 8.5 Menu 2. View interview

Answer each filter, or press Enter to skip it. All filters are combined.

| Filter | Allowed input |
|---|---|
| Keyword | At least 2 characters. Searches inside quote text and ignores capital letters. |
| Segment | A segment name exactly as set in `data.py`. |
| Topic | A topic name exactly, or "unmatched". Part of a name (for example, `speed`) shows a "Did you mean" list. |
| Participant ID | An ID exactly, for example `P04`. |
| Date or date range | One date (`2026-11-02`) or two dates separated by one comma (`2026-10-14, 2026-11-02`). Both days are included. |
| Minimum severity | 1 to 5 (Enter = 1). |
| Sort | 1 newest interview date, 2 highest severity, 3 topic A to Z. |

**Results** are shown ten per page: `n` next, `p` previous, a page number to jump, `b` back to the filters, `m` main menu. Each row shows the quote ID, interview date, participant ID and name, segment, topic, and severity, followed by the quote text.

**Reviewing "unmatched" sentences:** set Topic to "unmatched". Sentences with pain words (for example, "but", "never", "wish") are listed first, with the pain words shown. Press `t` and type a quote ID to tag the sentence; you return to the same page afterward.

**Date range rules:** one date, or two dates separated by one comma; the earlier date first; no future dates; format `YYYY-MM-DD`.

### 8.6 Menu 3. Edit / delete

Type `q` to edit a quote or `p` to edit a participant.

**Quote (q):** type the quote ID exactly, then choose:

- `1 Change topic`: pick a number from the topic list (the last number is "unmatched"), or `c` to create a new topic. A sentence moved out of "unmatched" asks for a severity.
- `2 Change severity` (1 to 5). Not available for "unmatched" sentences.
- `3 Change interview date.` The date belongs to the interview, so it changes for every quote from that interview, including all participants in a group interview.
- `4 Delete`, then confirm. `u` undoes the delete until you leave the screen.

**Participant (p):** type the participant ID exactly, then choose:

- `1 Edit details`: name and segment. Press Enter to keep the current value. A segment change moves all of the participant's quotes to the new segment in the report.
- `2 Delete`: deletes the participant with all their quotes and interviews, after confirmation. `u` undoes the delete.

### 8.7 Menu 4. Synthesis report

1. Choose `1 overall` (Enter) or `2 by segment`, then type a segment name.
2. The top ten topics are shown with Rank, Reach, Common segment (overall only), Average severity, Score, and Signal. See [section 7.5](#75-calculating-the-report) for the calculations.
3. Options:
   - `1 View shared keywords`: keywords that belong to two or more topics, with one example quote per topic. Type `y` to change a quote's topic.
   - `2 Reviewing "unmatched" quotes`: the "unmatched" list for the current view, with `t` to tag.
   - `r` **search topic**: type a topic name (or part of it) to see its rank, reach, segment split, and highest-severity quote, including topics outside the top ten.
   - `e` **export report**: saves the ranking for the current view (all topics, not only the top ten) as CSV or Markdown in `exports/`.
   - `b` returns to the overall or by-segment choice.

If every topic comes from one person, the report states: "Topics reflect a single interviewee's perspective. Additional interviews are needed."

### 8.8 Menu 5. Manage topics

Topics are listed newest first, ten per page, with their number of keywords and quotes. Seven starter topics are provided: onboarding, finding-things, trust-safety, pricing-value, speed-reliability, manual-effort, and support-help.

- `1 Add new topic`: a name of at least 3 characters using only lowercase letters, numbers, and hyphens (for example, `order-accuracy`), then comma-separated keywords of 2 to 40 characters each.
- `2 Edit a topic / keyword`: type the topic number. The topic name appears with its current text already typed; edit it and press Enter. The keywords line then appears; add, change, or delete keywords and press Enter. Renaming a topic moves its quotes with it.
- If a keyword already belongs to another topic, you are warned and asked whether to keep it in both. Shared keywords are listed in the report.

**Important:** keyword changes apply only to interviews imported afterward. Saved quotes keep their topics, because a person approved them during review. To change a saved quote's topic, use menu 3.

### 8.9 Menu 6. Export CSV / Markdown

Choose `1 CSV` (for Google Sheets or Excel) or `2 Markdown` (for Notion, a PRD, or GitHub). Both formats contain the same rows: every quote and every "unmatched" sentence, with the columns `quote_id, date, participant_id, participant_name, segment, topic, severity, text`. Files are saved in `exports/` with the date and time in the file name, so earlier exports are never overwritten.

### 8.10 Menu 7. Reset all data

Deletes every participant, interview, quote, "unmatched" sentence, and custom topic. The seven starter topics return with their original keywords. Use this when you have finished exploring the sample study and want to start with your own data.

1. Read the caution and type `y` to continue (`n` returns to the main menu).
2. Type `RESET` in capital letters. Any other input cancels the reset.
3. A backup is saved in `backups/` before anything is deleted. If the backup cannot be saved, nothing is deleted.

**To restore a backup:** close VerbatimIQ, copy the backup file from `backups/` to the project folder, and rename it to `insights.json`. The file `backups/insights_last_working.json` always holds your most recent save; VerbatimIQ uses it automatically if `insights.json` cannot be read.

### 8.11 Messages and what to do

VerbatimIQ never stops because of a typing mistake. It shows a message and asks again. The most common messages are listed below.

| Message | When it appears | What to do |
|---|---|---|
| `Please type a number from 0 to 7.` | The main menu choice is not 0 to 7. | Type one of the menu numbers. |
| `No new .txt, .md, or .docx files in the transcripts/ folder.` | The folder is empty, or every file in it was already imported. | Save your transcript in `transcripts/`, then type `r`. |
| `... isn't UTF-8 text.` | The file uses an older text encoding. | Save the file again as UTF-8 text. |
| `... can't be opened. The file may be damaged or password-protected.` | A .docx file is damaged or locked. | Save a new, unprotected copy. |
| `... has no text to read. Scanned images are currently unsupported.` | A .docx file contains only pictures of pages. | Export the transcript as text. |
| `... is empty.` | The file has no text. | Check that you saved the right file. |
| `This file holds X MB of text. The limit is 1 MB per interview session.` (or `These N files hold ...`) | The picked files are too large. The size of .txt and .md files is checked before they are read, so even a very large file is rejected at once. | Pick fewer files, or import the rest as a separate session. |
| `... has the same text as .... It was imported on ...` | The file is a copy of an imported file. | Type `n` unless you want a duplicate interview. |
| `No speaker names found in these files.` | The transcript has no `Name: text` lines. | Continue (everything counts as one participant), or press `b` and fix the file. |
| `Please mark at least one speaker as a participant (e or n).` | Every speaker was marked `i` or `s`. | Mark at least one speaker with `e` or `n`. |
| `P99 not found. Please check your spelling.` | The ID does not exist. IDs are matched exactly. | Type the ID as shown, for example `P04`, not `p04` or `P4`. |
| `Please type a quote ID (e.g., Q05).` or `Please type a participant ID (e.g., P04).` | Enter was pressed without typing an ID. | Type the ID, or `b` to go back. |
| `"admin" segment not found. Please check your spelling.` | The segment is not in `data.py`. | Type a segment exactly as listed in the prompt. |
| `Topic "xyz" not found. Please check your spelling.` | No topic name contains the text. | Check the topic list in menu 5. |
| `Please use the format YYYY-MM-DD (e.g., 2026-11-02).` | The date is in another format, or is a word such as "today". | Type the date as year, month, and day, or press Enter for today. |
| `Please recheck the day and month and enter a valid calendar date.` | The date does not exist, for example `2026-02-30`. | Correct the day or month. |
| `The interview date can't be in the future.` | The date is after today. | Type today's date or an earlier one. |
| `Please type only numbers from 1 to N, separated by commas (e.g., 7, 9).` | A list of numbers contains letters or numbers out of range. | Type numbers from the list, separated by commas. |
| `Please type at least N characters.` | A text entry is too short. | Type a longer entry. Single letters are reserved for keys such as `b` and `m`. |
| `Typed answers are limited to 1,000 characters.` | A typed answer is too long. | Use a transcript file, or split the text into several answers. |
| `Please use lowercase letters, numbers, and hyphens (e.g., new-topic).` | A topic name has capital letters, spaces, or symbols. | Rename the topic, for example `order-accuracy`. |
| `... already exists. Please add keywords in menu 5. Manage topics → 2 Edit a topic / keyword.` | The topic name is taken. | Choose another name, or edit the existing topic. |
| `Please use at least 2 characters for each keyword.` | A keyword is a single character. | Remove or lengthen that keyword. |
| `"..." is too long. Please keep each keyword to 40 characters or fewer.` | A keyword is longer than 40 characters, which usually means a comma is missing. | Split the text into shorter keywords with commas. |
| `No tagged quotes yet. Please add an interview or tag a quote.` | The report has nothing to rank. | Add an interview in menu 1. |
| `Couldn't save to insights.json (disk full or permission denied).` | The computer refused to save. | Free disk space or check folder permissions. Your change is kept in memory and saved with the next change. |
| `Couldn't write to exports/ (permission denied).` | The export folder cannot be written. | Check the folder permissions. Your data is still safe. |
| `insights.json could not be read (it may have been edited by hand).` | The save file cannot be read at all. | Nothing is lost. VerbatimIQ continues from your last working save, or starts with no data if there is none. To recover the newer data, fix the renamed file by hand and rename it to `insights.json`. |
| `insights.json had N records that could not be read as saved.` | Some records in the save file were damaged. | Nothing is lost. Those records were skipped or moved to "unmatched"; the original file was copied to `insights.broken.json` (or `insights.broken.2.json`, and so on). |
| `N participants have a segment that is not in data.py.` | Segments were renamed in `data.py` after data was saved. | Add the missing segments to `SEGMENTS` in `data.py`, or change the participants' segment in menu 3. To see the old segment names, look up a participant in menu 3. |
| `"transcripts" is currently a file.` | A file named `transcripts` replaced the folder. | Follow the message. |
| `insights.json was missing. Your last working save (...) was loaded.` | `insights.json` was deleted or moved. | Nothing to do; your most recent save was loaded. |
| `data.py has a typing error on line N and could not be loaded.` | `data.py` was edited and has a typing mistake, such as a missing bracket or quotation mark. | Fix that line, or copy `data.py` again from the original project. |
| `data.py: The setting ... is missing.` (or `... must be ...`) | A setting in `data.py` was deleted or has the wrong kind of value. | Restore the setting as in the original `data.py`. |
| `Some characters could not be read. Please set your terminal to UTF-8, or type them again.` | The terminal is not set to UTF-8, and you typed Thai, an accented letter, or an emoji. | Set the terminal to UTF-8, or type the entry without those characters. |
| `Some sentences are very long because the transcript has little punctuation.` | The transcript has few periods or question marks. | Continue, or use a transcript with punctuation. |
| `Something went wrong while ...` | An unexpected error (a bug). | Nothing was lost. Please report the issue and include the last entry in `errors.log`. |

---

## 9. UX writing guidelines

All on-screen text follows these rules:

- **Language:** American English, in plain words, with a professional and lightly formal tone.
- **Instructions say "please":** "Please type a number from 0 to 7."
- **No abbreviations in labels or messages:** "severity", not "sev"; "average", not "avg".
- **Punctuation:** "e.g.," with a comma; a serial comma in lists (letters, numbers, and hyphens); periods inside closing quotation marks, for example: saved as "unmatched." The exception is a quoted literal character, such as the colon in `after ":".`
- **People are "they":** participants are referred to as they and their, never it.
- **Error messages name what was typed:** `"admin" segment not found. Please check your spelling.` They do not list every valid option, so the screen never floods.
- **Optional fields say what Enter does:** "(press Enter = all)", "(press Enter = keep)".
- **Prefixes:** `[ok]` success, `[x]` rejected input, `[!]` warning, `[i]` information.
- **Menus refer to each other by number and name:** "menu 2. View interview", never "menu 2" alone.
- **Key labels are consistent:** `[b] back`, `[m] main menu`, `[u] undo`, `[n] next`, `[p] previous`, and `[b]` and `[m]` always come last.
- **Line breaks:** a line never breaks inside a sentence. A message that fits the terminal window is printed on one line. A longer message starts each sentence on a new line, indented under the message text. Every message sentence is written to fit within 80 characters, including its prefix, so it fits a standard 80-column terminal window. Two cases can be longer than a line: a window narrower than 80 columns, and quoted transcript text (the participant's own words). Then the text breaks between words, never inside a word, and keeps its indent. Lists, such as key options, "Did you mean" suggestions, and the counts before a reset, break only between items, never inside one. Tables are the one exception: a synthesis report row can be about 90 characters wide when segment names are long, so please widen the window if its rows wrap.

---

## 10. Files, data, and privacy

| File or folder | Contents | In git? |
|---|---|---|
| `insights.json` | All saved data: participants, interviews, answers, quotes, and topics. | No |
| `transcripts/` | Your transcript files. | No |
| `exports/` | CSV and Markdown exports. | No |
| `backups/` | Backups made before a reset, and `insights_last_working.json`, a copy of the most recent save that worked. | No |
| `insights.broken.json` (and `.2`, `.3`, ...) | A save file that could not be read, kept so nothing is lost. | No |
| `errors.log` | Technical details of unexpected errors, for bug reports. | No |
| `samples/` | The fictional sample study and sample transcript. | Yes |

All research data stays on your computer. Every file that may contain real interview data is listed in `.gitignore`, so it cannot be committed by accident. Participant names are stored as typed; use pseudonyms if your organization requires anonymized research data.

---

## 11. Adapting VerbatimIQ to your product

The segments **buyers** and **sellers** are only an example from the fictional e-commerce sample study. To use VerbatimIQ for your own product:

1. Open `data.py`.
2. Replace `SEGMENTS` with your own user groups, for example `["admins", "members"]` or `["new-users", "power-users"]`. Each name must be lowercase, have no spaces, and contain at least 2 characters.
3. Optionally, adjust `STARTER_TOPICS` and their keywords.
4. Run `python3 main.py`, then choose **7. Reset all data** to remove the sample study.

VerbatimIQ checks `data.py` when it starts and stops with a clear message if a segment or keyword breaks these rules.

---

## 12. Project structure

```
verbatimiq/
  README.md            This document
  LICENSE              MIT license, so teams can use and adapt the code
  main.py              Main menu, header, Reset all data, error handling
  data.py              Settings: segments, severity scale, starter topics, limits
  utils.py             Input helpers, [b]/[m] navigation, date and number checks
  storage.py           Crash-safe save and load, sample study, backups, errors.log
  transcripts.py       File list, .txt/.md/.docx reading, speaker separation
  tagger.py            Sentence splitting and keyword tagging
  interview.py         Menu 1. Add interview (import, speakers, review, spot check)
  quotes.py            Menu 2. View interview and menu 3. Edit / delete
  participants.py      Participant form, edit, and delete with undo
  analysis.py          Menu 4. Synthesis report
  topics.py            Menu 5. Manage topics
  export.py            Menu 6. Export CSV / Markdown, and report export
  samples/
    sample_marketplace.json   Fictional sample study (loaded on first run)
    sample_transcript.txt     Fictional group interview for trying an import
  transcripts/         Your transcript files (kept out of git)
  docs/
    SPEC.md            Product and build specification
  .gitignore           Keeps research data out of git
```

---

## 13. Risk and caution

The following situations can lead to errors, incorrect results, or partial support. Each entry includes a recommendation.

| # | Situation | What can happen | Recommendation |
|---|---|---|---|
| 1 | **Keyword matching is literal.** | A sentence can be tagged by a keyword used in another sense ("Load the cart first" matched as speed-reliability), and a pain point phrased without any keyword is saved as "unmatched". | Review every topic before accepting it, use [v] view all for long topics, complete the spot checks, and review "unmatched" sentences in menu 2. |
| 2 | **Negation is not understood.** | "The app is not slow" still matches "slow". | Read the sentences during review and remove or move such sentences with `e`. |
| 3 | **Ties between topics.** | A sentence with the same number of matches for two topics is suggested under the topic that appears first in the list. | Check the matched keywords shown in the review and move the sentence if needed. |
| 4 | **Keyword changes do not re-tag saved quotes.** | After you add or delete keywords, older quotes keep their topics. | Use menu 3 to correct individual quotes, or re-import a transcript after confirming the duplicate warning. |
| 5 | **Shared keywords.** | A keyword in two topics can send similar sentences to different topics. | Check "View shared keywords" in the report and keep each keyword in one topic where possible. |
| 6 | **Transcripts without speaker names.** | The whole text is assigned to one participant, including the interviewer's questions, which inflates topics mentioned in questions. | Export transcripts with speaker names in the `Name: text` format. Most transcription tools offer this option. |
| 7 | **Unusual speaker labels.** | A sentence that starts like a label ("Honestly: ...") can be listed as a separate speaker; a name written in lowercase is not detected. | Check the speaker list and line counts before marking. Skipping a false speaker removes its lines, so correct the file and re-import if needed. |
| 8 | **Summaries, notes, or action items inside a transcript file.** | Text under a heading is grouped as "(no speaker)", but notes without a heading are added to the previous speaker. | Keep files transcript-only, as required in menu 1. Skip "(no speaker)" blocks when marking speakers. |
| 9 | **.docx files with special content.** | Comments, footnotes, headers, and footers are not read; text in text boxes may appear twice or out of order; tracked insertions are read as if they were accepted. A document that contains only images of pages has no text to read. | Accept or reject all tracked changes, keep the transcript in normal paragraphs, or export it as .txt. |
| 10 | **Password-protected or damaged .docx files.** | They cannot be opened. | Save a new, unprotected copy and try again. |
| 11 | **PDF files.** | Not supported in this version and listed as skipped. | Export the transcript as .txt, .md, or .docx. |
| 12 | **Files that are not UTF-8.** | Older Thai or Windows encodings cannot be read. | Save the file again as UTF-8 text. |
| 13 | **Sentence splitting is designed for English.** | Thai text has no sentence punctuation, so a long Thai answer may become one sentence, and Thai table columns may not line up. | Review Thai topics carefully, and add Thai keywords to topics; they match as text. |
| 14 | **Abbreviations and unusual punctuation.** | Abbreviations not in the built-in list (for example, "Inc.") split a sentence early; a missing space after a period joins two sentences. | Review the sentences in each topic; edits keep the transcript intact. |
| 15 | **Editing topics on Windows.** | The pre-filled edit line uses Python's readline module, which is not available on Windows. | On Windows, the current value is shown and Enter keeps it; retype the full value to change it. |
| 16 | **Very long pastes in option 2.** | Some terminals cut a pasted line at about 1,024 characters. | Typed answers are limited to 1,000 characters; use a transcript file for longer text. |
| 17 | **Manual edits to insights.json.** | A formatting mistake makes the file unreadable. | VerbatimIQ renames it to insights.broken.json and continues from the last working save in backups/. To keep the edits, fix the renamed file and rename it to insights.json. |
| 18 | **Reset all data.** | All research data is deleted. | A backup is saved in `backups/` first. Keep that folder until you are sure you no longer need the data. |
| 19 | **Small studies.** | Percentages move quickly with few participants; one extra person can change a signal from WEAK to STRONG. | Read signals together with the Reach column, and treat studies with fewer than five participants as directional. |
| 20 | **Personal data.** | Participant names and interview content are stored in plain text on your computer. | Use pseudonyms where required, keep the project folder private, and never remove the research files from `.gitignore`. |
| 21 | **Single user at a time.** | Two people running VerbatimIQ on the same folder at once can overwrite each other's changes. | Use one copy of the project folder per person, and combine results through exports. |
| 22 | **Topics created during an interview review.** | A topic created with `c` during a review is saved immediately, even if you then leave the interview without saving it. | Topics cannot be deleted in this version. Rename an unused topic in menu 5 to reuse it, or create topics in menu 5 before importing. |
| 23 | **Transcripts with many speaker labels.** | Every distinct label is listed for marking, and the list is not split into pages. | Clean up labels such as "Note:" or "Price:" in the file before importing. |
| 24 | **Transcripts without punctuation.** | Raw auto-captions often have no periods or question marks, so each speaker's turn becomes one very long sentence. A whole turn then gets one topic, and topics may be less precise. | Use a transcript with punctuation where possible; most transcription tools offer it. VerbatimIQ warns you when this happens. |
| 25 | **A terminal that is not set to UTF-8.** | Thai, accented letters, and emoji cannot be read. VerbatimIQ asks you to type the entry again instead of saving garbled text. | Set the terminal to UTF-8 (the default on macOS, Linux, and modern Windows). |
| 26 | **Editing data.py.** | A typing mistake, such as a missing bracket or quotation mark, stops VerbatimIQ from starting. | VerbatimIQ names the line with the problem. Fix it, or copy data.py again from the original project. |
