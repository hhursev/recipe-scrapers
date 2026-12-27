# How To Develop a New Scraper

This guide walks through adding support for a new recipe website. Follow the
[setup guide](setup.md) first so `uv` and the development extras are installed.


## Find a website

First, check if the website is already supported:

- Check the [Supported Sites](../getting-started/supported-sites.md)
- Or verify programmatically:

```python
from recipe_scrapers import SCRAPERS
# Check if site is supported
print(SCRAPERS.get("bbcgoodfood.com"))
```

!!! note "Track Your Progress"
    Create an [issue](https://github.com/hhursev/recipe-scrapers/issues/new/choose) to track
    your work.

## Setup Repository

Fork the [recipe-scrapers repository](https://github.com/hhursev/recipe-scrapers) on GitHub and
follow these steps:

!!! tip "Quick Setup"
    ```sh
    # Clone your fork
    git clone https://github.com/YOUR-USERNAME/recipe-scrapers.git
    cd recipe-scrapers

    # Install uv first: https://docs.astral.sh/uv/getting-started/installation/
    # Then create the Python environment and install all development dependencies
    uv sync --all-extras
    ```

Create a new branch:

```sh
git checkout -b site/website-name
```

!!! tip "Run Tests"
    ```sh
    uv run --extra tests python -m unittest

    # Optional: Parallel testing
    uv run --extra tests python -m unittest_parallel --level test
    ```

## Generate Scraper Files

### 1. Select Recipe URL

!!! tip "Recipe Selection"
    Choose a recipe with multiple instruction steps when possible. A page that collapses
    every step into one block can hide parsing errors. Prefer a typical recipe for the site,
    and add a second URL later if the site uses ingredient groups or another layout variant.

### 2. Check Schema Support

Test if the site uses [Recipe Schema](https://schema.org/Recipe):

```python
from urllib.request import urlopen
from recipe_scrapers import scrape_html

url = "https://example.com/your-recipe"
html = urlopen(url).read().decode("utf-8")

scraper = scrape_html(html, url, supported_only=False)
print(scraper.schema.data)  # Empty dict if schema is not supported
```

### 3. Generate Files

```sh
uv run python generate.py <ClassName> <URL>
```

`<ClassName>` should be PascalCase, for example `BBCGoodFood`. `<URL>` should be the recipe
page you selected in the first step. The script downloads that page and writes the initial
test fixtures.

You can pass more than one URL. Each extra page becomes another fixture for the same scraper:

```sh
uv run python generate.py BBCGoodFood \
    https://www.bbcgoodfood.com/recipes/example-one \
    https://www.bbcgoodfood.com/recipes/example-two
```

This creates:

- Scraper module `recipe_scrapers/<classname>.py`
- Registration for the new class in `recipe_scrapers/__init__.py`
- Test fixtures in `tests/test_data/<host>/`

Fixture names follow the lowercase class name:

- One URL: `tests/test_data/<host>/<classname>.json` and `<classname>.testhtml`
- Several URLs: `<classname>_1.json` / `<classname>_1.testhtml`, then `_2`, and so on

`generate.py` fills `host` and leaves the other generated JSON fields empty. Replace those
placeholders with the values the scraper should return.

## Implementation

The generated class already delegates the common fields to Recipe Schema. Keep those methods
when schema data is complete, and override a method when the page HTML is the better source.

=== "With Recipe Schema"
    ```python
    from recipe_scrapers import scrape_html

    scraper = scrape_html(html, url)
    print(scraper.title())
    print(scraper.ingredients())
    ```

=== "Without Recipe Schema"
    ```python
    from ._utils import normalize_string

    def title(self):
        return normalize_string(self.soup.find("h1").get_text())
    ```

Look at nearby scrapers in `recipe_scrapers/` for patterns that match the site you are adding.

!!! info "Resources"
    - [Scraper Functions Guide](in-depth-guide-scraper-functions.md)
    - [HTML Scraping Guide](in-depth-guide-html-scraping.md)
    - [Ingredient Groups Guide](in-depth-guide-ingredient-groups.md)
    - [Debugging Guide](in-depth-guide-debugging.md)
    - [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)

## Testing

Tests are generated from the fixture files. There is no per-site `tests/test_<site>.py` module.
Each `*.testhtml` file is paired with a `*.json` file of the same name in
`tests/test_data/<host>/`.

### 1. Update Test Data

Edit the JSON file that `generate.py` created, for example
`tests/test_data/bbcgoodfood.com/bbcgoodfood.json`:

```json
{
    "host": "<host>",
    "canonical_url": "...",
    "site_name": "...",
    "author": "...",
    "language": "...",
    "title": "...",
    "ingredients": "...",
    "instructions_list": "...",
    "total_time": "...",
    "yields": "...",
    "image": "...",
    "description": "..."
}
```

Mandatory fields are `author`, `canonical_url`, `host`, `image`, `ingredients`,
`instructions_list`, `language`, `site_name`, `title`, `total_time`, and `yields`.
Optional fields such as `category`, `cook_time`, `cuisine`, `description`, `equipment`,
`ingredient_groups`, `keywords`, `nutrients`, `prep_time`, and `ratings` are checked only
when they are present in the JSON file.

Use the types the scraper returns: lists for `ingredients` and `instructions_list`, an integer
for `total_time`, and strings for most other fields.

### Test Data Population Help

The HTML file generated by `generate.py` can be used to print the current scraper output
while you fill in the JSON file:

```python
from pathlib import Path
from recipe_scrapers import scrape_html
import json

html = Path("tests/test_data/<host>/<TestFileName>.testhtml").read_text(encoding="utf-8")
scraper = scrape_html(html, "<URL>")
print(json.dumps(scraper.to_json(), indent=2, ensure_ascii=False))
```

This prints the values returned by the scraper. Copy the expected fields into the JSON file
and correct any values that do not match the recipe page.

### 2. Run Tests

Match the host directory or fixture name with `-k`:

```sh
python -m unittest -k <ClassName.lower()>
```

!!! warning "Edge Cases"
    Test with more than one recipe when the site has layout variants, such as pages with and
    without ingredient groups.

## Submit Changes

1. Commit your work:
```sh
git add -p  # Review changes
git commit -m "Add scraper for example.com"
git push origin site/website-name
```

2. Create a pull request at [recipe-scrapers](https://github.com/hhursev/recipe-scrapers/pulls)
