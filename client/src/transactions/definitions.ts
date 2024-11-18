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
export interface SetOperation {
    table: string 
    uuid: string 
    key: string[]
    value: any 
    type: OperationVariants.Set
}

// Specific operation for "ListInsert"
export interface ListInsertOperation {
    table: string 
    uuid: string 
    key: string[]
    value: any 
    type: OperationVariants.ListInsert
    where: "prepend" | "append" | { before: string } | { after: string } 
}

// Specific operation for "ListRemove"
export interface ListRemoveOperation {
    table: string 
    uuid: string 
    key: string[]
    value: any 
    type: OperationVariants.ListRemove
}


// Specific operation for creating a child
export interface ChildCreateOperation {
    table: string 
    child: any 
}

// Specific operation for "Create"
export interface CreateOperation {
    child: ChildCreateOperation 
    parent: ListInsertOperation 
    type: OperationVariants.Create
}

// Specific operation for "GetIndividual"
export interface GetIndividualOperation {
    table: string 
    uuid: string 
    user_id: number 
    conditions?: [string, any][]
    type: OperationVariants.GetIndividual
}

// Specific operation for "GetRecursive"
export interface GetRecursiveOperation {
    start_point: string 
    uuid: string 
    user_id: number 
    break_point?: string 
    type: OperationVariants.GetRecursive
}

// Specific operation for "GetDeleted"
export interface GetDeletedOperation {
    user_id: number 
    type: OperationVariants.GetDeleted
}

// Specific operation for "UndeleteRecursive"
export interface UndeleteRecursiveOperation {
    start_table: string 
    uuid: string 
    user_id: number 
    type: OperationVariants.UndeleteRecursive
}

// Specific operation for "DeleteRecursive"
export interface DeleteRecursiveOperation {
    start_table: string 
    uuid: string
    user_id: number 
    deletion_time: Date 
    type: OperationVariants.DeleteRecursive
}

// Full union types for all operations
export type Operations =
    | CreateOperation
    | SetOperation
    | ListInsertOperation
    | ListRemoveOperation
    | GetIndividualOperation
    | GetRecursiveOperation
    | GetDeletedOperation
    | UndeleteRecursiveOperation
    | DeleteRecursiveOperation

// Component post-operation type (subset of all operations)
export type ComponentPostOperations =
    | CreateOperation
    | SetOperation
    | ListInsertOperation
    | ListRemoveOperation
    | UndeleteRecursiveOperation
    | DeleteRecursiveOperation

export type Transaction = { txId: string; authorId: string; operations: Operations[] }

  