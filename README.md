# recipe-scrapers

[![Github](https://img.shields.io/github/stars/hhursev/recipe-scrapers?style=social)](https://github.com/hhursev/recipe-scrapers/)
[![Version](https://img.shields.io/pypi/v/recipe-scrapers.svg)](https://pypi.org/project/recipe-scrapers/)
[![PyPI - Python Version](https://img.shields.io/pypi/pyversions/recipe-scrapers)](https://pypi.org/project/recipe-scrapers/)
[![GitHub Actions Unittests](https://github.com/hhursev/recipe-scrapers/actions/workflows/unittests.yaml/badge.svg?branch=main)](https://github.com/hhursev/recipe-scrapers/actions/)
[![Coveralls](https://coveralls.io/repos/github/hhursev/recipe-scrapers/badge.svg?branch=main)](https://coveralls.io/github/hhursev/recipe-scrapers?branch=main)
[![License](https://img.shields.io/github/license/hhursev/recipe-scrapers)](https://github.com/hhursev/recipe-scrapers/blob/main/LICENSE)

## Quick Links

- [Documentation](https://docs.recipe-scrapers.com)
- [Supported Sites](https://docs.recipe-scrapers.com/getting-started/supported-sites/)
- [Contributing Guide](https://docs.recipe-scrapers.com/contributing/home/)
- [Issue Tracker](https://github.com/hhursev/recipe-scrapers/issues)
- [Share Project Ideas](https://github.com/hhursev/recipe-scrapers/issues/9)

A Python package for extracting recipe data from cooking websites. Parses recipe information from
either standard [HTML](https://developer.mozilla.org/en-US/docs/Web/HTML) structure,
[Schema](https://schema.org/) markup (including JSON-LD, Microdata, and RDFa formats) or
[OpenGraph](https://ogp.me/) metadata.

The package provides a simple and consistent API for retrieving data such as ingredients, instructions,
cooking times, and [more](https://docs.recipe-scrapers.com/contributing/in-depth-guide-scraper-functions/).

Compatible with the Python versions listed above. This package does not circumvent or bypass any
bot protection measures implemented by websites.

## Installation

```shell
pip install recipe-scrapers
```

## Basic Usage

```python
from recipe_scrapers import scrape_me

scraper = scrape_me("https://www.allrecipes.com/recipe/158968/spinach-and-feta-turkey-burgers/")
scraper.title()
scraper.instructions()
scraper.to_json()
# for a complete list of methods:
# help(scraper)
```

This package is focused **exclusively on HTML parsing**.

For advanced implementations, you'll need to implement your own solution for fetching recipe HTMLs
and managing network requests. The library works best when you provide both the HTML content and
its source domain.

You are encouraged to use our *scrape_html* method:

```python
from recipe_scrapers import scrape_html
```

Higher-quality image detection is enabled by default when multiple options are available
on a page. If you prefer to keep the first image returned by the site, disable the
behaviour on a per-call basis or via the global setting:

```python
scraper = scrape_html(html, url, best_image=False)
image_url = scraper.image()

from recipe_scrapers.settings import settings

settings.BEST_IMAGE_SELECTION = False
```

## Supported Sites

We support a wide range of recipe websites out of the box. Check our
[supported sites list](https://docs.recipe-scrapers.com/getting-started/supported-sites/)
for the full list.

You can also get the full list programmatically with:

```python
from recipe_scrapers import SCRAPERS

SCRAPERS.keys()
```

## Contributing

We welcome contributions! Please read our
[contribution guide](https://docs.recipe-scrapers.com/contributing/home/) to get started.

## Special Thanks

To all the [contributors](https://github.com/hhursev/recipe-scrapers/graphs/contributors) who
help make this project better!

[![Contributors](https://contrib.rocks/image?repo=hhursev/recipe-scrapers)](https://github.com/hhursev/recipe-scrapers/graphs/contributors)
