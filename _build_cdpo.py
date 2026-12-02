# The Training Centre - the Arlo-fed parts of the hand-built CDPO page.
#
# The layout is hand-built, but the text between each pair of
#   <!-- ttc-arlo: NAME -->  ...  <!-- /ttc-arlo -->
# markers is rewritten from the CDPO course in Arlo on every sync, so the client can
# change it there. Called by _build_pages.py.
import os, re, sys

import _course_extras as extras

BASE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(BASE, "courses", "cdpo", "index.html")
CODE = "CERT13"
BLOCK_RE = re.compile(r"(<!-- ttc-arlo: (\w+) -->)(.*?)(<!-- /ttc-arlo -->)", re.S)
TICK = ('<li class="flex items-start gap-3"><span class="text-[#13B4EA] mt-0.5"><svg class="w-5 h-5" viewBox="0 0 24 24" '
        'fill="none" stroke="currentColor" stroke-width="2"><path d="M5 13l4 4L19 7"/></svg></span><span>{}</span></li>')

# The accreditation answer is shown under the question people ask.
TITLES = {"Provided by": "Who accredits the certificate?", "CPD Hours": "How many CPD hours?"}
# Our own closing line on the CIPP/E comparison, kept under the client's answer.
CIPPE = ('<p class="text-[#47545D] leading-relaxed mt-4">Many delegates do both. '
         '<a href="/courses/cipp-e/" class="font-semibold text-[#0085B7]">See the CIPP/E course</a>.</p>')


def main(bp, templates, notes):
    t = next((x for x in templates if x.get("Code") == CODE), None)
    if t is None:
        return
    fm = bp.field_map(t)
    clean = lambda name: bp.sanitise(bp.strip_vat_sentences(fm.get(name, ""), notes), notes)
    # "CPD Hours" back in 2 Dec 2026: John confirmed 24 in both places in Arlo.
    details = "".join(extras.item(TITLES.get(name, name), clean(name)) for name in
                      ("Prerequisites", "Assessment", "CPD Hours", "Provided by", "Our Guarantee")
                      if bp.plain_text(clean(name)))
    parts = {
        "included": "".join("\n      " + TICK.format(bp.esc(i)) for i in bp.included_items(fm, notes)[0]),
        "about": "".join(clean(n) for n in ("About This Course", "Description")),
        "who": clean("Who Should Attend?"),
        "faq": re.sub(r"(compare to CIPP/E\?(?:(?!</details>).)*?)(</div>\s*</details>)",
                      lambda m: m.group(1) + CIPPE + m.group(2), extras.faq_items(bp, fm, notes), flags=re.S),
        "details": details,
    }
    with open(PAGE, encoding="utf-8", newline="") as f:
        page = f.read().replace("\r\n", "\n")
    seen = []

    def fill(m):
        seen.append(m.group(2))
        # An empty field in Arlo keeps what is there, rather than blanking the page.
        return m.group(1) + (parts.get(m.group(2)) or m.group(3)) + m.group(4)

    new = BLOCK_RE.sub(fill, page)
    if sorted(seen) != sorted(parts):
        sys.exit(f"ABORT: courses/cdpo/index.html has markers {seen}, expected {list(parts)}.")
    with open(PAGE, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)
    print("cdpo page: " + ", ".join(k for k, v in parts.items() if v) + " filled from Arlo")
