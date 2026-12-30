"""
Regenerates every /ar/*.html page from its English source + lang.js's
translations. Run this after editing any English page's data-i18n
content, nav, or footer, so the Arabic pages stay in sync.

Usage (from the project root, or anywhere):
    python3 scripts/generate_ar_site.py

What it does to each of the 13 pages:
  1. Updates the EN source in place: the language-switch links get real
     hrefs to the AR sibling, and (for indexable pages) reciprocal
     hreflang tags are added if missing.
  2. Bakes the Arabic translations from lang.js into a copy (title,
     nav, body copy, form labels, etc.) without touching anything that
     isn't driven by a data-i18n attribute.
  3. Rewrites that copy's head (lang/dir, <title>, meta description,
     canonical, og:*, JSON-LD url) to the Arabic/AR-URL versions, flips
     asset paths (css/js/images) to be root-absolute so /ar/ pages can
     share the site's existing files, and points the language switch
     back to the EN sibling.
  4. Writes the result to ar/<page>.html.

Safe to re-run any number of times — the EN-source edits are additive
and skipped if already present, and the AR output is fully regenerated
from scratch each run (never hand-edit anything under ar/, it will be
overwritten).
"""
import sys, json, re, os, subprocess

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(SCRIPT_DIR) + os.sep
sys.path.insert(0, SCRIPT_DIR)
from i18n_bake import bake

# Refresh translations.json from the current lang.js before every run.
subprocess.run(["node", os.path.join(SCRIPT_DIR, "extract_translations.js")], check=True)
T = json.load(open(os.path.join(SCRIPT_DIR, "translations.json"), encoding="utf-8"))
AR = T['ar']

# filename -> (en_canonical, ar_canonical, ar_title, ar_description, indexable)
PAGES = {
    "index.html": (
        "https://artluxdesign.com/", "https://artluxdesign.com/ar/",
        "آرت لوكس | فن ديكوري وجداريات ولوحات فنية في بيروت",
        "آرت لوكس استوديو فن ديكوري في بيروت: جداريات مخصصة، تذهيب وأرابيسك، ترميم الأثاث، ولوحات فنية أصلية.",
        True,
    ),
    "about.html": (
        "https://artluxdesign.com/about", "https://artluxdesign.com/ar/about",
        "من نحن · آرت لوكس | فن ديكوري ولوحات مع منال يحيى",
        "تعرّف على قصة آرت لوكس — فن ديكوري راقٍ، جداريات، ولوحات أصلية بريشة منال يحيى، بخبرة تتجاوز ٣٠ عامًا في قطر والكويت والسعودية والإمارات وفرنسا والمملكة المتحدة.",
        True,
    ),
    "projects.html": (
        "https://artluxdesign.com/projects", "https://artluxdesign.com/ar/projects",
        "المشاريع · آرت لوكس | رسم ديكوري، جداريات، وترميم أثاث",
        "أعمال آرت لوكس: تشطيبات أرابيسك وتذهيب مرسومة يدويًا، جداريات مخصصة، وترميم أثاث في لبنان وقطر.",
        True,
    ),
    "gallery.html": (
        "https://artluxdesign.com/gallery", "https://artluxdesign.com/ar/gallery",
        "المعرض · آرت لوكس | لوحات فنية فاخرة",
        "تصفح مجموعة آرت لوكس من اللوحات الأصلية والأعمال الفنية المخصصة بريشة منال يحيى.",
        True,
    ),
    "restoration.html": (
        "https://artluxdesign.com/restoration", "https://artluxdesign.com/ar/restoration",
        "ترميم الأثاث · آرت لوكس | تشطيبات مرسومة قبل وبعد",
        "ترميم أثاث مرسوم يدويًا من آرت لوكس — باتينا مخصصة، تفاصيل بورق الذهب، وتجديد القطع العتيقة. شاهد تحولات حقيقية قبل وبعد.",
        True,
    ),
    "glossary.html": (
        "https://artluxdesign.com/glossary", "https://artluxdesign.com/ar/glossary",
        "قاموس المصطلحات · آرت لوكس | شرح مصطلحات الفن الديكوري",
        "دليل لمصطلحات عمل آرت لوكس — أرابيسك، ورق الذهب، جص فينيسي، باتينا، فريسكو، وغيرها — موضحة بمشاريع حقيقية من لبنان والخليج.",
        True,
    ),
    "commission.html": (
        "https://artluxdesign.com/commission", "https://artluxdesign.com/ar/commission",
        "اطلب عملاً فنيًا مخصصًا · آرت لوكس",
        "اطلب عملاً فنيًا مخصصًا من آرت لوكس. شارك رؤيتك وتعاون مع فنانتنا لإنجاز قطعة فريدة من نوعها.",
        True,
    ),
    "contact.html": (
        "https://artluxdesign.com/contact", "https://artluxdesign.com/ar/contact",
        "تواصل معنا · آرت لوكس | فن ديكوري ولوحات",
        "تواصل مع آرت لوكس للفن الديكوري، الجداريات المخصصة، واللوحات الأصلية.",
        True,
    ),
    "ToS.html": (
        "https://artluxdesign.com/tos", "https://artluxdesign.com/ar/tos",
        "شروط الخدمة · آرت لوكس",
        "شروط خدمة آرت لوكس لاستخدام الموقع وطلبات الأعمال الفنية.",
        True,
    ),
    "privacy.html": (
        "https://artluxdesign.com/privacy", "https://artluxdesign.com/ar/privacy",
        "سياسة الخصوصية · آرت لوكس",
        "سياسة خصوصية آرت لوكس — تعرّف على كيفية جمعنا واستخدامنا وحمايتنا لبياناتك الشخصية عند زيارة موقعنا أو تعبئة نموذج.",
        True,
    ),
    "return.html": (
        "https://artluxdesign.com/return", "https://artluxdesign.com/ar/return",
        "سياسة الإلغاء · آرت لوكس",
        "سياسة إلغاء آرت لوكس للأعمال الفنية والجداريات المطلوبة خصيصًا.",
        True,
    ),
    # Non-indexable utility pages — translated for UX, no SEO metadata/hreflang needed.
    "thanks.html": (None, None, "شكرًا لك · آرت لوكس", None, False),
    "404.html": (None, None, "الصفحة غير موجودة · آرت لوكس", None, False),
}

DESKTOP_LANG_RE = re.compile(
    r'<div class="lang-switch" aria-label="Language selector">.*?</div>', re.DOTALL)
MOBILE_LANG_RE = re.compile(
    r'<div class="lang-switch lang-switch--mobile" aria-label="Language selector">.*?</div>', re.DOTALL)


def en_lang_switch(page):
    desktop = (
        '<div class="lang-switch" aria-label="Language selector">\n'
        f'        <a class="lang-btn active" data-lang="en" aria-current="page" href="{page}">EN</a>\n'
        '        <span class="lang-sep" aria-hidden="true">/</span>\n'
        f'        <a class="lang-btn" data-lang="ar" href="ar/{page}">ع</a>\n'
        '      </div>'
    )
    mobile = (
        '<div class="lang-switch lang-switch--mobile" aria-label="Language selector">\n'
        f'      <a class="lang-btn active" data-lang="en" aria-current="page" href="{page}">EN</a>\n'
        '      <span class="lang-sep" aria-hidden="true">/</span>\n'
        f'      <a class="lang-btn" data-lang="ar" href="ar/{page}">عربي</a>\n'
        '    </div>'
    )
    return desktop, mobile


def ar_lang_switch(page):
    desktop = (
        '<div class="lang-switch" aria-label="Language selector">\n'
        f'        <a class="lang-btn" data-lang="en" href="../{page}">EN</a>\n'
        '        <span class="lang-sep" aria-hidden="true">/</span>\n'
        f'        <a class="lang-btn active" data-lang="ar" aria-current="page" href="{page}">ع</a>\n'
        '      </div>'
    )
    mobile = (
        '<div class="lang-switch lang-switch--mobile" aria-label="Language selector">\n'
        f'      <a class="lang-btn" data-lang="en" href="../{page}">EN</a>\n'
        '      <span class="lang-sep" aria-hidden="true">/</span>\n'
        f'      <a class="lang-btn active" data-lang="ar" aria-current="page" href="{page}">عربي</a>\n'
        '    </div>'
    )
    return desktop, mobile


def absolutize_assets(html):
    html = re.sub(r'(href|src)="([a-zA-Z0-9_-]+\.(?:css|js))"', r'\1="/\2"', html)
    html = re.sub(r'href="(favicon\.svg|apple-touch-icon\.png)"', r'href="/\1"', html)
    html = re.sub(r'(href|src)="(Images/[^"]*)"', r'\1="/\2"', html)
    html = re.sub(r'srcset="(Images/[^"]*)"', r'srcset="/\1"', html)
    return html


def update_en_source(html, page, en_url, ar_url, indexable):
    desktop, mobile = en_lang_switch(page)
    html = DESKTOP_LANG_RE.sub(lambda m: desktop, html, count=1)
    html = MOBILE_LANG_RE.sub(lambda m: mobile, html, count=1)
    if indexable:
        hreflang_block = (
            f'<link rel="alternate" hreflang="en" href="{en_url}" />\n'
            f'  <link rel="alternate" hreflang="ar" href="{ar_url}" />\n'
            f'  <link rel="alternate" hreflang="x-default" href="{en_url}" />\n'
        )
        marker = f'<link rel="canonical" href="{en_url}" />'
        if marker not in html:
            # some pages have canonical without a self-closing slash before >
            marker = f'<link rel="canonical" href="{en_url}">'
        if marker in html and 'hreflang' not in html:
            html = html.replace(marker, marker + '\n  ' + hreflang_block.rstrip('\n'), 1)
    return html


def set_ar_head(html, page, meta):
    en_url, ar_url, ar_title, ar_desc, indexable = meta

    html = html.replace('<html lang="en" dir="ltr">', '<html lang="ar" dir="rtl">', 1)

    # Inject the page-locale flag right after the charset meta tag.
    html = html.replace(
        '<meta charset="UTF-8" />',
        '<meta charset="UTF-8" />\n  <script>window.ArtLuxPageLang = \'ar\';</script>',
        1,
    )

    # <title>
    html = re.sub(r'<title>.*?</title>', f'<title>{ar_title}</title>', html, count=1, flags=re.DOTALL)

    if indexable:
        # meta description
        html = re.sub(
            r'<meta name="description" content="[^"]*"\s*/?>',
            f'<meta name="description" content="{ar_desc}" />',
            html, count=1,
        )
        # canonical -> ar url
        html = re.sub(
            r'<link rel="canonical" href="[^"]*"\s*/?>',
            f'<link rel="canonical" href="{ar_url}" />',
            html, count=1,
        )
        # hreflang alternates were already baked in from the EN source (identical on both variants)
        # og:url / og:title / og:description
        html = re.sub(r'(<meta property="og:url"\s+content=")[^"]*(")', rf'\g<1>{ar_url}\g<2>', html, count=1)
        html = re.sub(r'(<meta property="og:title"\s+content=")[^"]*(")', rf'\g<1>{ar_title}\g<2>', html, count=1)
        html = re.sub(r'(<meta property="og:description"\s+content=")[^"]*(")', rf'\g<1>{ar_desc}\g<2>', html, count=1)
        # JSON-LD "url": "<en_url...>" self-reference -> ar_url (only the page's own exact canonical string)
        html = html.replace(f'"url": "{en_url}"', f'"url": "{ar_url}"')
        if en_url == "https://artluxdesign.com/":
            html = html.replace('"url": "https://artluxdesign.com/"', '"url": "https://artluxdesign.com/ar/"')

    # lang-switch block -> point back to EN sibling
    desktop, mobile = ar_lang_switch(page)
    html = DESKTOP_LANG_RE.sub(lambda m: desktop, html, count=1)
    html = MOBILE_LANG_RE.sub(lambda m: mobile, html, count=1)

    return html


def main():
    ar_dir = os.path.join(ROOT, "ar")
    os.makedirs(ar_dir, exist_ok=True)

    report = []
    for page, meta in PAGES.items():
        en_url, ar_url, ar_title, ar_desc, indexable = meta
        path = os.path.join(ROOT, page)
        raw = open(path, encoding="utf-8").read()

        # 1. Update the EN source in place (lang-switch hrefs + hreflang tags).
        updated_en = update_en_source(raw, page, en_url, ar_url, indexable)
        if updated_en != raw:
            open(path, "w", encoding="utf-8").write(updated_en)

        # 2. Bake Arabic translations into a fresh copy.
        baked, missing = bake(updated_en, AR)
        if missing:
            report.append((page, "MISSING KEYS", missing))

        # 3. Head/meta/canonical/hreflang + lang-switch-back + asset path fixes.
        baked = set_ar_head(baked, page, meta)
        baked = absolutize_assets(baked)

        out_path = os.path.join(ar_dir, page)
        open(out_path, "w", encoding="utf-8").write(baked)
        report.append((page, "OK", f"-> ar/{page} ({len(baked)} bytes)"))

    for r in report:
        print(r)


if __name__ == "__main__":
    main()
