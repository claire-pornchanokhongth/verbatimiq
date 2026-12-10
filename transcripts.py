"""Finding, reading and splitting transcript files (.txt, .md, .docx).

Only Python's standard library is used: zipfile and xml read .docx files.
"""
import hashlib
import os
import re
import zipfile
import xml.etree.ElementTree as ET

import data
from storage import BASE

FOLDER = os.path.join(BASE, "transcripts")
NO_SPEAKER = "(no speaker)"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# "Claire: text" or "Speaker 2: text" at the start of a line.
LABEL_RE = re.compile(r"^([A-Za-z฀-๿][A-Za-z0-9฀-๿ .'-]{0,30}?)\s*:\s*(.*)$")
# A timestamp before the name, e.g. "[00:01:23] Claire: ..." or "00:01 Claire: ..."
TIME_RE = re.compile(r"^\[?\(?\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?\]?\)?\s*[-–]?\s*")
NOT_NAMES = {"http", "https", "note that", "e.g", "i.e"}


class TranscriptError(Exception):
    """A file that can't be read. The message is shown to the user."""


def ensure_folder():
    if os.path.exists(FOLDER) and not os.path.isdir(FOLDER):
        raise TranscriptError("\"transcripts\" is currently a file.\n"
                              "Please rename the file and create a folder named \"transcripts.\"\n"
                              "Then place the file inside the folder.")
    try:
        os.makedirs(FOLDER, exist_ok=True)
    except OSError:
        raise TranscriptError("The transcripts/ folder can't be created (permission denied).")


def list_pending(imported_names):
    """Return (pending files newest first, skipped file names).

    Only names, sizes and save times are read here; the text is read later.
    """
    ensure_folder()
    pending, skipped = [], []
    for name in os.listdir(FOLDER):
        path = os.path.join(FOLDER, name)
        if name.startswith(".") or not os.path.isfile(path):
            continue
        if not name.lower().endswith(data.TRANSCRIPT_TYPES):
            skipped.append(name)
        elif name not in imported_names:
            stat = os.stat(path)
            pending.append({"name": name, "path": path, "size": stat.st_size, "mtime": stat.st_mtime})
    pending.sort(key=lambda f: f["mtime"], reverse=True)
    return pending, sorted(skipped)


def read_file(path):
    """Return the text of one file, or raise TranscriptError."""
    name = os.path.basename(path)
    if not os.path.exists(path):
        raise TranscriptError(f"{name} is no longer in transcripts/.\nPlease type r to refresh the list.")
    if name.lower().endswith(".docx"):
        return read_docx(path)
    try:
        with open(path, encoding="utf-8-sig") as f:
            text = f.read()
        if not text.strip():
            raise TranscriptError(f"{name} is empty.\nPlease check the file and try again.")
        return text
    except UnicodeDecodeError:
        raise TranscriptError(f"{name} isn't UTF-8 text.\nPlease save it as UTF-8 text and try again.")
    except OSError:
        raise TranscriptError(f"{name} can't be opened.\nPlease save a new copy and try again.")


def read_docx(path):
    """Read the paragraphs of a .docx. Heading paragraphs get a '# ' in front."""
    name = os.path.basename(path)
    try:
        with zipfile.ZipFile(path) as z:
            xml = z.read("word/document.xml")
            has_images = any(n.startswith("word/media/") for n in z.namelist())
        root = ET.fromstring(xml)
    except (zipfile.BadZipFile, KeyError, ET.ParseError, OSError):
        raise TranscriptError(f"{name} can't be opened.\nThe file may be damaged or password-protected.\n"
                              "Please save a new copy and try again.")
    lines = []
    for p in root.iter(W + "p"):
        parts = []
        for node in p.iter():
            if node.tag == W + "t" and node.text:
                parts.append(node.text)
            elif node.tag == W + "tab":
                parts.append(" ")
            elif node.tag in (W + "br", W + "cr"):
                parts.append("\n")
        text = "".join(parts)
        style = p.find(f"{W}pPr/{W}pStyle")
        if style is not None and style.get(W + "val", "").lower().startswith(("heading", "title")):
            text = "# " + text
        lines.append(text)
    text = "\n".join(lines)
    if not text.strip():
        if has_images:
            raise TranscriptError(f"{name} has no text to read.\nScanned images are currently unsupported.\n"
                                  "Please export the transcript as .txt or as .docx with text.")
        raise TranscriptError(f"{name} has no text to read.\nPlease check the file and try again.")
    return text


def text_hash(text):
    """Fingerprint of the text, ignoring spaces and capital letters."""
    norm = " ".join(text.lower().split())
    return hashlib.sha256(norm.encode("utf-8")).hexdigest()


# ---------- splitting the transcript into speaker turns ----------
def clean_line(raw):
    """Remove Markdown formatting from one line. Returns (text, is_heading)."""
    s = raw.strip()
    if s.startswith("#"):
        return s.lstrip("#").strip(), True
    s = re.sub(r"^>\s*", "", s)                      # quotes
    s = re.sub(r"^([-*+]|\d+[.)])\s+", "", s)        # bullets and numbered lists
    s = s.replace("**", "").replace("__", "")        # bold
    if s.startswith("|"):                            # table rows
        s = " ".join(c.strip() for c in s.strip("|").split("|"))
        if set(s) <= set("-: "):
            s = ""
    return s.strip(), False


def match_label(s):
    """Return (name, rest) if the line starts with 'Name:', else None."""
    s = TIME_RE.sub("", s)
    m = LABEL_RE.match(s)
    if not m:
        return None
    name = m.group(1).strip()
    if name.lower() in NOT_NAMES or len(name) < 2 or len(name.split()) > 3:
        return None
    if not (name[0].isupper() or "\u0E00" <= name[0] <= "\u0E7F"):
        return None
    return name, m.group(2).strip()


def name_lines(lines):
    """Short lines that repeat, like a name on its own line before each turn."""
    counts = {}
    for s in lines:
        words = s.split()
        if 0 < len(words) <= 3 and len(s) < 40 and not re.search(r"[.!?,:;]", s) \
                and all(w[0].isupper() or w[0].isdigit() for w in words):
            counts[s] = counts.get(s, 0) + 1
    return {s for s, n in counts.items() if n >= 3}


def parse_turns(text):
    """Split text into [speaker, text, line_count] turns.

    A line that starts with a name begins a new turn. A line without a name
    joins the previous speaker. Text under a heading with no name goes to
    "(no speaker)", so summaries and action items are never credited to a
    participant.
    """
    cleaned = [clean_line(raw) for raw in text.splitlines()]
    names = name_lines([s for s, h in cleaned if not h])
    turns = []
    speaker = None
    for s, is_heading in cleaned:
        if is_heading:
            speaker = NO_SPEAKER
            continue
        if not s:
            continue
        if s in names:
            speaker = s
            continue
        label = match_label(s)
        if label:
            speaker, s = label
            turns.append([speaker, s, 1])
            continue
        who = speaker or NO_SPEAKER
        if turns and turns[-1][0] == who:
            turns[-1][1] = (turns[-1][1] + " " + s).strip()
            turns[-1][2] += 1
        else:
            turns.append([who, s, 1])
    return [t for t in turns if t[1]]


def find_speakers(turns):
    """Speaker -> number of lines, in order of first appearance."""
    counts = {}
    for speaker, _, n in turns:
        counts[speaker] = counts.get(speaker, 0) + n
    return counts


def has_names(speakers):
    return len([s for s in speakers if s != NO_SPEAKER]) >= 2


def participant_text(turns, speaker_map, pid):
    """Join every turn of the speakers marked as this participant."""
    return " ".join(t for s, t, _ in turns if speaker_map.get(s) == pid)
