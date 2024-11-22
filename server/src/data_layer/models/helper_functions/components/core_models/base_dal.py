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
    This is the base dal from which all models inherit. It allows you to read and write to the database through the
    RecordMap object. Please note - the create and update functions take in an already populated record map. The
    QueryMixin allows us to use methods from the query mixin throughout the class.

    Crucially, all get methods, and the get call in update throw an error if an instance isn't found in the db. It's
    only the get site call in create, get_children and get_trash which allow for optional instance return.
    """

    def __init__(self, model: str, session: Optional[Session] = None):
        """
        The constructor for the BaseComponentsDal class.
        """
        self.session: Session = session or dal.session()
        self.model: ModelType = ModelType.instantiate_enum(table_type=model)

    def create(self, record_map: RecordMap, return_get: bool = True) -> Union[bool, RecordMap]:
        """
        This is the create method which creates a database item. If the model is site, it checks to ensure there isn't
        already a site for that user as each user can have only one site.
        """
        record_map.check_schema_presence(schema_type="create")
        if self.model is ModelType.SITE:
            result = self.session.query(self.model.value).filter_by(user_id=record_map.schema.user_id).all()
            if len(result) > 0:
                raise ValueError("Can't create site - can only have one site per user.")

        instance = self.model.value(**record_map.schema.model_dump(mode="json"))
        self.session.add(instance)

        if return_get:
            return RecordMap.from_model_instance(self.model, instance, operation_type="get")
        return True

    def get_one_by_conditions(self, conditions: List[Tuple[str, Any]]) -> RecordMap:
        """
        This method gets a component with a list of conditions. The first item of each tuple denotes the model field,
        and the second the value for that field for the condition to pass. This method returns only one item. Before
        we initiate the get call, we also check the conditions using a QueryMixin method.
        """
        conditions = self.check_core_get_conditions(conditions=conditions, model_type=self.model)

        instance = self.filter_one_by_conditions(conditions=conditions)
        if instance:
            return RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="get")
        conditions = dict(conditions)
        self.missing_checks(user_id=conditions.get("user_id"), uuid=conditions.get("uuid"))
    
    def get_all_by_conditions(self, conditions: List[Tuple[str, Any]]) -> List[RecordMap]:
        """
        This method gets all items in the database that satisfy a list of conditions. Before
        we initiate the get call, we also check the conditions using a QueryMixin method.
        """
        conditions = self.check_core_get_conditions(conditions=conditions, model_type=self.model)
        instances = self.filter_all_by_conditions(conditions=conditions)
        retrieved_results = []

        for instance in instances:
            retrieved_results.append(RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="get"))
        return retrieved_results

    def get_desired_fields_by_user_id_and_uuid(self, conditions: List[Tuple[str, Any]],
                                               desired_fields: List[str], recursive: bool = False) -> RecordMap:
        """
        This get method gets one item in the db by the user id and uuid of that item. However, it also takes in a list
        of desired fields, meaning that it returns only some of the columns from the model instance. Before we initiate
        the get call, we also check the conditions using a QueryMixin method.
        """
        self.desired_fields_error_handling(desired_fields=desired_fields, recursive=recursive)
        conditions = self.check_core_get_conditions(conditions=conditions, model_type=self.model)

        instance = self.filter_one_by_conditions(conditions=conditions, desired_fields=desired_fields)
        if instance:
            return RecordMap.from_model_instance(model=self.model, instance=instance, operation_type="update")
        conditions = dict(conditions)
        self.missing_checks(user_id=conditions.get("user_id"), uuid=conditions.get("uuid"))

    def get_children(self, user_id: int, child_uuids: List[str], conditions: List[Tuple[str, Any]],
                     desired_fields: Optional[List[str]] = None) -> List[RecordMap]:
        """
        This method gets all the children for a component. At the point this method is called, 'self.model' is the
        parent model, not the child model we're trying to query. With this in mind, we pass in a list of uuids which
        represent the children we're trying to query, the conditions for the query, and the desired fields for the
        instances we retrieve.

        If desired fields are present, we return an update schema representing the instances partial fields. If the
        desired fields aren't present, we just return get schemas.
        """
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

    def get_trash(self, user_id: int, parent_uuid: Optional[str] = None) \
            -> Union[List[Tuple[str, str, RecordMap]], List[Tuple[str, RecordMap]]]:
        """
        Retrieves deleted items where the parent is not deleted for a given model, for a given user. This is essentially
        the user's trash, and is only available if 'self.model' is site or block.

        The optional parent_uuid can subset and check for deleted items only with a given parent_uuid. This is easy as
        get_trash doesn't work on block or site, and only works on models with a parent_uuid field.

        We then return the parent path if the model is card or page. Built into this is the assumption we either get
        the trash within a space, or just the deleted spaces.

        We also check to ensure that the parent isn't deleted if this isn't getting the trash within spaces. Built into
        this logic is the assumption you won't be getting the trash within a space if that space is deleted.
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

        if parent_uuid:
            conditions['parent_uuid'] = parent_uuid

        # Start building the query
        query = self.session.query(self.model.value).filter_by(**conditions)

        # Execute the query
        instances = query.all()

        # Create return list
        return_list = []
        for instance in instances:
            if self.model != ModelType.SPACE and instance.parent.deleted:
                continue

            record_map = RecordMap.from_model_instance(
                model=self.model,
                instance=instance,
                operation_type="get"
            )

            if self.model != ModelType.SPACE:
                parent_title = instance.parent.properties['title']['rich_text']['text']['content']
                return_list.append((self.model.to_str(), parent_title, record_map))
            else:
                return_list.append((self.model.to_str(), record_map))

        return return_list

    def update_from_record_map(self, record_map: RecordMap, version_pre_change: int, return_get: bool = True,
                               set_to_none: Optional[List[str]] = None) -> Union[bool, RecordMap]:
        """
        This method updates the database from a record map. We pass in an update record map, which has the values we're
        trying to update. The return get param tells us if we want to return a bool or the get record map representing
        the updated database instance. If we pass in set_to_none, this allows us to update fields as none.

        We also pass in the version pre the change. We ensure that the instance we're overwriting in the db has the
        same version. If not, we call missing_checks with the version pre change.
        """
        record_map.check_schema_presence(schema_type="update")
        update_dict = record_map.schema.model_dump(exclude={'user_id', 'uuid'}, exclude_none=True, mode="json")

        valid_fields = record_map.schema.__fields__.keys()
        if set_to_none:
            for field in set_to_none:
                if field in valid_fields:
                    update_dict[field] = None
                else:
                    raise ValueError(f"Field '{field}' in set_to_none list is not a valid field on the model or schema")

        result = self.session.execute(
            update(self.model.value)
            .where(and_(self.model.value.uuid == record_map.schema.uuid,
                        self.model.value.user_id == record_map.schema.user_id,
                        self.model.value.version == version_pre_change))
            .values(**update_dict)
        )

        if result.rowcount == 0:
            self.missing_checks(user_id=record_map.schema.user_id, uuid=record_map.schema.uuid,
                                version_pre_change=version_pre_change)
            return False
        elif result.rowcount > 1:
            raise ValueError(f"Multiple records updated: {result.rowcount}")

        if return_get:
            return self.get_one_by_conditions(conditions=[("user_id", record_map.schema.user_id),
                                                          ("uuid", record_map.schema.uuid)])

        return True

    def hard_delete(self, uuid: str, user_id: int) -> bool:
        if self.model == ModelType.SITE:
            raise ValueError("Can't delete site - site is tied to the user.")

        instance = self.session.query(self.model.value).filter_by(uuid=uuid, user_id=user_id).first()
        if instance:
            if instance.deleted is False:
                raise ValueError(f"Component with uuid: {uuid} isn't deleted. Soft delete before hard deleting.")
            self.session.delete(instance)
        else:
            raise ValueError(f"No {self.model.value.__name__} found with uuid {uuid}")

        return True
