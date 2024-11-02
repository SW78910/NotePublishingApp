"""This is the base dal from which all my other models inherit."""
from sqlalchemy.orm import Session, load_only, joinedload, aliased
from sqlalchemy import update, and_, func
from typing import List, Optional, Union, Tuple, Any
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.mixins.query_mixin import QueryMixin
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.database import dal


class BaseComponentsDAL(QueryMixin):
    """
    This is the base dal from which all models inherit. It allows you to read
    and write to the database through the RecordMap object.
    Please note - the create and update functions take in an already populated record map.
    """

    def __init__(self, model: str, session: Optional[Session] = None):
        self.session: Session = session or dal.session()
        self.model: ModelType = ModelType.instantiate_enum(table_type=model)

    def create(self, record_map: RecordMap) -> RecordMap:
        record_map.check_schema_presence(schema_type="create")
        if self.model is ModelType.SITE:
            if self.get_one_by_conditions(conditions=[("user_id", record_map.schema.user_id),
                                                      ("uuid", record_map.schema.uuid)]):
                raise ValueError("Can't create site - can only have one site per user.")

        instance = self.model.value(**record_map.schema.model_dump(mode="json"))
        self.session.add(instance)
        return RecordMap.from_model_instance(self.model, instance, operation_type="get")

    def get_one_by_conditions(self, conditions: List[Tuple[str, Any]]) -> RecordMap:
        conditions = self.check_core_get_conditions(conditions=conditions, model_type=self.model)

        instance = self.filter_one_by_conditions(conditions=conditions)
        if instance:
            return RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="get")
        conditions = dict(conditions)
        self.missing_checks(user_id=conditions.get("user_id"), uuid=conditions.get("uuid"))
    
    def get_all_by_conditions(self, conditions: List[Tuple[str, Any]]) -> List[RecordMap]:
        conditions = self.check_core_get_conditions(conditions=conditions, model_type=self.model)
        instances = self.filter_all_by_conditions(conditions=conditions)
        retrieved_results = []

        for instance in instances:
            retrieved_results.append(RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="get"))
        return retrieved_results

    def get_desired_fields_by_user_id_and_uuid(self, conditions: List[Tuple[str, Any]],
                                               desired_fields: List[str], recursive: bool = False) -> RecordMap:
        self.desired_fields_error_handling(desired_fields=desired_fields, recursive=recursive)
        conditions = self.check_core_get_conditions(conditions=conditions, model_type=self.model)

        instance = self.filter_one_by_conditions(conditions=conditions, desired_fields=desired_fields)
        if instance:
            return RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="update")
        conditions = dict(conditions)
        self.missing_checks(user_id=conditions.get("user_id"), uuid=conditions.get("uuid"))

    def get_children(self, user_id: int, child_uuids: List[str], conditions: List[Tuple[str, Any]],
                     desired_fields: Optional[List[str]] = None) -> List[RecordMap]:
        child_model = self.model.get_child_model()
        query = self.session.query(child_model.value)

        if desired_fields:
            attrs = []
            for field in desired_fields:
                attr = getattr(child_model.value, field, None)
                if attr is None:
                    raise ValueError(f"Field '{field}' is not an attribute of '{child_model.value.__name__}'.")
                attrs.append(attr)

            query = query.with_entities(*attrs)

        query = query.filter(
            child_model.value.user_id == user_id,
            child_model.value.uuid.in_(child_uuids)
        )

        if conditions:
            for field, value in conditions:
                if hasattr(child_model.value, field):
                    query = query.filter(getattr(child_model.value, field) == value)
                else:
                    raise ValueError(f"Wrong conditions field - {child_model.value} doesn't have the {field} attribute.")
        children = query.all()

        return_record_maps = []
        for child in children:
            if not desired_fields:
                return_record_maps.append(RecordMap.from_model_instance(model=child_model, instance=child,
                                                                        operation_type="get"))
            elif desired_fields:
                return_record_maps.append(RecordMap.from_model_instance(model=child_model, instance=child,
                                                                        operation_type="update"))

        return return_record_maps

    def get_trash(self, user_id: int) -> List[Tuple[str, RecordMap]]:
        """
        Retrieves deleted items where the parent is not deleted for a given model, for a given user.
        """
        # Checks
        if self.model == ModelType.SITE or self.model == ModelType.BLOCK:
            raise ValueError(f"The get_trash method isn't allowed on {self.model}.")

        # Define conditions for the current model
        conditions = {
            'deleted': True,
            'deleted_by_parent': False,
            'user_id': user_id
        }

        # Start building the query
        query = self.session.query(self.model.value).filter_by(**conditions)

        # Execute the query
        instances = query.all()

        # Create return list
        return_list = []
        for instance in instances:
            parent_model = self.model.get_parent_model()

            if parent_model != ModelType.SITE and instance.parent.deleted:
                continue

            if parent_model == ModelType.SITE:
                parent_title = instance.parent.properties['title']['rich_text']['text']['content']
            else:
                parent_title = instance.parent.properties['title']['rich_text']['text']['content']

            record_map = RecordMap.from_model_instance(
                model=self.model,
                instance=instance,
                operation_type="get"
            )
            return_list.append((parent_title, record_map))

        return return_list

    def update_from_record_map(self, record_map: RecordMap, return_get: bool = True,
                               set_to_none: Optional[List[str]] = None) -> Union[bool, RecordMap]:
        record_map.check_schema_presence(schema_type="update")
        update_dict = record_map.schema.model_dump(exclude={'user_id', 'uuid'}, exclude_none=True, mode="json")

        valid_fields = record_map.schema.__fields__.keys()
        if set_to_none:
            for field in set_to_none:
                if field in valid_fields:
                    update_dict[field] = None
                else:
                    raise ValueError(f"Field '{field}' is not a valid field on the model or schema")

        result = self.session.execute(
            update(self.model.value)
            .where(and_(self.model.value.uuid == record_map.schema.uuid,
                        self.model.value.user_id == record_map.schema.user_id))
            .values(**update_dict)
        )

        if result.rowcount == 0:
            self.missing_checks(user_id=record_map.schema.user_id, uuid=record_map.schema.uuid)
            return False
        elif result.rowcount > 1:
            raise ValueError(f"Multiple records updated: {result.rowcount}")

        if return_get:
            return self.get_one_by_conditions(conditions=[("user_id", record_map.schema.user_id),
                                                          ("uuid", record_map.schema.uuid)])
        return True

    # def delete(self, uuid: str, user_id: int) -> bool:
    #     if self.model is ModelType.SITE:
    #         raise ValueError("Can't delete site - site is tied to the user.")
    #
    #     instance = self.session.query(self.model.value).filter_by(uuid=uuid, user_id=user_id).first()
    #     if instance:
    #         if instance.deleted is False:
    #             raise ValueError(f"User: {user_id} isn't deleted. Soft delete before hard deleting.")
    #         self.session.delete(instance)
    #     else:
    #         raise ValueError(f"No {self.model.value.__name__} found with uuid {uuid}")
    #
    #     return True
