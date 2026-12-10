"""Menu 6. Export CSV / Markdown, plus the report export used by menu 4."""
import csv
import os

from storage import BASE
from utils import say, plural, print_list, ask, ok, err, info, file_stamp, GoBack

EXPORT_DIR = os.path.join(BASE, "exports")
QUOTE_COLUMNS = ["quote_id", "date", "participant_id", "participant_name", "segment", "topic", "severity", "text"]
FORMAT_MENU = "1 CSV (for Google Sheets or Excel)  2 Markdown (for Notion, a PRD, or GitHub)"


def ensure_dir():
    if not os.path.isdir(EXPORT_DIR):
        os.makedirs(EXPORT_DIR)
        info("Created the exports/ folder.")


def write_table(path, columns, rows):
    """Write rows (lists) as CSV or as one Markdown table, by file extension."""
    if path.endswith(".csv"):
        with open(path, "w", newline="", encoding="utf-8-sig") as f:   # -sig so Excel reads Thai text
            writer = csv.writer(f)
            writer.writerow(columns)
            writer.writerows(rows)
    else:
        def cell(v):
            return str("" if v is None else v).replace("|", "\\|").replace("\n", " ")
        with open(path, "w", encoding="utf-8") as f:
            f.write("| " + " | ".join(columns) + " |\n")
            f.write("|" + "---|" * len(columns) + "\n")
            for r in rows:
                f.write("| " + " | ".join(cell(v) for v in r) + " |\n")


def save_table(name, columns, rows, fmt):
    """Returns the relative path, or None if the file can't be written."""
    ext = "csv" if fmt == "1" else "md"
    rel = f"exports/{name}_{file_stamp()}.{ext}"
    try:
        ensure_dir()
        write_table(os.path.join(BASE, rel), columns, rows)
        return rel
    except OSError:
        err("Couldn't write to exports/ (permission denied).\n"
            "Nothing was exported. Your data is still safe in insights.json.")
        return None


def quote_rows(store):
    rows = []
    for q in sorted(store.quotes, key=lambda q: int(q["id"][1:])):
        p = store.participants.get(q["pid"], {"name": "", "segment": ""})
        rows.append([q["id"], store.quote_date(q), q["pid"], p["name"], p["segment"],
                     q["topic"], "" if q["severity"] is None else q["severity"], q["text"]])
    return rows


def export_menu(store):
    while True:
        print("\nEXPORT")
        if not store.quotes:
            info("No quotes yet.")
        print(FORMAT_MENU)
        print("[b] back  [m] main menu")
        choice = ask("Choose: ")              # b goes back to the main menu
        if choice not in ("1", "2"):
            err("Please type 1, 2, b, or m.")
            continue
        if not store.quotes:
            info("No quotes yet.")
            continue
        rel = save_table("quotes", QUOTE_COLUMNS, quote_rows(store), choice)
        if rel:
            tagged = len(store.tagged_quotes())
            unmatched = len(store.unmatched())
            ok(f"Saved {rel}")
            tail = ", as one table" if choice == "2" else ""
            say(f"{plural(tagged, 'quote')} and " + plural(unmatched, '"unmatched" sentence') + tail, indent=5)
            print_list("     Columns: ", QUOTE_COLUMNS)
