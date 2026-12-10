"""Saving and loading. Every change is saved at once, in a crash-safe way.

save() writes insights.tmp first, then os.replace() swaps it in for
insights.json in one step, so insights.json is always the old save or the
new one, never half of each.
"""
import json
import os
from datetime import datetime
import re
import shutil
import traceback

import data
from utils import info, warn, err, say, now_stamp, file_stamp

BASE = os.path.dirname(os.path.abspath(__file__))
SAVE_PATH = os.path.join(BASE, "insights.json")
TMP_PATH = os.path.join(BASE, "insights.tmp")
BROKEN_PATH = os.path.join(BASE, "insights.broken.json")
SAMPLE_PATH = os.path.join(BASE, "samples", "sample_marketplace.json")
BACKUP_DIR = os.path.join(BASE, "backups")
LAST_WORKING = os.path.join(BACKUP_DIR, "insights_last_working.json")
ERROR_LOG = os.path.join(BASE, "errors.log")


def starter_topics():
    """The starter topics from data.py, in their usual order."""
    return {name: {"keywords": list(words), "created": "", "order": i}
            for i, (name, words) in enumerate(data.STARTER_TOPICS.items())}


ID_RE = {"P": re.compile(r"^P\d+$"), "I": re.compile(r"^I\d+$"),
         "A": re.compile(r"^A\d+$"), "Q": re.compile(r"^Q\d+$")}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _text(v, min_len=1):
    return isinstance(v, str) and len(v.strip()) >= min_len


def clean_data(d):
    """Check a loaded save file record by record.

    Returns (clean data, number of records skipped or repaired). Raises
    ValueError if the file does not have the expected shape at all.
    """
    if not isinstance(d, dict):
        raise ValueError("not a dict")
    for key, kind in (("participants", dict), ("interviews", dict), ("answers", list),
                      ("quotes", list), ("topics", dict)):
        if not isinstance(d.get(key), kind):
            raise ValueError("missing " + key)
    fixed = 0
    people = {}
    for pid, p in d["participants"].items():
        if isinstance(p, dict) and ID_RE["P"].match(str(pid)) and p.get("id") == pid \
                and _text(p.get("name"), 2) and _text(p.get("segment"), 2):
            people[pid] = {"id": pid, "name": p["name"], "segment": p["segment"]}
        else:
            fixed += 1
    interviews = {}
    for iid, i in d["interviews"].items():
        if isinstance(i, dict) and ID_RE["I"].match(str(iid)) and isinstance(i.get("date"), str) \
                and DATE_RE.match(i["date"]):
            files = i.get("files") if isinstance(i.get("files"), list) else []
            hashes = i.get("hashes") if isinstance(i.get("hashes"), list) else []
            interviews[iid] = {"id": iid, "date": i["date"], "source": str(i.get("source", "")),
                               "files": [str(f) for f in files], "hashes": [str(h) for h in hashes]}
        else:
            fixed += 1
    answers = []
    for a in d["answers"]:
        if isinstance(a, dict) and ID_RE["A"].match(str(a.get("id", ""))) and isinstance(a.get("pid"), str) \
                and isinstance(a.get("interview"), str) and isinstance(a.get("text"), str):
            a.setdefault("speakers", [])
            answers.append(a)
        else:
            fixed += 1
    quotes = []
    for q in d["quotes"]:
        if not (isinstance(q, dict) and ID_RE["Q"].match(str(q.get("id", ""))) and isinstance(q.get("pid"), str)
                and isinstance(q.get("topic"), str) and _text(q.get("text"))):
            fixed += 1
            continue
        sev = q.get("severity")
        valid_sev = isinstance(sev, int) and not isinstance(sev, bool) and 1 <= sev <= 5
        if q["topic"] == "unmatched":
            if sev is not None:
                fixed += 1
            sev = None
        elif not valid_sev:                 # a tagged quote must have a severity
            q["topic"], sev = "unmatched", None
            fixed += 1
        quotes.append({"id": q["id"], "pid": q["pid"], "answer_id": str(q.get("answer_id", "")),
                       "interview": str(q.get("interview", "")), "topic": q["topic"], "severity": sev,
                       "text": q["text"], "added_at": str(q.get("added_at", ""))})
    topics = {}
    for name, t in d["topics"].items():
        words = t.get("keywords") if isinstance(t, dict) else None
        if not (isinstance(name, str) and len(name) >= 3 and isinstance(words, list)):
            fixed += 1
            continue
        good = [w.lower() for w in words if isinstance(w, str) and len(w.strip()) >= 2]
        fixed += len(words) - len(good)
        if not isinstance(t.get("created"), str) or not isinstance(t.get("order"), int):
            fixed += 1
        topics[name] = {"keywords": good, "created": str(t.get("created") or ""),
                        "order": t.get("order") if isinstance(t.get("order"), int) else 99}
    # a quote whose topic no longer exists keeps its text but goes back to "unmatched"
    for q in quotes:
        if q["topic"] != "unmatched" and q["topic"] not in topics:
            q["topic"], q["severity"] = "unmatched", None
            fixed += 1
    return {"participants": people, "interviews": interviews, "answers": answers,
            "quotes": quotes, "topics": topics}, fixed


class Store:
    """All saved data. Lists and dicts only, so it maps straight to JSON."""

    def __init__(self):
        self.participants = {}   # dict: "P01" -> {"id", "name", "segment"}
        self.interviews = {}     # dict: "I01" -> {"id", "date", "files", "text_hash"}
        self.answers = []        # list of dicts: one per participant per interview
        self.quotes = []         # list of dicts: one per topic, or one per "unmatched" sentence
        self.topics = starter_topics()

    # ---------- save and load ----------
    def to_dict(self):
        return {"participants": self.participants, "interviews": self.interviews,
                "answers": self.answers, "quotes": self.quotes, "topics": self.topics}

    def load_dict(self, d):
        self.participants = d["participants"]
        self.interviews = d["interviews"]
        self.answers = d["answers"]
        self.quotes = d["quotes"]
        self.topics = d["topics"]

    def save(self):
        """Write every change at once. Returns True if it worked."""
        try:
            with open(TMP_PATH, "w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, ensure_ascii=False, indent=1)
            os.replace(TMP_PATH, SAVE_PATH)
        except OSError:
            err("Couldn't save to insights.json (disk full or permission denied).\n"
                "Your change is kept while the program runs.\n"
                "It will be saved with the next change once the issue is solved.")
            return False
        try:                                  # a copy of the last save that worked, used if insights.json breaks later
            os.makedirs(BACKUP_DIR, exist_ok=True)
            shutil.copyfile(SAVE_PATH, LAST_WORKING)
        except OSError:
            pass
        return True

    def load(self):
        """Load insights.json, or the sample study on the first run."""
        if os.path.exists(TMP_PATH):
            try:
                os.remove(TMP_PATH)
                info("Found an unfinished save from last time (insights.tmp) and removed it.\n"
                     "Your last complete save is loaded.")
            except OSError:
                pass
        if os.path.exists(SAVE_PATH):
            try:
                with open(SAVE_PATH, encoding="utf-8") as f:
                    data_, fixed = clean_data(json.load(f))
            except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError):
                self.recover_unreadable()
                return
            self.load_dict(data_)
            if fixed:
                kept = broken_path()
                try:
                    shutil.copyfile(SAVE_PATH, kept)
                except OSError:
                    pass
                which = "The record was" if fixed == 1 else "These records were"
                warn(f"insights.json had {fixed} record{'s' if fixed != 1 else ''} that could not be read as saved.\n"
                     f"{which} skipped or moved to \"unmatched.\"\n"
                     f"The original file was copied to {os.path.basename(kept)}. Nothing is lost.")
                self.save()
            return
        if self.load_last_working():                  # insights.json was deleted or moved away
            info(f"insights.json was missing. Your last working save ({self.last_time}) was loaded.")
            self.save()
            return
        self.load_sample()
        info(f"No saved data yet. Loaded the sample study ({len(self.participants)} participants, "
             f"{len(self.tagged_quotes())} quotes).\n"
             "Your changes will be saved to insights.json.\n"
             "To start clean with your own data, use 7. Reset all data.")

    def load_last_working(self):
        """Load backups/insights_last_working.json. Returns True if it worked."""
        try:
            with open(LAST_WORKING, encoding="utf-8") as f:
                self.load_dict(clean_data(json.load(f))[0])
            self.last_time = datetime.fromtimestamp(os.path.getmtime(LAST_WORKING)).strftime("%Y-%m-%d %H:%M")
            return True
        except (ValueError, KeyError, TypeError, AttributeError, OSError, RecursionError):
            return False

    def recover_unreadable(self):
        """insights.json can't be read at all: keep it under a new name, then continue
        from the last save that worked, or start with no data. Never load the sample study here."""
        kept = broken_path()
        try:
            os.replace(SAVE_PATH, kept)
        except OSError:
            kept = SAVE_PATH
        name = os.path.basename(kept)
        first = f"insights.json could not be read (it may have been edited by hand).\nIt was renamed to {name}."
        if self.load_last_working():
            warn(first + f"\nNothing is lost. Your last working save ({self.last_time}) was loaded instead.")
        else:
            self.__init__()
            warn(first + "\nNothing is lost, and VerbatimIQ started with no data.\n"
                         f"To recover your data, fix {name} by hand.\nThen rename it to insights.json.")
        self.save()

    def load_sample(self):
        try:
            with open(SAMPLE_PATH, encoding="utf-8") as f:
                self.load_dict(clean_data(json.load(f))[0])
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            self.__init__()
        self.save()

    def backup(self):
        """Copy insights.json into backups/. Returns the path, or None on failure."""
        try:
            os.makedirs(BACKUP_DIR, exist_ok=True)
            path = os.path.join(BACKUP_DIR, f"insights_backup_{file_stamp()}.json")
            if os.path.exists(SAVE_PATH):
                shutil.copyfile(SAVE_PATH, path)
            else:
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(self.to_dict(), f, ensure_ascii=False, indent=1)
            return path
        except OSError:
            return None

    def reset(self):
        """Delete everything; the starter topics come back."""
        self.__init__()
        self.save()

    # ---------- lookups ----------
    def tagged_quotes(self):
        return [q for q in self.quotes if q["topic"] != "unmatched"]

    def unmatched(self):
        return [q for q in self.quotes if q["topic"] == "unmatched"]

    def find_quote(self, qid):
        for q in self.quotes:
            if q["id"] == qid:
                return q
        return None

    def quote_date(self, q):
        interview = self.interviews.get(q["interview"])
        return interview["date"] if interview else "????-??-??"

    def next_id(self, prefix, existing):
        numbers = [int(k[1:]) for k in existing if k[1:].isdigit()]
        return f"{prefix}{max(numbers, default=0) + 1:02d}"

    def next_quote_id(self):
        numbers = [int(q["id"][1:]) for q in self.quotes]
        return f"Q{max(numbers, default=0) + 1:02d}"

    def topic_names(self):
        """Topics in display order: newest created first, then starter topics."""
        custom = sorted((n for n, t in self.topics.items() if t["created"]),
                        key=lambda n: self.topics[n]["created"], reverse=True)
        starters = sorted((n for n, t in self.topics.items() if not t["created"]),
                          key=lambda n: self.topics[n]["order"])
        return custom + starters

    def review_order(self):
        """Topics in the order used by numbered topic lists: starters, then custom (oldest first)."""
        starters = sorted((n for n, t in self.topics.items() if not t["created"]),
                          key=lambda n: self.topics[n]["order"])
        custom = sorted((n for n, t in self.topics.items() if t["created"]),
                        key=lambda n: self.topics[n]["created"])
        return starters + custom


def broken_path():
    """insights.broken.json, then insights.broken.2.json, .3, ... so an older copy is never overwritten."""
    if not os.path.exists(BROKEN_PATH):
        return BROKEN_PATH
    n = 2
    while os.path.exists(os.path.join(BASE, f"insights.broken.{n}.json")):
        n += 1
    return os.path.join(BASE, f"insights.broken.{n}.json")


def log_error():
    """Write the full technical details to errors.log (kept out of git)."""
    try:
        with open(ERROR_LOG, "a", encoding="utf-8") as f:
            f.write(f"--- {now_stamp()}\n{traceback.format_exc()}\n")
    except OSError:
        pass
