from ._abstract import AbstractScraper
from ._exceptions import FieldNotProvidedByWebsiteException
from ._grouping_utils import IngredientGroup, group_ingredients


class SallysBlog(AbstractScraper):
    @classmethod
    def host(cls):
        return "sallys-blog.de"

    def ingredients(self):
        ingredients = []
        groupings = self.soup.find_all(
            "div",
            {"class": "recipe-ingredient-section"},
        )
        for grouping in groupings:
            for ingredient in grouping.find_all("li"):
                quantity = ingredient.find(
                    "span",
                    {"class": "font-bold text-right"},
                )
                title = ingredient.find(
                    "span",
                    {"class": "font-normal"},
                )
                ingredients.append(f"{quantity.text} {title.text}")

        return ingredients

    def author(self):
        return "Sally's Blog"

    def ingredient_groups(self):
        groups = group_ingredients(
            self.ingredients(),
            self.soup,
            ".recipe-ingredient-section h3",
            ".recipe-ingredient-section li",
        )

        if len(groups) > 1:
            return groups
        else:
            return [IngredientGroup(ingredients=self.ingredients(), purpose=None)]

    def description(self):
        match = self.soup.find(
            "div",
            {"class": "excerpt-text"},
        )
        return match.text

    def keywords(self):
        # site has no support for recipe keywords
        raise FieldNotProvidedByWebsiteException(return_value=None)
