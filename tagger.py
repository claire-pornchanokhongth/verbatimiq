"""Sentence splitting and keyword tagging (no AI, no API calls)."""
import re

ABBREVIATIONS = ("e.g.", "i.e.", "etc.", "mr.", "ms.", "mrs.", "dr.", "vs.", "approx.")
_cache = {}


def split_sentences(text):
    """Split at . ! or ? followed by a space, so 3.5 and $4.99 stay whole.

    A piece that ends with a known abbreviation (e.g., Dr.) is joined back
    to the next piece.
    """
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    sentences = []
    for part in parts:
        part = part.strip()
        if not part:
            continue
        if sentences and sentences[-1].split()[-1].lower() in ABBREVIATIONS:   # whole last word only
            sentences[-1] += " " + part
        else:
            sentences.append(part)
    return sentences


def _is_thai(word):
    return any("฀" <= c <= "๿" for c in word)


def keyword_hits(sentence, keywords):
    """Return the keywords found in the sentence.

    Single words match whole words only ("bug" does not match "debug").
    Phrases and Thai keywords match as text.
    """
    low = sentence.lower()
    hits = []
    for k in keywords:
        if " " in k or _is_thai(k):
            found = k in low
        else:
            pattern = _cache.get(k)
            if pattern is None:
                pattern = re.compile(r"(?<![\w'])" + re.escape(k) + r"(?![\w'])")
                _cache[k] = pattern
            found = bool(pattern.search(low))
        if found:
            hits.append(k)
    return hits


def tag_sentence(sentence, topics, order):
    """Return (topic or None, matched keywords).

    The topic with the most keyword hits wins. A tie goes to the topic that
    comes first in the topic list; the user can move the sentence in review.
    """
    best, best_hits = None, []
    for name in order:
        hits = keyword_hits(sentence, topics[name]["keywords"])
        if len(hits) > len(best_hits):
            best, best_hits = name, hits
    return best, best_hits


def pain_words_in(sentence, pain_words):
    return keyword_hits(sentence, pain_words)
