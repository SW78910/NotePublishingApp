import type { RecordMap, RecordWithTable } from "../schemas/RecordMapSchemas";

export function* iterateRecordMap(recordMap: RecordMap): Generator<RecordWithTable> {
	for (const [table, idMap] of Object.entries(recordMap)) {
		for (const [uuid, record] of Object.entries(idMap)) {
			yield { table, uuid, record } as RecordWithTable
		}
	}
}