"""Topics and their keywords: list, add, edit, and pick from a list."""
import re
from datetime import datetime

from utils import print_items, print_list, shorten, say, as_number, end_sentence, ask, ok, err, warn, info, get_yes_no, GoBack, run_steps, page_bounds, line
import data

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


# ---------- checks ----------
def check_name(store, name, current=None):
    """Return an error message, or None if the topic name is fine."""
    if len(name) < 3:
        return "Please type at least 3 characters."
    if not NAME_RE.match(name):
        return "Please use lowercase letters, numbers, and hyphens (e.g., new-topic)."
    if name == "unmatched":
        return "\"unmatched\" is reserved. Please choose another name."
    if name in store.topics and name != current:
        return (f"{name} already exists.\n"
                "Please add keywords in menu 5. Manage topics → 2 Edit a topic / keyword.")
    return None


def parse_keywords(text):
    """'a, B ,a' -> (['a', 'b'], None) or (None, error message)."""
    words = []
    for raw in text.split(","):
        w = raw.strip().lower()
        if not w:
            continue
        if len(w) < 2:
            return None, f"Please use at least 2 characters for each keyword (\"{w}\" is too short)."
        if len(w) > 40:
            return None, (f"\"{shorten(w, 30)}\" is too long.\n"
                          "Please keep each keyword to 40 characters or fewer.")
        if w not in words:
            words.append(w)
    if not words:
        return None, "Please add at least one keyword."
    return words, None


def confirm_shared(store, topic, words, old_words=()):
    """Warn about keywords that already belong to another topic; ask to keep each."""
    kept = []
    for w in words:
        others = [n for n, t in store.topics.items() if n != topic and w in t["keywords"]]
        if others and w not in old_words:
            warn(f"\"{w}\" is also a keyword of {', '.join(others)}. Sentences with it may match both.")
            if not get_yes_no(f"Keep it in {topic} too? (y/n): "):
                continue
        kept.append(w)
    return kept


# ---------- add ----------
def add_topic(store, indent=""):
    """Ask a new topic name and keywords. Returns the new topic name."""
    state = {}

    def name_step(s):
        while True:
            name = ask(f"{indent}Topic name (lowercase-with-hyphens): ")
            problem = check_name(store, name)
            if not problem:
                s["name"] = name
                return
            err(pad=indent, msg=problem)

    def keyword_step(s):
        while True:
            words, problem = parse_keywords(ask(f"{indent}Keywords (comma-separated): "))
            if not problem:
                s["words"] = words
                return
            err(pad=indent, msg=problem)

    run_steps([name_step, keyword_step], state)
    name = state["name"]
    words = confirm_shared(store, name, state["words"])
    if not words:
        err("No keywords left, so the topic was not added.")
        return None
    store.topics[name] = {"keywords": words,
                          "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f"), "order": 0}
    store.save()
    ok(pad=indent, msg=f"Added topic {name} ({len(words)} keyword{'s' if len(words) != 1 else ''}).")
    return name


# ---------- pick a topic from a numbered list ----------
def pick_topic(store, prompt="Please pick a topic number: ", allow_unmatched=True,
               allow_create=True, exclude=(), indent="  "):
    """Show topics as a numbered grid and return the chosen name."""
    names = [n for n in store.review_order() if n not in exclude]
    if allow_unmatched:
        names.append("unmatched")
    cells = []
    for i, n in enumerate(names, 1):
        cells.append(f"{i} " + ('"unmatched"' if n == "unmatched" else n))
    if allow_create:
        cells.append("c create a new topic")
    print_items(indent, cells)
    while True:
        text = ask(prompt)
        if allow_create and text == "c":
            new = add_topic(store, indent=indent)
            if new:
                return new
            continue
        if as_number(text) is not None and 1 <= as_number(text) <= len(names):
            return names[as_number(text) - 1]
        err(f"Please type a number from 1 to {len(names)}" + (", or c." if allow_create else "."))


# ---------- partial-name suggestions ----------
def resolve_topic(store, text, allow_unmatched=True):
    """Exact name -> name. Partial -> asks "Did you mean". Returns name or None."""
    valid = list(store.topics) + (["unmatched"] if allow_unmatched else [])
    while True:                       # a loop, not recursion, so retries never run out
        if text in valid:
            return text
        matches = [n for n in store.topic_names() if text.lower() in n][:9]
        if not matches:
            return None
        print_items("Did you mean  ", [f"{i} \"{n}\"" for i, n in enumerate(matches, 1)], end="?")
        answer = ask("Please pick a number, or type the topic again: ")
        if as_number(answer) is not None and 1 <= as_number(answer) <= len(matches):
            return matches[as_number(answer) - 1]
        if not answer:
            return None
        text = answer


# ---------- menu 5 ----------
def manage_topics(store):
    page = 1
    while True:
        names = store.topic_names()
        counts = {}
        for q in store.tagged_quotes():
            counts[q["topic"]] = counts.get(q["topic"], 0) + 1
        page, pages, start, end = page_bounds(len(names), page, data.PAGE_SIZE)
        print("\nMANAGE TOPICS")
        print(f"{'#':<4}{'Topic':<20}{'Keywords':>9}{'Quotes':>9}")
        for i in range(start, end):
            n = names[i]
            print(f"{i + 1:<4}{n:<20}{len(store.topics[n]['keywords']):>9}{counts.get(n, 0):>9}")
        line()
        print(f"Page {page}/{pages} | {start + 1}-{end} of {len(names)}")
        if pages > 1:
            print("[n] next  [p] previous")
        print("1 Add new topic  2 Edit a topic / keyword  [b] back  [m] main menu")
        try:
            choice = ask("Choose: ")
        except GoBack:
            return
        if choice == "n" and pages > 1:
            if page == pages:
                info("You're on the last page.")
            page += 1
        elif choice == "p" and pages > 1:
            if page == 1:
                info("You're on the first page.")
            page -= 1
        elif choice == "1":
            try:
                add_topic(store)
            except GoBack:
                pass
        elif choice == "2":
            try:
                edit_topic(store, names)
            except GoBack:
                pass
        else:
            err("Please type 1, 2, b, or m" + (", or n or p." if pages > 1 else "."))


def prefilled(prompt, value):
    """Show value already typed after the prompt, so the user can edit it.

    Uses the built-in readline module (macOS and Linux). Where readline is
    missing (Windows), the current value is shown and Enter keeps it.
    """
    try:
        import readline
    except ImportError:
        readline = None
    if readline:
        readline.set_startup_hook(lambda: readline.insert_text(value))
        try:
            text = input(prompt).strip()
        finally:
            readline.set_startup_hook()
    else:
        text = input(f"{prompt}(press Enter = keep \"{value}\") ").strip()
    if text == "m":
        from utils import BackToMenu
        raise BackToMenu
    if text == "b":
        raise GoBack
    return text if text else value


def edit_topic(store, names):
    while True:
        text = ask("Please type the topic number to edit: ")
        if as_number(text) is not None and 1 <= as_number(text) <= len(names):
            old = names[as_number(text) - 1]
            break
        err(f"Please type a number from 1 to {len(names)}.")
    say("You can now edit every field's text after \":\".\nYou can also add new keywords.\n"
        "Press Enter to confirm each field.", indent=0)
    state = {"name": old, "words": list(store.topics[old]["keywords"])}

    def name_step(s):
        while True:
            name = prefilled("Topic name: ", s["name"])
            problem = check_name(store, name, current=old)
            if not problem:
                s["name"] = name
                return
            err(problem)

    def keyword_step(s):
        while True:
            words, problem = parse_keywords(prefilled("Keywords: ", ", ".join(s["words"])))
            if not problem:
                s["words"] = words
                return
            err(problem)

    run_steps([name_step, keyword_step], state)
    new, words = state["name"], state["words"]
    old_words = store.topics[old]["keywords"]
    words = confirm_shared(store, new, words, old_words)
    added = [w for w in words if w not in old_words]
    removed = [w for w in old_words if w not in words]
    if not words:
        err("A topic needs at least one keyword. Nothing was changed.")
        return
    topic = store.topics.pop(old)
    topic["keywords"] = words
    store.topics[new] = topic
    moved = 0
    if new != old:
        for q in store.quotes:
            if q["topic"] == old:
                q["topic"] = new
                moved += 1
    store.save()
    if new != old:
        ok(f"{old} renamed to {new} ({moved} quote{'s' if moved != 1 else ''} moved with it).")
    if added or removed:
        ok(f"{new} updated.")
        if added:
            print_list("     Keywords added: ", [f"\"{w}\"" for w in added], ".")
        if removed:
            print_list("     Keywords removed: ", [f"\"{w}\"" for w in removed], ".")
        say("Existing quotes keep their topic. Keyword changes apply from the next interview.", indent=5)
    elif new == old:
        info(f"{new} unchanged.")
