from enum import Enum
from data_layer.models.model_definition import Block
from data_layer.models.model_definition import Card
from data_layer.models.model_definition import Page
from data_layer.models.model_definition.space import Space


class ModelType(Enum):
    BLOCK = Block
    CARD = Card
    PAGE = Page
    SPACE = Space

    @classmethod
    def instantiate_enum(cls, table_type: str) -> 'ModelType':
        if table_type.upper() == "BLOCK":
            return cls.BLOCK
        elif table_type.upper() == "CARD":
            return cls.CARD
        elif table_type.upper() == "PAGE":
            return cls.PAGE
        elif table_type.upper() == "SPACE":
            return cls.SPACE
        else:
            raise ValueError(f"'{table_type}' is not a valid table type.")

    def get_child_model(self) -> 'ModelType':
        if self == ModelType.SPACE:
            return ModelType.PAGE
        elif self == ModelType.PAGE:
            return ModelType.CARD
        elif self == ModelType.CARD:
            return ModelType.BLOCK
        elif self == ModelType.BLOCK:
            return ModelType.BLOCK

    def to_str_plural(self) -> str:
        if self == ModelType.SPACE:
            return "sites"
        elif self == ModelType.PAGE:
            return "pages"
        elif self == ModelType.CARD:
            return "cards"
        elif self == ModelType.BLOCK:
            return "blocks"

    def to_str(self) -> str:
        if self == ModelType.SPACE:
            return "site"
        elif self == ModelType.PAGE:
            return "page"
        elif self == ModelType.CARD:
            return "card"
        elif self == ModelType.BLOCK:
            return "block"


