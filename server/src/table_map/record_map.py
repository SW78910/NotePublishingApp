from server.src.models.block import BlockModel
from server.src.models.card import CardModel
from server.src.models.page import PageModel
from server.src.models.site import SiteModel
from typing import TypeVar, Type, Generic, Dict, Any, Optional, List
from sqlalchemy.inspection import inspect

T = TypeVar('T', BlockModel, CardModel, PageModel, SiteModel)


class RecordMap(Generic[T]):
    """
    - This class holds the RecordMap - which is a universal object encapsulating a single
      record of a model type.
    - The record is stored as a dictionary representation of the model instance.
    - We read and write to the database through this RecordMap object.
    - It holds only one record as we aren't batching transactions.
    """

    def __init__(self, model: Type[T]):
        self.model = model
        self.data: Dict[str, Any] = {}

    def validate(self):
        model_fields = set(inspect(self.model).columns.keys())
        for field in self.data.keys():
            if field not in model_fields:
                raise ValueError(f"Field '{field}' is not present in {self.model.__name__}")

    def update(self, updates: Dict[str, Any]):
        self.data.update(updates)

    def to_model_instance(self) -> T:
        # Create instance with known data, leaving other fields as default
        return self.model(**self.data)

    @classmethod
    def from_model_instance(cls, model: Type[T], instance: T, desired_fields: Optional[List[str]] = None) -> 'RecordMap[T]':
        record_map = cls(model)
        if desired_fields:
            record_map.data = {field: getattr(instance, field) for field in desired_fields if hasattr(instance, field)}
        else:
            record_map.data = {c.name: getattr(instance, c.name) for c in instance.__table__.columns}
        return record_map
