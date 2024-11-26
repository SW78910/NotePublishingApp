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
        conditions = self.check_core_get_all_conditions(conditions=conditions, model_type=self.model)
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

    def get_trash_in_space(self, user_id: int, space_uuid: str) -> List[Tuple[str, str, RecordMap]]:
        """
        Retrieves deleted pages or cards for a user within a specified space, ensuring that the items
        are not deleted by their parent and that their parent entities are not themselves deleted.
        This method supports `ModelType.PAGE` and `ModelType.CARD`.

        **Query Construction and Joins:**

        1. **Initialize the Base Query:**
           - Get the model class from `self.model.value` (either `Page` or `Card`).
           - Start a query on this model: `query = self.session.query(current_model)`.
           - Apply base conditions:
             - The item is deleted: `current_model.deleted == True`.
             - Not deleted by parent: `current_model.deleted_by_parent == False`.
             - Belongs to the user: `current_model.user_id == user_id`.

        2. **Model-Specific Joins and Conditions:**

           - **For `ModelType.PAGE`:**
             - Join the parent `Space` model using the `parent` relationship.
             - Ensure the parent space is not deleted: `parent_model.deleted == False`.
             - Filter pages within the specified space: `current_model.parent_uuid == space_uuid`.

           - **For `ModelType.CARD`:**
             - Join the parent `Page` model using `parent`.
             - Join the grandparent `Space` model from the parent `Page`.
             - Ensure the parent page and grandparent space are not deleted.
             - Filter cards whose parent pages belong to the specified space.

        **Understanding the Joins:**

        - **Why Join?**
          - To access attributes (`deleted` status) of parent models which are not directly available.
          - Joins bring related tables into the query, enabling conditions on parent attributes.

        - **Order of Operations:**
          - Perform joins before adding conditions that reference the joined models.
          - This ensures SQLAlchemy can resolve all references correctly.

        - **Dynamic Relationships:**
          - Use `getattr()` to access relationships (`parent`) dynamically based on `self.model`.
          - This avoids hardcoding model names and keeps the method flexible.
        """
        # Checks
        if self.model not in [ModelType.PAGE, ModelType.CARD]:
            raise ValueError(f"The get_trash method isn't allowed on {self.model}.")

        # Preset some crucial variables
        current_model = self.model.value
        query = self.session.query(current_model)
        conditions = [
            current_model.deleted == True,
            current_model.deleted_by_parent == False,
            current_model.user_id == user_id,
        ]

        # Add to query depending on model
        if self.model == ModelType.PAGE:
            parent_rel = getattr(current_model, 'parent')
            parent_model = parent_rel.property.mapper.class_
            query = query.join(parent_rel)

            conditions.append(parent_model.deleted == False)
            conditions.append(current_model.parent_uuid == space_uuid)

        elif self.model == ModelType.CARD:
            parent_rel = getattr(current_model, 'parent')
            parent_model = parent_rel.property.mapper.class_
            query = query.join(parent_rel)

            grandparent_rel = getattr(parent_model, 'parent')
            grandparent_model = grandparent_rel.property.mapper.class_
            query = query.join(grandparent_rel)

            conditions.extend([
                parent_model.deleted == False,
                grandparent_model.deleted == False,
                parent_model.parent_uuid == space_uuid
            ])

        instances = query.filter(*conditions).all()

        # Create return list
        return_list = []
        for instance in instances:
            record_map = RecordMap.from_model_instance(
                model=self.model,
                instance=instance,
                operation_type="get"
            )

            parent_title = instance.parent.properties['title']['rich_text']['text']['content']
            return_list.append((self.model.to_str(), parent_title, record_map))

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
