import * as Models from "./modelSchemas"
import * as t from "../helpers/dataHelpers/dataTypes"


export type TableToRecord = {
    user: Models.UserRecord,
    block: Models.BlockRecord,
    card: Models.CardRecord,
    page: Models.PageRecord,
    space: Models.SpaceRecord,
    site: Models.SiteRecord
}

export type AllRecordTable = keyof TableToRecord
export type ComponentsRecordTable = Exclude<AllRecordTable, "user">

export type RecordValue<T extends AllRecordTable | ComponentsRecordTable = AllRecordTable> = TableToRecord[T]

export type RecordWithTable<T extends AllRecordTable | ComponentsRecordTable = AllRecordTable> = {
	[K in T]: { table: K; uuid: string; record: TableToRecord[K] }
}[T]

export type RecordPointer<T extends AllRecordTable | ComponentsRecordTable = AllRecordTable> = {
	[K in T]: { table: K; uuid: string }
}[T]

export type AllRecordMap = {
	[T in AllRecordTable]?: {
		[uuid: string]: TableToRecord[T] | undefined
	}
}

export type ComponentsRecordMap = {
	[T in ComponentsRecordTable]?: {
	  [uuid: string]: TableToRecord[T] | undefined
	}
}

// export const recordSchemas: { [K in keyof TableToRecord]: t.Validator<TableToRecord[K]> } = {
// 	user: Models.UserSchema,
// 	block: Models.BlockSchema,
//     card: Models.CardSchema,
//     page: Models.PageSchema,
//     space: Models.SpaceSchema,
//     site: Models.SiteSchema
// }

// export function validateRecord(value: RecordWithTable) {
// 	return recordSchemas[value.table].validate(value.record)
// }

// export function validateRecordMap(recordMap: RecordMap) {
// 	for (const value of iterateRecordMap(recordMap)) {
// 		const error = validateRecord(value)
// 		if (error) return error
// 	}
// }

