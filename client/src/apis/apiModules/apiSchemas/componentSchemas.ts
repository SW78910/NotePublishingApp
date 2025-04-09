import { GetAllConditions, Transaction, GetDeletedInSpaceOperation, GetRecursiveOperation, GetIndividualOperation } from "src/transactions/transactionDefinitions"
import { RecordWithTable, ComponentsRecordTable, TableToRecord } from "src/schemas/recordMapSchemas"


type ComponentRecordTypes = "block" | "card" | "page" | "space" | "site"
type GetDeletedInSpaceArrayItem<T extends ComponentRecordTypes = ComponentRecordTypes> = {
    parent_title: string, 
    uuid: string,
    table: T,
    record: TableToRecord[T]
} 

export type ComponentTypeMap = {
    getAllConditions: [GetAllConditions, RecordWithTable<ComponentsRecordTable>[]];
    getRecursive: [GetRecursiveOperation, RecordWithTable<ComponentsRecordTable>[]];
    getIndividual: [GetIndividualOperation, RecordWithTable<ComponentsRecordTable>];
    transactionPost: [Transaction, { txId: string; success: boolean }];
    getDeletedInSpace: [GetDeletedInSpaceOperation, GetDeletedInSpaceArrayItem[]];
}

