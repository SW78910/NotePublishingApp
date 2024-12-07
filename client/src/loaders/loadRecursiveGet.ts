import { start } from "repl"
import { setRecordMap, convertToRecordMap } from "../schemas/recordMapHelpers"
import { AllRecordMap, RecordPointer, ComponentsRecordTable, ComponentsRecordMap } from "../schemas/recordMapSchemas"
import { ClientEnvironment } from "../services/clientEnvironment"
import { Loader, LoaderCache } from "../services/loaderCache"
import { RecordCache } from "../services/recordCache"
import { RecordStorage } from "../services/recordStorage"
import { BreakPointOptions, quantifyBreakpoint } from "../tree/helpers"
import { RecordWithTableTree } from "../tree/recordWithTableTree"
import { GetRecursiveOperation } from "../transactions/transactionDefinitions"
import { OperationVariants } from "../transactions/transactionDefinitions"

type LoaderInput = {
    startPointer: RecordPointer<ComponentsRecordTable>
    breakPoint?: BreakPointOptions
}


export function loadRecursiveGet(environment: ClientEnvironment, input: LoaderInput): Loader<void> {
	const { loaderCache, recordCache, recordStorage, api } = environment

	const { startPointer, breakPoint } = input

	// TODO: this key is also used in the WebsocketPubsubClient callback
	const existingLoader = loaderCache.get(`recursiveGet/${startPointer.table}/${startPointer.uuid}`)
	if (existingLoader && quantifyBreakpoint(existingLoader.breakPoint) >= quantifyBreakpoint(breakPoint)) return existingLoader

	const loader = new Loader<void>(breakPoint)
	loaderCache.set(`recursiveGet/${startPointer.table}/${startPointer.uuid}`, loader)

	// TODO: keep track in storage of whether we've fetched any messages yet so we don't
	// just return an empty array.
	const cached = RecordWithTableTree.init(recordStorage, startPointer, breakPoint).then((tree) => {
		return tree.populateTreeDown(recordStorage).then(() => {
			const recordMap: ComponentsRecordMap = {}
			const records = tree.generateRecordsFromTreeDown()

			for (const record of records) {
				setRecordMap(recordMap, { table: record.table, uuid: record.uuid }, record)
			}
			recordCache.writeRecordMap(recordMap)
			loader.resolve
			return records
		})
	})

	const requestArgs: GetRecursiveOperation = {
		start_point: startPointer.table,
		uuid: startPointer.uuid,
		break_point: breakPoint,
		type: OperationVariants.GetRecursive
	}
	
	api.functions.getRecursive(requestArgs).then((response) => {
		if (response.status === 200) {
			const recordMap = convertToRecordMap(response.body)
			recordCache.writeRecordMap(recordMap)
			recordStorage.writeRecordMap(recordMap)
			return loader.resolve()
		}

		// If we're offline, then we want to wait to see if its cached.
		if (response.status === 0) {
			return cached
				.then((records) => {
					if (!records) loader.reject(new Error("Offline cache miss."))
				})
				.catch(loader.reject)
		}

		return loader.reject(new Error("Network error: " + response.status))
	})

	return loader
}

export function unloadMessages(environment: ClientEnvironment, threadId: string) {
	// TODO: its possible that we're leaving records behind in the record cache that were never subscribed to.
	// For example, if we loadMessages, but never call useRecord on a record that was returned, then it won't get purged.
	const { loaderCache } = environment
	loaderCache.delete(`messages/${threadId}`)
}

