"""Menu 4. Synthesis report: ranking, topic search, shared keywords, export."""
import data
import export
import quotes as quotemod
import tagger
import topics as topicmod
from utils import shorten, say, plural, print_list, ask, ok, err, info, get_yes_no, GoBack, run_steps

COLUMNS_ALL = ["rank", "topic", "reach", "reach_percent", "common_segment", "average_severity", "score", "signal"]
COLUMNS_SEG = ["rank", "topic", "reach", "reach_percent", "average_severity", "score", "signal"]


def signal(people, total):
    """STRONG 50%+, MODERATE 25% to 49.9%, WEAK under 25% or only 1 person."""
    pct = 100 * people / total if total else 0
    if people <= 1:
        return "WEAK"
    if pct >= 50:
        return "STRONG"
    if pct >= 25:
        return "MODERATE"
    return "WEAK"


def topic_stats(store, pids):
    """Calculated every time, never stored. Counts people, not quotes."""
    stats = {}
    for q in store.tagged_quotes():
        if q["pid"] not in pids:
            continue
        s = stats.setdefault(q["topic"], {"people": {}, "quotes": 0, "best": None})
        s["quotes"] += 1
        s["people"][q["pid"]] = max(s["people"].get(q["pid"], 0), q["severity"])   # each person's highest
        if s["best"] is None or q["severity"] > s["best"]["severity"]:
            s["best"] = q
    return stats


def rank_topics(store, pids):
    total = len(pids)
    rows = []
    for topic, s in topic_stats(store, pids).items():
        people = len(s["people"])
        average = sum(s["people"].values()) / people
        segments = {}
        for pid in s["people"]:
            seg = store.participants[pid]["segment"]
            segments[seg] = segments.get(seg, 0) + 1
        top = max(segments.values())
        common = "/".join(sorted(k for k, v in segments.items() if v == top))
        rows.append({"topic": topic, "people": people, "total": total,
                     "pct": 100 * people / total, "common": common, "segments": segments,
                     "average": average, "score": people * average,
                     "signal": signal(people, total), "best": s["best"]})
    rows.sort(key=lambda r: r["topic"])
    rows.sort(key=lambda r: (r["score"], r["average"], r["people"]), reverse=True)
    for i, r in enumerate(rows, 1):
        r["rank"] = i
    return rows


def reach(r):
    return f"{r['people']}/{r['total']} ({r['pct']:.1f}%)"


def print_table(rows, by_segment):
    width = max([17] + [len(r["topic"]) for r in rows]) + 2
    head = f"{'Rank':<6}{'Topic':<{width}}{'Reach':<14}"
    if not by_segment:
        head += f"{'Common segment':<16}"
    print(head + f"{'Average severity':<18}{'Score':<7}Signal")
    for r in rows:
        text = f"{r['rank']:<6}{r['topic']:<{width}}{reach(r):<14}"
        if not by_segment:
            text += f"{r['common']:<16}"
        print(text + f"{r['average']:<18.1f}{r['score']:<7.1f}{r['signal']}")


def shared_keywords(store):
    """Keyword -> topics, for keywords that belong to 2 or more topics."""
    owners = {}
    for name in store.review_order():
        for w in store.topics[name]["keywords"]:
            owners.setdefault(w, []).append(name)
    return {w: t for w, t in owners.items() if len(t) > 1}


def synthesis_report(store):
    state = {}

    def view_step(s):
        while True:
            text = ask("1 overall  2 by segment  (press Enter = 1): ")
            if text in ("", "1", "2"):
                s["view"] = text or "1"
                return
            err("Please type 1 or 2 (or press Enter = 1).")

    def segment_step(s):
        if s["view"] == "1":
            s["segment"] = None
            return
        while True:
            text = ask(f"Segment ({'/'.join(data.SEGMENTS)}): ")
            if text == "":
                err("Please type a segment.")
            elif text not in data.SEGMENTS:
                err(f"\"{shorten(text, 30)}\" segment not found. Please check your spelling.")
            else:
                s["segment"] = text
                return

    while True:
        print("\nSYNTHESIS REPORT")
        run_steps([view_step, segment_step], state)       # b on the first step goes to the main menu
        try:
            report_screen(store, state["segment"])
        except GoBack:
            continue


def report_screen(store, segment):
    while True:
        print()
        pids = [p for p, v in store.participants.items() if segment is None or v["segment"] == segment]
        rows = rank_topics(store, pids)
        if not rows:
            info("No tagged quotes yet. Please add an interview or tag a quote.")
            quotemod.wait_back()
            raise GoBack
        quotes_in_view = len([q for q in store.tagged_quotes() if q["pid"] in pids])
        shown = rows[:data.TOP_N]
        print(f"Top {len(shown)} of {plural(len(rows), 'topic')} ({plural(len(pids), 'participant')}, "
              f"{plural(quotes_in_view, 'quote')})")
        print_table(shown, segment is not None)
        if all(r["people"] == 1 for r in rows):
            info("Topics reflect a single interviewee's perspective. Additional interviews are needed.")
        shared = shared_keywords(store)
        unmatched = len([q for q in store.unmatched() if q["pid"] in pids])
        print()
        info(f"{plural(len(shared), 'keyword')} in shared topics and "
             + plural(unmatched, '"unmatched" sentence') + ".")
        print("1  View shared keywords  2  Reviewing \"unmatched\" quotes")
        print("[r] search topic  [e] export report  [b] back  [m] main menu")
        choice = ask("Choose: ")
        try:
            if choice == "1":
                show_shared(store, shared, pids)
            elif choice == "2":
                quotemod.show_unmatched(store, set(pids))
            elif choice == "r":
                search_topic(store, rows)
            elif choice == "e":
                export_report(rows, segment)
            else:
                err("Please type 1, 2, r, e, b, or m.")
        except GoBack:
            continue


def search_topic(store, rows):
    while True:
        text = ask("Topic: ")
        name = topicmod.resolve_topic(store, text, allow_unmatched=False)
        if not name:
            err(f"Topic \"{shorten(text, 30)}\" not found. Please check your spelling.")
            continue
        match = [r for r in rows if r["topic"] == name]
        if not match:
            info(f"{name} has no tagged quotes in this view yet.")
        else:
            r = match[0]
            print(f"{name} - rank {r['rank']} of {len(rows)}")
            print(f"{'Reach':<14}{'Common segment':<16}{'Average severity':<18}{'Score':<7}Signal")
            print(f"{reach(r):<14}{r['common']:<16}{r['average']:<18.1f}{r['score']:<7.1f}{r['signal']}")
            print("Segments: " + ", ".join(f"{s} {r['segments'].get(s, 0)}" for s in data.SEGMENTS))
            print("Highest severity quote:")
            print("  " + quotemod.quote_line(store, r["best"]))
            say(f"\"{r['best']['text'][:200]}\"", indent=2)
        print("[r] search another topic  [b] back  [m] main menu")
        while True:
            key = ask("Choose: ")
            if key == "r":
                break
            err("Please type r, b, or m.")


def show_shared(store, shared, pids):
    if not shared:
        info("No keywords are shared between topics.")
        return
    items = list(shared.items())
    print(f"{len(items)} SHARED KEYWORDS (1 example is shown for each topic)")
    for n, (word, owners) in enumerate(items, 1):
        print(f"{n} \"{word}\" - {', '.join(owners)}")
        for topic in owners:
            example = next((q for q in store.tagged_quotes() if q["topic"] == topic and q["pid"] in pids
                            and tagger.keyword_hits(q["text"], [word])), None)
            if example:
                p = store.participants.get(example["pid"], {"name": "?"})
                print(f"    {topic:<18} {example['id']}  {example['pid']} ({p['name']})")
                say(f"\"{example['text'][:120]}\"", indent=6)
            else:
                print(f"    {topic:<18} (no quotes with this keyword yet)")
        if n % data.PAGE_SIZE == 0 and n < len(items):
            ask("(press Enter = next page) ")
    if get_yes_no("Change topic? (y/n): "):
        q = quotemod.ask_quote(store)
        quotemod.quote_editor(store, q)


def export_report(rows, segment):
    view = "overall" if segment is None else segment
    print(f"Export this report ({view}, all {plural(len(rows), 'topic')}) as:")
    print(export.FORMAT_MENU)
    print("[b] back  [m] main menu")
    while True:
        fmt = ask("Choose: ")
        if fmt in ("1", "2"):
            break
        err("Please type 1, 2, b, or m.")
    columns = COLUMNS_ALL if segment is None else COLUMNS_SEG
    table = []
    for r in rows:
        values = [r["rank"], r["topic"], f"{r['people']}/{r['total']}", f"{r['pct']:.1f}"]
        if segment is None:
            values.append(r["common"])
        values += [f"{r['average']:.1f}", f"{r['score']:.1f}", r["signal"]]
        table.append(values)
    rel = export.save_table(f"report_{view}", columns, table, fmt)
    if rel:
        ok(f"Saved {rel}")
        say(f"{plural(len(rows), 'topic')}", indent=5)
        print_list("     Columns: ", columns)
