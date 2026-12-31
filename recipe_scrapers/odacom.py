from html import unescape

from ._abstract import AbstractScraper


class OdaCom(AbstractScraper):
    @classmethod
    def host(cls):
        return "oda.com"

    def image(self):
        image = self.schema.image()

        if isinstance(image, list):
            image = image[0] if image else None

        if isinstance(image, str):
            return unescape(image)

        return image
