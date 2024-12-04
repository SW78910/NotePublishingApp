import { DeleteRecursiveOperation, UndeleteRecursiveOperation, CreateOperation, Transaction } from "./transactionDefinitions"
import { RecordPointer, ComponentsRecordTable } from "../schemas/recordMapSchemas"


function mapCreate(operation: CreateOperation): RecordPointer<ComponentsRecordTable>[] {
    const { child: { table: childTable, uuid: childUuid } } = operation
    const recordPointer1 = { table: childTable, uuid: childUuid } as  RecordPointer<ComponentsRecordTable>

    const { parent: { table: parentTable, uuid: parentUuid } } = operation
    const recordPointer2 = { table: parentTable, uuid: parentUuid } as  RecordPointer<ComponentsRecordTable>

    return [recordPointer1, recordPointer2]
}

type UndelDelInput = DeleteRecursiveOperation | UndeleteRecursiveOperation

function mapUndelDelRecursive(operation: UndelDelInput):  RecordPointer<ComponentsRecordTable> {
    const { start_table, uuid } = operation 
    return { table: start_table, uuid: uuid } as  RecordPointer<ComponentsRecordTable> 
}


export function transactionToPointer(transaction: Transaction):  RecordPointer<ComponentsRecordTable>[] {
    return transaction.operations.flatMap((operation) => {
        if (operation.type == "create") {
            return mapCreate(operation)
        } else if (operation.type == "delete_recursive" || operation.type == "undelete_recursive") {
            return mapUndelDelRecursive(operation)
        } else {
            const { table, uuid } = operation
            return { table: table, uuid: uuid } as  RecordPointer<ComponentsRecordTable>
        }
    })
}
