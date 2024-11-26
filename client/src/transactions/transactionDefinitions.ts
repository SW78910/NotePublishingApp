import * as t from "../helpers/dataTypes"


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

// Specific operation for "Set"
export const setOperationSchema = t.object({
  table: t.string,
  uuid: t.string,
  key: t.array(t.string),
  value: t.any,
  type: t.literal(OperationVariants.Set),
});

export type SetOperation = t.Infer<typeof setOperationSchema>;

// Specific operation for "ListInsert"
export const listInsertOperationSchema = t.object({
  table: t.string,
  uuid: t.string,
  key: t.array(t.string),
  value: t.any,
  type: t.literal(OperationVariants.ListInsert),
  where: t.union(
    t.literal("prepend"),
    t.literal("append"),
    t.object({ before: t.string }),
    t.object({ after: t.string })
  ),
});

export type ListInsertOperation = t.Infer<typeof listInsertOperationSchema>;

// Specific operation for "ListRemove"
export const listRemoveOperationSchema = t.object({
  table: t.string,
  uuid: t.string,
  key: t.array(t.string),
  value: t.any,
  type: t.literal(OperationVariants.ListRemove),
});

export type ListRemoveOperation = t.Infer<typeof listRemoveOperationSchema>;

// Specific operation for creating a child
export const childCreateOperationSchema = t.object({
  table: t.string,
  uuid: t.uuid, 
  child: t.any,
});

export type ChildCreateOperation = t.Infer<typeof childCreateOperationSchema>;

// Specific operation for "Create"
export const createOperationSchema = t.object({
  child: childCreateOperationSchema,
  parent: listInsertOperationSchema,
  type: t.literal(OperationVariants.Create),
});

export type CreateOperation = t.Infer<typeof createOperationSchema>;

// Specific operation for "GetIndividual"
export const getIndividualOperationSchema = t.object({
  table: t.string,
  uuid: t.string,
  conditions: t.optional(t.array(t.tuple(t.string, t.any))),
  type: t.literal(OperationVariants.GetIndividual),
});

export type GetIndividualOperation = t.Infer<typeof getIndividualOperationSchema>;

// Specific operation for "GetRecursive"
export const getRecursiveOperationSchema = t.object({
  start_point: t.string,
  uuid: t.string,
  break_point: t.optional(t.string),
  type: t.literal(OperationVariants.GetRecursive),
});

export type GetRecursiveOperation = t.Infer<typeof getRecursiveOperationSchema>;

// Specific operation for "GetAllConditions"
export const GetAllConditionsOperationSchema = t.object({
  table: t.string,
  conditions: t.array(t.tuple(t.string, t.any)),
  type: t.literal(OperationVariants.GetAllConditions),
});

export type GetAllConditions = t.Infer<typeof GetAllConditionsOperationSchema>;

// Specific operation for "GetDeletedInSpace"
export const getDeletedInSpaceOperationSchema = t.object({
  space_uuid: t.string,
  type: t.literal(OperationVariants.GetDeletedInSpace),
});

export type GetDeletedInSpaceOperation = t.Infer<typeof getDeletedInSpaceOperationSchema>;

// Specific operation for "UndeleteRecursive"
export const undeleteRecursiveOperationSchema = t.object({
  start_table: t.string,
  uuid: t.string,
  type: t.literal(OperationVariants.UndeleteRecursive),
});

export type UndeleteRecursiveOperation = t.Infer<typeof undeleteRecursiveOperationSchema>;

// Specific operation for "DeleteRecursive"
export const deleteRecursiveOperationSchema = t.object({
  start_table: t.string,
  uuid: t.string,
  deletion_time: t.datetime,
  type: t.literal(OperationVariants.DeleteRecursive),
});

export type DeleteRecursiveOperation = t.Infer<typeof deleteRecursiveOperationSchema>;

// Specific operation for "HardDelete"
export const hardDeleteOperationSchema = t.object({
  tabLe: t.string,
  uuid: t.string,
  type: t.literal(OperationVariants.HardDelete),
});

export type HardDeleteOperation = t.Infer<typeof hardDeleteOperationSchema>;

// Full union types for all operations
export const operations = t.union(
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
  hardDeleteOperationSchema
);

export type Operations = t.Infer<typeof operations>;

// Component post-operation type (subset of all operations)
export const componentPostOperations = t.union(
  createOperationSchema,
  setOperationSchema,
  listInsertOperationSchema,
  listRemoveOperationSchema,
  undeleteRecursiveOperationSchema,
  deleteRecursiveOperationSchema,
  hardDeleteOperationSchema
);

export type ComponentPostOperations = t.Infer<typeof componentPostOperations>;

// Transaction type
export const transaction = t.object({
  txId: t.string,
  operations: t.array(componentPostOperations),
});

export type Transaction = t.Infer<typeof transaction>;
