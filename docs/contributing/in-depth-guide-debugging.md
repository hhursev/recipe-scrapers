# In Depth Guide: Debugging

This guide covers the usual ways to debug a scraper: run the failing fixture, inspect the
saved HTML, compare scraper output with the expected JSON, and refresh fixtures when a site
changes.

Follow the [setup guide](setup.md) first so the development extras are installed.


## Run the failing test

Scraper tests are loaded from `tests/test_data/<host>/`. Each `*.testhtml` file is paired with
a `*.json` file of the same name. Match the host or fixture name with `-k`:

```sh
uv run --extra tests python -m unittest -k ica.se -v
```

The failure output names the field that did not match, for example `.ingredients()` or
`.instructions_list()`. Library tests live in `tests/library/` and can be run with:

```sh
uv run --extra tests python -m unittest discover -s tests/library -v
```


## Inspect scraper output

Print the current scraper result for a saved fixture and compare it with the JSON file:

```python
from pathlib import Path
from recipe_scrapers import scrape_html
import json

host = "ica.se"
html = Path("tests/test_data/ica.se/ica.testhtml").read_text(encoding="utf-8")
expected = json.loads(Path("tests/test_data/ica.se/ica.json").read_text(encoding="utf-8"))

scraper = scrape_html(html, host)
actual = scraper.to_json()

for key, value in expected.items():
    if actual.get(key) != value:
        print(f"{key}:")
        print("  expected:", value)
        print("  actual:  ", actual.get(key))
```

If a field is missing from `actual`, the scraper raised an exception for that method.
Call the method directly to see the error:

```python
print(scraper.ingredients())
```


## Check the saved HTML

Open the `.testhtml` file and confirm the recipe title, ingredients, and instructions are
still present. If the saved page is a bot-check, cookie wall, or error document, the scraper
cannot succeed until the fixture contains the real recipe HTML.

When you need to inspect selectors, use the same BeautifulSoup object the scraper uses:

```python
from pathlib import Path
from bs4 import BeautifulSoup

html = Path("tests/test_data/ica.se/ica.testhtml").read_text(encoding="utf-8")
soup = BeautifulSoup(html, "html.parser")
print(soup.find("h1"))
```

See the [HTML Scraping Guide](in-depth-guide-html-scraping.md) for common selector patterns.


## Updating test data

Over time websites change their layout and underlying HTML, and that can break a scraper.
Download a fresh copy of the fixture with `scripts/update_test.py`:

```sh
uv run python scripts/update_test.py tests/test_data/ica.se/ica.json
```

The script reads `canonical_url` from the JSON file, downloads that page, writes the matching
`.testhtml` file, and rebuilds the JSON from the current scraper output.

Inspect the updated files before committing them. Confirm that the new HTML is the recipe
page and that the JSON still matches the recipe.

An example:

```sh
$ uv run python scripts/update_test.py tests/test_data/ica.se/ica.json

$ git status tests/test_data/ica.se/
On branch update-test
Changes not staged for commit:
  (use "git add <file>..." to update what will be committed)
  (use "git restore <file>..." to discard changes in working directory)
	modified:   tests/test_data/ica.se/ica.json
	modified:   tests/test_data/ica.se/ica.testhtml

no changes added to commit (use "git add" and/or "git commit -a")

$ git diff tests/test_data/ica.se/ica.json
diff --git a/tests/test_data/ica.se/ica.json b/tests/test_data/ica.se/ica.json
index 0fdc152f..cd34bac8 100644
--- a/tests/test_data/ica.se/ica.json
+++ b/tests/test_data/ica.se/ica.json
@@ -17,8 +17,8 @@
     "1 tsk torkad basilika",
     "2 1/2 dl torrt vitt vin",
     "1 1/2 fiskbuljongtärning",
-    "2 - 2 1/2 dl Oatly iMat eller vispgrädde",
-    "1 dl Oatly iMat Fraiche eller crème fraiche",
+    "2 dl vispgrädde",
+    "1 dl crème fraiche",
     "2 dl vatten",
     "1 pkt saffran (à 0,5 g)",
     "1 tsk salt",
... # Truncated
```

Here the ingredients changed from branded products to unbranded ones, and the scraper still
parsed the page.

The update can also fail:

* The website blocks the download, or the HTML cannot be fetched for another reason. Obtain
  the recipe HTML another way if needed, and keep in mind the project's
  [policy on technical access controls](../copyright-and-usage.md#librarys-role).
* The scraper no longer parses the page correctly. Fix the scraper, then update the JSON
  so it matches the corrected output.
* Some older fixtures do not have a usable `canonical_url`. Find the recipe URL, update the
  JSON file by hand, and rerun the script.


!!! warning "Use with caution"
    This tool is meant for updating fixtures while debugging. Do not use it to mass-refresh
    scrapers or to open a large batch of issues. Focus on one scraper and work out why it
    failed.
