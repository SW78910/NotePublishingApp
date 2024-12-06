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
import { iterateComponentsRecordMap } from "../schemas/recordMapHelpers"
import { ComponentsRecordMap, RecordPointer, ComponentsRecordTable, AllRecordTable, RecordValue, TableToRecord } from "../schemas/recordMapSchemas"
import { GetAllConditions } from "../transactions/transactionDefinitions"

type conditionsItemKey<T extends ComponentsRecordTable = ComponentsRecordTable> = keyof RecordValue[T]
type conditionsList = [field: conditionsItemKey, value: any][]

type modelsWithParent = "block" | "card" | "page"| "space"
type possibleGetParentTypes = "card" | "page" | "space"

type RecordChange<T extends ComponentsRecordTable = ComponentsRecordTable> = {
  [K in T]: {
    table: K
    uuid: string
    before: RecordValue<K> | undefined
    after: RecordValue<K> | undefined
  };
}[T]

type RecordTuples = {
	[K in ComponentsRecordTable]: { key: [K, string]; value: RecordValue<K> }
}[ComponentsRecordTable]


// Note - table and uuid are the table and uuid of the child. The uuid is singular because although
// a parent has many children each index entry represents a single parent-child relationship. 
// Also Note - We call the indexChildren method the record change belongs to the record with uuid parent_uuid.
// Lastly - note that it's position that ensures we retrieve and set the records in the correct order of the
// parent_uuid's children array.
type GetChildrenIndexTuple = {
    key: ["index", "getChildren", { parent_uuid: string }, { position: number }, { child_table: string }, { child_uuid: string }]
    value: undefined
}

// Note - table is the table of the parent. Here, this index is updated when the child gets changed. So the 
// child_uuid field corresponds to the record being changed in RecordChange. 
type GetParentIndexTuple = {
    key: ["index", "getParent", { child_uuid: string }, { parent_table: string }, { parent_uuid: string }]
    value: undefined
}

type RecordCacheSchema = 
    | RecordTuples
    | GetChildrenIndexTuple
    | GetParentIndexTuple

export class RecordCache {
	private db = new TupleDatabaseClient<RecordCacheSchema>(
		new TupleDatabase(new InMemoryTupleStorage())
	)

    // Attribute caches for indexes
    // string is parent, value is child record pointers
	private getChildrenCache = new Map<string, { childRecordPointers: RecordPointer<ComponentsRecordTable>[] }>();
    // string is child, value is parent record pointer
	private getParentCache = new Map<string, { parentRecordPointer: RecordPointer<ComponentsRecordTable> | null }>();

	// Records by primary index.
	getRecord<T extends ComponentsRecordTable>(pointer: RecordPointer<T>): RecordValue<T> | undefined {
		return this.db.get([pointer.table, pointer.uuid]) as RecordValue<T> | undefined
	}

	subscribeRecord<T extends ComponentsRecordTable>(pointer: RecordPointer<T>, fn: () => void): () => void {
		return this.db.subscribe(
			{ gte: [pointer.table, pointer.uuid], lte: [pointer.table, pointer.uuid] },
			fn
		)
	}

	writeRecordMap(recordMap: ComponentsRecordMap, force = false) {
        const tx = this.db.transact();
      
        for (const { table, uuid, record } of iterateComponentsRecordMap(recordMap)) {
          if (record.deleted) {
            // If the record is deleted, remove it from the cache if it exists
            const existing = tx.get([table, uuid])
            if (existing) {
              tx.remove([table, uuid])
              // Update indexes accordingly
              const change = { uuid, table, before: existing, after: undefined } as RecordChange
              this.indexChildren(tx, change)
              this.indexParent(tx, change)
            }
          } else {
            const existing = tx.get([table, uuid]);
            if (force || !existing || existing.version < record.version) {
              // Write primary index.
              tx.set([table, uuid], record)
      
              // Write secondary indexes.
              const change = { uuid, table, before: existing, after: record } as RecordChange
              this.indexChildren(tx, change)
              this.indexParent(tx, change)
            }
          }
        }
      
        tx.commit()
    }
      
    getAllConditions<T extends ComponentsRecordTable = ComponentsRecordTable>(table: T, conditions: conditionsList) {
        if (!["block", "card", "page", "space", "site"].includes(table)) return

        const records = this.db
            .subspace([table as "block" | "card" | "page" | "space" | "site"])
            .scan()
            .map(({ value }) => value as RecordValue<T>)
            .filter(record => {
                // Check all conditions for the record
                return conditions.every(([field, value]) => record[field] === value);
            })
            .map(record => ({ table, uuid: record.uuid } as RecordPointer<ComponentsRecordTable>))

        return records
    }

	purgeRecords(pointers: RecordPointer<ComponentsRecordTable>[]) {
		const tx = this.db.transact()

		for (const pointer of pointers) {
			// Write primary index.
			tx.remove([pointer.table, pointer.uuid])

			// Write secondary indexes.
			const before = this.getRecord(pointer)
			const change = { ...pointer, before, after: undefined } as RecordChange
			// this.indexGetComponents(tx, change)
            this.indexChildren(tx, change)
            this.indexParent(tx, change)
		}

		tx.commit()
	}

    // getChildren index
	getChildren(parentUuid: string) {
		const cached = this.getChildrenCache.get(parentUuid);
		if (cached) return cached;

		const childPointers = this.db
			.subspace(["index", "getChildren", { parent_uuid: parentUuid }])
			.scan()
			.map(({ key }) => namedTupleToObject(key))
            .filter(({ child_table }) => child_table !== "user")
			.sort((a, b) => a.position - b.position) // Ensure proper order - not a tuple-db thing
			.map(({ child_table, child_uuid }) => ({ table: child_table, uuid: child_uuid } as RecordPointer<ComponentsRecordTable>))

		const result = { childRecordPointers: childPointers }
		this.getChildrenCache.set(parentUuid, result)
		return result
	}

	subscribeChildren(parentUuid: string, fn: () => void): () => void {
		return this.db.subscribe(
			{ prefix: ["index", "getChildren", { parent_uuid: parentUuid }] },
			fn
		)
	}

    // Note - if one record changes, only one indexChildren entry may have changed - and it's the 
    // entry corresponding to the child_uuid of the record that changed. However, the index entry
    // only changes if the parent_uuid changes, as that's the information it stores.
    private indexChildren(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
        const { before, after, table } = change
        if (!["block", "card", "page", "space", "site"].includes(table)) return
        
        let indexKey: GetChildrenIndexTuple["key"] | undefined

        let beforeChildren: string[] = []
        let afterChildren: string[] = []
        let parentUuid: string = "" 

        if (before && !before.deleted) {
            beforeChildren = before.children
            parentUuid = before.uuid        
        }

        if (after && !after.deleted) {
            afterChildren = after.children
            parentUuid = after.uuid
        }

        // Cleanup the cache
		this.getChildrenCache.delete(parentUuid);

        // Map both arrays to include positions
        const mappedBefore = beforeChildren.map((uuid, index) => ({ uuid, position: index }));
        const mappedAfter = afterChildren.map((uuid, index) => ({ uuid, position: index }));

        // Find added or reordered children
        const addedChildren = mappedAfter.filter(({ uuid, position }) => {
            const match = mappedBefore.find((item) => item.uuid === uuid);
            return !match || match.position !== position; // Added or reordered
        });

        // Find removed or reordered children
        const removedChildren = mappedBefore.filter(({ uuid, position }) => {
            const match = mappedAfter.find((item) => item.uuid === uuid);
            return !match || match.position !== position; // Removed or reordered
        });

        for (const { uuid, position } of removedChildren) {
            indexKey = [
                        "index", 
                        "getChildren", 
                        { parent_uuid: parentUuid }, 
                        { position: position },
                        { child_table: table },
                        { child_uuid: uuid}
                    ]

            tx.remove(indexKey)
        }

        for (const { uuid, position } of addedChildren) {
            indexKey = [
                "index", 
                "getChildren", 
                { parent_uuid: parentUuid }, 
                { position: position },
                { child_table: table },
                { child_uuid: uuid}
            ]

            tx.set(indexKey, undefined);
        }
    }

    // getParent index
	getParent(childUuid: string) {
		const cached = this.getParentCache.get(childUuid);
		if (cached) return cached

		const result = this.db
			.subspace(["index", "getParent", { child_uuid: childUuid }])
			.scan()
			.map(({ key }) => namedTupleToObject(key))
            .map(({ parent_table, parent_uuid }) => ({ table: parent_table, uuid: parent_uuid } as RecordPointer<ComponentsRecordTable>))[0] || null

		const cacheResult = { parentRecordPointer: result }
		this.getParentCache.set(childUuid, cacheResult)
		return cacheResult
	}

	subscribeParent(childUuid: string, fn: () => void): () => void {
		return this.db.subscribe(
			{ prefix: ["index", "getParent", { child_uuid: childUuid }] },
			fn
		)
	}

    private getParentTypeForTable(table: possibleGetParentTypes): string {
        switch (table) {
          case "card":
            return "page"
          case "page":
            return "space"
          case "space":
            return "site"
        }
    }

    private indexParent(tx: TupleTransactionApi<RecordCacheSchema>, change: RecordChange) {
        const { before, after, table } = change as RecordChange<modelsWithParent>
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

        // Cleanup the cache
		if (before) this.getParentCache.delete(before.uuid);
		if (after) this.getParentCache.delete(after.uuid);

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
