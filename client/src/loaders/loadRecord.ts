import { setRecordMap, convertToRecordMap } from "../schemas/recordMapHelpers"
import { ComponentsRecordMap, RecordPointer, ComponentsRecordTable } from "../schemas/recordMapSchemas"
import { ClientEnvironment } from "../services/clientEnvironment"
import { Loader } from "../services/loaderCache"
import { GetIndividualOperation, OperationVariants } from "../transactions/transactionDefinitions"

export function loadRecord(environment: ClientEnvironment, pointer: RecordPointer<ComponentsRecordTable>): Loader<void> {
	const { loaderCache, recordCache, recordStorage, api } = environment

	const existingLoader = loaderCache.get(`record/${pointer.table}/${pointer.uuid}`)
	if (existingLoader) return existingLoader

	const loader = new Loader<void>()
	loaderCache.set(`record/${pointer.table}/${pointer.uuid}`, loader)

	// If we already have the record in memory, then we don't need to load it.
	const value = recordCache.getRecord(pointer)
	if (value) {
		loader.resolve()
		return loader
	}

	// If the app is offline, a user edits records locally, creating a newer version of the 
	// record in the cache or storage. When the server comes back online, the server may send
	// back a now older version of the record. This doesn't matter as it won't overwrite the cache
	// cause of the version checks when writing a record map.
	const cached = recordStorage.getRecord(pointer).then((record) => {
		if (!record) return
		const recordMap: ComponentsRecordMap = {}
		setRecordMap(recordMap, pointer, record)
		recordCache.writeRecordMap(recordMap)
		loader.resolve()
		return record
	})

    const requestArgs: GetIndividualOperation = {
        table: pointer.table,
        uuid: pointer.uuid,
        type: OperationVariants.GetIndividual
    }

	api.functions.getIndividual(requestArgs).then((response) => {
		if (response.status === 200) {
			const recordMap = convertToRecordMap([response.body])
			recordCache.writeRecordMap(recordMap)
			recordStorage.writeRecordMap(recordMap)
			return loader.resolve()
		}

		// If we're offline, then we want to wait to see if its cached.
		if (response.status === 0) {
			return cached
				.then((record) => {
					if (!record) loader.reject(new Error("Offline cache miss."))
				})
				.catch(loader.reject)
		}

		return loader.reject(new Error("Network error: " + response.status))
	})

	return loader
}

export function unloadRecord(environment: ClientEnvironment, pointer: RecordPointer<ComponentsRecordTable>) {
	const { loaderCache, recordCache } = environment
	recordCache.purgeRecords([pointer])
	loaderCache.delete(`record/${pointer.table}/${pointer.uuid}`)
}
