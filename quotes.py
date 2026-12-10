"""Menu 2. View interview, and menu 3. Edit / delete."""
import re

import data
import participants as parts
import tagger
import topics as topicmod
from utils import (say, as_number, ask, ok, err, info, get_int, get_yes_no, get_date, get_text, check_date,
                   page_bounds, shorten, line, end_sentence, print_items, GoBack, run_steps)

QMENU = "1 Change topic  2 Change severity  3 Change interview date  4 Delete\n[b] back  [m] main menu"


# ---------- shared display ----------
def topic_label(topic):
    return '"unmatched"' if topic == "unmatched" else topic


def quote_line(store, q):
    """quote_id, date, participant_id (participant_name), segment, topic, severity."""
    p = store.participants.get(q["pid"], {"name": "?", "segment": "?"})
    sev = "no severity" if q["severity"] is None else f"severity {q['severity']}"
    return (f"{q['id']:<5} {store.quote_date(q)}  {q['pid']} ({p['name']})  {p['segment']}  "
            f"{topic_label(q['topic'])}  {sev}")


def print_quote(store, q, indent=5):
    print(quote_line(store, q))
    say(f"\"{shorten(q['text'], 200)}\"", indent)


# ======================================================================
# Menu 2. View interview
# ======================================================================
def parse_range(text):
    """'2026-08-01' or '2026-08-01, 2026-08-08'. Returns ((start, end), None) or (None, error)."""
    if text.count(",") >= 2:
        return None, "Please type only one or two dates (e.g., 2026-08-01, 2026-08-08)."
    if "," in text:
        first, second = [p.strip() for p in text.split(",")]
        if not second:
            return None, "Please add the second date after the comma to complete the range.\nYou can also type one date only."
        if not first:
            return None, "Please add the first date before the comma to complete the range.\nYou can also type one date only."
        dates = []
        for part in (first, second):
            value, problem = check_date(part)
            if problem:
                return None, future_wording(problem)
            dates.append(value)
        if dates[1] < dates[0]:
            return None, "Please put the earlier date first."
        return (dates[0], dates[1]), None
    if re.search(r"\d\s*[-–]\s*\d{4}-", text) or re.search(r"\s[-–]\s", text):
        return None, "Please separate the two dates with a comma (e.g., 2026-08-01, 2026-08-08)."
    value, problem = check_date(text)
    if problem:
        return None, future_wording(problem)
    return (value, value), None


def future_wording(problem):
    if "future" in problem:
        return "Dates can't be in the future. Please use today or an earlier date."
    return problem.replace("2026-11-02", "2026-08-01")


def ask_filters(store):
    """Ask every filter. b goes back one filter; b on the first goes to the main menu."""
    f = {}

    def keyword(s):
        s["keyword"] = get_text("Keyword (press Enter = all): ", 2, 100, allow_blank=True,
                                hint=" (or press Enter = all)")

    def segment(s):
        while True:
            text = ask(f"Segment ({'/'.join(data.SEGMENTS)}, press Enter = all): ")
            if text == "" or text in data.SEGMENTS:
                s["segment"] = text
                return
            err(f"\"{shorten(text, 30)}\" segment not found. Please check your spelling (or press Enter = all).")

    def topic(s):
        while True:
            text = ask("Topic (press Enter = all; \"unmatched\" also works): ")
            if text == "":
                s["topic"] = ""
                return
            name = topicmod.resolve_topic(store, text)
            if name:
                s["topic"] = name
                return
            err(f"Topic \"{shorten(text, 30)}\" not found. Please check your spelling (or press Enter = all).")

    def person(s):
        while True:
            text = ask("Participant ID (press Enter = all): ")
            if text == "" or text in store.participants:
                s["pid"] = text
                return
            err(f"{shorten(text, 30)} not found. Please check your spelling (or press Enter = all).")

    def dates(s):
        while True:
            text = ask("Date or date range (separate by \",\", press Enter = skip): ")
            if text == "":
                s["range"] = None
                return
            value, problem = parse_range(text)
            if value:
                s["range"] = value
                return
            err(problem)

    def severity(s):
        s["min_sev"] = get_int("Minimum severity 1-5 (press Enter = 1): ", 1, 5, default=1,
                               hint=" (or press Enter = 1)")

    def sort(s):
        while True:
            text = ask("Sort  1 newest  2 highest severity  3 topic A-Z  (press Enter = 1): ")
            if text in ("", "1", "2", "3"):
                s["sort"] = text or "1"
                return
            err("Please type 1, 2, or 3 (or press Enter = 1).")

    run_steps([keyword, segment, topic, person, dates, severity, sort], f)
    return f


def search_quotes(store, f):
    """Filter (all filters combined with AND) and sort. Returns the list."""
    unmatched = f["topic"] == "unmatched"
    pool = store.unmatched() if unmatched else store.tagged_quotes()
    results = []
    for q in pool:
        p = store.participants.get(q["pid"], {})
        when = store.quote_date(q)
        if f["keyword"] and f["keyword"].lower() not in q["text"].lower():
            continue
        if f["segment"] and p.get("segment") != f["segment"]:
            continue
        if f["topic"] and q["topic"] != f["topic"]:
            continue
        if f["pid"] and q["pid"] != f["pid"]:
            continue
        if f["range"] and not f["range"][0] <= when <= f["range"][1]:
            continue
        if not unmatched and q["severity"] < f["min_sev"]:
            continue
        results.append(q)
    def key_id(q):
        return int(q["id"][1:])

    # newest first is the base order; the other sorts are stable on top of it
    results.sort(key=lambda q: (store.quote_date(q), key_id(q)), reverse=True)
    if unmatched:
        results.sort(key=lambda q: len(tagger.pain_words_in(q["text"], data.PAIN_WORDS)), reverse=True)
    elif f["sort"] == "2":
        results.sort(key=lambda q: q["severity"], reverse=True)
    elif f["sort"] == "3":
        results.sort(key=lambda q: q["topic"])
    return results


def view_interview(store):
    if not store.quotes:
        info("No quotes yet. Please add an interview in menu 1. Add interview first.")
        wait_back()
        return
    print("\nVIEW INTERVIEW")
    print("(You can press [b] back one step, [m] main menu, at any prompt)")
    while True:
        f = ask_filters(store)            # b on the first filter goes to the main menu
        try:
            show_results(store, f)
        except GoBack:
            continue


def sort_label(f):
    return {"1": "newest", "2": "highest severity", "3": "topic A-Z"}[f["sort"]]


def show_results(store, f, pids=None):
    """Results in pages of 10. b goes back (to the filters)."""
    page = 1
    while True:
        results = search_quotes(store, f)
        if pids is not None:
            results = [q for q in results if q["pid"] in pids]
        unmatched = f["topic"] == "unmatched"
        if not results:
            print("0 quotes match these filters." if not unmatched else "[i] No \"unmatched\" sentences.")
            wait_back()
            raise GoBack
        page, pages, start, end = page_bounds(len(results), page, data.PAGE_SIZE)
        print()
        if unmatched:
            print(f"{len(results)} \"unmatched\" sentences | likely pain points first")
        else:
            when = ""
            if f["range"]:
                a, b = f["range"]
                when = f"{a} | " if a == b else f"{a} to {b} | "
            print(f"{len(results)} quote{'s' if len(results) != 1 else ''} | {when}sorted by {sort_label(f)}")
        line()
        for q in results[start:end]:
            print_quote(store, q)
            if unmatched:
                pains = tagger.pain_words_in(q["text"], data.PAIN_WORDS)
                if pains:
                    print(f"      (pain words: {', '.join(pains)})")
        line()
        tag = "[t] tag  " if unmatched else ""
        if pages > 1:
            print(f"Page {page}/{pages} | {'quotes ' if not unmatched else ''}{start + 1}-{end} of {len(results)}")
            print_items("", ([tag.strip()] if tag else []) + ["[n] next", "[p] previous", "[number] go to page", "[b] back", "[m] main menu"])
        else:
            print(f"{tag}[b] back  [m] main menu")
        key = ask("> ")
        if key == "n" and pages > 1:
            if page == pages:
                info("You're on the last page.")
            page += 1
        elif key == "p" and pages > 1:
            if page == 1:
                info("You're on the first page.")
            page -= 1
        elif pages > 1 and as_number(key) is not None and 1 <= as_number(key) <= pages:
            page = as_number(key)
        elif key == "t" and unmatched:
            try:
                q = ask_quote(store)
                quote_editor(store, q, tag_mode=True)
            except GoBack:
                pass
            info(f"Back to the \"unmatched\" list, page {page}.")
        else:
            options = (["t"] if unmatched else []) + (["n", "p", f"a page number from 1 to {pages}"] if pages > 1 else []) + ["b", "m"]
            err("Please type " + ", ".join(options[:-1]) + ", or " + options[-1] + ".")


def wait_back():
    print("[b] back  [m] main menu")
    while True:
        try:
            ask("> ")
        except GoBack:
            return
        err("Please type b or m.")


def show_unmatched(store, pids=None):
    """The "unmatched" list on its own (used by the report)."""
    f = {"keyword": "", "segment": "", "topic": "unmatched", "pid": "", "range": None, "min_sev": 1, "sort": "1"}
    try:
        show_results(store, f, pids)
    except GoBack:
        return


# ======================================================================
# Menu 3. Edit / delete
# ======================================================================
def ask_quote(store):
    while True:
        qid = ask("Quote ID: ")
        if qid == "":
            err("Please type a quote ID (e.g., Q05).")
            continue
        q = store.find_quote(qid)
        if q:
            return q
        err(f"{shorten(qid, 30)} not found. Please check your spelling.")


def edit_delete(store):
    print("\nEDIT / DELETE")
    while True:
        kind = ask("Edit (q = quote, p = participant): ")       # b here goes to the main menu
        if kind == "q":
            while True:
                try:
                    q = ask_quote(store)
                except GoBack:
                    break
                quote_editor(store, q)
        elif kind == "p":
            while True:
                try:
                    pid = parts.ask_participant_id(store, "Participant ID: ", allow_new=False)
                except GoBack:
                    break
                participant_menu(store, pid)
        else:
            err("Please type q, p, b, or m.")


def quote_editor(store, q, tag_mode=False):
    """ED-01. Returns when the user presses b (or after a change in tag mode)."""
    while True:
        if q not in store.quotes:
            return
        print_quote(store, q, indent=0)
        print(QMENU)
        try:
            choice = ask("Choose: ")
        except GoBack:
            return
        try:
            if choice == "1":
                change_topic(store, q)
                if tag_mode:
                    return
            elif choice == "2":
                change_severity(store, q)
            elif choice == "3":
                change_date(store, q)
            elif choice == "4":
                if delete_quote(store, q):
                    return
            else:
                err("Please type 1, 2, 3, 4, b, or m.")
        except GoBack:
            continue


def change_topic(store, q):
    old = q["topic"]
    new = topicmod.pick_topic(store, "Please pick a topic number: ", allow_unmatched=True)
    if new == old:
        info(f"{q['id']} is already in {topic_label(old)}.")
        return
    extra = ""
    if new == "unmatched":
        q["severity"] = None
    elif q["severity"] is None:
        print("This sentence has no severity yet.")
        q["severity"] = get_int("Severity 1-5: ", 1, 5)
        extra = f" (severity {q['severity']})"
    q["topic"] = new
    store.save()
    ok(f"{q['id']}: {topic_label(old)} -> {topic_label(new)}{extra}")


def change_severity(store, q):
    if q["severity"] is None:
        err("Please give this sentence a topic first (1 Change topic).")
        return
    old = q["severity"]
    new = get_int(f"New severity 1-5 (now {old}): ", 1, 5)
    q["severity"] = new
    store.save()
    ok(f"{q['id']} severity {old} -> {new}")


def change_date(store, q):
    interview = store.interviews.get(q["interview"])
    if not interview:
        err("This quote has no interview record, so its date can't be changed.")
        return
    p = store.participants.get(q["pid"], {"name": "?"})
    count = len([x for x in store.tagged_quotes() if x["interview"] == interview["id"]])
    say(f"{q['id']} comes from interview {interview['id']} with {q['pid']} ({p['name']}), dated {interview['date']}.\n"
        f"Changing it changes the date of all {count} quotes from that interview.", indent=0)
    old = interview["date"]
    new = get_date(f"New interview date (YYYY-MM-DD, press Enter = keep {old}): ", keep=old)
    interview["date"] = new
    store.save()
    if new == old:
        info("Date unchanged.")
    else:
        ok(f"Interview {interview['id']}: {old} -> {new} ({count} quotes)")


def delete_quote(store, q):
    """Delete with undo. Returns True if the quote stays deleted."""
    if not get_yes_no(f"Delete {q['id']} \"{shorten(q['text'], 45)}\"? (y/n): "):
        info("Nothing deleted.")
        return False
    position = store.quotes.index(q)
    store.quotes.remove(q)
    store.save()
    ok(f"{q['id']} deleted.")
    print("[u] undo  [b] back  [m] main menu")
    while True:
        try:
            key = ask("> ")
        except GoBack:
            return True
        if key == "u":
            store.quotes.insert(position, q)
            store.save()
            ok(f"{q['id']} restored.")
            return False
        err("Please type u, b, or m.")


def participant_menu(store, pid):
    while True:
        if pid not in store.participants:
            return
        p = store.participants[pid]
        interviews = len({a["interview"] for a in store.answers if a["pid"] == pid})
        quotes = len([q for q in store.tagged_quotes() if q["pid"] == pid])
        print(f"{pid} - {p['name']}, {p['segment']}, {interviews} interview{'s' if interviews != 1 else ''}, "
              f"{quotes} quote{'s' if quotes != 1 else ''}")
        print("1 Edit details  2 Delete  [b] back  [m] main menu")
        try:
            choice = ask("Choose: ")
        except GoBack:
            return
        if choice == "1":
            try:
                parts.edit_participant(store, pid)
            except GoBack:
                continue
        elif choice == "2":
            snapshot = parts.delete_participant(store, pid)
            if snapshot is None:
                continue
            count = len([q for q in snapshot[2] if q["pid"] == pid and q["topic"] != "unmatched"])
            print("[u] undo  [b] back  [m] main menu")
            while True:
                try:
                    key = ask("> ")
                except GoBack:
                    return
                if key == "u":
                    parts.restore(store, snapshot)
                    ok(f"{pid} and their {count} quotes restored.")
                    break
                err("Please type u, b, or m.")
        else:
            err("Please type 1, 2, b, or m.")
