from enum import Enum
from typing import Dict, Any
from pydantic import ValidationError
from schemas.models.models import (
    BlockSchema,
    CardSchema,
    PageSchema,
    SiteSchema
)


class ModelSchemaMapping(Enum):
    BlockSchemaMap = BlockSchema
    CardSchemaMap = CardSchema
    PageSchemaMap = PageSchema
    SiteSchemaMap = SiteSchema

    @classmethod
    def instantiate_enum(cls, model_type: str) -> 'ModelSchemaMapping':
        if model_type.upper() == "BLOCK":
            return cls.BlockSchemaMap
        elif model_type.upper() == "CARD":
            return cls.CardSchemaMap
        elif model_type.upper() == "PAGE":
            return cls.PageSchemaMap
        elif model_type.upper() == "SITE":
            return cls.SiteSchemaMap
        else:
            raise ValueError(f"'{model_type}' is not a valid model type.")

    def validate(self, model_data: Dict[str, Any], flexible: bool = False) -> Dict[str, Any]:
        schema = self.value
        try:
            if flexible:
                validated_data = schema(**model_data, exclude_unset=True)
                return {k: v for k, v in validated_data.dict().items() if k in model_data}
            else:
                validated_data = schema(**model_data)
                return validated_data.dict()
        except ValidationError as e:
            raise ValueError(f"Validation error for {self.name}: {str(e)}")

