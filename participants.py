"""Participants: one form for adding and editing, plus delete with undo."""
import data
from utils import shorten, plural, say, ask, ok, err, info, warn, get_text, get_yes_no, GoBack, run_steps


def segment_prompt(keep=None):
    choices = "/".join(data.SEGMENTS)
    return f"Segment ({choices}, press Enter = keep \"{keep}\"): " if keep else f"Segment ({choices}): "


def ask_segment(prompt, keep=None, indent=""):
    """Exact match only: "Buyers" is not "buyers"."""
    while True:
        text = ask(prompt)
        if text == "" and keep:
            return keep
        if text == "":
            err("Please type a segment.")
        elif text in data.SEGMENTS:
            return text
        else:
            err(pad=indent, msg=f"\"{shorten(text, 30)}\" segment not found. Please check your spelling"
                + (" (or press Enter = keep)." if keep else "."))


def participant_form(current=None, indent="  "):
    """Ask name and segment. When editing, Enter keeps the current value.

    Returns {"name", "segment"}. Used for adding (menu 1) and editing (menu 3).
    """
    state = dict(current or {})

    def name_step(s):
        if current:
            while True:
                text = ask(f"{indent}Participant Name (press Enter = keep \"{current['name']}\"): ")
                if text == "":
                    s["name"] = current["name"]
                    return
                if len(text) >= 2 and len(text) <= 40:
                    s["name"] = text
                    return
                err(pad=indent, msg="Please type 2 to 40 characters (or press Enter = keep).")
        s["name"] = get_text(f"{indent}Participant Name: ", 2, 40)

    def segment_step(s):
        s["segment"] = ask_segment(indent + segment_prompt(current["segment"] if current else None),
                                   current["segment"] if current else None, indent)

    run_steps([name_step, segment_step], state)
    return {"name": state["name"], "segment": state["segment"]}


def label(p):
    return f"{p['id']} ({p['name']}, {p['segment']})"


def ask_participant_id(store, prompt, extra=None, allow_new=True):
    """Ask for an existing participant ID (exact match), or n for a new one."""
    pool = dict(store.participants)
    pool.update(extra or {})
    pad = prompt[:len(prompt) - len(prompt.lstrip())]      # errors line up under an indented prompt
    while True:
        text = ask(prompt)
        if allow_new and text == "n":
            return "n"
        if text in pool:
            return text
        if text == "":
            err("Please type a participant ID (e.g., P04).", pad)
            continue
        if allow_new:
            err(f"{shorten(text, 30)} not found. Please check your spelling, or type an existing ID.\n"
                "Type n to create a new participant.", pad)
        else:
            err(f"{shorten(text, 30)} not found. Please check your spelling.", pad)


def edit_participant(store, pid):
    p = store.participants[pid]
    old = dict(p)
    new = participant_form(p)
    p.update(new)
    store.save()
    if new == {"name": old["name"], "segment": old["segment"]}:
        info(f"{pid} unchanged.")
        return
    ok(f"{pid} updated.")
    if new["name"] != old["name"]:
        print(f"     Name: {old['name']} -> {new['name']}")
    if new["segment"] != old["segment"]:
        print(f"     Segment: {old['segment']} -> {new['segment']}")
        count = len([q for q in store.tagged_quotes() if q["pid"] == pid])
        say(f"Their {plural(count, 'quote')} now count{'s' if count == 1 else ''} under {new['segment']}.", indent=5)


def delete_participant(store, pid):
    """Delete a participant with their quotes and answers. Returns undo data or None."""
    quotes = [q for q in store.quotes if q["pid"] == pid]
    tagged = [q for q in quotes if q["topic"] != "unmatched"]
    interviews = sorted({a["interview"] for a in store.answers if a["pid"] == pid})
    if quotes or interviews:
        warn(f"{pid} has {len(tagged)} quotes and {len(interviews)} interview"
             f"{'s' if len(interviews) != 1 else ''}. Deleting removes them too.")
    if not get_yes_no(f"Delete {pid}? (y/n): "):
        info("Nothing deleted.")
        return None
    snapshot = (dict(store.participants), list(store.answers), list(store.quotes), dict(store.interviews))
    del store.participants[pid]
    store.quotes = [q for q in store.quotes if q["pid"] != pid]
    store.answers = [a for a in store.answers if a["pid"] != pid]
    used = {a["interview"] for a in store.answers}
    store.interviews = {k: v for k, v in store.interviews.items() if k in used}
    store.save()
    ok(f"{pid} and their {len(tagged)} quotes deleted.")
    return snapshot


def restore(store, snapshot):
    store.participants, store.answers, store.quotes, store.interviews = snapshot
    store.save()
