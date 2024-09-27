"""This is the base dal from which all my other models inherit."""
from sqlalchemy.orm import Session
from sqlalchemy import update, and_, Result
from typing import List, Any, Optional, Tuple
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.mixins.transaction_mixin import TransactionMixin
from data_layer.models.helper_functions.components.mixins.recursive_mixin import RecursiveMixin
from data_layer.models.helper_functions.components.mixins.query_mixin import QueryMixin
from data_layer.models.helper_functions.components.model_mapping import ModelType
from data_layer.models.helper_functions.components.mixins.utils import set_core_conditions


class BaseComponentsDAL(TransactionMixin, QueryMixin, RecursiveMixin):
    """
    This is the base dal from which all models inherit. It allows you to read
    and write to the database through the RecordMap object.
    Please note - the create and update functions take in an already populated record map.
    """

    def __init__(self, session: Session, model: str):
        self.session = session
        self.model: ModelType = ModelType.instantiate_enum(table_type=model)

    def create(self, record_map: RecordMap) -> RecordMap:
        record_map.check_schema_presence(schema_type="create")
        instance = self.model.value(**record_map.schema.model_dump())
        self.session.add(instance)
        self.commit_or_rollback()
        return RecordMap.from_model_instance(self.model, instance, operation_type="create")

    def get_by_user_id_and_uuid(self, user_id: int, uuid: str, conditions: Optional[List[Tuple[str, Any]]] = None,
                                check_deleted: bool = False) -> RecordMap:
        set_core_conditions(user_id=user_id, uuid=uuid, conditions=conditions, check_deleted=check_deleted)

        instance = self.filter_one_by_conditions(conditions=conditions)
        if instance:
            return RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="get")
        self.missing_checks(user_id=user_id, uuid=uuid)

    def get_desired_fields_by_user_id_and_uuid(self, user_id: int, uuid: str, conditions: Optional[List[Tuple[str, Any]]] = None,
                                               check_deleted: bool = False, desired_fields: Optional[List[str]] = None) -> RecordMap:
        set_core_conditions(user_id=user_id, uuid=uuid, conditions=conditions, check_deleted=check_deleted)

        instance = self.filter_one_by_conditions(conditions=conditions, desired_fields=desired_fields)
        if instance:
            return RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="update")
        self.missing_checks(user_id=user_id, uuid=uuid)

    def update_from_record_map(self, record_map: RecordMap) -> RecordMap:
        record_map.check_schema_presence(schema_type="update")
        update_dict = record_map.schema.model_dump(exclude={'uuid', 'uuid'}, exclude_none=True)

        result = self.session.execute(
            update(self.model.value)
            .where(and_(self.model.value.uuid == record_map.schema.uuid,
                        self.model.value.user == record_map.schema.user_id))
            .values(**update_dict)
        )

        if result.rowcount == 0:
            self.check_deleted_missing(record_map.data['uuid'])
        elif result.rowcount > 1:
            raise ValueError(f"Multiple records updated: {result.rowcount}")

        self.commit_or_rollback()
        return self.get_by_user_id_and_uuid(user_id=record_map.schema.user_id, uuid=record_map.schema.uuid)

    def delete(self, deletion_targets: List[Tuple[str, int]]) -> bool:
        for uuid, user_id in deletion_targets:
            instance = self.session.query(self.model.value).filter_by(uuid=uuid, user_id=user_id).first()
            if instance:
                if instance.deleted is False:
                    raise ValueError(f"User: {user_id} isn't deleted. Soft delete before hard deleting.")
                self.session.delete(instance)
            else:
                raise ValueError(f"No {self.model.value.__name__} found with uuid {uuid}")
        self.commit_or_rollback()
        return True
