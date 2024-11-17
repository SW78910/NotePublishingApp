/*

A local cache of records along with listeners for changes to those records.

*/

import { differenceWith, isEqual, uniq } from "lodash"
import {
	InMemoryTupleStorage,
	TupleDatabase,
	TupleDatabaseClient,
	TupleTransactionApi,
	namedTupleToObject,
} from "tuple-database"
import { iterateRecordMap } from "../helpers/RecordMapHelpers"
import { RecordMap, RecordPointer, RecordTable, RecordValue } from "../schemas/RecordMapSchemas"

type RecordChange<T extends RecordTable = RecordTable> = {
	[K in T]: {
		table: K
		uuid: string
		before: RecordValue<K> | undefined
		after: RecordValue<K> | undefined
	}
}[T]

type RecordTuples = {
	[K in RecordTable]: { key: [K, string]; value: RecordValue<K> }
}[RecordTable]

type GetBlocksForUserIndexTuple = {
	key: ["index", "getBlocks", { user_id: number }]
	value: undefined
}

type GetCardsForUserIndexTuple = {
    key: ["index", "getCards", { user_id: number }]
	value: undefined
}

type GetPagesForUserIndexTuple = {
    key: ["index", "getPages", { user_id: number }]
	value: undefined
}

type GetSpacesForUserIndexTuple = {
    key: ["index", "getSpaces", { user_id: number }]
	value: undefined
}


type RecordCacheSchema = RecordTuples | GetBlocksForUserIndexTuple | GetCardsForUserIndexTuple | 
                         GetPagesForUserIndexTuple | GetSpacesForUserIndexTuple

export class RecordCache {
	private db = new TupleDatabaseClient<RecordCacheSchema>(
		new TupleDatabase(new InMemoryTupleStorage())
	)

	// Records by primary index.
	getRecord<T extends RecordTable>(pointer: RecordPointer<T>): RecordValue<T> | undefined {
		return this.db.get([pointer.table, pointer.uuid]) as RecordValue<T> | undefined
	}

	subscribeRecord<T extends RecordTable>(pointer: RecordPointer<T>, fn: () => void): () => void {
		return this.db.subscribe(
			{ gte: [pointer.table, pointer.uuid], lte: [pointer.table, pointer.uuid] },
			fn
		)
	}

	writeRecordMap(recordMap: RecordMap) {
		const tx = this.db.transact()

		for (const { table, uuid, record } of iterateRecordMap(recordMap)) {
			const existing = tx.get([table, uuid])
            // Write primary index.
            tx.set([table, uuid], record)

            // Write secondary indexes.
            const change = { uuid, table, before: existing, after: record } as RecordChange
            this.indexBlocks(tx, change)
            this.indexCards(tx, change)
            this.indexPages(tx, change)
            this.indexSpaces(tx, change)
		}

		tx.commit()
	}

	purgeRecords(pointers: RecordPointer[]) {
		const tx = this.db.transact()

		for (const pointer of pointers) {
			// Write primary index.
			tx.remove([pointer.table, pointer.uuid])

			// Write secondary indexes.
			const before = this.getRecord(pointer)
			const change = { ...pointer, before, after: undefined } as RecordChange
			this.indexBlocks(tx, change)
            this.indexCards(tx, change)
            this.indexPages(tx, change)
            this.indexSpaces(tx, change)
		}

		tx.commit()
	}

	// TODO: consolidate with RecordStorage
	private indexBlocks(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
		const { before, after, table } = change
		if (table !== "block") return

		let beforeKey: GetBlocksForUserIndexTuple["key"] | undefined
		let afterKey: GetBlocksForUserIndexTuple["key"] | undefined

        if (before && !before.deleted) {
			const { user_id: user_id } = before
			for (const userId of member_ids) {
				beforeTuples.push(["index", "getThreads", { userId }, { repliedAt }, { threadId }])
			}
		}

		if (after && !after.deleted) {
			const { user_id: user_id } = after
			for (const userId of member_ids) {
				afterTuples.push(["index", "getThreads", { userId }, { repliedAt }, { threadId }])
			}
		}
		const newKeys = differenceWith(afterTuples, beforeTuples, isEqual)
		const oldKeys = differenceWith(beforeTuples, afterTuples, isEqual)

		for (const oldKey of oldKeys) tx.remove(oldKey)
		for (const newKey of newKeys) tx.set(newKey, undefined)

		// Cleanup the cache (React useSyncExternalStore idiosyncrasy)
		const userIds = uniq([...oldKeys, ...newKeys].map(([_0, _1, { userId }]) => userId))
		for (const userId of userIds) this.getThreadsCache.delete(userId)








		if (before && !before.deleted) {
			const { user_id: user_id } = before
			beforeKey = ["index", "getBlocks", { user_id }]
		}
		if (after && !after.deleted) {
			const { user_id: user_id } = after
			beforeKey = ["index", "getBlocks", { user_id }]
		}

		// No update to the index!
		if (isEqual(beforeKey, afterKey)) return

		if (beforeKey) tx.remove(beforeKey)
		if (afterKey) tx.set(afterKey, undefined)
	}

    private indexCards(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
		const { before, after, table } = change
		if (table !== "block") return

		let beforeKey: GetBlocksForUserIndexTuple["key"] | undefined
		let afterKey: GetBlocksForUserIndexTuple["key"] | undefined

		if (before && !before.deleted) {
			const { user_id: user_id } = before
			beforeKey = ["index", "getBlocks", { user_id }]
		}
		if (after && !after.deleted) {
			const { user_id: user_id } = after
			beforeKey = ["index", "getBlocks", { user_id }]
		}

		// No update to the index!
		if (isEqual(beforeKey, afterKey)) return

		if (beforeKey) tx.remove(beforeKey)
		if (afterKey) tx.set(afterKey, undefined)
	}

    private indexPages(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
		const { before, after, table } = change
		if (table !== "block") return

		let beforeKey: GetBlocksForUserIndexTuple["key"] | undefined
		let afterKey: GetBlocksForUserIndexTuple["key"] | undefined

		if (before && !before.deleted) {
			const { user_id: user_id } = before
			beforeKey = ["index", "getBlocks", { user_id }]
		}
		if (after && !after.deleted) {
			const { user_id: user_id } = after
			beforeKey = ["index", "getBlocks", { user_id }]
		}

		// No update to the index!
		if (isEqual(beforeKey, afterKey)) return

		if (beforeKey) tx.remove(beforeKey)
		if (afterKey) tx.set(afterKey, undefined)
	}

    private indexSpaces(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
		const { before, after, table } = change
		if (table !== "block") return

		let beforeKey: GetBlocksForUserIndexTuple["key"] | undefined
		let afterKey: GetBlocksForUserIndexTuple["key"] | undefined

		if (before && !before.deleted) {
			const { user_id: user_id } = before
			beforeKey = ["index", "getBlocks", { user_id }]
		}
		if (after && !after.deleted) {
			const { user_id: user_id } = after
			beforeKey = ["index", "getBlocks", { user_id }]
		}

		// No update to the index!
		if (isEqual(beforeKey, afterKey)) return

		if (beforeKey) tx.remove(beforeKey)
		if (afterKey) tx.set(afterKey, undefined)
	}

	
	reset() {
		while (true) {
			const tuples = this.db.scan({ limit: 100 })
			if (tuples.length === 0) break
			const tx = this.db.transact()
			for (const tuple of tuples) tx.remove(tuple.key)
			tx.commit()
		}
	}
}
