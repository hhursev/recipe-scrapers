import unittest
from pathlib import Path

from recipe_scrapers import (
    AbstractScraper,
    NoSchemaFoundInWildMode,
    RecipeSchemaNotFound,
    WebsiteNotImplementedError,
    scrape_html,
)
from recipe_scrapers._warnings import FieldNotProvidedByWebsiteWarning


class TestExceptions(unittest.TestCase):
    def test_website_not_implemented_error(self):
        with self.assertRaises(WebsiteNotImplementedError):
            scrape_html(html="<html></html>", org_url="http://example.com/recipe")

    def test_no_schema_found_in_wild_mode_error(self):
        exception = NoSchemaFoundInWildMode("example.com")

        self.assertEqual(exception.url, "example.com")
        self.assertEqual(exception.message, "No Recipe Schema found at example.com.")

    def test_no_schema_found_for_fill_plugin(self):
        class TestScraper(AbstractScraper):
            @classmethod
            def host(cls):
                return "example.com"

        scraper = TestScraper(html="<html></html>", url="http://example.com/recipe")
        with self.assertRaises(RecipeSchemaNotFound):
            scraper.category()

    def test_unprovided_fields_return_none_with_warning(self):
        test_data = Path(__file__).parent.parent / "test_data"
        for host, filename, method in (
            ("gourmandize.com", "gourmandize.testhtml", "yields"),
            ("kfoods.com", "kfoods.testhtml", "language"),
        ):
            with self.subTest(host=host):
                html = (test_data / host / filename).read_text(encoding="utf-8")
                scraper = scrape_html(html, org_url=f"https://{host}/recipe")
                with self.assertWarns(FieldNotProvidedByWebsiteWarning):
                    self.assertIsNone(getattr(scraper, method)())
