from ._abstract import AbstractScraper
from ._utils import normalize_string
from ._grouping_utils import group_ingredients


class VarechaPravdaSK(AbstractScraper):
    @classmethod
    def host(cls):
        return "varecha.pravda.sk"

    def _format_ingredient(self, element):
        ingredient_name = normalize_string(
            element.find("span", class_="rc-surovina__nazov").text
        )
        ingredient_amount = normalize_string(
            element.find("span", class_="rc-surovina__mnozstvo").text
        )

        if ingredient_amount:
            return f"{ingredient_amount} {ingredient_name}"
        return ingredient_name

    def ingredients(self):
        return [
            self._format_ingredient(item)
            for item in self.soup.select(".rc-suroviny .rc-surovina")
        ]

    def ingredient_groups(self):
        return group_ingredients(
            self.ingredients(),
            self.soup,
            ".rc-suroviny .rc-suroviny__nadpis",
            ".rc-suroviny .rc-surovina",
        )
