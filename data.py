"""Study settings and starter data for VerbatimIQ.

This is the only file you need to change to use VerbatimIQ for your own
product. The segments below (buyers and sellers) are an example from the
fictional e-commerce sample study. Replace them with your own user groups.
"""

APP_NAME = "VERBATIM IQ"
TAGLINE = "from interview notes to product bets"

# Your user groups. Rules: lowercase, at least 2 characters, no spaces.
SEGMENTS = ["buyers", "sellers"]

# Fixed severity scale, so two people tagging the same quote land on
# similar numbers.
SEVERITY = {
    1: "minor annoyance",
    2: "easy workaround",
    3: "slows me down every week",
    4: "costs real time or money",
    5: "blocker / would switch products",
}

# Starter topics that fit most digital products. Each keyword needs at
# least 2 characters. Single words match whole words only; phrases (with a
# space) and Thai keywords match as text.
STARTER_TOPICS = {
    "onboarding": ["sign up", "signup", "register", "first time", "confusing",
                   "verify", "verification", "setup", "set up", "tutorial", "login", "log in"],
    "finding-things": ["search", "can't find", "cannot find", "filter", "menu",
                       "where is", "scroll", "category", "find"],
    "trust-safety": ["trust", "scam", "fake", "safe", "worried", "privacy",
                     "accurate", "fraud", "real", "review", "reviews", "suspicious", "genuine"],
    "pricing-value": ["price", "prices", "fee", "fees", "expensive", "cost",
                      "discount", "promo", "charge", "worth", "shipping fee", "cheap", "coupon"],
    "speed-reliability": ["slow", "slower", "crash", "crashed", "freeze", "froze",
                          "load", "loading", "error", "bug", "late", "lag", "spinning", "timeout"],
    "manual-effort": ["manual", "manually", "every time", "repeat", "copy",
                      "spreadsheet", "paperwork", "by hand", "retype", "export"],
    "support-help": ["support", "help", "reply", "refund", "contact", "complaint",
                     "chat", "agent", "dispute", "ticket"],
}

# Words that suggest a pain point. Used only to sort "unmatched"
# sentences so likely pain points come first.
PAIN_WORDS = ["but", "can't", "cannot", "never", "annoying", "hate", "wish",
              "confusing", "frustrating", "problem", "hard", "difficult", "worst",
              "slow", "gave up", "give up", "stuck", "too", "not"]

TRANSCRIPT_TYPES = (".txt", ".md", ".docx")
MAX_SESSION_BYTES = 1024 * 1024        # 1 MB of text per interview session
MAX_TYPED_CHARS = 1000                 # typed answers (option 2)
MIN_TYPED_CHARS = 10
PAGE_SIZE = 10                         # every list longer than this is paged
NEW_FILES_SHOWN = 5                    # newest pending files shown first
SPOT_CHECK_BATCH = 5                   # spot check size per batch
TOP_N = 10                             # topics shown in the report
