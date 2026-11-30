import json
import re

from ._abstract import AbstractScraper
from ._utils import get_minutes, get_yields, normalize_string


class ThirtySeconds(AbstractScraper):
    """Scraper for 30seconds.com (30Seconds Food).

    Most recipe pages expose only an ``Article`` schema, with the recipe itself
    living in the page markup: an ``Ingredients`` list (a ``<ul>`` that follows a
    ``<strong>Ingredients</strong>`` header, or — on pages without that header —
    the ``<ul>`` right after the ``Servings:`` line) and a directions ``<ol>``
    that follows a "Here's how to make it" / "Directions" header. Some pages also
    carry a full ``Recipe`` schema; where that exists the SchemaOrg plugin covers
    it, but these overrides parse the markup so both layouts work.
    """

    @classmethod
    def host(cls):
        return "30seconds.com"

    def _article(self):
        """First JSON-LD node carrying a name/headline (the Article, usually)."""
        if getattr(self, "_article_cache", None) is not None:
            return self._article_cache
        node = {}
        for block in re.findall(
            r"<script[^>]+type=['\"]application/ld\+json['\"][^>]*>(.*?)</script>",
            self.page_data,
            re.S,
        ):
            try:
                obj = json.loads(block)
            except json.JSONDecodeError:
                continue
            for candidate in obj if isinstance(obj, list) else [obj]:
                if isinstance(candidate, dict) and (
                    candidate.get("name") or candidate.get("headline")
                ):
                    node = candidate
                    break
            if node:
                break
        self._article_cache = node
        return node

    def author(self):
        author = self._article().get("author")

        if isinstance(author, list):
            author = author[0] if author else None
        if isinstance(author, dict):
            author = author.get("name")
        if author:
            return normalize_string(author)

        author = self.soup.select_one(".profile-byline .user-name")
        return normalize_string(author.get_text()) if author else "30Seconds Food"

    def title(self):
        article = self._article()
        title = article.get("headline") or article.get("name")
        if title:
            return normalize_string(title)

        title = self.soup.select_one("h1.tip-title")
        if title:
            small = title.find("small")
            text = title.get_text()
            if small:
                text = text.replace(small.get_text(), "")
            return normalize_string(text)

        return ""

    def site_name(self):
        return self.opengraph.site_name()

    def image(self):
        image = self._article().get("image")

        if isinstance(image, list):
            image = image[0] if image else None
        if isinstance(image, dict):
            image = image.get("url")
        if image:
            return image

        image = self.soup.select_one("figure.tip-img img[src]")
        return image["src"] if image else self.opengraph.image()

    def total_time(self):
        content = self.soup.select_one("div.print-content")
        if content:
            match = re.search(
                r"Total Time:\s*([^\n]+)",
                content.get_text("\n"),
                re.I,
            )
            if match:
                return get_minutes(match.group(1))

        return 0

    def yields(self):
        content = self.soup.select_one("div.print-content")
        if content:
            match = re.search(
                r"Servings:\s*([^\n]+)",
                content.get_text("\n"),
                re.I,
            )
            if match:
                return get_yields(match.group(1))

        return None

    def ingredients(self):
        content = self.soup.select_one("div.print-content")
        if not content:
            return []

        ingredients = []
        started = False

        for element in content.find_all(["p", "ul", "ol"], recursive=False):
            text = normalize_string(element.get_text())

            if element.name == "p":
                if (
                    text.lower().rstrip(":") == "ingredients"
                    or "servings:" in text.lower()
                ):
                    started = True
                elif started and "here's how" in text.lower():
                    break

            elif element.name == "ol" and started:
                break

            elif element.name == "ul" and started:
                ingredients.extend(
                    normalize_string(item.get_text()) for item in element.find_all("li")
                )

        return [ingredient for ingredient in ingredients if ingredient]

    def instructions(self):
        content = self.soup.select_one("div.print-content")
        if not content:
            return ""

        directions = content.find("ol")
        if not directions:
            return ""

        return "\n".join(
            normalize_string(item.get_text())
            for item in directions.find_all("li")
            if normalize_string(item.get_text())
        )
