"""Menu 1. Add interview: import transcript files or type a single answer."""
import random
from datetime import datetime

import data
import participants as parts
import tagger
import topics as topicmod
import transcripts as tr
from utils import (say, wrap, print_list, shorten, plural, ask, ok, err, info, warn, get_int, get_yes_no, get_date, parse_numbers,
                   numbers_error, page_bounds, now_stamp, end_sentence, BackToMenu, GoBack, run_steps)

OPTS = "[v] view all  [y] accept all  [e] edit  [n] skip  [b] back  [m] main menu"
STATUS = {"in_review": False}     # read by main.py when Ctrl+C is pressed


# ======================================================================
# Menu entry
# ======================================================================
def add_interview(store):
    while True:
        print("\nADD INTERVIEW")
        say("Before you start: please save your transcript file(s) in transcripts/.\n"
            "This folder is inside the project folder (verbatimiq/transcripts/).\n"
            "Please make sure all files contain only the transcript.", indent=0)
        print("1 Import transcript file(s) (.txt, .md, or .docx) from transcripts/")
        say("Up to 1 MB per input set (about 20 hours of talk).\n"
            "Recommended: one interview session at a time. Several files from one session "
            "can be picked together, up to 1 MB combined.\n"
            ".docx files count by the text inside them.", indent=2)
        print("2 Type a single answer")
        say("One paragraph, up to 1,000 characters. For quick notes from a call.", indent=2)
        print("[b] back  [m] main menu")
        choice = ask("Choose: ")          # b here raises GoBack to the main menu
        try:
            if choice == "1":
                import_transcript(store)
            elif choice == "2":
                typed_answer(store)
            else:
                err("Please type 1, 2, b, or m.")
        except GoBack:
            STATUS["in_review"] = False
            continue


# ======================================================================
# Option 1: transcript files
# ======================================================================
def imported_names(store):
    names = set()
    for interview in store.interviews.values():
        names.update(interview.get("files", []))
    return names


def known_hashes(store):
    """text hash -> (file name, interview)"""
    known = {}
    for iid, interview in store.interviews.items():
        for name, h in zip(interview.get("files", []), interview.get("hashes", [])):
            known[h] = (name, iid, interview["date"])
    return known


def show_files(files, start, end, with_time_label=True):
    for i in range(start, end):
        f = files[i]
        when = datetime.fromtimestamp(f["mtime"]).strftime("%Y-%m-%d %H:%M")
        size = f"{max(1, round(f['size'] / 1024)) if f['size'] else 0} KB"
        print(f"  {i + 1:>2} {f['name']:<38}{size:>7}   " + ("saved " if with_time_label else "") + when)


def pick_files(store):
    """AI-02, AI-02b, AI-03. Returns [(name, text, hash)] for the picked files."""
    mode, page = "new", 1
    while True:
        try:
            pending, skipped = tr.list_pending(imported_names(store))
        except tr.TranscriptError as e:
            err(str(e))
            raise GoBack
        if not pending:
            info("No new .txt, .md, or .docx files in the transcripts/ folder.\n"
                 "Please save your transcript there and type r to refresh.")
            print("[r] refresh  [b] back  [m] main menu")
            while ask("> ") != "r":
                err("Please type r, b, or m.")
            continue
        if mode == "new":
            print("\nPending import in transcripts/ | sorted by newest")
            shown = min(len(pending), data.NEW_FILES_SHOWN)
            show_files(pending, 0, shown)
            if len(pending) > shown:
                print(f"Showing the {shown} newest of {len(pending)} new files.")
            if skipped:
                info(f"Skipped {plural(len(skipped), 'unreadable file')} (only .txt, .md, or .docx):")
                print_list("    ", skipped, ".")
            print(f"[a] all new files ({len(pending)})  [r] refresh  [b] back  [m] main menu")
            limit = shown
        else:
            page, pages, start, end = page_bounds(len(pending), page, data.PAGE_SIZE)
            print(f"\nAll new files detected in transcripts/, newest first ({len(pending)}):")
            show_files(pending, start, end, with_time_label=False)
            print(f"Page {page}/{pages} | {start + 1}-{end} of {len(pending)}")
            print("[n] next  [p] previous  [b] back  [m] main menu")
            limit = len(pending)
        try:
            text = ask("Please pick one or more numbers (e.g., 1, 2): ")
        except GoBack:
            if mode == "all":
                mode = "new"
                continue
            raise
        if mode == "new" and text == "a":
            mode, page = "all", 1
            continue
        if text == "r":
            continue
        if mode == "all" and text in ("n", "p"):
            if text == "n" and page >= pages:
                info("You're on the last page.")
            elif text == "p" and page <= 1:
                info("You're on the first page.")
            page += 1 if text == "n" else -1
            continue
        numbers = parse_numbers(text, limit)
        if not numbers:
            numbers_error(limit)
            continue
        picked = check_picked(store, [pending[n - 1] for n in numbers])
        if picked:
            return picked


def check_picked(store, files):
    """Read the picked files and check them. Returns the list, or None to ask again."""
    picked, total = [], 0
    known = known_hashes(store)
    on_disk = sum(f["size"] for f in files if not f["name"].lower().endswith(".docx"))
    if on_disk > data.MAX_SESSION_BYTES:          # checked before reading, so a huge file never freezes the app
        size_error(len(files), on_disk)
        return None
    for f in files:
        try:
            text = tr.read_file(f["path"])
        except tr.TranscriptError as e:
            err(str(e))
            return None
        h = tr.text_hash(text)
        if h in known:
            name, iid, when = known[h]
            warn(f"{f['name']} has the same text as {name}.\n"
                 f"It was imported on {when} (interview {iid}).")
            if not get_yes_no("Import it again anyway? (y/n): "):
                info("Skipped. Please pick other files:")
                return None
        total += len(text.encode("utf-8"))
        picked.append((f["name"], text, h))
    if total > data.MAX_SESSION_BYTES:
        size_error(len(picked), total)
        return None
    info(f"{plural(len(picked), 'file')} selected ({max(1, round(total / 1024))} KB / 1 MB).")
    return picked


def size_error(count, size):
    subject = "This file holds" if count == 1 else f"These {count} files hold"
    err(f"{subject} {size / 1024 / 1024:.1f} MB of text. The limit is 1 MB per interview session.\n"
        "Please pick fewer files, or import the rest as a separate session.")


def ask_interview_date():
    value = get_date("Interview date (YYYY-MM-DD, press Enter = today): ")
    ok(f"Saved interview date as {value}. Reading files...")
    return value


def import_transcript(store):
    """The whole import, step by step. b goes back one step."""
    stage, state = "files", {}
    while True:
        try:
            if stage == "files":
                state["files"] = pick_files(store)
                stage = "date"
            elif stage == "date":
                state["date"] = ask_interview_date()
                text = "\n".join(t for _, t, _ in state["files"])
                state["turns"] = tr.parse_turns(text)
                stage = "speakers"
            elif stage == "speakers":
                state["map"], state["new"] = mark_speakers(store, state["turns"])
                stage = "review"
            elif stage == "review":
                STATUS["in_review"] = True
                texts = {}
                for pid in ordered_pids(state["map"]):
                    texts[pid] = tr.participant_text(state["turns"], state["map"], pid)
                result = review_interview(store, texts, state["new"])
                if result is None:          # nothing matched and the user chose not to save
                    return
                spot_check(store, result)
                save_interview(store, result, state["date"], state["new"],
                               [(n, h) for n, _, h in state["files"]], state["map"])
                STATUS["in_review"] = False
                after_save()
                return
        except GoBack:
            previous = {"date": "files", "speakers": "date", "review": "speakers"}
            if stage == "files":
                return                      # back to ADD INTERVIEW
            if stage == "review":
                info("Back to marking speakers.")
            STATUS["in_review"] = False
            stage = previous[stage]


def after_save():
    print("[b] back  [m] main menu")
    while True:
        try:
            ask("> ")
        except GoBack:
            return
        err("Please type b or m.")


def ordered_pids(speaker_map):
    pids = []
    for value in speaker_map.values():
        if value not in ("i", "s") and value not in pids:
            pids.append(value)
    return pids


# ---------- speakers ----------
def mark_speakers(store, turns):
    """Returns (speaker -> "i" / "s" / participant ID, new participants)."""
    speakers = tr.find_speakers(turns)
    new = {}
    if not tr.has_names(speakers):
        warn("No speaker names found in these files.\nExpected format:")
        say("Claire: How do you usually pay?\nSomchai: Mostly by card, but the fee...", indent=6)
        say("The whole text is now treated as one participant's words.\nThis includes any interviewer questions.")
        while True:
            choice = ask("Who is this participant?  e = existing   n = new   (b = back): ")
            if choice in ("e", "n"):
                break
            err("Please type e, n, b, or m.")
        pid = existing_or_new(store, choice, new)
        p = new.get(pid) or store.participants[pid]
        ok(f"All lines = {parts.label(p)}")
        return {s: pid for s in speakers}, new

    names = list(speakers)
    print("Speakers found:")
    width = max(len(n) for n in names) + 2
    for i, n in enumerate(names, 1):
        print(f"  {i} {n:<{width}}({plural(speakers[n], 'line')})")
    print("Please mark each speaker:  i = interviewer   e = existing participant")
    print("                           n = new participant   s = skip")
    print("                           (b = back to the previous speaker, m = main menu)")
    answers = {}
    i = 0
    while True:
        while i < len(names):
            name = names[i]
            prev = answers.get(name)
            if prev:
                desc = {"i": "interviewer", "s": "skip"}.get(prev, prev)
                prompt = f"Speaker {i + 1} \"{name}\" ({desc}, press Enter = keep): "
            else:
                prompt = f"Speaker {i + 1} \"{name}\": "
            try:
                choice = ask(prompt)
            except GoBack:
                if i == 0:
                    raise
                i -= 1
                continue
            if choice == "" and prev:
                if prev not in ("i", "s"):
                    p = new.get(prev) or store.participants[prev]
                    ok(f"Speaker {i + 1} = {parts.label(p)}")
                i += 1
            elif choice in ("i", "s"):
                answers[name] = choice
                i += 1
            elif choice in ("e", "n"):
                try:
                    pid = existing_or_new(store, choice, new)
                except GoBack:
                    continue
                others = [n for n, v in answers.items() if v == pid and n != name]
                if others:
                    warn(f"{pid} is already Speaker {names.index(others[0]) + 1}.\n"
                         "The transcript may have split one person into two labels.")
                    if not get_yes_no(f"Use {pid} for both? (y/n): "):
                        continue
                    ok(f"Speakers {names.index(others[0]) + 1} and {i + 1} = {pid}")
                else:
                    p = new.get(pid) or store.participants[pid]
                    if choice == "e":
                        ok(f"Speaker {i + 1} = {parts.label(p)}")
                answers[name] = pid
                i += 1
            else:
                err("Please type i, e, n, s, b, or m.")
        pids = [v for v in answers.values() if v not in ("i", "s")]
        if pids:
            break
        err("Please mark at least one speaker as a participant (e or n).")
        answers, i = {}, 0
    unique = ordered_pids(answers)
    info(f"{plural(len(unique), 'participant')} in this interview: {', '.join(unique)}.")
    if any(p in new for p in unique):
        say("New participants are saved together with the interview.")
    new = {k: v for k, v in new.items() if k in unique}
    return answers, new


def existing_or_new(store, choice, new):
    """e = ask an existing ID, n = participant form. Returns the ID."""
    if choice == "e":
        pid = parts.ask_participant_id(store, "  Participant ID: ", extra=new)
        if pid != "n":
            return pid
    form = parts.participant_form()
    pid = store.next_id("P", list(store.participants) + list(new))
    new[pid] = {"id": pid, "name": form["name"], "segment": form["segment"]}
    ok(f"New participant {pid} - {form['name']}, {form['segment']}")
    return pid


# ---------- topic review ----------
def build_groups(store, texts):
    """Split and tag each participant's text. Returns review data."""
    order = store.review_order()
    result = {"order": order, "people": {}}
    for pid, text in texts.items():
        sentences = tagger.split_sentences(text)
        assign, matched = [], []
        for s in sentences:
            topic, hits = tagger.tag_sentence(s, store.topics, order)
            assign.append(topic)
            matched.append(hits)
        topic_order = [t for t in order if t in assign]
        result["people"][pid] = {"sentences": sentences, "assign": assign, "matched": matched,
                                 "topics": topic_order, "decisions": {}}
    return result


def review_interview(store, texts, new):
    """Review each participant's topics. Returns the review data, or None if not saved."""
    result = build_groups(store, texts)
    found_any = False
    for pid, person in result["people"].items():
        n = len(person["sentences"])
        tagged = len([a for a in person["assign"] if a])
        info(f"{pid}: {plural(n, 'sentence')}.")
        if any(len(s) > 1000 for s in person["sentences"]):
            warn("Some sentences are very long because the transcript has little punctuation.\n"
                 "Topics may be less precise. A transcript with punctuation gives better results.")
        if person["topics"]:
            found_any = True
            say(f"Found {plural(len(person['topics']), 'topic')} in {plural(tagged, 'sentence')}. "
                  f"{n - tagged} sentence{'s' if n - tagged != 1 else ''} had no match (saved as \"unmatched.\")")
            if any(len(s) > 1000 for s in person["sentences"]):
                say("You can view these sentences in menu 2. View interview.\n"
                    "You can edit or delete them in menu 3. Edit / delete.")
        else:
            say("Found 0 topics.")
    if not found_any:
        total = sum(len(p["sentences"]) for p in result["people"].values())
        say("Please manage topics first and import again (menu 5. Manage topics).\n"
            f"You can also save all {plural(total, 'sentence')} as \"unmatched\" now.")
        if get_yes_no("Save as \"unmatched\"? (y/n): "):
            return result
        info("Interview discarded. Nothing was saved.")
        return None
    print("Severity scale:")
    print("  1 minor annoyance  2 easy workaround  3 slows me down every week")
    print("  4 costs real time or money  5 blocker / would switch products")
    review_steps(store, result)
    return result


def steps_of(result):
    return [(pid, t) for pid, person in result["people"].items() for t in person["topics"]]


def sentences_in(person, topic):
    return [i for i, a in enumerate(person["assign"]) if a == topic]


def topic_header(result, pid, topic):
    person = result["people"][pid]
    idx = sentences_in(person, topic)
    words = []
    for i in idx:
        for w in person["matched"][i]:
            if w not in words:
                words.append(w)
    k = person["topics"].index(topic) + 1
    shown = ", ".join(words[:4]) + (", ..." if len(words) > 4 else "")
    matched = f" (matched: {shown})" if words else ""
    return f"{pid} - {k}/{len(person['topics'])} {topic} - {plural(len(idx), 'sentence')}{matched}"


def confirm_leave():
    if get_yes_no("Leave this interview? Nothing from it has been saved yet, including new participants. (y/n): "):
        info("Interview discarded.")
        STATUS["in_review"] = False
        raise BackToMenu
    return False


def review_steps(store, result):
    """One decision per topic per participant. b goes back one topic."""
    step = 0
    while True:
        steps = steps_of(result)
        if step >= len(steps):
            return
        pid, topic = steps[step]
        person = result["people"][pid]
        idx = sentences_in(person, topic)
        print("\n" + topic_header(result, pid, topic))
        for i in idx[:2]:
            say(f"\"{shorten(person['sentences'][i], 200)}\"")
        decision = person["decisions"].get(topic)
        if decision:
            print("    Your answer: " + ("skipped" if decision == "skip" else f"accepted, severity {decision}"))
        print("    " + OPTS)
        try:
            key = ask("> ")
        except GoBack:
            if step == 0:
                raise
            step -= 1
            continue
        except BackToMenu:
            confirm_leave()
            continue
        if key == "y":
            try:
                severity = get_int("Severity 1-5: ", 1, 5)
            except GoBack:
                continue
            except BackToMenu:
                confirm_leave()
                continue
            if isinstance(decision, int) and decision != severity:
                ok(f"{topic} changed: severity {decision} -> {severity}")
            else:
                ok(f"{topic} accepted ({plural(len(idx), 'sentence')}, severity {severity})")
            person["decisions"][topic] = severity
            step += 1
        elif key == "n":
            person["decisions"][topic] = "skip"
            verb = "is" if len(idx) == 1 else "are"
            info(end_sentence(f"{topic} skipped: its {plural(len(idx), 'sentence')} {verb} saved as \"unmatched\""))
            step += 1
        elif key == "v":
            try:
                view_all(result, pid, topic)
            except BackToMenu:
                confirm_leave()
        elif key == "e":
            try:
                edit_topic_sentences(store, result, pid, topic)
            except GoBack:
                pass
            except BackToMenu:
                confirm_leave()
            if not sentences_in(person, topic):
                info(f"{topic} has no sentences left.")
                person["topics"].remove(topic)
                person["decisions"].pop(topic, None)
        else:
            err("Please type v, y, e, n, b, or m.")


def view_all(result, pid, topic):
    """AI-15a. Enter = next page, n/p = next/previous topic, b = back."""
    steps = [t for t in result["people"][pid]["topics"]]
    current = steps.index(topic)
    page = 1
    while True:
        person = result["people"][pid]
        shown_topic = steps[current]
        idx = sentences_in(person, shown_topic)
        page, pages, start, end = page_bounds(len(idx), page, data.PAGE_SIZE)
        if page == 1:
            print(f"{pid} - {current + 1}/{len(steps)} {shown_topic} - all {plural(len(idx), 'sentence')}")
        for n in range(start, end):
            i = idx[n]
            words = ", ".join(person["matched"][i])
            print(wrap(f"\"{person['sentences'][i]}\"" + (f"  ({words})" if words else ""), f"  {n + 1:>2} "))
        extra = "  (press Enter = next page)" if page < pages else ""
        print(f"Page {page}/{pages} | {start + 1}-{end} of {len(idx)}{extra}")
        print("[n] next topic  [p] previous topic  [b] back")
        try:
            key = ask("> ")
        except GoBack:
            return
        if key == "" and page < pages:
            page += 1
        elif key == "n":
            if current + 1 < len(steps):
                current, page = current + 1, 1
            else:
                info("This is the last topic.")
        elif key == "p":
            if current > 0:
                current, page = current - 1, 1
            else:
                info("This is the first topic.")
        elif key == "":
            info("You're on the last page.")
        else:
            err("Please type n, p, b, or m (or press Enter = next page).")


def edit_topic_sentences(store, result, pid, topic):
    """AI-16. Pick sentences by number, then 1 Remove or 2 Move."""
    person = result["people"][pid]
    idx = sentences_in(person, topic)
    page = 1
    while True:
        page, pages, start, end = page_bounds(len(idx), page, data.PAGE_SIZE)
        for n in range(start, end):
            print(wrap(f"\"{person['sentences'][idx[n]]}\"", f"  {n + 1:>2} "))
        if pages > 1:
            print(f"Page {page}/{pages} | {start + 1}-{end} of {len(idx)}")
            print("[n] next  [p] previous  [b] back")
        else:
            print("[b] back")
        while True:
            text = ask("Please type the sentence numbers to change (e.g., 7, 9): ")
            if text in ("n", "p") and pages > 1:
                if text == "n" and page == pages:
                    info("You're on the last page.")
                elif text == "p" and page == 1:
                    info("You're on the first page.")
                else:
                    page += 1 if text == "n" else -1
                    break
                continue
            if text == "":
                err("Please type at least one sentence number, or b to go back.")
                continue
            numbers = parse_numbers(text, len(idx))
            if not numbers:
                numbers_error(len(idx))
                continue
            print("1  Remove sentences  2  Move sentences to another topic")
            try:
                while True:
                    action = ask("Choose: ")
                    if action in ("1", "2"):
                        break
                    err("Please type 1 or 2.")
            except GoBack:
                continue
            chosen = [idx[n - 1] for n in numbers]
            label = ", ".join(str(n) for n in numbers)
            word = "Sentence" if len(numbers) == 1 else "Sentences"
            if action == "1":
                for i in chosen:
                    person["assign"][i] = None
                they = "It is" if len(numbers) == 1 else "They are"
                ok(f"Removed {word.lower()} {label}. {they} saved as \"unmatched.\"")
            else:
                target = topicmod.pick_topic(store, f"Move {word.lower()} {label} to (number): ",
                                             allow_unmatched=False, exclude=[topic])
                for i in chosen:
                    person["assign"][i] = target
                if target not in person["topics"]:
                    person["topics"].append(target)
                left = len(sentences_in(person, topic))
                ok(f"{word} {label} moved to {target}. {topic} now has {plural(left, 'sentence')}.")
            return


# ---------- spot check ----------
def spot_check(store, result):
    """5 random accepted sentences at a time, so each one gets real attention."""
    pool = []
    for pid, person in result["people"].items():
        for i, topic in enumerate(person["assign"]):
            if topic and isinstance(person["decisions"].get(topic), int):
                pool.append((pid, i))
    random.shuffle(pool)
    result["spot"] = [0, 0, 0]          # checked, correct, fixed
    while pool:
        batch, pool = pool[:data.SPOT_CHECK_BATCH], pool[data.SPOT_CHECK_BATCH:]
        print(f"\nSPOT CHECK - {plural(len(batch), 'random accepted sentence')}. Is each one in the right topic?")
        correct = fixed = 0
        for n, (pid, i) in enumerate(batch, 1):
            person = result["people"][pid]
            topic = person["assign"][i]
            sentence = person["sentences"][i]
            while True:
                try:
                    head = f"  {n} {topic:<18} "
                    answer = ask(f"{head}\"{shorten(sentence, 200)}\"  (y/n): ", hang=" " * (len(head) + 1))
                except GoBack:
                    answer = ""
                except BackToMenu:
                    confirm_leave()
                    continue
                if answer in ("y", "n"):
                    break
                err("Please type y or n.")
            if answer == "y":
                correct += 1
                continue
            try:
                target = topicmod.pick_topic(store, "    Please pick the right topic (number or c): ",
                                             allow_unmatched=True, indent="    ")
            except (GoBack, BackToMenu):
                correct += 1
                continue
            if target == "unmatched":
                person["assign"][i] = None
                ok(pad="    ", msg="Moved to \"unmatched.\"")
            else:
                person["assign"][i] = target
                if not isinstance(person["decisions"].get(target), int):
                    person["decisions"][target] = get_int("    Severity 1-5: ", 1, 5)
                if target not in person["topics"]:
                    person["topics"].append(target)
                ok(pad="    ", msg=f"Moved to {target}.")
            fixed += 1
        result["spot"][0] += len(batch)
        result["spot"][1] += correct
        result["spot"][2] += fixed
        info(f"Spot check: {correct}/{len(batch)} correct ({fixed} fixed).")
        if not pool or not get_yes_no("Check 5 more? (y/n): "):
            return


# ---------- saving ----------
def save_interview(store, result, when, new, files, speaker_map, source="transcript"):
    """Save the interview, its new participants, answers and quotes in one go."""
    iid = store.next_id("I", store.interviews)
    store.interviews[iid] = {"id": iid, "date": when, "source": source,
                             "files": [n for n, _ in files], "hashes": [h for _, h in files]}
    for pid, p in new.items():
        store.participants[pid] = p
    summary = []
    for pid, person in result["people"].items():
        aid = store.next_id("A", [a["id"] for a in store.answers])
        speakers = [s for s, v in speaker_map.items() if v == pid]
        store.answers.append({"id": aid, "pid": pid, "interview": iid, "speakers": speakers,
                              "text": " ".join(person["sentences"])})
        made = []
        unmatched = 0
        for topic in person["topics"]:
            sev = person["decisions"].get(topic)
            idx = sentences_in(person, topic)
            if not isinstance(sev, int) or not idx:
                continue
            q = new_quote(store, pid, aid, iid, topic, sev,
                          " ".join(person["sentences"][i] for i in idx))
            made.append(q)
        for i, sentence in enumerate(person["sentences"]):
            topic = person["assign"][i]
            if not topic or not isinstance(person["decisions"].get(topic), int):
                new_quote(store, pid, aid, iid, "unmatched", None, sentence)
                unmatched += 1
        summary.append((pid, aid, made, unmatched))
    store.save()
    if source == "typed":
        pid, aid, made, unmatched = summary[0]
        bits = [f"{q['id']} {q['topic']} (severity {q['severity']})" for q in made]
        bits.append(f"{unmatched} \"unmatched\" sentence{'s' if unmatched != 1 else ''}")
        ok(f"Saved {aid}: " + ", ".join(bits))
        return
    ok(f"Saved interview {iid} ({plural(len(files), 'file')}, {when}):")
    for pid, aid, made, unmatched in summary:
        say(f"{pid} - {plural(len(made), 'quote')}, {unmatched} \"unmatched\" sentence{'s' if unmatched != 1 else ''}", indent=5)
    checked, correct, fixed = result.get("spot", (0, 0, 0))
    if checked:
        say(f"Spot check {correct}/{checked} correct ({fixed} fixed)", indent=5)


def new_quote(store, pid, aid, iid, topic, severity, text):
    q = {"id": store.next_quote_id(), "pid": pid, "answer_id": aid, "interview": iid,
         "topic": topic, "severity": severity, "text": text, "added_at": now_stamp()}
    store.quotes.append(q)
    return q


# ======================================================================
# Option 2: a typed answer
# ======================================================================
def typed_answer(store):
    state = {"new": {}}

    def pid_step(s):
        s["new"] = {}
        pid = parts.ask_participant_id(store, "Participant ID, or n for a new participant: ")
        if pid == "n":
            pid = existing_or_new(store, "n", s["new"])
        s["pid"] = pid

    def date_step(s):
        s["date"] = get_date("Interview date (YYYY-MM-DD, press Enter = today): ")

    def answer_step(s):
        while True:
            text = ask("Answer (one paragraph, 10-1,000 characters): ")
            if len(text) < data.MIN_TYPED_CHARS:
                err("Please type at least 10 characters.")
            elif len(text) > data.MAX_TYPED_CHARS:
                err("Typed answers are limited to 1,000 characters. For longer text, "
                    "please use a transcript file (option 1) or text splitting.")
            else:
                norm = " ".join(text.lower().split())
                dup = [a for a in store.answers if a["pid"] == s["pid"]
                       and " ".join(a["text"].lower().split()) == norm]
                if dup:
                    err(f"{s['pid']} already has this exact answer ({dup[0]['id']}).")
                    continue
                s["text"] = text
                return

    run_steps([pid_step, date_step, answer_step], state)
    STATUS["in_review"] = True
    result = review_interview(store, {state["pid"]: state["text"]}, state["new"])
    if result is None:
        return
    save_interview(store, result, state["date"], state["new"], [], {"typed": state["pid"]}, source="typed")
    STATUS["in_review"] = False
    after_save()
