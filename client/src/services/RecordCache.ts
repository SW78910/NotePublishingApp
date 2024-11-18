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

type modelsWithChildren = "block" | "card" | "page"| "space" | "site"
type modelsWithParent = "block" | "card" | "page"| "space"
type possibleGetParentTypes = "card" | "page" | "space"

type RecordChange<T extends RecordTable = RecordTable> = {
	[K in T]: {
		table: K
		uuid: string
		before: RecordValue<K> | undefined
		after: RecordValue<K> | undefined
	}
}[T]

type ConstrainedRecordChange<T extends RecordTable = RecordTable, AllowedTables extends T = T> = {
  [K in AllowedTables]: {
    table: K;
    uuid: string;
    before: RecordValue<K> | undefined;
    after: RecordValue<K> | undefined;
  };
}[AllowedTables];


type RecordTuples = {
	[K in RecordTable]: { key: [K, string]; value: RecordValue<K> }
}[RecordTable]

type GetBlocksForUserIndexTuple = {
	key: ["index", "getBlocks", { user_id: number }, { uuid: string }]
	value: undefined
}

type GetCardsForUserIndexTuple = {
    key: ["index", "getCards", { user_id: number }, { uuid: string }]
	value: undefined
}

type GetPagesForUserIndexTuple = {
    key: ["index", "getPages", { user_id: number }, { uuid: string }]
	value: undefined
}

type GetSpacesForUserIndexTuple = {
    key: ["index", "getSpaces", { user_id: number }, { uuid: string }]
	value: undefined
}

type GetSiteForUserIndexTuple = {
    key: ["index", "getSite", { user_id: number }, { uuid: string }]
	value: undefined
}

// Note - table and uuid are the table and uuid of the child. The uuid is singular because although
// a parent has many children each index entry represents a single parent-child relationship. 
// Also Note - We call the indexChildren method the record change belongs to the record with uuid parent_uuid.
type GetChildrenIndexTuple = {
    key: ["index", "getChildren", { parent_uuid: string }, { child_table: string }, { child_uuid: string }]
    value: undefined
}

// Note - table is the table of the parent. Here, this index is updated when the child gets changed. So the 
// child_uuid field corresponds to the record being changed in RecordChange. 
type GetParentIndexTuple = {
    key: ["index", "getParent", { child_uuid: string }, { parent_table: string }, { parent_uuid: string }]
    value: undefined
}

type RecordCacheSchema = RecordTuples | 
                         GetBlocksForUserIndexTuple | 
                         GetCardsForUserIndexTuple | 
                         GetPagesForUserIndexTuple | 
                         GetSpacesForUserIndexTuple | 
                         GetSiteForUserIndexTuple |
                         GetChildrenIndexTuple |
                         GetParentIndexTuple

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
            this.indexSites(tx, change)
            this.indexChildren(tx, change)
            this.indexParent(tx, change)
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
            this.indexSites(tx, change)
            this.indexChildren(tx, change)
            this.indexParent(tx, change)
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
			const { user_id: user_id, uuid: uuid } = before
			beforeKey = ["index", "getBlocks", { user_id }, { uuid }]
		}
		if (after && !after.deleted) {
			const { user_id: user_id, uuid: uuid } = after
			afterKey = ["index", "getBlocks", { user_id }, { uuid }]
		}

		// No update to the index!
		if (isEqual(beforeKey, afterKey)) return

		if (beforeKey) tx.remove(beforeKey)
		if (afterKey) tx.set(afterKey, undefined)
	}

    private indexCards(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
		const { before, after, table } = change
		if (table !== "card") return

		let beforeKey: GetCardsForUserIndexTuple["key"] | undefined
		let afterKey: GetCardsForUserIndexTuple["key"] | undefined

		if (before && !before.deleted) {
			const { user_id: user_id, uuid: uuid } = before
			beforeKey = ["index", "getCards", { user_id }, { uuid }]
		}
		if (after && !after.deleted) {
			const { user_id: user_id, uuid: uuid } = after
			afterKey = ["index", "getCards", { user_id }, { uuid }]
		}

		// No update to the index!
		if (isEqual(beforeKey, afterKey)) return

		if (beforeKey) tx.remove(beforeKey)
		if (afterKey) tx.set(afterKey, undefined)
	}

    private indexPages(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
		const { before, after, table } = change
		if (table !== "page") return

		let beforeKey: GetPagesForUserIndexTuple["key"] | undefined
		let afterKey: GetPagesForUserIndexTuple["key"] | undefined

		if (before && !before.deleted) {
			const { user_id: user_id, uuid: uuid } = before
			beforeKey = ["index", "getPages", { user_id }, { uuid }]
		}
		if (after && !after.deleted) {
			const { user_id: user_id, uuid: uuid } = after
			afterKey = ["index", "getPages", { user_id }, { uuid }]
		}

		// No update to the index!
		if (isEqual(beforeKey, afterKey)) return

		if (beforeKey) tx.remove(beforeKey)
		if (afterKey) tx.set(afterKey, undefined)
	}

    private indexSpaces(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
		const { before, after, table } = change
		if (table !== "space") return

		let beforeKey: GetSpacesForUserIndexTuple["key"] | undefined
		let afterKey: GetSpacesForUserIndexTuple["key"] | undefined

		if (before && !before.deleted) {
			const { user_id: user_id, uuid: uuid } = before
			beforeKey = ["index", "getSpaces", { user_id }, { uuid }]
		}
		if (after && !after.deleted) {
			const { user_id: user_id, uuid: uuid } = after
			afterKey = ["index", "getSpaces", { user_id }, { uuid }]
		}

		// No update to the index!
		if (isEqual(beforeKey, afterKey)) return

		if (beforeKey) tx.remove(beforeKey)
		if (afterKey) tx.set(afterKey, undefined)
	}

    private indexSites(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
		const { before, after, table } = change
		if (table !== "site") return

		let beforeKey: GetSiteForUserIndexTuple["key"] | undefined
		let afterKey: GetSiteForUserIndexTuple["key"] | undefined

		if (before && !before.deleted) {
			const { user_id: user_id, uuid: uuid } = before
			beforeKey = ["index", "getSite", { user_id }, { uuid }]
		}
		if (after && !after.deleted) {
			const { user_id: user_id, uuid: uuid } = after
			afterKey = ["index", "getSite", { user_id }, { uuid }]
		}

		// No update to the index!
		if (isEqual(beforeKey, afterKey)) return

		if (beforeKey) tx.remove(beforeKey)
		if (afterKey) tx.set(afterKey, undefined)
	}

    // Note - if one record changes, only one indexChildren entry may have changed - and it's the 
    // entry corresponding to the child_uuid of the record that changed. However, the index entry
    // only changes if the parent_uuid changes, as that's the information it stores.
    private indexChildren(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
        const { before, after, table } = change as ConstrainedRecordChange<RecordTable, modelsWithChildren>
        if (!["block", "card", "page", "space", "site"].includes(table)) return
        
        let indexKey: GetChildrenIndexTuple["key"] | undefined

        let beforeChildren: string[] = []
        let beforeParentUuid: string = ""
        let afterChildren: string[] = []
        let afterParentUuid: string = "" 

        if (before && !before.deleted) {
            beforeChildren = before.children
            beforeParentUuid = before.uuid
        }

        if (after && !after.deleted) {
            afterChildren = after.children
            afterParentUuid = after.uuid
        }

        // We rely on the RecordChange typing so don't return an error message
        if (beforeParentUuid != afterParentUuid) return

        const removedChildren = beforeChildren.filter(
            (child) => !afterChildren.includes(child)
        );

        const addedChildren = afterChildren.filter(
            (child) => !beforeChildren.includes(child)
        );

        for (const childUuid of removedChildren) {
            indexKey = [
                        "index", 
                        "getChildren", 
                        { parent_uuid: beforeParentUuid }, 
                        { child_table: table },
                        { child_uuid: childUuid}
                    ]

            tx.remove(indexKey)
        }

        for (const childUuid of addedChildren) {
            indexKey = [
                "index", 
                "getChildren", 
                { parent_uuid: beforeParentUuid }, 
                { child_table: table },
                { child_uuid: childUuid}
            ]

            tx.set(indexKey, undefined);
        }
    }

    private getParentTypeForTable(table: possibleGetParentTypes): string {
        switch (table) {
          case "card":
            return "page";
          case "page":
            return "space";
          case "space":
            return "site";
        }
    }

    private indexParent(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
        const { before, after, table } = change as ConstrainedRecordChange<RecordTable, modelsWithParent>
        if (!["block", "card", "page", "space"].includes(table)) return

        let beforeKey: GetParentIndexTuple["key"] | undefined
        let afterKey: GetParentIndexTuple["key"] | undefined

        let parentUuid: string
        let parentTable: string

        if (before && !before.deleted) {
            if (table === "block") {
                parentUuid = before.parent_block_uuid || before.parent_card_uuid;
                parentTable = before.parent_block_uuid ? "block" : "card";
                beforeKey = ["index", "getParent", { child_uuid: before.uuid }, { parent_table: parentTable }, { parent_uuid: parentUuid }]
            } else {
                parentUuid = before.parent_uuid;
                parentTable = this.getParentTypeForTable(table);
                beforeKey = ["index", "getParent", { child_uuid: before.uuid }, { parent_table: parentTable }, { parent_uuid: parentUuid }]
            }
        }

        if (after && !after.deleted) {
            if (table === "block") {
                parentUuid = after.parent_block_uuid || after.parent_card_uuid;
                parentTable = after.parent_block_uuid ? "block" : "card";
                afterKey = ["index", "getParent", { child_uuid: after.uuid }, { parent_table: parentTable }, { parent_uuid: parentUuid }]
            } else {
                parentUuid = after.parent_uuid;
                parentTable = this.getParentTypeForTable(table);
                afterKey = ["index", "getParent", { child_uuid: after.uuid }, { parent_table: parentTable }, { parent_uuid: parentUuid }]
            }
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
