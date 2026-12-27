import re

from ._abstract import AbstractScraper
from ._exceptions import StaticValueException
from ._utils import normalize_string

# Steps are named either after a section ("Pour la sauce") or just numbered
# ("Étape 1"); numbered names carry no information and are dropped.
NUMBERED_STEP = re.compile(r"^étape\s*\d+$", re.IGNORECASE)


class AtelierDesChefs(AbstractScraper):
    @classmethod
    def host(cls):
        return "atelierdeschefs.fr"

    def author(self):
        # the schema double-escapes it: "L&apos;atelier des Chefs"
        return normalize_string(self.schema.author())

    def site_name(self):
        raise StaticValueException(return_value="L'atelier des Chefs")

    def yields(self):
        return self.schema.yields()

    def instructions(self):
        steps = self.schema.data.get("recipeInstructions") or []
        if not isinstance(steps, list):
            return self.schema.instructions()
        return "\n".join(line for line in self._step_lines(steps) if line)

    def _step_lines(self, steps):
        for step in steps:
            if not isinstance(step, dict):
                yield normalize_string(str(step))
                continue
            name = normalize_string(step.get("name") or step.get("Name") or "")
            if name and not NUMBERED_STEP.match(name):
                yield name
            children = step.get("itemListElement")
            if isinstance(children, dict):
                children = [children]
            if children:
                yield from self._step_lines(children)
            # a single step often holds the whole method, one action per line
            for line in (step.get("text") or "").split("\n"):
                yield normalize_string(line)
