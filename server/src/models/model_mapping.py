from enum import Enum
from server.src.models.block import BlockModel
from server.src.models.card import CardModel
from server.src.models.page import PageModel
from server.src.models.site import SiteModel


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
