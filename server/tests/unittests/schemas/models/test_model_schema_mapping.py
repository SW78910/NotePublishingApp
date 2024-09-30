import unittest
from data_layer.schemas.components.models.model_schema_mapping import (
    ModelOperationType,
    SchemaTypesMixin,
    BlockSchema,
    CardSchema,
    PageSchema,
    SpaceSchema,
    SiteSchema,
    ModelSchemaMapping
)

from data_layer.schemas.components.models.models import (
    GetBlockSchema,
    UpdateBlockSchema,
    CreateBlockSchema,
    GetCardSchema,
    UpdateCardSchema,
    CreateCardSchema,
    GetPageSchema,
    UpdatePageSchema,
    CreatePageSchema,
    GetSpaceSchema,
    UpdateSpaceSchema,
    CreateSpaceSchema,
    GetSiteSchema,
    UpdateSiteSchema,
    CreateSiteSchema
)


class TestModelOperationType(unittest.TestCase):
    def test_instantiate_enum_valid(self):
        self.assertEqual(
            ModelOperationType.instantiate_enum('GET'),
            ModelOperationType.GET
        )
        self.assertEqual(
            ModelOperationType.instantiate_enum('update'),
            ModelOperationType.UPDATE
        )
        self.assertEqual(
            ModelOperationType.instantiate_enum('Create'),
            ModelOperationType.CREATE
        )

    def test_instantiate_enum_invalid(self):
        with self.assertRaises(ValueError):
            ModelOperationType.instantiate_enum('INVALID')

        with self.assertRaises(ValueError):
            ModelOperationType.instantiate_enum('delete')

        with self.assertRaises(ValueError):
            ModelOperationType.instantiate_enum('')

    def test_enum_values(self):
        self.assertEqual(ModelOperationType.GET.value, 'GET')
        self.assertEqual(ModelOperationType.UPDATE.value, 'UPDATE')
        self.assertEqual(ModelOperationType.CREATE.value, 'CREATE')


class TestBlockSchema(unittest.TestCase):
    def test_block_schema_get(self):
        operation_type = ModelOperationType.GET
        schema = BlockSchema.return_schema(operation_type=operation_type)
        self.assertEqual(schema.value, GetBlockSchema)

    def test_block_schema_update(self):
        operation_type = ModelOperationType.UPDATE
        schema = BlockSchema.return_schema(operation_type)
        self.assertEqual(schema.value, UpdateBlockSchema)

    def test_block_schema_create(self):
        operation_type = ModelOperationType.CREATE
        schema = BlockSchema.return_schema(operation_type)
        self.assertEqual(schema.value, CreateBlockSchema)


class TestCardSchema(unittest.TestCase):
    def test_card_schema_get(self):
        operation_type = ModelOperationType.GET
        schema = CardSchema.return_schema(operation_type)
        self.assertEqual(schema.value, GetCardSchema)

    def test_card_schema_update(self):
        operation_type = ModelOperationType.UPDATE
        schema = CardSchema.return_schema(operation_type)
        self.assertEqual(schema.value, UpdateCardSchema)

    def test_card_schema_create(self):
        operation_type = ModelOperationType.CREATE
        schema = CardSchema.return_schema(operation_type)
        self.assertEqual(schema.value, CreateCardSchema)


class TestPageSchema(unittest.TestCase):
    def test_page_schema_get(self):
        operation_type = ModelOperationType.GET
        schema = PageSchema.return_schema(operation_type)
        self.assertEqual(schema.value, GetPageSchema)

    def test_page_schema_update(self):
        operation_type = ModelOperationType.UPDATE
        schema = PageSchema.return_schema(operation_type)
        self.assertEqual(schema.value, UpdatePageSchema)

    def test_page_schema_create(self):
        operation_type = ModelOperationType.CREATE
        schema = PageSchema.return_schema(operation_type)
        self.assertEqual(schema.value, CreatePageSchema)


class TestSpaceSchema(unittest.TestCase):
    def test_space_schema_get(self):
        operation_type = ModelOperationType.GET
        schema = SpaceSchema.return_schema(operation_type)
        self.assertEqual(schema.value, GetSpaceSchema)

    def test_space_schema_update(self):
        operation_type = ModelOperationType.UPDATE
        schema = SpaceSchema.return_schema(operation_type)
        self.assertEqual(schema.value, UpdateSpaceSchema)

    def test_space_schema_create(self):
        operation_type = ModelOperationType.CREATE
        schema = SpaceSchema.return_schema(operation_type)
        self.assertEqual(schema.value, CreateSpaceSchema)


class TestSiteSchema(unittest.TestCase):
    def test_site_schema_get(self):
        operation_type = ModelOperationType.GET
        schema = SiteSchema.return_schema(operation_type)
        self.assertEqual(schema.value, GetSiteSchema)

    def test_site_schema_update(self):
        operation_type = ModelOperationType.UPDATE
        schema = SiteSchema.return_schema(operation_type)
        self.assertEqual(schema.value, UpdateSiteSchema)

    def test_site_schema_create(self):
        operation_type = ModelOperationType.CREATE
        schema = SiteSchema.return_schema(operation_type)
        self.assertEqual(schema.value, CreateSiteSchema)


class TestModelSchemaMapping(unittest.TestCase):
    def test_instantiate_enum_valid(self):
        self.assertEqual(
            ModelSchemaMapping.instantiate_enum('block'),
            ModelSchemaMapping.BlockSchemaMap
        )
        self.assertEqual(
            ModelSchemaMapping.instantiate_enum('CARD'),
            ModelSchemaMapping.CardSchemaMap
        )
        self.assertEqual(
            ModelSchemaMapping.instantiate_enum('Page'),
            ModelSchemaMapping.PageSchemaMap
        )
        self.assertEqual(
            ModelSchemaMapping.instantiate_enum('space'),
            ModelSchemaMapping.SpaceSchemaMap
        )
        self.assertEqual(
            ModelSchemaMapping.instantiate_enum('SITE'),
            ModelSchemaMapping.SiteSchemaMap
        )

    def test_instantiate_enum_invalid(self):
        with self.assertRaises(ValueError):
            ModelSchemaMapping.instantiate_enum('INVALID')

        with self.assertRaises(ValueError):
            ModelSchemaMapping.instantiate_enum('')

    def test_mapping_return_schema(self):
        operation_type = ModelOperationType.GET
        block_schema_enum = ModelSchemaMapping.instantiate_enum('block')
        schema = block_schema_enum.value.return_schema(operation_type)
        self.assertEqual(schema.value, GetBlockSchema)


if __name__ == '__main__':
    unittest.main()