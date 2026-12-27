import json
import unittest
from pathlib import Path

from recipe_scrapers import scrape_html


class TestHelloFresh(unittest.TestCase):
    def test_instruction_images_preserve_text(self):
        directory = Path(__file__).parents[1] / "test_data" / "hellofresh.com"
        for filename in ("hellofresh.testhtml", "hellofresh_adhoc.testhtml"):
            path = directory / filename
            with self.subTest(path=path):
                expected = json.loads(path.with_suffix(".json").read_text())
                scraper = scrape_html(path.read_text(), expected["canonical_url"])
                steps = scraper.schema.data["recipeInstructions"]
                blocks = scraper.soup.select('[data-test-id="instruction-step"]')
                self.assertEqual(
                    scraper.instructions_list(), expected["instructions_list"]
                )
                self.assertEqual(
                    [step["image"] for step in steps],
                    [block.img["src"] for block in blocks],
                )

    def test_missing_and_existing_images(self):
        recipe = {
            "@context": "https://schema.org",
            "@type": "Recipe",
            "name": "Soup",
            "recipeInstructions": [
                {"@type": "HowToStep", "text": "Chop."},
                {"@type": "HowToStep", "text": "Cook.", "image": "original.jpg"},
                {"@type": "HowToStep", "text": "Serve."},
            ],
        }
        html = f'<script type="application/ld+json">{json.dumps(recipe)}</script>'
        block = '<div data-test-id="instruction-step"><img src="/photo.jpg"></div>'
        url = "https://www.hellofresh.com/recipes/soup"
        scraper = scrape_html(html + block, url)
        self.assertEqual(
            scraper.schema.data["recipeInstructions"], recipe["recipeInstructions"]
        )

        html += '<div data-test-id="instruction-step"></div>' + block * 2
        steps = scrape_html(html, url).schema.data["recipeInstructions"]
        self.assertNotIn("image", steps[0])
        self.assertEqual(steps[1]["image"], "original.jpg")
        self.assertEqual(steps[2]["image"], "https://www.hellofresh.com/photo.jpg")
