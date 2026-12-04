# The Training Centre - the Arlo-fed parts of the hand-built course pages
# (CDPO, AIGP, CIPP/E and TAISE).
#
# The layout of each page is hand-built, but the text between each pair of
#   <!-- ttc-arlo: NAME -->  ...  <!-- /ttc-arlo -->
# markers is rewritten from that course in Arlo on every sync, so the client can
# change it there. Called by _build_pages.py.
#
# CDPO was connected first (Nov 2026). AIGP, CIPP/E and TAISE were connected on
# 4 Dec 2026, after John found the AIGP page never mentioned the exam although Arlo did.
import os, re, sys

import _course_extras as extras

BASE = os.path.dirname(os.path.abspath(__file__))
BLOCK_RE = re.compile(r"(<!-- ttc-arlo: (\w+) -->)(.*?)(<!-- /ttc-arlo -->)", re.S)

# Arlo course code -> (page folder, fields shown under the FAQ, markers the page must carry).
# CIPP/E keeps its own "covers" and "who" layout, so only 4 of its parts come from Arlo.
FULL = ("included", "about", "who", "review", "faq", "details")
PAGES = {
    "CERT13": ("cdpo", ("Prerequisites", "Assessment", "CPD Hours", "Provided by", "Our Guarantee"), FULL),
    "AIGO": ("aigp", ("Prerequisites", "Assessment", "CPD Hours", "Accreditation", "Our Guarantee"), FULL),
    "TRUS": ("taise", ("Prerequisites", "Assessment", "CPD Hours"), FULL),
    "CERT7": ("cipp-e", ("Prerequisites", "Accreditation", "Our Guarantee"), ("included", "review", "faq", "details")),
}

TICK = ('<li class="flex items-start gap-3"><span class="text-[#13B4EA] mt-0.5"><svg class="w-5 h-5" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="2"><path d="M5 13l4 4L19 7"/></svg></span><span>{}</span></li>')
REVIEW = ('\n      <figure class="bg-white rounded-[8px] p-7">'
          '\n        <blockquote class="text-[#2C2C2C] leading-relaxed">&ldquo;{}&rdquo;</blockquote>'
          '\n        <figcaption class="mt-4 text-sm font-semibold text-[#47545D]">{}</figcaption>'
          '\n      </figure>\n      ')

# The accreditation answer is shown under the question people ask.
TITLES = {"Provided by": "Who accredits the certificate?", "Accreditation": "Who accredits the certificate?",
          "CPD Hours": "How many CPD hours?", "Assessment": "What is the exam like?"}
# Our own closing line on the CDPO page's CIPP/E comparison, kept under the client's answer.
CIPPE = ('<p class="text-[#47545D] leading-relaxed mt-4">Many delegates do both. '
         '<a href="/courses/cipp-e/" class="font-semibold text-[#0085B7]">See the CIPP/E course</a>.</p>')


def build_page(bp, t, folder, fields, markers, notes):
    fm = bp.field_map(t)
    clean = lambda name: bp.sanitise(bp.strip_vat_sentences(fm.get(name, ""), notes), notes)
    details = "".join(extras.item(TITLES.get(name, name), clean(name)) for name in fields
                      if bp.plain_text(clean(name)))
    review = extras.review_quote(bp, fm, notes) if extras.SHOW_REVIEWS else None
    faq = extras.faq_items(bp, fm, notes)
    if folder == "cdpo":
        faq = re.sub(r"(compare to CIPP/E\?(?:(?!</details>).)*?)(</div>\s*</details>)",
                     lambda m: m.group(1) + CIPPE + m.group(2), faq, flags=re.S)
    parts = {
        "included": "".join("\n      " + TICK.format(bp.esc(i)) for i in bp.included_items(fm, notes)[0]),
        "about": "".join(clean(n) for n in ("About This Course", "Description")),
        "who": clean("Who Should Attend?"),
        "review": REVIEW.format(*review) if review else "",
        "faq": faq,
        "details": details,
    }
    page_path = os.path.join(BASE, "courses", folder, "index.html")
    with open(page_path, encoding="utf-8", newline="") as f:
        page = f.read().replace("\r\n", "\n")
    seen = []

    def fill(m):
        seen.append(m.group(2))
        # An empty field in Arlo keeps what is there, rather than blanking the page.
        return m.group(1) + (parts.get(m.group(2)) or m.group(3)) + m.group(4)

    new = BLOCK_RE.sub(fill, page)
    if sorted(seen) != sorted(markers):
        sys.exit(f"ABORT: courses/{folder}/index.html has markers {seen}, expected {list(markers)}.")
    with open(page_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)
    print(f"{folder} page: " + ", ".join(k for k in markers if parts.get(k)) + " filled from Arlo")


def main(bp, templates, notes):
    for code, (folder, fields, markers) in PAGES.items():
        t = next((x for x in templates if x.get("Code") == code), None)
        if t is None:
            continue
        build_page(bp, t, folder, fields, markers, notes)
