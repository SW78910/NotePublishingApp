import unittest
from pydantic import ValidationError
from data_layer.transactions.operations import (
    OperationVariants, BaseUpdateOperation, SetOperation,
    ListInsertOperation, ListRemoveOperation, ChildCreateOperation,
    CreateOperation, GetIndividualOperation, GetRecursiveOperation,
    SoftDeleteOperation, HardDeleteOperation, parse_operation
)
from data_layer.schemas.components.models.model_schema_mapping import CreateSchemas
from data_layer.models.helper_functions.components.model_mapping import ModelType
from data_layer.schemas.components.models.models import CreateSiteSchema, UpdateSiteSchema
from data_layer.schemas.components.properties.rich_text import RichTextObject, Text, Annotations, RichTextTypeEnum
from data_layer.schemas.components.properties.site_properties import TitleProperty, BioProperty, SiteProperties


class TestOperationVariants(unittest.TestCase):
    def test_instantiate_enum(self):
        self.assertEqual(OperationVariants.instantiate_enum("CREATE"), OperationVariants.Create)
        self.assertEqual(OperationVariants.instantiate_enum("SET"), OperationVariants.Set)
        with self.assertRaises(ValueError):
            OperationVariants.instantiate_enum("INVALID")


class TestUpdateOperations(unittest.TestCase):
    def test_base_update_operation(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_key"],
            "value": "test_value"
        }
        operation = BaseUpdateOperation(**valid_data)
        self.assertEqual(operation.table, "test_table")

        with self.assertRaises(ValidationError):
            BaseUpdateOperation(**{**valid_data, "key": ["deleted"]})

        with self.assertRaises(ValidationError):
            BaseUpdateOperation(**{**valid_data, "extra_field": "not_allowed"})

    def test_set_operation(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_key"],
            "value": "test_value",
            "type": OperationVariants.Set
        }
        operation = SetOperation(**valid_data)
        self.assertEqual(operation.type, OperationVariants.Set)

        with self.assertRaises(ValidationError):
            SetOperation(**{**valid_data, "extra_field": "not_allowed"})

    def test_list_insert_operation(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_key"],
            "value": "test_value",
            "where": "append",
            "type": OperationVariants.ListInsert
        }
        operation = ListInsertOperation(**valid_data)
        self.assertEqual(operation.where, "append")

        with self.assertRaises(ValidationError):
            ListInsertOperation(**{**valid_data, "extra_field": "not_allowed"})

    def test_list_remove_operation(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "key": ["valid_key"],
            "value": "test_value",
            "type": OperationVariants.ListRemove
        }
        operation = ListRemoveOperation(**valid_data)
        self.assertEqual(operation.type, OperationVariants.ListRemove)

        with self.assertRaises(ValidationError):
            ListRemoveOperation(**{**valid_data, "extra_field": "not_allowed"})


class TestCreateOperation(unittest.TestCase):
    def setUp(self):
        self.title_property = TitleProperty(
            rich_text=RichTextObject(
                rich_text_type=RichTextTypeEnum.TEXT_TYPE,
                text=Text(content='Site Title'),
                annotations=Annotations(
                    bold=True, italics=False, underline=False, text_size=16
                )
            )
        )
        self.bio_property = BioProperty(
            rich_text=RichTextObject(
                rich_text_type=RichTextTypeEnum.TEXT_TYPE,
                text=Text(content='Site Bio'),
                annotations=Annotations(
                    bold=False, italics=True, underline=False, text_size=12
                )
            )
        )
        self.site_properties = SiteProperties(
            title=self.title_property,
            bio=self.bio_property
        )
        self.create_schema = CreateSiteSchema(
            uuid="uuid",
            user_id=1,
            children=["child"],
            properties=self.site_properties
        )
        self.get_schema = UpdateSiteSchema(
            uuid="uuid",
            user_id=1,
            children=["child"]
        )

    def test_valid_child_create_operation_with_instance(self):
        valid_data = {
            "table": "site",
            "child": self.create_schema
        }
        operation = ChildCreateOperation(**valid_data)
        self.assertEqual(operation.table, "site")
        self.assertIsInstance(operation.child, CreateSiteSchema)

    def test_valid_child_create_operation_with_dict(self):
        create_schema_dict = self.create_schema.model_dump()
        valid_data = {
            "table": "site",
            "child": create_schema_dict
        }
        operation = ChildCreateOperation(**valid_data)
        self.assertEqual(operation.table, "site")
        self.assertIsInstance(operation.child, CreateSiteSchema)

    def test_child_create_operation_no_extra_fields(self):
        with self.assertRaises(ValidationError):
            ChildCreateOperation(table="site", child=self.create_schema, extra_field="not_allowed")

    def test_child_create_operation_with_wrong_schema_type(self):
        invalid_data = {
            "table": "site",
            "child": self.get_schema
        }
        with self.assertRaises(ValueError):
            ChildCreateOperation(**invalid_data)

    def test_child_create_operation_with_invalid_table(self):
        invalid_data = {
            "table": "invalid_table",
            "child": self.create_schema
        }
        with self.assertRaises(ValueError):
            ChildCreateOperation(**invalid_data)

    def test_child_create_operation_with_invalid_dict(self):
        invalid_data = {
            "table": "site",
            "child": {"invalid": "data"}
        }
        with self.assertRaises(ValueError):
            ChildCreateOperation(**invalid_data)

    def test_valid_create_operation(self):
        valid_data = {
            "child": {
                "table": "site",
                "child": self.create_schema
            },
            "parent": {
                "table": "parent_table",
                "uuid": "parent_uuid",
                "user_id": 1,
                "key": ["children"],
                "value": "child_value",
                "where": "append",
                "type": OperationVariants.ListInsert
            }
        }
        operation = CreateOperation(**valid_data)
        self.assertEqual(operation.child.table, "site")
        self.assertEqual(operation.child.child, self.create_schema)

    def test_create_operation_invalid_parent_key(self):
        invalid_data = {
            "child": {
                "table": "site",
                "child": self.create_schema
            },
            "parent": {
                "table": "parent_table",
                "uuid": "parent_uuid",
                "user_id": 1,
                "key": ["invalid"],
                "value": "child_value",
                "where": "append",
                "type": OperationVariants.ListInsert
            }
        }
        with self.assertRaises(ValueError):
            CreateOperation(**invalid_data)

    def test_create_operation_no_extra_fields(self):
        valid_data = {
            "child": {
                "table": "site",
                "child": self.create_schema
            },
            "parent": {
                "table": "parent_table",
                "uuid": "parent_uuid",
                "user_id": 1,
                "key": ["children"],
                "value": "child_value",
                "where": "append",
                "type": OperationVariants.ListInsert
            }
        }
        with self.assertRaises(ValidationError):
            CreateOperation(**{**valid_data, "extra_field": "not_allowed"})


class TestGetIndividualOperation(unittest.TestCase):
    def test_valid_creation(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "type": OperationVariants.GetIndividual
        }
        operation = GetIndividualOperation(**valid_data)
        self.assertEqual(operation.check_deleted, False)

    def test_no_extra_fields(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "type": OperationVariants.GetIndividual
        }
        with self.assertRaises(ValidationError):
            GetIndividualOperation(**{**valid_data, "extra_field": "not_allowed"})


class TestGetRecursiveOperation(unittest.TestCase):
    def test_valid_creation(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "type": OperationVariants.GetRecursive,
            "break_point": ModelType.BLOCK
        }
        operation = GetRecursiveOperation(**valid_data)
        self.assertEqual(operation.break_point, ModelType.BLOCK)

    def test_no_extra_fields(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "type": OperationVariants.GetRecursive,
            "break_point": ModelType.BLOCK
        }
        with self.assertRaises(ValidationError):
            GetRecursiveOperation(**{**valid_data, "extra_field": "not_allowed"})


class TestSoftDeleteOperation(unittest.TestCase):
    def test_valid_creation(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "type": OperationVariants.SoftDelete
        }
        operation = SoftDeleteOperation(**valid_data)
        self.assertEqual(operation.type, OperationVariants.SoftDelete)

    def test_no_extra_fields(self):
        valid_data = {
            "table": "test_table",
            "uuid": "test_uuid",
            "user_id": 1,
            "type": OperationVariants.SoftDelete
        }
        with self.assertRaises(ValidationError):
            SoftDeleteOperation(**{**valid_data, "extra_field": "not_allowed"})


class TestHardDeleteOperation(unittest.TestCase):
    def test_valid_creation(self):
        valid_data = {
            "table": "test_table",
            "deletion_targets": [("uuid1", 1), ("uuid2", 2)],
            "type": OperationVariants.HardDelete
        }
        operation = HardDeleteOperation(**valid_data)
        self.assertEqual(len(operation.deletion_targets), 2)

    def test_invalid_deletion_targets(self):
        invalid_data = {
            "table": "test_table",
            "deletion_targets": [],
            "type": OperationVariants.HardDelete
        }
        with self.assertRaises(ValidationError):
            HardDeleteOperation(**invalid_data)

    def test_no_extra_fields(self):
        valid_data = {
            "table": "test_table",
            "deletion_targets": [("uuid1", 1), ("uuid2", 2)],
            "type": OperationVariants.HardDelete
        }
        with self.assertRaises(ValidationError):
            HardDeleteOperation(**{**valid_data, "extra_field": "not_allowed"})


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
            "key": ["valid_key"],
            "value": "test_value",
            "where": "append"
        }
        operation = parse_operation(data)
        self.assertIsInstance(operation, ListInsertOperation)

    def test_parse_invalid_operation(self):
        data = {
            "type": "invalid_type"
        }
        with self.assertRaises(ValueError):
            parse_operation(data)


if __name__ == '__main__':
    unittest.main()