import { useCallback, useSyncExternalStore } from "react"
import { RecordPointer, ComponentsRecordTable } from "../schemas/recordMapSchemas"
import { loadRecord } from "../loaders/loadRecord"
import { useClientEnvironment } from "../services/clientEnvironment"

export function useRecord<T extends ComponentsRecordTable>(pointer: RecordPointer<T>) {
	const environment = useClientEnvironment()

	const { recordCache } = environment

	// Load from storage / api.
	const loader = loadRecord(environment, pointer as RecordPointer<ComponentsRecordTable>)
	if (!loader.resolved) throw loader.promise

	// Query from the in-memory cache.
	const subscribe = useCallback(
		(update: () => void) => {
			return recordCache.subscribeRecord(pointer, update)
		},
		[pointer.table, pointer.uuid]
	)

	const getSnapshot = useCallback(() => {
		return recordCache.getRecord(pointer)
	}, [pointer.table, pointer.uuid])

	const record = useSyncExternalStore(subscribe, getSnapshot)

	return record
}
