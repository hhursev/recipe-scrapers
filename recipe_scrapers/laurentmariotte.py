import re

from bs4 import NavigableString

from ._abstract import AbstractScraper
from ._exceptions import ElementNotFoundInHtml
from ._grouping_utils import IngredientGroup
from ._utils import get_minutes, get_yields, normalize_string

# Recipes are plain WordPress posts without any Recipe schema: a few bold
# header lines (times, servings), ingredient paragraphs (one ingredient per
# <br>, optionally preceded by an italic "Pour la pâte :" group heading), then
# a "La recette" paragraph followed by one paragraph per step.
INSTRUCTIONS_MARKER = re.compile(r"^la recette\s*:?$", re.IGNORECASE)
TIME_LINE = re.compile(r"^(préparation|cuisson)\s*:\s*(.+)$", re.IGNORECASE)
YIELDS_LINE = re.compile(r"^(?:ingrédients\s+)?pour\s+\d", re.IGNORECASE)
NOTE_LINE = re.compile(r"^(astuce|conseil|variante)s?\s*:", re.IGNORECASE)


class LaurentMariotte(AbstractScraper):
    @classmethod
    def host(cls):
        return "laurentmariotte.com"

    def author(self):
        author = self.soup.find("meta", {"name": "author", "content": True})
        return author["content"] if author else "Laurent Mariotte"

    def title(self):
        heading = self.soup.select_one("div.post_text_inner h2.entry_title")
        if heading is None:
            raise ElementNotFoundInHtml("h2.entry_title")
        # the heading starts with the publication date, e.g. "07 Sep"
        return normalize_string(
            "".join(heading.find_all(string=True, recursive=False))
        )

    def image(self):
        return self.opengraph.image()

    def prep_time(self):
        return self._time("préparation")

    def cook_time(self):
        return self._time("cuisson")

    def total_time(self):
        times = [self._time("préparation"), self._time("cuisson")]
        times = [time for time in times if time]
        return sum(times) if times else None

    def yields(self):
        for line in self._header_lines():
            if YIELDS_LINE.match(line):
                return get_yields(line)
        return None

    def ingredients(self):
        return [
            ingredient
            for group in self.ingredient_groups()
            for ingredient in group.ingredients
        ]

    def ingredient_groups(self):
        groups = [IngredientGroup(ingredients=[], purpose=None)]
        for line in self._header_lines():
            if TIME_LINE.match(line) or YIELDS_LINE.match(line):
                continue
            if line.endswith(":"):
                purpose = line.rstrip(" :")
                if groups[-1].ingredients or groups[-1].purpose:
                    groups.append(IngredientGroup(ingredients=[], purpose=purpose))
                else:
                    groups[-1].purpose = purpose
            elif ":" not in line:  # skips e.g. "Plat à tarte : 28 cm"
                groups[-1].ingredients.append(line)
        return [group for group in groups if group.ingredients]

    def instructions(self):
        return "\n".join(
            line for line in self._instruction_lines() if not NOTE_LINE.match(line)
        )

    def notes(self):
        return [line for line in self._instruction_lines() if NOTE_LINE.match(line)]

    def _paragraphs(self):
        content = self.soup.select_one("div.post_text_inner")
        if content is None:
            raise ElementNotFoundInHtml("div.post_text_inner")
        before, after, found_marker = [], [], False
        for paragraph in content.find_all("p", recursive=False):
            lines = self._lines(paragraph)
            if len(lines) == 1 and INSTRUCTIONS_MARKER.match(lines[0]):
                found_marker = True
            elif found_marker:
                after.extend(lines)
            else:
                before.extend(lines)
        if not found_marker:
            raise ElementNotFoundInHtml("La recette")
        return before, after

    def _header_lines(self):
        return self._paragraphs()[0]

    def _instruction_lines(self):
        return self._paragraphs()[1]

    def _time(self, label):
        for line in self._header_lines():
            match = TIME_LINE.match(line)
            if match and match.group(1).lower() == label:
                # "25 à 30 min" -> "25-30 min", the upper bound is kept
                return get_minutes(match.group(2).replace(" à ", "-"))
        return None

    @staticmethod
    def _lines(paragraph):
        """Text of a paragraph split on <br>, without splitting inline tags
        (the site sometimes writes "<b>3h</b><b>05</b>")."""
        text = "".join(
            str(node) if isinstance(node, NavigableString) else "\n"
            for node in paragraph.descendants
            if isinstance(node, NavigableString) or node.name == "br"
        )
        lines = (normalize_string(line) for line in text.split("\n"))
        return [line for line in lines if line]
