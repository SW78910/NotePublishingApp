"""This is the base dal from which all my other models inherit."""
from sqlalchemy.orm import Session
from sqlalchemy import update, and_, Result
from typing import List, Any, Optional, Tuple
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.mixins.transaction_mixin import TransactionMixin
from data_layer.models.helper_functions.components.mixins.recursive_mixin import RecursiveMixin
from data_layer.models.helper_functions.components.mixins.query_mixin import QueryMixin
from data_layer.models.helper_functions.components.model_mapping import ModelType


class BaseComponentsDAL(TransactionMixin, QueryMixin, RecursiveMixin):
    """
    This is the base dal from which all models inherit. It allows you to read
    and write to the database through the RecordMap object.
    """

    def __init__(self, session: Session, model: str):
        self.session = session
        self.model: ModelType = ModelType.instantiate_enum(table_type=model)

    def create(self, record_map: RecordMap) -> RecordMap:
        record_map.validate()
        instance = record_map.to_model_instance()
        self.session.add(instance)
        self.commit_or_rollback()
        return RecordMap.from_model_instance(self.model, instance, operation_type="create")

    def get_by_uuid(self, uuid: str, conditions: List[Tuple[str, Any]],
                    desired_fields: Optional[List[str]] = None) -> RecordMap:
        if not any(field == "uuid" for field, value in conditions):
            conditions.append(("uuid", uuid))

        instance = self.filter_one_by_conditions(conditions=conditions, desired_fields=desired_fields)
        if instance:
            return RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="get",
                                                 desired_fields=desired_fields)
        self.check_deleted_missing(uuid)

    def get_individual_by_condition(self, conditions: List[Tuple[str, Any]],
                                    desired_fields: Optional[List[str]] = None) -> RecordMap:
        instance = self.filter_one_by_conditions(conditions=conditions, desired_fields=desired_fields)
        if instance:
            return RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="get",
                                                 desired_fields=desired_fields)
        raise ValueError(f"No {self.model.value.__name__} instance found for conditions")

    def update_from_record_map(self, record_map: RecordMap) -> bool:
        record_map.validate()

        record_map_data = record_map.data
        update_dict = {k: v for k, v in record_map_data.items() if k != 'uuid'}

        result = self.session.execute(
            update(self.model.value)
            .where(and_(self.model.value.uuid == record_map.data['uuid'], self.model.value.deleted == False))
            .values(**update_dict)
        )

        if result.rowcount == 0:
            self.check_deleted_missing(record_map.data['uuid'])
        elif result.rowcount > 1:
            raise ValueError(f"Multiple records updated: {result.rowcount}")

        self.commit_or_rollback()
        return True

    def delete(self, uuid: str) -> None:
        instance = self.session.query(self.model.value).filter_by(uuid=uuid).first()
        if instance:
            self.session.delete(instance)
            self.commit_or_rollback()
        else:
            raise ValueError(f"No {self.model.value.__name__} found with uuid {uuid}")

