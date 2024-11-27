import type { AllRecordMap, ComponentsRecordMap, RecordWithTable, ComponentsRecordTable } from "../schemas/recordMapSchemas";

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