import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LANGUAGES = ("en", "fr", "de", "it", "es")
PAGES = ("privacy", "support")


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.lang = None
        self.links = []
        self.headings = []
        self.source = path.read_text(encoding="utf-8")
        self.feed(self.source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag in ("h1", "h2"):
            self.headings.append(tag)
        self.links += [attrs[name] for name in ("href", "src") if name in attrs]

    def broken_links(self):
        local = [link for link in self.links if not link.startswith(("https:", "mailto:"))]
        return [link for link in local if not self.resolve(link).is_file()]

    def resolve(self, link):
        target = self.path.parent / link
        return target / "index.html" if link.endswith("/") else target


def page(language, name):
    return Page(ROOT / language / name / "index.html")


class SiteTest(unittest.TestCase):
    def test_every_local_link_points_to_a_file(self):
        pages = [Page(ROOT / "index.html")]
        pages += [page(language, name) for language in LANGUAGES for name in PAGES]
        for item in pages:
            with self.subTest(page=str(item.path.relative_to(ROOT))):
                self.assertEqual(item.broken_links(), [])

    def test_each_page_declares_its_language_and_one_title(self):
        for language in LANGUAGES:
            for name in PAGES:
                with self.subTest(language=language, page=name):
                    item = page(language, name)
                    self.assertEqual(item.lang, language)
                    self.assertEqual(item.headings.count("h1"), 1)

    def test_translations_have_the_same_sections(self):
        for name in PAGES:
            expected = page("en", name).headings
            for language in LANGUAGES:
                with self.subTest(language=language, page=name):
                    self.assertEqual(page(language, name).headings, expected)

    def test_no_placeholder_is_left(self):
        for language in LANGUAGES:
            for name in PAGES:
                with self.subTest(language=language, page=name):
                    self.assertNotIn("{{", page(language, name).source)


if __name__ == "__main__":
    unittest.main()
