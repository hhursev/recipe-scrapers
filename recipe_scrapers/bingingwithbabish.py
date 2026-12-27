from ._abstract import AbstractScraper


class BingingWithBabish(AbstractScraper):
    @classmethod
    def host(cls, domain: str = "babi.sh"):
        return domain
