import re
from urllib.parse import urljoin

from ._abstract import AbstractScraper
from ._utils import get_minutes


class HelloFresh(AbstractScraper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # HelloFresh publishes the photos alongside the steps in the page but
        # often omits them from the corresponding HowToStep objects.
        steps = self.schema.data.get("recipeInstructions")
        if not isinstance(steps, list) or not steps:
            return

        blocks = self.soup.select('[data-test-id="instruction-step"]')
        if len(blocks) != len(steps):
            return

        for step, block in zip(steps, blocks, strict=True):
            if not isinstance(step, dict) or step.get("@type") != "HowToStep":
                continue
            image = block.find("img", src=True)
            if not step.get("image") and image and image["src"]:
                try:
                    step["image"] = urljoin(self.url, image["src"])
                except ValueError:
                    continue

    @classmethod
    def host(cls, domain="com"):
        return f"hellofresh.{domain}"

    def cook_time(self):
        script_tag = self.soup.find("script", {"id": "__NEXT_DATA__"})
        if script_tag:
            script_content = script_tag.string
            total_time_match = re.search(r'"totalTime":"(PT\d+M)"', script_content)
            if total_time_match:
                total_time_str = total_time_match.group(1)
                return get_minutes(total_time_str)

    def prep_time(self):
        script_tag = self.soup.find("script", {"id": "__NEXT_DATA__"})
        if script_tag:
            script_content = script_tag.string
            prep_time_match = re.search(r'"prepTime":"(PT\d+M)"', script_content)
            if prep_time_match:
                prep_time_str = prep_time_match.group(1)
                return get_minutes(prep_time_str)

    # Note: HelloFresh uses the 'totalTime' metadata field to represent only the cook time.
    # To get the actual total time, the 'prepTime' and 'totalTime' (which is the cook time) need to be added.
    def total_time(self):
        prep_time, cook_time = self.prep_time(), self.cook_time()
        if prep_time or cook_time:
            return (prep_time or 0) + (cook_time or 0)
