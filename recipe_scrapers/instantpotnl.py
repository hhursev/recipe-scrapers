import re

from ._abstract import AbstractScraper
from ._exceptions import ElementNotFoundInHtml
from ._grouping_utils import IngredientGroup
from ._utils import get_minutes, get_yields, normalize_string

# The site publishes recipes in English and Dutch, as WYSIWYG blog posts
# without schema.org Recipe markup, so headings and labels are matched in
# both languages.
INGREDIENT_HEADINGS = {"ingredients", "ingrediënten", "ingredienten"}
INSTRUCTION_HEADINGS = {
    "preparation method",
    "preparation",
    "instructions",
    "bereidingswijze",
    "bereiding",
    "instructies",
}

# Trailing promotional paragraphs that follow the actual instructions.
PROMO_PREFIXES = (
    "discover more",
    "looking for",
    "looking to",
    "to the main page",
    "next article",
    "ontdek meer",
    "bekijk ook",
    "naar de hoofdpagina",
    "volgend artikel",
)

LABEL_PATTERNS = {
    "yields": r"(?:servings?|portions?|porties|personen)\s*:\s*([^\n]+)",
    "prep_time": r"(?:prep(?:aration)? time|voorbereidingstijd|bereidingstijd)\s*:\s*([^\n]+)",
    "cook_time": r"(?:cook(?:ing)? time|kooktijd)\s*:\s*([^\n]+)",
    "total_time": r"(?:total time|totale tijd|totaaltijd)\s*:\s*([^\n]+)",
    "equipment": r"(?:appliance|apparaat)\s*:\s*([^\n]+)",
}


class InstantPotNL(AbstractScraper):
    @classmethod
    def host(cls):
        return "instantpot.nl"

    def _content(self):
        content = self.soup.select_one(".ty-wysiwyg-content")
        if content is None:
            raise ElementNotFoundInHtml("Recipe content not found.")
        return content

    def _sections(self):
        """Split the WYSIWYG content into (labelled-info text, ingredient
        elements, instruction elements) based on the section headings.

        Headings are usually <h2> elements, but older Dutch posts use a
        bold paragraph instead, so both shapes are recognised.
        """
        info_lines = []
        ingredients = []
        instructions = []
        section = "info"
        for element in self._content().find_all(recursive=False):
            text = normalize_string(element.get_text(" ", strip=True))
            heading = text.rstrip(":").lower()
            if heading in INGREDIENT_HEADINGS:
                section = "ingredients"
                continue
            if heading in INSTRUCTION_HEADINGS:
                section = "instructions"
                continue
            if section == "info":
                # The servings/times block separates its labels with <br>,
                # so keep those line breaks for label parsing.
                for line in element.get_text("\n").splitlines():
                    line = normalize_string(line)
                    if line:
                        info_lines.append(line)
            elif section == "ingredients":
                ingredients.append(element)
            else:
                instructions.append(element)
        return "\n".join(info_lines), ingredients, instructions

    def _labelled_value(self, key):
        info, _, _ = self._sections()
        match = re.search(LABEL_PATTERNS[key], info, flags=re.IGNORECASE)
        if not match:
            raise ElementNotFoundInHtml(f"{key} not found.")
        return match.group(1).strip()

    def _minutes(self, key):
        value = self._labelled_value(key)
        # get_minutes does not know the Dutch word for hours.
        value = re.sub(r"\buur\b", "hours", value, flags=re.IGNORECASE)
        minutes = get_minutes(value)
        if minutes is None:
            raise ElementNotFoundInHtml(f"{key} not found.")
        return minutes

    def author(self):
        author = self.soup.select_one('a[title="Author"] span')
        if author is None:
            raise ElementNotFoundInHtml("Author not found.")
        return normalize_string(author.get_text(" ", strip=True))

    def site_name(self):
        return "Instant Pot"

    def title(self):
        title = self.soup.find("h1")
        if title is None:
            raise ElementNotFoundInHtml("Title not found.")
        return normalize_string(title.get_text(" ", strip=True))

    def category(self):
        category = self.soup.select_one('a[title="Article category"]')
        if category is None:
            raise ElementNotFoundInHtml("Category not found.")
        return normalize_string(category.get_text(" ", strip=True))

    def description(self):
        return self.opengraph.description()

    def image(self):
        return self.opengraph.image()

    def yields(self):
        return get_yields(self._labelled_value("yields"))

    def prep_time(self):
        return self._minutes("prep_time")

    def cook_time(self):
        return self._minutes("cook_time")

    def total_time(self):
        return self._minutes("total_time")

    def equipment(self):
        return [self._labelled_value("equipment")]

    def ingredient_groups(self):
        _, elements, _ = self._sections()
        groups = []
        purpose = None
        current = []

        def flush():
            if current:
                groups.append(
                    IngredientGroup(ingredients=list(current), purpose=purpose)
                )
                current.clear()

        for element in elements:
            if element.name in ("ul", "ol"):
                for item in element.find_all("li", recursive=False):
                    text = normalize_string(item.get_text(" ", strip=True))
                    if text:
                        current.append(text)
                flush()
                purpose = None
                continue
            text = normalize_string(element.get_text(" ", strip=True))
            if not text:
                continue
            if text.startswith(("-", "•")):
                # Older Dutch posts list ingredients as dash-prefixed
                # paragraphs instead of a <ul>.
                current.append(text.lstrip("-• ").strip())
            else:
                # A plain paragraph between ingredient lists is the
                # heading of the next group.
                flush()
                purpose = text.rstrip(":")
        flush()
        if not groups:
            raise ElementNotFoundInHtml("Ingredients not found.")
        return groups

    def ingredients(self):
        return [
            ingredient
            for group in self.ingredient_groups()
            for ingredient in group.ingredients
        ]

    def instructions(self):
        _, _, elements = self._sections()
        instructions = []
        heading = None
        for element in elements:
            if element.name in ("ul", "ol"):
                for item in element.find_all("li", recursive=False):
                    text = normalize_string(item.get_text(" ", strip=True))
                    if text:
                        instructions.append(text)
                continue
            text = normalize_string(element.get_text(" ", strip=True))
            if not text:
                continue
            if text.lower().startswith(PROMO_PREFIXES):
                break
            strong = element.find("strong")
            strong_text = (
                normalize_string(strong.get_text(" ", strip=True)) if strong else ""
            )
            if strong_text and text == strong_text:
                # A bold-only paragraph is the heading of the next step.
                heading = strong_text.rstrip(":")
                continue
            if strong_text and text.startswith(strong_text):
                rest = text[len(strong_text) :].lstrip(" :")
                if rest:
                    text = f"{strong_text.rstrip(':')}: {rest}"
            # Older posts number their steps; the numbering is not part
            # of the instruction text.
            text = re.sub(r"^\d+\.\s+", "", text)
            if heading:
                text = f"{heading}: {text}"
                heading = None
            instructions.append(text)
        if not instructions:
            raise ElementNotFoundInHtml("Instructions not found.")
        return "\n".join(instructions)
