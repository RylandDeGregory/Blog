import os
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.classes = []
        self.links = []
        self.post_links = []
        self.in_post = False
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        self.classes.extend(classes)
        if tag == "article" and "magazine-post" in classes:
            self.in_post = True
        if "href" in attrs:
            self.links.append(attrs["href"])
            if self.in_post and attrs["href"].startswith("/posts/"):
                self.post_links.append(attrs["href"])

    def handle_endtag(self, tag):
        if tag == "article":
            self.in_post = False


class MagazinePagesTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.output = Path(cls.temp.name) / "public"
        config = Path(cls.temp.name) / "pagination.toml"
        config.write_text(
            "[params.home.posts]\npaginate = 2\n"
            "[params.section]\npaginate = 2\n"
            "[params.list]\npaginate = 2\n",
            encoding="utf-8",
        )
        subprocess.run(
            [
                os.environ.get("HUGO", "hugo"),
                "--config", f"config.toml,{config}",
                "--destination", str(cls.output),
            ],
            cwd=ROOT,
            check=True,
            stdout=subprocess.DEVNULL,
        )

    def page(self, name):
        return Page(self.output / name / "index.html")

    def test_pagination_preserves_unique_posts_and_only_first_page_is_featured(self):
        for first, second in (
            ("", "page/2"),
            ("posts", "posts/page/2"),
            ("categories/azure", "categories/azure/page/2"),
        ):
            with self.subTest(first=first):
                page1, page2 = self.page(first), self.page(second)
                self.assertEqual(page1.classes.count("magazine-post"), 2)
                self.assertEqual(page2.classes.count("magazine-post"), 2)
                self.assertTrue(set(page1.post_links).isdisjoint(page2.post_links))
        self.assertEqual(self.page("").classes.count("magazine-featured"), 1)
        self.assertNotIn("magazine-featured", self.page("page/2").classes)

    def test_navigation_and_article_features_remain_available(self):
        self.assertIn("/categories/azure/", self.page("posts").links)
        categories = self.page("categories")
        self.assertIn("magazine-categories", categories.classes)
        self.assertIn("/categories/powershell/", categories.links)
        self.assertIn("magazine-archive", self.page("categories/azure").classes)
        self.assertIn("https://github.com/RylandDeGregory", self.page("about").links)
        article = self.page("posts/azure-ai-gateway")
        self.assertIn("magazine-article", article.classes)
        self.assertIn("/categories/azure/", article.links)
        self.assertIn("toc-content", article.classes)


if __name__ == "__main__":
    unittest.main()
