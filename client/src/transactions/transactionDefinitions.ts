import { z } from "zod";


// Enums for operation types
export enum OperationVariants {
  Create = "create",
  Set = "set",
  ListInsert = "list_insert",
  ListRemove = "list_remove",
  GetIndividual = "get_individual",
  GetRecursive = "get_recursive",
  GetAllConditions = "get_all_conditions",
  GetDeletedInSpace = "get_deleted_in_space",
  UndeleteRecursive = "undelete_recursive",
  DeleteRecursive = "delete_recursive",
  HardDelete = "hard_delete"
}

// -----------------------------------------------------------------------------
// Specific operation for "Set"
// -----------------------------------------------------------------------------
export const setOperationSchema = z.object({
  table: z.string(),
  uuid: z.string(),
  key: z.array(z.string()),
  value: z.any(),
  type: z.literal(OperationVariants.Set),
});
export type SetOperation = z.infer<typeof setOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for "ListInsert"
// -----------------------------------------------------------------------------
export const listInsertOperationSchema = z.object({
  table: z.string(),
  uuid: z.string(),
  key: z.array(z.string()),
  value: z.any(),
  type: z.literal(OperationVariants.ListInsert),
  where: z.union([
    z.literal("prepend"),
    z.literal("append"),
    z.object({ before: z.string() }),
    z.object({ after: z.string() }),
  ]),
});
export type ListInsertOperation = z.infer<typeof listInsertOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for "ListRemove"
// -----------------------------------------------------------------------------
export const listRemoveOperationSchema = z.object({
  table: z.string(),
  uuid: z.string(),
  key: z.array(z.string()),
  value: z.any(),
  type: z.literal(OperationVariants.ListRemove),
});
export type ListRemoveOperation = z.infer<typeof listRemoveOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for creating a child
// -----------------------------------------------------------------------------
export const childCreateOperationSchema = z.object({
  table: z.string(),
  uuid: z.string().uuid(), // using Zod's UUID validator
  child: z.any(),
});
export type ChildCreateOperation = z.infer<typeof childCreateOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for "Create"
// -----------------------------------------------------------------------------
export const createOperationSchema = z.object({
  child: childCreateOperationSchema,
  parent: listInsertOperationSchema,
  type: z.literal(OperationVariants.Create),
});
export type CreateOperation = z.infer<typeof createOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for "GetIndividual"
// -----------------------------------------------------------------------------
export const getIndividualOperationSchema = z.object({
  table: z.string(),
  uuid: z.string(),
  type: z.literal(OperationVariants.GetIndividual),
});
export type GetIndividualOperation = z.infer<typeof getIndividualOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for "GetRecursive"
// -----------------------------------------------------------------------------
export const getRecursiveOperationSchema = z.object({
  start_point: z.string(),
  uuid: z.string(),
  break_point: z.string().optional(),
  type: z.literal(OperationVariants.GetRecursive),
});
export type GetRecursiveOperation = z.infer<typeof getRecursiveOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for "GetAllConditions"
// -----------------------------------------------------------------------------
export const GetAllConditionsOperationSchema = z.object({
  table: z.string(),
  conditions: z.array(z.tuple([z.string(), z.any()])),
  type: z.literal(OperationVariants.GetAllConditions),
});
export type GetAllConditionsOperation = z.infer<typeof GetAllConditionsOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for "GetDeletedInSpace"
// -----------------------------------------------------------------------------
export const getDeletedInSpaceOperationSchema = z.object({
  space_uuid: z.string(),
  type: z.literal(OperationVariants.GetDeletedInSpace),
});
export type GetDeletedInSpaceOperation = z.infer<typeof getDeletedInSpaceOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for "UndeleteRecursive"
// -----------------------------------------------------------------------------
export const undeleteRecursiveOperationSchema = z.object({
  start_table: z.string(),
  uuid: z.string(),
  type: z.literal(OperationVariants.UndeleteRecursive),
});
export type UndeleteRecursiveOperation = z.infer<typeof undeleteRecursiveOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for "DeleteRecursive"
// -----------------------------------------------------------------------------
export const deleteRecursiveOperationSchema = z.object({
  start_table: z.string(),
  uuid: z.string(),
  deletion_time: z.date(),
  type: z.literal(OperationVariants.DeleteRecursive),
});
export type DeleteRecursiveOperation = z.infer<typeof deleteRecursiveOperationSchema>;

// -----------------------------------------------------------------------------
// Specific operation for "HardDelete"
// -----------------------------------------------------------------------------
export const hardDeleteOperationSchema = z.object({
  tabLe: z.string(), // Field intentionally named "tabLe"
  uuid: z.string(),
  type: z.literal(OperationVariants.HardDelete),
});
export type HardDeleteOperation = z.infer<typeof hardDeleteOperationSchema>;

// -----------------------------------------------------------------------------
// Full union types for all operations using discriminated union
// -----------------------------------------------------------------------------
export const operations = z.discriminatedUnion("type", [
  createOperationSchema,
  setOperationSchema,
  listInsertOperationSchema,
  listRemoveOperationSchema,
  getIndividualOperationSchema,
  getRecursiveOperationSchema,
  GetAllConditionsOperationSchema,
  getDeletedInSpaceOperationSchema,
  undeleteRecursiveOperationSchema,
  deleteRecursiveOperationSchema,
  hardDeleteOperationSchema,
]);
export type Operations = z.infer<typeof operations>;

// -----------------------------------------------------------------------------
// Component post-operation type (subset of all operations)
// -----------------------------------------------------------------------------
export const componentPostOperations = z.union([
  createOperationSchema,
  setOperationSchema,
  listInsertOperationSchema,
  listRemoveOperationSchema,
  undeleteRecursiveOperationSchema,
  deleteRecursiveOperationSchema,
  hardDeleteOperationSchema,
]);
export type ComponentPostOperations = z.infer<typeof componentPostOperations>;

// -----------------------------------------------------------------------------
// Transaction type
// -----------------------------------------------------------------------------
export const transaction = z.object({
  txId: z.string(),
  operations: z.array(componentPostOperations),
});
export type Transaction = z.infer<typeof transaction>;
