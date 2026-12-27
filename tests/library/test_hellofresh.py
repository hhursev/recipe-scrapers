import json
import unittest
from pathlib import Path

from recipe_scrapers import scrape_html


class TestHelloFresh(unittest.TestCase):
    def scrape_steps(self, steps, blocks):
        recipe = {
            "@context": "https://schema.org",
            "@type": "Recipe",
            "name": "Soup",
            "recipeInstructions": steps,
        }
        html = f'<script type="application/ld+json">{json.dumps(recipe)}</script>'
        scraper = scrape_html(html + blocks, "https://www.hellofresh.com/recipes/soup")
        return scraper.schema.data["recipeInstructions"]

    def test_instruction_images_preserve_text(self):
        directory = Path(__file__).parents[1] / "test_data" / "hellofresh.com"
        for filename in ("hellofresh.testhtml", "hellofresh_adhoc.testhtml"):
            path = directory / filename
            with self.subTest(path=path):
                expected = json.loads(
                    path.with_suffix(".json").read_text(encoding="utf-8")
                )
                html = path.read_text(encoding="utf-8")
                scraper = scrape_html(html, expected["canonical_url"])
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
        instructions = [
            {"@type": "HowToStep", "text": "Chop."},
            {"@type": "HowToStep", "text": "Cook.", "image": "original.jpg"},
            {"@type": "HowToStep", "text": "Serve."},
        ]
        block = '<div data-test-id="instruction-step"><img src="/photo.jpg"></div>'
        self.assertEqual(self.scrape_steps(instructions, block), instructions)

        blocks = '<div data-test-id="instruction-step"></div>' + block * 2
        steps = self.scrape_steps(instructions, blocks)
        self.assertNotIn("image", steps[0])
        self.assertEqual(steps[1]["image"], "original.jpg")
        self.assertEqual(steps[2]["image"], "https://www.hellofresh.com/photo.jpg")

    def test_instructions_without_how_to_steps(self):
        block = '<div data-test-id="instruction-step"><img src="/photo.jpg"></div>'
        for instructions in ([], "Serve.", [{"@type": "HowToSection", "name": "Soup"}]):
            with self.subTest(instructions=instructions):
                self.assertEqual(self.scrape_steps(instructions, block), instructions)

    def test_invalid_image_url_does_not_skip_later_photos(self):
        instructions = [
            {"@type": "HowToStep", "text": "Cook."},
            {"@type": "HowToStep", "text": "Serve."},
        ]
        blocks = (
            '<div data-test-id="instruction-step"><img src="https://[bad"></div>'
            '<div data-test-id="instruction-step"><img src="/soup.jpg"></div>'
        )
        steps = self.scrape_steps(instructions, blocks)
        self.assertEqual(steps[0], instructions[0])
        self.assertEqual(steps[1]["image"], "https://www.hellofresh.com/soup.jpg")
