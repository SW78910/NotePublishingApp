import { ComponentsRecordTable, TableToRecord } from "../schemas/recordMapSchemas"
import { ClientEnvironment } from "../services/clientEnvironment"
import { Loader } from "../services/loaderCache"
import { GetDeletedInSpaceOperation, OperationVariants } from "../transactions/transactionDefinitions"

export type GetDeletedInSpaceArrayItem<T extends ComponentsRecordTable = ComponentsRecordTable> = {
	parent_title: string, 
    uuid: string,
    table: T,
    record: TableToRecord[T]
} 

export function loadDeletedInSpace(environment: ClientEnvironment, spaceUuid: string): Loader<GetDeletedInSpaceArrayItem[]> {
	const { loaderCache, api } = environment

	const existingLoader = loaderCache.get(`trashInSpace/${spaceUuid}`)
	if (existingLoader) return existingLoader

	const loader = new Loader<GetDeletedInSpaceArrayItem[]>()
	loaderCache.set(`delInSpace/${spaceUuid}`, loader)

    const requestArgs: GetDeletedInSpaceOperation = {
        space_uuid: spaceUuid,
        type: OperationVariants.GetDeletedInSpace
    }

	api.functions.getDeletedInSpace(requestArgs).then((response) => {
		if (response.status === 200) {
			return loader.resolve(response.body as GetDeletedInSpaceArrayItem[])
		} else {
			loader.reject(new Error('Failed to fetch trash items'))
		}
	})

	return loader
}

export function unloadRecord(environment: ClientEnvironment, spaceUuid: string) {
	const { loaderCache } = environment
	loaderCache.delete(`trashInSpace/${spaceUuid}`)
}
