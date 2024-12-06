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
	const { api } = environment

	const loader = new Loader<GetDeletedInSpaceArrayItem[]>()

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
