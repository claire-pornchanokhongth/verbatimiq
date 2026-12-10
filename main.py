"""VerbatimIQ: from interview notes to product bets.

Run with:  python3 main.py
Standard library only. Every change is saved at once to insights.json.
"""
import sys

try:
    import data
except Exception as e:                      # a typo in data.py must not show a Python error
    import traceback
    frames = [f for f in traceback.extract_tb(e.__traceback__) if f.filename.endswith("data.py")]
    line = getattr(e, "lineno", None) or (frames[-1].lineno if frames else None)
    where = f" on line {line}" if line else ""
    from utils import err
    err(f"data.py has a typing error{where} and could not be loaded.\n"
        f"Details: {type(e).__name__}: {getattr(e, 'msg', e)}\n"
        "Please fix that line, or copy data.py again from the original project.\n"
        "Then run VerbatimIQ again.")
    sys.exit(1)

import analysis
import export
import interview
import quotes
import topics
from storage import Store, log_error
from utils import say, plural, print_items, ok, err, info, warn, ask, get_yes_no, BackToMenu, GoBack

MENU = [
    ("1", "Add interview", interview.add_interview, "adding the interview"),
    ("2", "View interview", quotes.view_interview, "showing the quotes"),
    ("3", "Edit / delete", quotes.edit_delete, "editing"),
    ("4", "Synthesis report", analysis.synthesis_report, "building the report"),
    ("5", "Manage topics", topics.manage_topics, "managing topics"),
    ("6", "Export CSV / Markdown", export.export_menu, "exporting"),
    ("7", "Reset all data", None, "resetting the data"),
]


REQUIRED = {"APP_NAME": str, "TAGLINE": str, "SEGMENTS": list, "SEVERITY": dict, "STARTER_TOPICS": dict,
            "PAIN_WORDS": list, "TRANSCRIPT_TYPES": tuple, "MAX_SESSION_BYTES": int, "MAX_TYPED_CHARS": int,
            "MIN_TYPED_CHARS": int, "PAGE_SIZE": int, "NEW_FILES_SHOWN": int, "SPOT_CHECK_BATCH": int, "TOP_N": int}
KINDS = {str: "text in quotation marks", list: "a list in [ ]", dict: "a dictionary in { }",
         tuple: "a list in ( )", int: "a whole number"}


def check_config():
    """Stop early with a clear message if a setting in data.py is missing or invalid."""
    problems = []
    for name, kind in REQUIRED.items():
        if not hasattr(data, name):
            problems.append(f"The setting {name} is missing.")
        elif not isinstance(getattr(data, name), kind) or isinstance(getattr(data, name), bool):
            problems.append(f"{name} must be {KINDS[kind]}.")
    if problems:
        for p in problems:
            err("data.py: " + p)
        return False
    if not data.SEGMENTS:
        problems.append("SEGMENTS is empty.")
    for s in data.SEGMENTS:
        if not isinstance(s, str) or len(s) < 2 or s != s.lower() or " " in s:
            problems.append(f"Segment {s!r} is not valid.\n"
                            "Segments must be lowercase, with no spaces, and at least 2 characters long.")
    if len(set(map(str, data.SEGMENTS))) != len(data.SEGMENTS):
        problems.append("SEGMENTS has a name twice.")
    for name, words in data.STARTER_TOPICS.items():
        if not isinstance(words, list) or not words:
            problems.append(f"Topic {name!r} needs a list of keywords.")
        elif any(not isinstance(w, str) or len(w.strip()) < 2 for w in words):
            problems.append(f"Topic {name!r} has a keyword that is not valid.\n"
                            "Each keyword must be text of at least 2 characters.")
    if any(not isinstance(w, str) for w in data.PAIN_WORDS):
        problems.append("PAIN_WORDS must contain only text.")
    for p in problems:
        err("data.py: " + p)
    return not problems


def print_header(store):
    print("\n" + "=" * 52)
    print(f"  {data.APP_NAME} - {data.TAGLINE}")
    print("=" * 52)
    print("Segments: " + ", ".join(data.SEGMENTS))
    print(f"{plural(len(store.participants), 'participant')} | {plural(len(store.tagged_quotes()), 'quote')}")
    unmatched = len(store.unmatched())
    if unmatched:
        warn(plural(unmatched, '"unmatched" sentence') + " to review (menu 2. View interview)")


def print_menu():
    for key, name, _, _ in MENU:
        print(f"{key}. {name}")
    print("0. Exit (changes save automatically)")


def reset_all(store):
    print("\nRESET ALL DATA")
    warn("Caution: this action will delete all saved data and cannot be undone:")
    unmatched = plural(len(store.unmatched()), '"unmatched" sentence')
    print_items("    ", [plural(len(store.participants), 'participant') + ",", plural(len(store.interviews), 'interview') + ",",
                         plural(len(store.tagged_quotes()), 'quote') + ",", unmatched + ",",
                         f"and {plural(len(store.topics), 'topic')} with their keywords."], sep=" ")
    if not get_yes_no("Do you want to delete all data? (y/n): "):
        return
    if ask("Please type RESET in capital letters to confirm: ", allow_back=False) != "RESET":
        info("Reset canceled. Nothing was deleted.")
        return
    path = store.backup()
    if not path:
        err("Couldn't save the backup to backups/ (disk full or permission denied).\n"
            "Nothing was deleted. Please solve the issue and try again.")
        return
    store.reset()
    ok("Backup saved: backups/" + path.replace("\\", "/").split("/backups/")[-1])
    ok("All data deleted.")


def main():
    for stream in (sys.stdin, sys.stdout):      # never crash on characters the terminal can't handle
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, ValueError):
            pass
    if not check_config():
        sys.exit(1)
    store = Store()
    store.load()
    unknown = sorted({p["segment"] for p in store.participants.values() if p["segment"] not in data.SEGMENTS})
    if unknown:
        count = len([p for p in store.participants.values() if p["segment"] in unknown])
        missing = "segments" if len(unknown) > 1 else "segment"
        warn(f"{count} participant{'s have' if count != 1 else ' has'} a segment that is not in data.py.\n"
             f"Please add the missing {missing} to SEGMENTS in data.py.\n"
             "You can also change their segment in menu 3. Edit / delete.")
    actions = {key: (func or reset_all, verb) for key, _, func, verb in MENU}
    while True:
        print_header(store)
        print_menu()
        choice = input("Choose: ").strip()
        if choice == "0":
            info("Every change is already saved to insights.json.")
            print("Goodbye!")
            return
        if choice in ("m", "b"):
            info("You're already on the main menu.")
            continue
        if choice not in actions:
            err(f"Please type a number from 0 to {len(MENU)}.")
            continue
        func, verb = actions[choice]
        try:
            func(store)
        except (BackToMenu, GoBack):
            interview.STATUS["in_review"] = False
            info("Back to the main menu.")
        except (KeyboardInterrupt, EOFError):
            raise
        except Exception:
            log_error()
            err(f"Something went wrong while {verb}.\nNothing was lost. Back to the main menu.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print()
        if interview.STATUS["in_review"]:
            info("Stopped. The interview you were reviewing was not saved. Goodbye!")
        else:
            info("Stopped. Every change is already saved. Goodbye!")
