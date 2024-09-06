from enum import Enum
from .block import BlockModel
from .card import CardModel
from .page import PageModel
from .site import SiteModel


class ModelType(Enum):
    BLOCK = BlockModel
    CARD = CardModel
    PAGE = PageModel
    SITE = SiteModel

    @classmethod
    def instantiate_enum(cls, table_type: str) -> 'ModelType':
        if table_type.upper() == "BLOCK":
            return cls.BLOCK
        elif table_type.upper() == "CARD":
            return cls.CARD
        elif table_type.upper() == "PAGE":
            return cls.PAGE
        elif table_type.upper() == "SITE":
            return cls.SITE
        else:
            raise ValueError(f"'{table_type}' is not a valid table type.")

    def get_child_model(self) -> 'ModelType':
        if self == ModelType.SITE:
            return ModelType.PAGE
        elif self == ModelType.PAGE:
            return ModelType.CARD
        elif self == ModelType.CARD:
            return ModelType.BLOCK
        elif self == ModelType.BLOCK:
            return ModelType.BLOCK

    def to_str_plural(self) -> str:
        if self == ModelType.SITE:
            return "sites"
        elif self == ModelType.PAGE:
            return "pages"
        elif self == ModelType.CARD:
            return "cards"
        elif self == ModelType.BLOCK:
            return "blocks"

    def to_str(self) -> str:
        if self == ModelType.SITE:
            return "site"
        elif self == ModelType.PAGE:
            return "page"
        elif self == ModelType.CARD:
            return "card"
        elif self == ModelType.BLOCK:
            return "block"


