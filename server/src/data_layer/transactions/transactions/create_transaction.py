from data_layer.transactions.operations import CreateOperation
from data_layer.record_map.record_map import RecordMap
from data_layer.models.helper_functions.components.core_models.base_dal import BaseComponentsDAL
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.transactions.transactions.list_insert_transaction import ListInsertTransaction


class CreateTransaction:

    def __int__(self, operation: CreateOperation, commit: bool):
        self.operation: CreateOperation = operation
        self.commit: bool = commit

    def apply_create_operation(self) -> RecordMap:
        parent_table = ModelType.instantiate_enum(table_type=self.operation.parent.table)
        child_table = self.operation.child.table
        if parent_table.get_child_model().to_str() != child_table:
            raise ValueError(f"Child and parent aren't in correct hierarchy - Can't add uuid of {child_table} instance "
                             f"to children field on {parent_table.to_str()}")

        db = BaseComponentsDAL(model=self.operation.child.table)

        child_record_map = RecordMap(model=db.model.value)
        child_record_map.populate(data=self.operation.child.child.model_dump(), operation_type="create")
        new_child_record_map = db.create(record_map=child_record_map, commit=False)

        list_insert_transaction = ListInsertTransaction(operation=self.operation.parent, commit=self.commit)
        list_insert_transaction.apply_list_insert_operation()

        return new_child_record_map
