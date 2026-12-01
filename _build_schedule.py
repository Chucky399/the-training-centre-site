# The Training Centre - schedule page clean-up.
#
# The schedule page is hand-built, so each course on it is written in by hand. When a
# course is withdrawn from Arlo its block has to come off here too, or the page keeps
# advertising a course nobody can book. A course that returns to Arlo with dates is
# picked up by the page's own "More courses" section.
# Called by _build_pages.py after the withdrawals are worked out.
import json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(BASE, "schedule", "index.html")
WITHDRAWN = os.path.join(BASE, "courses", "_withdrawn.json")
ARTICLE_RE = re.compile(r'\r?\n[ \t]*<article\b(?:(?!</article>).)*</article>', re.S)


def main():
    try:
        with open(WITHDRAWN, encoding="utf-8") as f:
            gone = set(json.load(f))
    except (ValueError, OSError):
        return
    with open(PAGE, encoding="utf-8", newline="") as f:
        page = f.read()
    removed = []

    def keep(m):
        # The heading link is what says which course a block belongs to. Other links
        # inside a block can point at related courses, so they are not looked at.
        h = re.search(r'<h3[^>]*>\s*<a href="([^"]+)"', m.group(0))
        if h and h.group(1) in gone:
            removed.append(h.group(1))
            return ""
        return m.group(0)

    new = ARTICLE_RE.sub(keep, page)
    if removed:
        with open(PAGE, "w", encoding="utf-8", newline="") as f:
            f.write(new)
    print(f"schedule page: {len(removed)} withdrawn course block(s) removed"
          + (": " + ", ".join(removed) if removed else ""))


if __name__ == "__main__":
    main()
