"""
Safely bake data-i18n translations into a copy of the raw HTML text,
without re-serializing the document (preserves SVG attribute casing,
exact whitespace, etc.). Works by tracking exact character offsets
via a custom HTMLParser subclass, then splicing the ORIGINAL text.
"""
from html.parser import HTMLParser

VOID_LIKE = {'input', 'textarea'}  # data-i18n on these sets `placeholder`, not innerHTML

class OffsetTrackingParser(HTMLParser):
    def __init__(self, raw_text):
        super().__init__(convert_charrefs=False)
        self.raw = raw_text
        self.line_starts = [0]
        for i, ch in enumerate(raw_text):
            if ch == '\n':
                self.line_starts.append(i + 1)
        self.stack = []        # list of dict(tag=, key=, content_start=)
        self.tasks = []        # list of (start, end, new_text, kind)
        self.placeholder_tasks = []  # list of (tag_start, tag_end, key)

    def _abs_offset(self):
        line, col = self.getpos()
        return self.line_starts[line - 1] + col

    def handle_starttag(self, tag, attrs):
        start_off = self._abs_offset()
        raw_tag_text = self.get_starttag_text()
        end_off = start_off + len(raw_tag_text)
        attr_dict = dict(attrs)
        key = attr_dict.get('data-i18n')
        if key:
            if tag in VOID_LIKE:
                self.placeholder_tasks.append((start_off, end_off, key, raw_tag_text))
            else:
                self.stack.append({'tag': tag, 'key': key, 'content_start': end_off})
            return
        # Track non-i18n tags too, so stack nesting of SAME tag name stays correct
        if tag not in VOID_LIKE and tag not in ('br','img','input','meta','link','hr','source','col'):
            self.stack.append({'tag': tag, 'key': None, 'content_start': end_off})

    def handle_startendtag(self, tag, attrs):
        # self-closing tag like <br/> or <path d="..."/> — no content, no push
        pass

    def handle_endtag(self, tag):
        end_off = self._abs_offset()
        # pop until matching tag name (handles our own harmless mis-tracking gracefully)
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]['tag'] == tag:
                entry = self.stack.pop(i)
                # also pop/discard anything pushed after it that never closed (malformed/void we didn't know about)
                del self.stack[i:]
                if entry['key']:
                    self.tasks.append((entry['content_start'], end_off, entry['key']))
                break


def bake(raw_text, translations, placeholder_only_tags=VOID_LIKE):
    parser = OffsetTrackingParser(raw_text)
    parser.feed(raw_text)

    replacements = []  # (start, end, new_text)
    missing_keys = []

    for start, end, key in parser.tasks:
        if key not in translations:
            missing_keys.append(key)
            continue
        replacements.append((start, end, translations[key]))

    for start_off, end_off, key, raw_tag_text in parser.placeholder_tasks:
        if key not in translations:
            missing_keys.append(key)
            continue
        new_val = translations[key]
        # Replace placeholder="..." within this tag's raw text only
        import re
        new_tag_text, n = re.subn(
            r'placeholder="[^"]*"', 'placeholder="' + new_val.replace('"', '&quot;') + '"',
            raw_tag_text, count=1
        )
        if n == 0:
            missing_keys.append(f'(no placeholder attr on tag for key {key})')
            continue
        replacements.append((start_off, end_off, new_tag_text))

    replacements.sort(key=lambda r: r[0])
    # sanity: no overlaps
    for i in range(1, len(replacements)):
        if replacements[i][0] < replacements[i-1][1]:
            raise ValueError(f"Overlapping replacement ranges: {replacements[i-1]} vs {replacements[i]}")

    out = raw_text
    for start, end, new_text in sorted(replacements, key=lambda r: -r[0]):
        out = out[:start] + new_text + out[end:]

    return out, missing_keys
