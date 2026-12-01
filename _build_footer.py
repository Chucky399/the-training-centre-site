# The Training Centre - footer company details.
#
# The wording comes from footer-company-details.txt, so the company name, number,
# address or VAT number can be changed by editing that 1 file on GitHub. The next
# "Arlo course sync" run writes it into the footer of every page.
# Called by _build_pages.py, so the workflow needs no extra step.
import html, os, re, sys

BASE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(BASE, "footer-company-details.txt")
SKIP_DIRS = {".git", ".github", "assets", "functions", "__pycache__"}

# The details paragraph is the only thing inside the footer's bottom strip. Matching
# on the strip, not on the wording, means it is still found after the wording changes.
FOOTER_RE = re.compile(
    r'(<div class="border-t border-white/10">\s*'
    r'<div class="max-w-6xl mx-auto px-5 py-5 text-xs leading-relaxed">\s*<p>)'
    r'(.*?)(</p>\s*</div>\s*</div>\s*</footer>)', re.S)


def fail(why):
    """Stop the run where the editor will see it. Carrying on would publish the old
    wording on the generated pages and the new wording on the rest."""
    msg = f"footer-company-details.txt: {why} Nothing has been published. Fix it and run the sync again."
    if os.environ.get("GITHUB_ACTIONS"):
        print(f"::error title=Footer wording needs fixing::{msg}")
    sys.exit("ABORT: " + msg)


def read_details():
    """The footer wording, on 1 line. Lines starting with # are instructions."""
    if not os.path.exists(SOURCE):
        fail("the file is missing.")
    with open(SOURCE, encoding="utf-8-sig") as f:
        text = " ".join(l.strip() for l in f if l.strip() and not l.lstrip().startswith("#"))
    if not text:
        fail("there is no wording in it.")
    if "<" in text or ">" in text or len(text) > 800:
        fail("it must be plain text under 800 characters, with no < or >.")
    return html.escape(text, quote=False).replace("\u00a9", "&copy;")


def main():
    details = read_details()
    found = changed = 0
    for root, dirs, files in os.walk(BASE):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if not name.endswith(".html"):
                continue
            path = os.path.join(root, name)
            with open(path, encoding="utf-8", newline="") as f:
                page = f.read()
            # A function, not a replacement string, so a backslash in the text is safe.
            new, n = FOOTER_RE.subn(lambda m: m.group(1) + details + m.group(3), page)
            found += n
            if new != page:
                with open(path, "w", encoding="utf-8", newline="") as f:
                    f.write(new)
                changed += 1
    print(f"footer details: {found} footers found, {changed} updated")


if __name__ == "__main__":
    main()
