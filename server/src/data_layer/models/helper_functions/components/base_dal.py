"""This is the base dal from which all my other models inherit."""
from sqlalchemy.orm import Session, load_only
from sqlalchemy import update, and_, Result, func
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

    def create(self, record_map: RecordMap, commit: bool = True) -> RecordMap:
        record_map.check_schema_presence(schema_type="create")
        if type(self.model) is ModelType.SITE:
            if self.get_by_user_id_and_uuid(user_id=record_map.schema.user_id, uuid=record_map.schema.uuid):
                raise ValueError("Can't create site - can only have one site per user.")

        instance = self.model.value(**record_map.schema.model_dump())
        self.session.add(instance)
        if commit:
            self.commit_or_rollback()
        return RecordMap.from_model_instance(self.model, instance, operation_type="create")

    def get_by_user_id_and_uuid(self, user_id: int, uuid: str, check_deleted: bool = False) -> RecordMap:
        conditions = set_core_conditions(user_id=user_id, uuid=uuid, check_deleted=check_deleted)

        instance = self.filter_one_by_conditions(conditions=conditions)
        if instance:
            return RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="get")
        self.missing_checks(user_id=user_id, uuid=uuid)

    def get_desired_fields_by_user_id_and_uuid(self, user_id: int, uuid: str, desired_fields: List[str],
                                               check_deleted: bool = False, recursive: bool = False) -> RecordMap:
        self.desired_fields_error_handling(desired_fields=desired_fields, recursive=recursive)
        conditions = set_core_conditions(user_id=user_id, uuid=uuid, check_deleted=check_deleted)

        instance = self.filter_one_by_conditions(conditions=conditions, desired_fields=desired_fields)
        if instance:
            return RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="update")
        self.missing_checks(user_id=user_id, uuid=uuid)

    def get_children(self, user_id: int, parent_uuids: List[str], check_deleted: bool,
                     desired_fields: Optional[List[str]] = None) -> List[RecordMap]:
        child_model = self.model.get_child_model()
        query = self.session.query(child_model)

        if desired_fields:
            query = query.options(load_only(*desired_fields))

        query = query.filter(
            child_model.value.user_id == user_id,
            child_model.value.deleted == check_deleted,
            child_model.value.uuid.in_(
                self.session.query(
                    func.unnest(self.model.value.children)
                ).filter(self.model.value.uuid.in_(parent_uuids))
            )
        )
        children = query.all()

        return_record_maps = [
            RecordMap.from_model_instance(model=self.model, instance=child, operation_type="get")
            for child in children
        ]

        return return_record_maps

    def update_from_record_map(self, record_map: RecordMap, commit: bool = True) -> RecordMap:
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

        if commit:
            self.commit_or_rollback()
        return self.get_by_user_id_and_uuid(user_id=record_map.schema.user_id, uuid=record_map.schema.uuid)

    def delete(self, deletion_targets: List[Tuple[str, int]]) -> bool:
        if type(self.model) is ModelType.SITE:
            raise ValueError("Can't delete site - site is tied to the user.")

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
