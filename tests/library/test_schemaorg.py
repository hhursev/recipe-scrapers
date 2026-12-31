import json
import unittest

from recipe_scrapers._factory import SchemaScraperFactory
from recipe_scrapers._schemaorg import SchemaOrg
from recipe_scrapers.settings import settings

JSONLD_PAGE_TEMPLATE = """
<html>
<head>
<link href="http://recipe.test/template" type="canonical" />
<script type="application/ld+json">{jsonld}</script>
</head>
</html>
"""

SIMPLE_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Test Recipe",
  "recipeIngredient": ["1 slice of bread", "5g margarine"],
  "recipeInstructions": ["spread the margarine on the bread"]
}
"""

MULTI_ENTITY_SCHEMA = """
[
  {
    "@context": "https://schema.org",
    "@type": "Recipe",
    "@id": "http://recipe.test/template",
    "name": "Test Recipe",
  },
  {
    "@context": "https://schema.org",
    "@type": "Recipe",
    "@id": "http://recipe.test/other",
    "name": "Another great test recipe",
  },
  {
    "@context": "https://schema.org",
    "@type": "WebPage",
    "@id": "http://recipe.test/template",
    "mainEntity": {
      "@context": "https://schema.org",
      "@type": "Recipe",
      "@id": "http://recipe.test/template",
      "recipeIngredient": ["1 slice of bread", "5g margarine"],
      "recipeInstructions": ["spread the margarine on the bread"]
    }
  }
]
"""
PROPERTY_VALUE_INGREDIENTS_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "PropertyValue Recipe",
  "recipeIngredient": [
    "3 or 4 ripe bananas, smashed",
    { "@type": "PropertyValue", "value": 1, "name": "egg" },
    { "@type": "PropertyValue", "value": "3/4", "name": "sugar", "unitCode": "G21" },
    { "@type": "PropertyValue", "value": "1/2", "name": "flour", "unitText": "cup" }
  ],
  "recipeInstructions": "Mix and bake."
}
"""

OBJECT_INGREDIENTS_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Object Ingredients Recipe",
  "recipeIngredient": {
    "1": "<p>250 g of flour</p>",
    "2": "<p>4 eggs</p>"
  },
  "recipeInstructions": "Mix and bake."
}
"""

SINGLE_PROPERTY_VALUE_INGREDIENT_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Single PropertyValue Recipe",
  "recipeIngredient": { "@type": "PropertyValue", "value": 1, "name": "egg" },
  "recipeInstructions": "Boil."
}
"""

HOWTO_SECTION_DICT_ITEM_LIST_ELEMENT_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Section Dict Recipe",
  "recipeIngredient": [],
  "recipeInstructions": [
    {"@type": "HowToStep", "text": "First step."},
    {
      "@type": "HowToSection",
      "itemListElement": {"@type": "HowToStep", "text": "Wrapped step."}
    }
  ]
}
"""

HOWTO_SECTION_EMPTY_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Empty Section Recipe",
  "recipeIngredient": [],
  "recipeInstructions": [
    {"@type": "HowToStep", "text": "First step."},
    {"@type": "HowToSection"}
  ]
}
"""

HOWTO_SECTION_MIXED_ITEM_LIST_ELEMENT_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Mixed Section Recipe",
  "recipeIngredient": [],
  "recipeInstructions": [
    {"@type": "HowToStep", "text": "Prep."},
    {
      "@type": "HowToSection",
      "name": "Standard section",
      "itemListElement": [
        {"@type": "HowToStep", "text": "List step one."},
        {"@type": "HowToStep", "text": "List step two."}
      ]
    },
    {
      "@type": "HowToSection",
      "name": "Wrapped section",
      "itemListElement": {"@type": "HowToStep", "text": "Dict step."}
    }
  ]
}
"""

HOWTO_STEP_LIST_ITEM_LIST_ELEMENT_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Step With Tips Recipe",
  "recipeIngredient": [],
  "recipeInstructions": [
    {"@type": "HowToStep", "text": "Slice the leek."},
    {
      "@type": "HowToStep",
      "text": "Serve.",
      "itemListElement": [
        {"@type": "HowToTip", "text": "Keep the green parts for a soup."}
      ]
    }
  ]
}
"""

HOWTO_STEP_DICT_ITEM_LIST_ELEMENT_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Step With Dict Recipe",
  "recipeIngredient": [],
  "recipeInstructions": [
    {"@type": "HowToStep", "text": "First step."},
    {
      "@type": "HowToStep",
      "itemListElement": {"@type": "HowToStep", "text": "Nested step."}
    }
  ]
}
"""

HOWTO_STEP_EMPTY_ITEM_LIST_ELEMENT_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Step With Empty List Recipe",
  "recipeIngredient": [],
  "recipeInstructions": [
    {"@type": "HowToStep", "text": "First step.", "itemListElement": []},
    {"@type": "HowToStep", "text": "Second step."}
  ]
}
"""

BEST_IMAGE_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Image Comparison",
  "image": [
    "https://images.example.com/recipe-320x240.jpg",
    {
      "@type": "ImageObject",
      "url": "https://images.example.com/recipe-1280x720.jpg",
      "width": 1280,
      "height": 720
    },
    "https://images.example.com/recipe-640x480.jpg"
  ],
  "recipeIngredient": [],
  "recipeInstructions": []
}
"""

DIETARY_RESTRICTIONS_SCHEMA = """
{
  "@context": "https://schema.org",
  "@type": "Recipe",
  "name": "Avocado panzanella",
  "recipeIngredient": [],
  "recipeInstructions": [],
  "suitableForDiet": [
    "https://schema.org/VegetarianDiet",
    {
      "@type": "Diet",
      "name": "Vegan"
    },
    {
      "@type": "Diet",
      "name": "Mediterranean"
    }
  ]
}
"""


class TestSchemaOrg(unittest.TestCase):

    def test_simple(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(jsonld=SIMPLE_SCHEMA)
        parser = SchemaOrg(page_data)

        self.assertEqual("Test Recipe", parser.title())
        self.assertIn("1 slice of bread", parser.ingredients())
        self.assertIn("5g margarine", parser.ingredients())
        self.assertEqual("spread the margarine on the bread", parser.instructions())

    def test_multi_entity_aggregation(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(jsonld=MULTI_ENTITY_SCHEMA)
        parser = SchemaOrg(page_data)

        self.assertEqual("Test Recipe", parser.title())
        self.assertIn("1 slice of bread", parser.ingredients())
        self.assertIn("5g margarine", parser.ingredients())
        self.assertEqual("spread the margarine on the bread", parser.instructions())

    def test_property_value_ingredients(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(
            jsonld=PROPERTY_VALUE_INGREDIENTS_SCHEMA
        )
        parser = SchemaOrg(page_data)
        ingredients = parser.ingredients()
        self.assertIn("3 or 4 ripe bananas, smashed", ingredients)
        self.assertIn("1 egg", ingredients)
        self.assertIn("3/4 G21 sugar", ingredients)
        self.assertIn("1/2 cup flour", ingredients)

    def test_object_ingredients(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(jsonld=OBJECT_INGREDIENTS_SCHEMA)
        parser = SchemaOrg(page_data)
        self.assertEqual(["250 g of flour", "4 eggs"], parser.ingredients())

    def test_mixed_ingredient_lists(self):
        eggs = {"@type": "PropertyValue", "value": 2, "name": "eggs"}
        for ingredients in (
            [["milk", "salt"], eggs, "flour"],
            ["milk", ["salt", eggs], "flour"],
            [["milk", "salt"], None, [eggs, "flour"]],
        ):
            with self.subTest(ingredients=ingredients):
                recipe = json.loads(SIMPLE_SCHEMA)
                recipe["recipeIngredient"] = ingredients
                page_data = JSONLD_PAGE_TEMPLATE.format(jsonld=json.dumps(recipe))
                self.assertEqual(
                    ["milk", "salt", "2 eggs", "flour"],
                    SchemaOrg(page_data).ingredients(),
                )

    def test_single_property_value_ingredient(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(
            jsonld=SINGLE_PROPERTY_VALUE_INGREDIENT_SCHEMA
        )
        parser = SchemaOrg(page_data)
        self.assertEqual(["1 egg"], parser.ingredients())

    def test_howto_section_with_dict_item_list_element(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(
            jsonld=HOWTO_SECTION_DICT_ITEM_LIST_ELEMENT_SCHEMA
        )
        parser = SchemaOrg(page_data)
        self.assertEqual("First step.\nWrapped step.", parser.instructions())

    def test_howto_section_with_missing_item_list_element(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(jsonld=HOWTO_SECTION_EMPTY_SCHEMA)
        parser = SchemaOrg(page_data)
        self.assertEqual("First step.", parser.instructions())

    def test_howto_section_with_mixed_item_list_element_shapes(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(
            jsonld=HOWTO_SECTION_MIXED_ITEM_LIST_ELEMENT_SCHEMA
        )
        parser = SchemaOrg(page_data)
        self.assertEqual(
            "Prep.\n"
            "Standard section\n"
            "List step one.\n"
            "List step two.\n"
            "Wrapped section\n"
            "Dict step.",
            parser.instructions(),
        )

    def test_howto_step_with_list_item_list_element(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(
            jsonld=HOWTO_STEP_LIST_ITEM_LIST_ELEMENT_SCHEMA
        )
        parser = SchemaOrg(page_data)
        self.assertEqual("Slice the leek.\nServe.", parser.instructions())

    def test_howto_step_with_dict_item_list_element(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(
            jsonld=HOWTO_STEP_DICT_ITEM_LIST_ELEMENT_SCHEMA
        )
        parser = SchemaOrg(page_data)
        self.assertEqual("First step.\nNested step.", parser.instructions())

    def test_howto_step_with_empty_item_list_element(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(
            jsonld=HOWTO_STEP_EMPTY_ITEM_LIST_ELEMENT_SCHEMA
        )
        parser = SchemaOrg(page_data)
        self.assertEqual("First step.\nSecond step.", parser.instructions())

    def test_best_image_selection(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(jsonld=BEST_IMAGE_SCHEMA)

        default_scraper = SchemaScraperFactory.generate(
            html=page_data,
            url="http://recipe.test/template",
        )
        self.assertEqual(
            "https://images.example.com/recipe-1280x720.jpg",
            default_scraper.image(),
        )

        best_image_scraper = SchemaScraperFactory.generate(
            html=page_data,
            url="http://recipe.test/template",
            best_image=False,
        )
        self.assertEqual(
            "https://images.example.com/recipe-320x240.jpg",
            best_image_scraper.image(),
        )

    def test_best_image_setting_toggle(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(jsonld=BEST_IMAGE_SCHEMA)

        original = settings.BEST_IMAGE_SELECTION
        try:
            settings.BEST_IMAGE_SELECTION = True
            configured_scraper = SchemaScraperFactory.generate(
                html=page_data,
                url="http://recipe.test/template",
            )
            self.assertEqual(
                "https://images.example.com/recipe-1280x720.jpg",
                configured_scraper.image(),
            )
        finally:
            settings.BEST_IMAGE_SELECTION = original

    def test_dietary_restrictions_with_diet_objects(self):
        page_data = JSONLD_PAGE_TEMPLATE.format(jsonld=DIETARY_RESTRICTIONS_SCHEMA)
        parser = SchemaOrg(page_data)

        self.assertEqual(
            ["Vegetarian Diet", "Vegan", "Mediterranean"],
            parser.dietary_restrictions(),
        )

    def test_nutrients_with_non_dict_nutrition(self):
        for nutrition in ("[]", "null", '"250 calories"'):
            with self.subTest(nutrition=nutrition):
                jsonld = SIMPLE_SCHEMA.replace(
                    '"name": "Test Recipe",',
                    '"name": "Test Recipe", "nutrition": %s,' % nutrition,
                )
                page_data = JSONLD_PAGE_TEMPLATE.format(jsonld=jsonld)
                parser = SchemaOrg(page_data)

                self.assertEqual({}, parser.nutrients())
