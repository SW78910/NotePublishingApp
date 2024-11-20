import * as t from "../helpers/dataTypes"


// Enums for operation types
export enum OperationVariants {
    Create = "create",
    Set = "set",
    ListInsert = "list_insert",
    ListRemove = "list_remove",
    GetIndividual = "get_individual",
    GetRecursive = "get_recursive",
    GetDeleted = "get_deleted",
    UndeleteRecursive = "undelete_recursive",
    DeleteRecursive = "delete_recursive"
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
  user_id: t.number,
  conditions: t.optional(t.array(t.tuple(t.string, t.any))),
  type: t.literal(OperationVariants.GetIndividual),
});

export type GetIndividualOperation = t.Infer<typeof getIndividualOperationSchema>;

// Specific operation for "GetRecursive"
export const getRecursiveOperationSchema = t.object({
  start_point: t.string,
  uuid: t.string,
  user_id: t.number,
  break_point: t.optional(t.string),
  type: t.literal(OperationVariants.GetRecursive),
});

export type GetRecursiveOperation = t.Infer<typeof getRecursiveOperationSchema>;

// Specific operation for "GetDeleted"
export const getDeletedOperationSchema = t.object({
  user_id: t.number,
  type: t.literal(OperationVariants.GetDeleted),
});

export type GetDeletedOperation = t.Infer<typeof getDeletedOperationSchema>;

// Specific operation for "UndeleteRecursive"
export const undeleteRecursiveOperationSchema = t.object({
  start_table: t.string,
  uuid: t.string,
  user_id: t.number,
  type: t.literal(OperationVariants.UndeleteRecursive),
});

export type UndeleteRecursiveOperation = t.Infer<typeof undeleteRecursiveOperationSchema>;

// Specific operation for "DeleteRecursive"
export const deleteRecursiveOperationSchema = t.object({
  start_table: t.string,
  uuid: t.string,
  user_id: t.number,
  deletion_time: t.datetime,
  type: t.literal(OperationVariants.DeleteRecursive),
});

export type DeleteRecursiveOperation = t.Infer<typeof deleteRecursiveOperationSchema>;

// Full union types for all operations
export const operations = t.union(
  createOperationSchema,
  setOperationSchema,
  listInsertOperationSchema,
  listRemoveOperationSchema,
  getIndividualOperationSchema,
  getRecursiveOperationSchema,
  getDeletedOperationSchema,
  undeleteRecursiveOperationSchema,
  deleteRecursiveOperationSchema
);

export type Operations = t.Infer<typeof operations>;

// Component post-operation type (subset of all operations)
export const componentPostOperations = t.union(
  createOperationSchema,
  setOperationSchema,
  listInsertOperationSchema,
  listRemoveOperationSchema,
  undeleteRecursiveOperationSchema,
  deleteRecursiveOperationSchema
);

export type ComponentPostOperations = t.Infer<typeof componentPostOperations>;

// Transaction type
export const transaction = t.object({
  txId: t.string,
  authorId: t.string,
  operations: t.array(componentPostOperations),
});

export type Transaction = t.Infer<typeof transaction>;
