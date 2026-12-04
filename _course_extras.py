# The Training Centre - the "Questions Delegates Ask Us" and "Reviews" sections of a
# course in Arlo. The wording is always the client's own, taken from Arlo.
import html, re, sys
from html.parser import HTMLParser

FAQ_FIELD = "Questions Delegates Ask Us"
REVIEW_FIELD = "Reviews"
# Reviews stay off the site until the owner has confirmed each is a real customer's
# words, given with permission. John confirmed all of them on 2 Dec 2026 ("the other
# feedback/references are from real customers, so please add those too").
SHOW_REVIEWS = True


class _Blocks(HTMLParser):
    """Flattens the field into (list depth, html) lines: one per <p> or <li>."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.depth, self.lines, self.buf = 0, [], ""

    def _flush(self):
        if re.sub(r"<[^>]+>|\s|\xa0", "", self.buf):
            self.lines.append((self.depth, self.buf.strip(" \n\t\xa0")))
        self.buf = ""

    def handle_starttag(self, tag, attrs):
        if tag in ("ul", "ol"):
            self._flush(); self.depth += 1
        elif tag in ("li", "p", "div", "br"):
            self._flush()
        elif tag == "a":
            self.buf += f'<a href="{html.escape(dict(attrs).get("href") or "")}">'

    def handle_endtag(self, tag):
        if tag in ("ul", "ol"):
            self._flush(); self.depth = max(0, self.depth - 1)
        elif tag in ("li", "p", "div"):
            self._flush()
        elif tag == "a":
            self.buf += "</a>"

    def handle_data(self, data):
        self.buf += html.escape(data, quote=False)


def blocks(raw):
    p = _Blocks(); p.feed(raw or ""); p.close(); p._flush()
    return p.lines


def faq_pairs(raw):
    """[(question, [answers])]. The shallowest lines are questions and anything indented
    under one is its answer, which covers both ways these are typed in Arlo. Returns []
    if a question has no answer, so a half-read FAQ is never published."""
    lines = blocks(raw)
    if not lines:
        return []
    top = min(d for d, _ in lines)
    pairs = []
    for d, text in lines:
        if d == top:
            pairs.append((text, []))
        elif pairs:
            pairs[-1][1].append(text)
    return pairs if all(a for _, a in pairs) else []


def item(title, body):
    return f"""
      <details class="group border border-[#323F48]/10 rounded-[8px] bg-white">
        <summary class="flex items-center justify-between cursor-pointer list-none px-6 py-4 font-semibold text-[#1E2B34]">
          {title}
          <span class="text-[#0085B7] group-open:rotate-45 text-2xl font-light leading-none ml-4">+</span>
        </summary>
        <div class="px-6 pb-5 -mt-1">{body}</div>
      </details>"""


def faq_items(bp, fm, notes):
    raw = fm.get(FAQ_FIELD, "")
    if not blocks(raw):
        return ""
    pairs = faq_pairs(raw)
    if not pairs:
        notes.append("faq-layout-not-recognised: shown as 1 block")
        # Whole lines are dropped, never part of 1: the VAT filter does not see tags.
        body = bp.sanitise("".join(f"<p>{t}</p>" for _, t in blocks(raw) if not bp.VAT_RE.search(t)), notes)
        return item("Questions delegates ask us", body) if body else ""
    out = ""
    for q, answers in pairs:
        # VAT wording stays off imported copy (see strip_vat_sentences). A question that
        # touches it goes with its answer, so no other question is left mispaired.
        if any(bp.VAT_RE.search(re.sub(r"<[^>]+>", "", x)) for x in (q, *answers)):
            notes.append("faq-vat-question-removed: " + q[:60])
            continue
        q = re.sub(r"<[^>]+>", "", q)
        wrap = "".join(f"<p>{a}</p>" for a in answers) if len(answers) < 3 else \
               "<ul>" + "".join(f"<li>{a}</li>" for a in answers) + "</ul>"
        out += item(bp.sanitise(q, notes), bp.sanitise(wrap, notes))
    return out


def faq_section(bp, fm, notes):
    items = faq_items(bp, fm, notes)
    if not items:
        return ""
    return f"""
<section id="faq" class="scroll-mt-28 max-w-3xl mx-auto px-5 py-16">
  <h2 class="font-display font-extrabold text-3xl sm:text-4xl text-[#1E2B34]">Questions delegates ask</h2>
  <div class="space-y-3 mt-9">{items}</div>
</section>
"""


def review_quote(bp, fm, notes):
    """(quote, who) as page-ready HTML, or None. The last line of the field is who said it."""
    lines = [re.sub(r"<[^>]+>", "", t) for _, t in blocks(fm.get(REVIEW_FIELD, ""))]
    if len(lines) < 2:
        return None
    who = lines[-1].strip(" -–—")
    quote = " ".join(lines[:-1]).strip(" \"“”")
    if "jarrett" in (who + quote).lower():
        notes.append("review-held: names the agency")
        return None
    return bp.sanitise(quote, notes), bp.sanitise(who, notes)


def reviews_section(bp, fm, notes):
    """No star rating is added: none is given."""
    if not SHOW_REVIEWS:
        return ""
    r = review_quote(bp, fm, notes)
    if not r:
        return ""
    quote, who = r
    return f"""
<section id="testimonials" class="scroll-mt-28 bg-[#323F48]">
  <div class="max-w-3xl mx-auto px-5 py-16">
    <h2 class="font-display font-extrabold text-3xl sm:text-4xl text-white">What delegates say</h2>
    <figure class="bg-white rounded-[8px] p-7 mt-9">
      <blockquote class="text-[#2C2C2C] leading-relaxed">&ldquo;{quote}&rdquo;</blockquote>
      <figcaption class="mt-4 text-sm font-semibold text-[#47545D]">{who}</figcaption>
    </figure>
  </div>
</section>
"""
