import { ComponentsRecordTable, TableToRecord, RecordWithTable, ComponentsRecordMap } from "../schemas/recordMapSchemas"
import { ClientEnvironment } from "../services/clientEnvironment"
import { Loader } from "../services/loaderCache"
import { GetDeletedInSpaceOperation, OperationVariants } from "../transactions/transactionDefinitions"
import { setRecordMap } from "../schemas/recordMapHelpers"
import { GetAllConditions } from "../transactions/transactionDefinitions"


type LoaderInput = {
    table: ComponentsRecordTable
    conditions: [string, any][]
}


export function loadGetAllConditionsDel(environment: ClientEnvironment, input: LoaderInput): Loader<RecordWithTable<ComponentsRecordTable>[]> {
    // TO DO - Add a conditions check into both these loaders
    // We assume you won't be searching for deleted_by_parent or deleted_at without searching for deleted
    // const delConditionsCheck = input.conditions.some(([k, v]) => k === "deleted" && v === true)
    // if (delConditionsCheck) {
    const { loaderCache, api } = environment

    const existingLoader = loaderCache.get(`getAllConditionsDel/${input.table}/${input.conditions}`)
    if (existingLoader) return existingLoader

    const loader = new Loader<RecordWithTable<ComponentsRecordTable>[]>()
    loaderCache.set(`getAllConditionsDel/${input.table}/${input.conditions}`, loader)

    const requestArgs: GetAllConditions = {
        table: input.table,
        conditions: input.conditions,
        type: OperationVariants.GetAllConditions
    }

    api.functions.getAllConditions(requestArgs).then((response) => {
        if (response.status === 200) {
            return loader.resolve(response.body as RecordWithTable<ComponentsRecordTable>[])
        } else {
            loader.reject(new Error('Failed to fetch all deleted items'))
        }
    })

    return loader
}


export function loadGetAllConditions(environment: ClientEnvironment, input: LoaderInput): Loader<void> {
    const { loaderCache, recordCache, recordStorage, api } = environment

    const existingLoader = loaderCache.get(`getAllConditions/${input.table}/${input.conditions}`)
    if (existingLoader) return existingLoader

    const loader = new Loader<void>
    loaderCache.set(`getAllConditions/${input.table}/${input.conditions}`, loader)

    // TODO: keep track in storage of whether we've fetched any messages yet so we don't
    // just return an empty array.

    const cached = recordStorage.getAllConditions(input.table, input.conditions).then((records) => {
        const recordMap: ComponentsRecordMap = {}
        for (const record of records) {
            setRecordMap(recordMap, { table: record.table, uuid: record.uuid }, record)
        }
        recordCache.writeRecordMap(recordMap)
        loader.resolve()
        return records
    })

    const requestArgs: GetAllConditions = {
        table: input.table,
        conditions: input.conditions,
        type: OperationVariants.GetAllConditions
    }

    api.functions.getAllConditions(requestArgs).then((response) => {
        if (response.status === 200) {
            for (const item of response.body) {
                recordCache.writeRecordMap(item.record)
                recordStorage.writeRecordMap(item.record)
            }
            return loader.resolve()
        }

        // If we're offline, then we want to wait to see if its cached.
        if (response.status === 0) {
            return cached
                .then((messages) => {
                    if (!messages) loader.reject(new Error("Offline cache miss."))
                })
                .catch(loader.reject)
        }

        return loader.reject(new Error("Network error: " + response.status))
    })

    return loader
}


export function unloadRecord(environment: ClientEnvironment, input: LoaderInput) {
	const { loaderCache } = environment
    const delConditionsCheck = input.conditions.some(([k, v]) => k === "deleted" && v === true)
    if (delConditionsCheck) {
        loaderCache.delete(`getAllConditionsDel/${input.table}/${input.conditions}`)
    } else {
        loaderCache.delete(`getAllConditions/${input.table}/${input.conditions}`)
    }
}

