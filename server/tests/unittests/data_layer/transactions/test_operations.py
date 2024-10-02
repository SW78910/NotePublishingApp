import unittest
from pydantic import ValidationError
from data_layer.transactions.operations import (
    OperationVariants, BaseUpdateOperation, SetOperation,
    ListInsertOperation, ListRemoveOperation, ChildCreateOperation,
    CreateOperation, GetIndividualOperation, GetRecursiveOperation,
    SetDeletedRecursiveOperation, HardDeleteOperation, parse_operation
)
from data_layer.models.helper_functions.components.core_models.model_mapping import ModelType
from data_layer.schemas.components.models.models import CreateSiteSchema, UpdateSiteSchema
from data_layer.schemas.components.properties.rich_text import RichTextObject, Text, Annotations, RichTextTypeEnum
from data_layer.schemas.components.properties.site_properties import TitleProperty, BioProperty, SiteProperties


class TestOperationVariants(unittest.TestCase):
    def test_instantiate_enum(self):
        self.assertEqual(OperationVariants.instantiate_enum("CREATE"), OperationVariants.Create)
        self.assertEqual(OperationVariants.instantiate_enum("SET"), OperationVariants.Set)
        self.assertEqual(OperationVariants.instantiate_enum("LIST_INSERT"), OperationVariants.ListInsert)
        self.assertEqual(OperationVariants.instantiate_enum("LIST_REMOVE"), OperationVariants.ListRemove)
        self.assertEqual(OperationVariants.instantiate_enum("GET_INDIVIDUAL"), OperationVariants.GetIndividual)
        self.assertEqual(OperationVariants.instantiate_enum("GET_RECURSIVE"), OperationVariants.GetRecursive)
        self.assertEqual(OperationVariants.instantiate_enum("SET_DELETED_RECURSIVE"), OperationVariants.SetDeletedRecursive)
        self.assertEqual(OperationVariants.instantiate_enum("HARD_DELETE"), OperationVariants.HardDelete)
        with self.assertRaises(ValueError):
            OperationVariants.instantiate_enum("INVALID")


class TestUpdateOperations(unittest.TestCase):
    def test_base_update_operation_valid(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_key"],
            "value": "test_value"
        }
        operation = BaseUpdateOperation(**valid_data)
        self.assertEqual(operation.table, "test_table")
        self.assertEqual(operation.uuid, "test_uuid")
        self.assertEqual(operation.user_id, 1)
        self.assertEqual(operation.key, ["valid_key"])
        self.assertEqual(operation.value, "test_value")

    def test_base_update_operation_invalid_key(self):
        invalid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["deleted", "some_key"],
            "value": "test_value"
        }
        with self.assertRaises(ValidationError) as context:
            BaseUpdateOperation(**invalid_data)
        self.assertIn("The first element of 'key' cannot be 'deleted'", str(context.exception))

    def test_base_update_operation_extra_fields(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_key"],
            "value": "test_value",
            "extra_field": "not_allowed"
        }
        with self.assertRaises(ValidationError) as context:
            BaseUpdateOperation(**valid_data)

    def test_set_operation(self):
        valid_data = {
            "type": OperationVariants.Set,
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_key"],
            "value": "test_value"
        }
        operation = SetOperation(**valid_data)
        self.assertEqual(operation.type, OperationVariants.Set)
        self.assertEqual(operation.key, ["valid_key"])

    def test_set_operation_invalid_extra_fields(self):
        valid_data = {
            "type": OperationVariants.Set,
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_key"],
            "value": "test_value",
            "extra_field": "not_allowed"
        }
        with self.assertRaises(ValidationError):
            SetOperation(**valid_data)

    def test_list_insert_operation(self):
        valid_data = {
            "type": OperationVariants.ListInsert,
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_list"],
            "value": "test_value",
            "where": "append"
        }
        operation = ListInsertOperation(**valid_data)
        self.assertEqual(operation.type, OperationVariants.ListInsert)
        self.assertEqual(operation.where, "append")

    def test_list_insert_invalid_extra_fields(self):
        invalid_data = {
            "type": OperationVariants.ListInsert,
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_list"],
            "value": "test_value",
            "where": "append",
            "extra": "extra"
        }
        with self.assertRaises(ValidationError):
            SetOperation(**invalid_data)

    def test_list_insert_operation_invalid_where(self):
        invalid_data = {
            "type": OperationVariants.ListInsert,
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_list"],
            "value": "test_value",
            "where": "invalid_position"
        }
        with self.assertRaises(ValidationError):
            ListInsertOperation(**invalid_data)

    def test_list_remove_operation(self):
        valid_data = {
            "type": OperationVariants.ListRemove,
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_list"],
            "value": "test_value"
        }
        operation = ListRemoveOperation(**valid_data)
        self.assertEqual(operation.type, OperationVariants.ListRemove)

    def test_list_remove_operation_extra_fields(self):
        valid_data = {
            "type": OperationVariants.ListRemove,
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_list"],
            "value": "test_value",
            "extra_field": "not_allowed"
        }
        with self.assertRaises(ValidationError):
            ListRemoveOperation(**valid_data)


class TestChildCreateOperation(unittest.TestCase):
    def setUp(self):
        # Create a valid CreateSiteSchema instance
        self.title_property = TitleProperty(
            rich_text=RichTextObject(
                rich_text_type=RichTextTypeEnum.TEXT_TYPE,
                text=Text(content="Site Title"),
                annotations=Annotations(
                    bold=True, italics=False, underline=False, text_size=16
                )
            )
        )
        self.bio_property = BioProperty(
            rich_text=RichTextObject(
                rich_text_type=RichTextTypeEnum.TEXT_TYPE,
                text=Text(content="Site Bio"),
                annotations=Annotations(
                    bold=False, italics=True, underline=False, text_size=12
                )
            )
        )
        self.site_properties = SiteProperties(
            title=self.title_property,
            bio=self.bio_property
        )
        self.create_site_schema = CreateSiteSchema(
            uuid="uuid",
            user_id=1,
            children=["child_uuid"],
            properties=self.site_properties
        )

    def test_valid_child_create_operation_with_instance(self):
        valid_data = {
            "table": "site",
            "child": self.create_site_schema
        }
        operation = ChildCreateOperation(**valid_data)
        self.assertEqual(operation.table, "site")
        self.assertIsInstance(operation.child, CreateSiteSchema)

    def test_valid_child_create_operation_with_dict(self):
        valid_data = {
            "table": "site",
            "child": self.create_site_schema.model_dump()
        }
        operation = ChildCreateOperation(**valid_data)
        self.assertEqual(operation.table, "site")
        self.assertIsInstance(operation.child, CreateSiteSchema)

    def test_child_create_operation_invalid_table(self):
        invalid_data = {
            "table": "invalid_table",
            "child": self.create_site_schema
        }
        with self.assertRaises(ValueError) as context:
            ChildCreateOperation(**invalid_data)
        self.assertIn("Invalid table name: invalid_table", str(context.exception))

    def test_child_create_operation_invalid_child_data(self):
        invalid_child = {"invalid": "data"}
        invalid_data = {
            "table": "site",
            "child": invalid_child
        }
        with self.assertRaises(ValueError) as context:
            ChildCreateOperation(**invalid_data)
        self.assertIn("Invalid child data for site", str(context.exception))

    def test_child_create_operation_extra_fields(self):
        valid_data = {
            "table": "site",
            "child": self.create_site_schema,
            "extra_field": "not_allowed"
        }
        with self.assertRaises(ValidationError):
            ChildCreateOperation(**valid_data)


class TestCreateOperation(unittest.TestCase):
    def setUp(self):
        # Set up a valid ChildCreateOperation
        self.child_create_operation = ChildCreateOperation(
            table="site",
            child=CreateSiteSchema(
                uuid="uuid",
                user_id=1,
                children=[],
                properties=SiteProperties(
                    title=TitleProperty(
                        rich_text=RichTextObject(
                            rich_text_type=RichTextTypeEnum.TEXT_TYPE,
                            text=Text(content="Site Title"),
                            annotations=Annotations(
                                bold=False, italics=False, underline=False, text_size=12
                            )
                        )
                    ),
                    bio=BioProperty(
                        rich_text=RichTextObject(
                            rich_text_type=RichTextTypeEnum.TEXT_TYPE,
                            text=Text(content="Site Bio"),
                            annotations=Annotations(
                                bold=False, italics=False, underline=False, text_size=12
                            )
                        )
                    )
                )
            )
        )
        # Set up a valid ListInsertOperation
        self.parent_list_insert_operation = ListInsertOperation(
            type=OperationVariants.ListInsert,
            table="parent_table",
            uuid="parent_uuid",
            user_id=1,
            key=["children"],
            value="child_uuid",
            where="append"
        )

    def test_valid_create_operation(self):
        valid_data = {
            "child": self.child_create_operation,
            "parent": self.parent_list_insert_operation,
            "type": OperationVariants.Create
        }
        operation = CreateOperation(**valid_data)
        self.assertIsInstance(operation.child, ChildCreateOperation)
        self.assertIsInstance(operation.parent, ListInsertOperation)

    def test_create_operation_invalid_parent_key(self):
        invalid_parent = ListInsertOperation(
            type=OperationVariants.ListInsert,
            table="parent_table",
            uuid="parent_uuid",
            user_id=1,
            key=["invalid_key"],
            value="child_uuid",
            where="append"
        )
        invalid_data = {
            "child": self.child_create_operation,
            "parent": invalid_parent,
            "type": OperationVariants.Create
        }
        with self.assertRaises(ValueError) as context:
            CreateOperation(**invalid_data)
        self.assertIn("The first element of 'key' in parent ListInsertOperation must be 'children'", str(context.exception))

    def test_create_operation_extra_fields(self):
        valid_data = {
            "child": self.child_create_operation,
            "parent": self.parent_list_insert_operation,
            "type": OperationVariants.Create,
            "extra_field": "not_allowed"
        }
        with self.assertRaises(ValidationError):
            CreateOperation(**valid_data)


class TestGetIndividualOperation(unittest.TestCase):
    def test_valid_get_individual_operation(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "conditions": [("deleted", False)],
            "type": OperationVariants.GetIndividual
        }
        operation = GetIndividualOperation(**valid_data)
        self.assertEqual(operation.table, "test_table")
        self.assertEqual(operation.conditions, [("deleted", False)])

    def test_get_individual_operation_missing_conditions(self):
        invalid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "conditions": [],
            "type": OperationVariants.GetIndividual
        }
        with self.assertRaises(ValidationError):
            GetIndividualOperation(**invalid_data)

    def test_get_individual_operation_extra_fields(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "conditions": [("deleted", False)],
            "type": OperationVariants.GetIndividual,
            "extra_field": "not_allowed"
        }
        with self.assertRaises(ValidationError):
            GetIndividualOperation(**valid_data)


class TestGetRecursiveOperation(unittest.TestCase):
    def test_valid_get_recursive_operation(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "conditions": [("deleted", False)],
            "type": OperationVariants.GetRecursive,
            "break_point": None
        }
        operation = GetRecursiveOperation(**valid_data)
        self.assertEqual(operation.table, "test_table")
        self.assertEqual(operation.break_point, None)

    def test_get_recursive_operation_with_break_point(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "conditions": [("deleted", False)],
            "type": OperationVariants.GetRecursive,
            "break_point": ModelType.PAGE
        }
        operation = GetRecursiveOperation(**valid_data)
        self.assertEqual(operation.break_point, ModelType.PAGE)

    def test_get_recursive_operation_missing_conditions(self):
        invalid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "conditions": [],
            "type": OperationVariants.GetRecursive
        }
        with self.assertRaises(ValidationError):
            GetRecursiveOperation(**invalid_data)

    def test_get_recursive_operation_extra_fields(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "conditions": [("deleted", False)],
            "type": OperationVariants.GetRecursive,
            "extra_field": "not_allowed"
        }
        with self.assertRaises(ValidationError):
            GetRecursiveOperation(**valid_data)


class TestSetDeletedRecursiveOperation(unittest.TestCase):
    def test_valid_set_deleted_recursive_operation(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "value": True,
            "type": OperationVariants.SetDeletedRecursive
        }
        operation = SetDeletedRecursiveOperation(**valid_data)
        self.assertEqual(operation.value, True)

    def test_set_deleted_recursive_operation_missing_value(self):
        invalid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "type": OperationVariants.SetDeletedRecursive
        }
        with self.assertRaises(ValidationError):
            SetDeletedRecursiveOperation(**invalid_data)

    def test_set_deleted_recursive_operation_extra_fields(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "value": False,
            "type": OperationVariants.SetDeletedRecursive,
            "extra_field": "not_allowed"
        }
        with self.assertRaises(ValidationError):
            SetDeletedRecursiveOperation(**valid_data)


class TestHardDeleteOperation(unittest.TestCase):
    def test_valid_hard_delete_operation(self):
        valid_data = {
            "table": "test_table",
            "deletion_targets": [("uuid1", 1), ("uuid2", 2)],
            "type": OperationVariants.HardDelete
        }
        operation = HardDeleteOperation(**valid_data)
        self.assertEqual(len(operation.deletion_targets), 2)

    def test_hard_delete_operation_empty_deletion_targets(self):
        invalid_data = {
            "table": "test_table",
            "deletion_targets": [],
            "type": OperationVariants.HardDelete
        }
        with self.assertRaises(ValidationError):
            HardDeleteOperation(**invalid_data)

    def test_hard_delete_operation_extra_fields(self):
        valid_data = {
            "table": "test_table",
            "deletion_targets": [("uuid1", 1)],
            "type": OperationVariants.HardDelete,
            "extra_field": "not_allowed"
        }
        with self.assertRaises(ValidationError):
            HardDeleteOperation(**valid_data)


class TestParseOperation(unittest.TestCase):
    def test_parse_set_operation(self):
        data = {
            "type": "set",
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_key"],
            "value": "test_value"
        }
        operation = parse_operation(data)
        self.assertIsInstance(operation, SetOperation)
        self.assertEqual(operation.type, OperationVariants.Set)

    def test_parse_list_insert_operation(self):
        data = {
            "type": "list_insert",
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_list"],
            "value": "test_value",
            "where": "append"
        }
        operation = parse_operation(data)
        self.assertIsInstance(operation, ListInsertOperation)
        self.assertEqual(operation.type, OperationVariants.ListInsert)

    def test_parse_create_operation(self):
        data = {
            "type": "create",
            "child": {
                "table": "site",
                "child": {
                    "uuid": "child_uuid",
                    "user_id": 1,
                    "children": [],
                    "properties": {
                        "title": {
                            "rich_text": {
                                "rich_text_type": "text",
                                "text": {"content": "Site Title"},
                                "annotations": {
                                    "bold": False,
                                    "italics": False,
                                    "underline": False,
                                    "text_size": 12
                                }
                            }
                        },
                        "bio": {
                            "rich_text": {
                                "rich_text_type": "text",
                                "text": {"content": "Site Bio"},
                                "annotations": {
                                    "bold": False,
                                    "italics": False,
                                    "underline": False,
                                    "text_size": 12
                                }
                            }
                        }
                    }
                }
            },
            "parent": {
                "type": "list_insert",
                "table": "parent_table",
                "uuid": "parent_uuid",
                "user_id": 1,
                "key": ["children"],
                "value": "child_uuid",
                "where": "append"
            }
        }
        operation = parse_operation(data)
        self.assertIsInstance(operation, CreateOperation)
        self.assertIsInstance(operation.child.child, CreateSiteSchema)

    def test_parse_invalid_operation_type(self):
        data = {
            "type": "invalid_type"
        }
        with self.assertRaises(ValueError) as context:
            parse_operation(data)
        self.assertIn("'invalid_type' is not a valid operation type.", str(context.exception))


if __name__ == '__main__':
    unittest.main()