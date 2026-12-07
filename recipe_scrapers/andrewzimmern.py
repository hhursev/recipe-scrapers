from ._abstract import AbstractScraper
from ._exceptions import ElementNotFoundInHtml
from ._utils import get_minutes, get_yields, normalize_string


class AndrewZimmern(AbstractScraper):
    @classmethod
    def host(cls):
        return "andrewzimmern.com"

    def author(self):
        return self.site_name()

    def site_name(self):
        return self.opengraph.site_name()

    def title(self):
        title = self.soup.select_one(".ingredients h2")
        if title is None:
            raise ElementNotFoundInHtml("Could not find the recipe title.")
        return normalize_string(title.get_text(" "))

    def image(self):
        return self.opengraph.image()

    def ingredients(self):
        return [
            normalize_string(item.get_text(" "))
            for item in self.soup.select(".ingredients_list li")
        ]

    def instructions(self):
        heading = self.soup.select_one(".preparation h3")
        if heading is None:
            raise ElementNotFoundInHtml("Could not find the recipe instructions.")

        steps = []
        for element in heading.find_next_siblings():
            if element.name in {"h2", "h3", "h4"} or element.get("id") == "endnotes":
                break
            if element.name == "p":
                step = normalize_string(element.get_text(" "))
                if element.find("strong") and step.rstrip(":").casefold() == "tips":
                    break
                steps.append(step)
            elif element.name in {"ol", "ul"}:
                steps.extend(
                    normalize_string(item.get_text(" "))
                    for item in element.find_all("li", recursive=False)
                )
        return "\n".join(filter(None, steps))

    def total_time(self):
        return get_minutes(self._metadata_value("total"))

    def yields(self):
        return get_yields(self._metadata_value("servings"))

    def _metadata_value(self, label):
        for element in self.soup.select(".recipe_meta p"):
            key, separator, value = element.get_text(" ", strip=True).partition(":")
            if separator and key.strip().casefold() == label:
                return value.strip()
        raise ElementNotFoundInHtml(f"Could not find the recipe {label}.")
