import { start } from "repl"
import { setRecordMap } from "../schemas/recordMapHelpers"
import { AllRecordMap, RecordPointer, ComponentsRecordTable } from "../schemas/recordMapSchemas"
import { ClientEnvironment } from "../services/clientEnvironment"
import { Loader, LoaderCache } from "../services/loaderCache"
import { RecordCache } from "../services/recordCache"
import { RecordStorage } from "../services/recordStorage"
import { breakPointOptions, quantifyBreakpoint } from "../tree/helpers"
import { RecordValueTree } from "../tree/recordValueTree"

type LoaderInput = {
    startPointer: RecordPointer<ComponentsRecordTable>
    breakPoint?: breakPointOptions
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

	const tree = new RecordValueTree(startPointer, breakPoint).populateTreeDown().then()
	
	
	
	
	
	recordStorage.getMessages().then((messages) => {
		const recordMap: RecordMap = {}
		for (const message of messages) {
			setRecordMap(recordMap, { table: "message", id: message.id }, message)
		}
		recordCache.writeRecordMap(recordMap)
		loader.resolve()
		return messages
	})

	api.getMessages({ threadId, limit: limit + 1 }).then((response) => {
		if (response.status === 200) {
			const { recordMap } = response.body
			recordCache.writeRecordMap(recordMap)
			recordStorage.writeRecordMap(recordMap)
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

export function unloadMessages(environment: ClientEnvironment, threadId: string) {
	// TODO: its possible that we're leaving records behind in the record cache that were never subscribed to.
	// For example, if we loadMessages, but never call useRecord on a record that was returned, then it won't get purged.
	const { loaderCache } = environment
	loaderCache.delete(`messages/${threadId}`)
}

