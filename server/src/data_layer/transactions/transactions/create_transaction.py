"""Defines the transaction for creating a component."""
from data_layer.transactions.operations import CreateOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.transactions.transactions.list_insert_transaction import ListInsertTransaction
from sqlalchemy.orm import Session


class CreateTransaction:
    """
    This is the CreateTransaction - which is responsible for creating a component.
    """

    def __init__(self, operation: CreateOperation, session: Session):
        """
        Constructor for the CreateTransaction class.
        """
        self.operation: CreateOperation = operation
        self.session: Session = session

    def apply_create_operation(self) -> bool:
        """
        Does the create operation. There are 2 parts - there's creating the child then changing the children value on
        the parent. We use the same session across both.
        """
        parent_table = ModelType.instantiate_enum(table_type=self.operation.parent.table)
        child_table = self.operation.child.table
        if parent_table.get_child_model().to_str() != child_table:
            raise ValueError(f"Child and parent aren't in correct hierarchy - Can't add uuid of {child_table} instance "
                             f"to children field on {parent_table.to_str()}")

        db = BaseComponentsDAL(model=self.operation.child.table, session=self.session)

        child_record_map = RecordMap(model=db.model)
        child_record_map.populate_from_schema(schema=self.operation.child.child, operation_type="create")
        create_operation_result = db.create(record_map=child_record_map, return_get=False)

        list_insert_transaction = ListInsertTransaction(operation=self.operation.parent, session=self.session)
        list_operation_result = list_insert_transaction.apply_list_insert_operation()

        if not create_operation_result and list_operation_result:
            raise ValueError("Unknown silent error during create operation.")

        return create_operation_result
