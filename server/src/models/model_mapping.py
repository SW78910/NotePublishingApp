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
