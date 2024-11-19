import * as Models from "./modelSchemas"
import { iterateRecordMap } from "../helpers/recordMapHelpers"
import * as t from "../helpers/dataTypes"

export type TableToRecord = {
    user: Models.UserRecord,
    block: Models.BlockRecord,
    card: Models.CardRecord,
    page: Models.PageRecord,
    space: Models.SpaceRecord,
    site: Models.SiteRecord
}

export type RecordTable = keyof TableToRecord

export type RecordValue<T extends RecordTable = RecordTable> = TableToRecord[T]

export type RecordWithTable<T extends RecordTable = RecordTable> = {
	[K in T]: { table: K; uuid: string; record: TableToRecord[K] }
}[T]

export type RecordPointer<T extends RecordTable = RecordTable> = {
	[K in T]: { table: K; uuid: string }
}[T]

export type RecordMap = {
	[T in RecordTable]?: {
		[uuid: string]: TableToRecord[T] | undefined
	}
}

export type SpecificRecordMap<T extends RecordTable = RecordTable> = {
	[K in T]?: {
		[uuid: string]: TableToRecord[K] | undefined
	}
}

export const recordSchemas: { [K in keyof TableToRecord]: t.Validator<TableToRecord[K]> } = {
	user: Models.UserSchema,
	block: Models.BlockSchema,
    card: Models.CardSchema,
    page: Models.PageSchema,
    space: Models.SpaceSchema,
    site: Models.SiteSchema
}

export function validateRecord(value: RecordWithTable) {
	return recordSchemas[value.table].validate(value.record)
}

export function validateRecordMap(recordMap: RecordMap) {
	for (const value of iterateRecordMap(recordMap)) {
		const error = validateRecord(value)
		if (error) return error
	}
}

