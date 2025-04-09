import { 
    GetAllConditionsOperation, 
    Transaction, 
    GetDeletedInSpaceOperation, 
    GetRecursiveOperation, 
    GetIndividualOperation 
} from "src/transactions/transactionDefinitions";
import { RecordWithTable, ComponentsRecordTable, TableToRecord } from "src/schemas/recordMapSchemas";


// Define component type mapping
type ComponentRecordTypes = "block" | "card" | "page" | "space" | "site";
type GetDeletedInSpaceArrayItem<T extends ComponentRecordTypes = ComponentRecordTypes> = {
    parent_title: string, 
    uuid: string,
    table: T,
    record: TableToRecord[T]
};

export type ComponentTypeMap = {
    getAllConditions: [GetAllConditionsOperation, RecordWithTable<ComponentsRecordTable>[]];
    getRecursive: [GetRecursiveOperation, RecordWithTable<ComponentsRecordTable>[]];
    getIndividual: [GetIndividualOperation, RecordWithTable<ComponentsRecordTable>];
    transactionPost: [Transaction, { txId: string; success: boolean }];
    getDeletedInSpace: [GetDeletedInSpaceOperation, GetDeletedInSpaceArrayItem[]];
};

// Define component endpoint types
export type ComponentEndpointTypes = keyof ComponentTypeMap;

// Define input and output types for each endpoint
export type ComponentEndpointInputTypes<T extends ComponentEndpointTypes> = ComponentTypeMap[T][0]; 
export type ComponentEndpointOutputTypes<T extends ComponentEndpointTypes> = ComponentTypeMap[T][1]; 