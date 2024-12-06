import type { AllRecordMap, ComponentsRecordMap, RecordWithTable, ComponentsRecordTable, RecordPointer } from "../schemas/recordMapSchemas"

export function* iterateAllRecordMap(recordMap: AllRecordMap): Generator<RecordWithTable> {
	for (const [table, idMap] of Object.entries(recordMap)) {
		for (const [uuid, record] of Object.entries(idMap)) {
			yield { table, uuid, record } as RecordWithTable
		}
	}
}

export function* iterateComponentsRecordMap(recordMap: ComponentsRecordMap): Generator<RecordWithTable<ComponentsRecordTable>> {
	for (const [table, idMap] of Object.entries(recordMap)) {
		for (const [uuid, record] of Object.entries(idMap)) {
			yield { table, uuid, record } as RecordWithTable<ComponentsRecordTable>
		}
	}
}

/** NOTE: this function mutates the recordMap! */
export function setRecordMap<
	R extends { [table: string]: { [uuid: string]: any } },
	T extends keyof R,
>(recordMap: R, pointer: { table: T; uuid: string }, value: NonNullable<R[T]>[string]) {
	const { table, uuid } = pointer

	// @ts-ignore
	if (!recordMap[table]) recordMap[table] = {}
	// @ts-ignore
	recordMap[table][uuid] = value
}

