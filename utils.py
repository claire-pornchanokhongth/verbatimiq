"""Input helpers shared by every menu.

Every prompt goes through ask(). Typing "m" anywhere raises BackToMenu,
and typing "b" raises GoBack. Because every text field needs at least
2 characters, "b" and "m" can never be valid data.
"""
import re
import shutil
import textwrap
from datetime import date, datetime


class BackToMenu(Exception):
    """Raised when the user types m at any prompt."""


class GoBack(Exception):
    """Raised when the user types b at any prompt."""


# ---------- messages ----------
# A line break never falls inside a sentence. A message that fits the terminal
# window stays on one line; a longer one starts each sentence on a new line,
# indented under the message text. Each "\n" in a message also starts a new line.
SENTENCE_END = re.compile(r'(?<=[^\d][.!?])\s+(?=[A-Z0-9"])|(?<=[.!?]")\s+(?=[A-Z0-9"])')


def width():
    return max(40, shutil.get_terminal_size((100, 24)).columns - 1)


def wrap(text, first="", rest=None):
    rest = " " * len(first) if rest is None else rest
    lines = []
    for part in text.split("\n"):
        indent = first if not lines else rest
        if len(indent + part) <= width():
            lines.append(indent + part)
        else:
            for sentence in SENTENCE_END.split(part):
                indent = first if not lines else rest
                if len(indent + sentence) <= width():
                    lines.append(indent + sentence)
                else:
                    # only for text longer than the window, such as a long quote or a very
                    # narrow window: break between words (never inside a word), keeping the indent
                    lines.append(textwrap.fill(sentence, width(), initial_indent=indent, subsequent_indent=rest,
                                               break_long_words=False, break_on_hyphens=False))
    return "\n".join(lines)


def print_items(prefix, items, end="", sep="  "):
    """Print a list of short items, starting a new line between items (never inside one)."""
    line = prefix
    pad = " " * len(prefix)
    for i, item in enumerate(items):
        piece = item + (end if i == len(items) - 1 else "")
        if line not in (prefix, pad) and len(line + sep + piece) > width():
            print(line)
            line = pad + piece
        else:
            line = line + (sep if line not in (prefix, pad) else "") + piece
    print(line)


def print_list(prefix, words, end=""):
    """Print "a, b, c" after a prefix, breaking lines only between items."""
    items = [w + "," for w in words[:-1]] + ([end_sentence(words[-1]) if end == "." else words[-1] + end] if words else [])
    print_items(prefix, items, sep=" ")


def ok(msg, pad=""):
    print(wrap(msg, pad + "[ok] ", pad + " " * 5))


def err(msg, pad=""):
    print(wrap(msg, pad + "[x] ", pad + " " * 4))


def warn(msg, pad=""):
    print(wrap(msg, pad + "[!] ", pad + " " * 4))


def info(msg, pad=""):
    print(wrap(msg, pad + "[i] ", pad + " " * 4))


def say(msg, indent=4):
    """A plain line (or paragraph), wrapped with the given indent."""
    print(wrap(msg, " " * indent))


def plural(n, word, words=None):
    """plural(1, "quote") -> "1 quote"; plural(2, "quote") -> "2 quotes"."""
    return f"{n} {word if n == 1 else (words or word + 's')}"


def end_sentence(s):
    """American punctuation: the period goes inside a closing quotation mark."""
    return s[:-1] + '."' if s.endswith('"') else s + "."


def line(char="-", width=60):
    print(char * width)


# ---------- reading input ----------
def as_number(text):
    """'12' -> 12. Anything else (letters, '1.5', '²', a 5,000-digit number) -> None."""
    if text.isascii() and text.isdigit() and len(text) <= 6 and str(int(text)) == text:
        return int(text)
    return None


def ask(prompt, allow_back=True, allow_menu=True, hang=None):
    """Read one answer. Only spaces at the start and end are trimmed.

    hang: the indent for the second and later lines of a long prompt (default: the prompt's own indent).
    """
    if len(prompt) > width():          # a long prompt is split between sentences; the answer goes after the last one
        prompt = wrap(prompt.rstrip(), "", lead(prompt) if hang is None else hang) + " "
    while True:
        text = input(prompt).strip()
        if "\ufffd" not in text:
            break
        err("Some characters could not be read. Please set your terminal to UTF-8, or type them again.")
    if allow_menu and text == "m":
        raise BackToMenu
    if allow_back and text == "b":
        raise GoBack
    return text


def lead(prompt):
    """The spaces in front of a prompt, so its error messages line up under it."""
    return prompt[:len(prompt) - len(prompt.lstrip())]


def get_int(prompt, low, high, default=None, hint=""):
    """Ask for a whole number from low to high. Enter returns default if given."""
    while True:
        text = ask(prompt)
        if text == "" and default is not None:
            return default
        value = as_number(text)
        if value is not None and low <= value <= high:
            return value
        err(f"Please type a whole number from {low} to {high}{hint}.", lead(prompt))


def get_text(prompt, min_len=2, max_len=500, allow_blank=False, hint=""):
    """Ask for text with a length check. Enter returns "" if allow_blank."""
    while True:
        text = ask(prompt)
        if text == "" and allow_blank:
            return ""
        if len(text) < min_len:
            err(f"Please type at least {min_len} characters{hint}.", lead(prompt))
        elif len(text) > max_len:
            err(f"Please type at most {max_len:,} characters{hint}.", lead(prompt))
        else:
            return text


def get_yes_no(prompt):
    while True:
        text = ask(prompt)
        if text == "y":
            return True
        if text == "n":
            return False
        err("Please type y or n.", lead(prompt))


# ---------- dates ----------
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def check_date(text):
    """Return (iso_date, None) if valid, or (None, error message)."""
    if not DATE_RE.match(text):
        return None, "Please use the format YYYY-MM-DD (e.g., 2026-11-02)."
    try:
        value = datetime.strptime(text, "%Y-%m-%d").date()
    except ValueError:
        return None, "Please recheck the day and month and enter a valid calendar date."
    if value > date.today():
        return None, "The interview date can't be in the future. Please use today or an earlier date."
    return value.isoformat(), None


def get_date(prompt, keep=None):
    """Ask for a date. Enter = today, or Enter = keep when keep is given."""
    while True:
        text = ask(prompt)
        if text == "":
            return keep if keep else date.today().isoformat()
        value, problem = check_date(text)
        if value:
            return value
        err(problem)


def parse_numbers(text, high):
    """'7, 9' -> [7, 9]. Returns None if anything is not a number from 1 to high."""
    parts = [p.strip() for p in text.split(",")]
    numbers = []
    for p in parts:
        value = as_number(p)
        if value is None or not 1 <= value <= high:
            return None
        if value not in numbers:           # repeated numbers count once
            numbers.append(value)
    return numbers


def numbers_error(high):
    if high == 1:
        err("Please type 1, or b to go back.")
    else:
        example = "7, 9" if high >= 9 else "1, 2"
        err(f"Please type only numbers from 1 to {high}, separated by commas (e.g., {example}).")


# ---------- display ----------
def shorten(text, width):
    return text if len(text) <= width else text[: width - 3] + "..."


def page_bounds(total, page, size):
    pages = max(1, (total + size - 1) // size)
    page = min(max(1, page), pages)
    start = (page - 1) * size
    return page, pages, start, min(start + size, total)


def now_stamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def file_stamp():
    return datetime.now().strftime("%Y-%m-%d_%H%M")


def run_steps(steps, state):
    """Run form steps in order. GoBack in a step returns to the previous step.

    GoBack on the first step is passed to the caller, so it can go back too.
    """
    i = 0
    while i < len(steps):
        try:
            steps[i](state)
            i += 1
        except GoBack:
            if i == 0:
                raise
            i -= 1
