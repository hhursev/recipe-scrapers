from ._abstract import AbstractScraper
from ._utils import normalize_string


class SimplyRecipes(AbstractScraper):
    @classmethod
    def host(cls):
        return "simplyrecipes.com"

    def instructions(self):
        container = self.soup.find(
            "div", {"class": ["structured-project__steps", "mm-recipes-steps__content"]}
        )
        if container is None or container.ol is None:
            return self.schema.instructions()
        steps = container.ol.find_all("li")

        instructions = []
        for step in steps:
            heading = step.find(class_="mntl-sc-block-subheading")
            heading_text = heading.text if heading else ""
            instructions.append(
                normalize_string(
                    heading_text + "".join([p.text for p in step.find_all("p")])
                )
            )
        return "\n".join(instructions)
