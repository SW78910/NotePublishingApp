import { differenceWith, isEqual, sortBy } from "lodash"
import {
	AsyncTupleDatabase,
	AsyncTupleDatabaseClient,
	namedTupleToObject,
	transactionalReadAsync,
	transactionalReadWriteAsync,
} from "tuple-database"
import { IndexedDbTupleStorage } from "tuple-database/storage/IndexedDbTupleStorage"
// import { FuzzyMatch, computeMatchScore, fuzzyMatch } from "../../shared/fuzzyMatch"
import { iterateComponentsRecordMap } from "../schemas/recordMapHelpers"
import { ComponentsRecordMap, RecordPointer, ComponentsRecordTable, AllRecordTable, RecordValue, TableToRecord, RecordWithTable } from "../schemas/recordMapSchemas"


const debug = (...args: any[]) => {
	// console.log("recordStorage:", ...args)
}

type conditionsItemKey<T extends ComponentsRecordTable = ComponentsRecordTable> = Exclude<keyof RecordValue[T], "deleted" | "deleted_at" | "deleted_by_parent">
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

type StorageVersion = { key: ["version"]; value: number }

type RecordTuples = {
	[K in ComponentsRecordTable]: { key: [K, string]; value: RecordValue<K> }
}[ComponentsRecordTable]

type GetChildrenIndexTuple = {
    key: ["index", "getChildren", { parent_uuid: string }, { position: number }, { child_table: string }, { child_uuid: string }]
    value: undefined
}

type GetParentIndexTuple = {
    key: ["index", "getParent", { child_uuid: string }, { parent_table: string }, { parent_uuid: string }]
    value: undefined
}

type RecordStorageSchema =
	| StorageVersion
	| RecordTuples
    | GetChildrenIndexTuple
    | GetParentIndexTuple


// Writing this with transactionalReadWriteAsync is important because it will handle retries!
const writeRecordMap = transactionalReadWriteAsync<RecordStorageSchema>()(
	async (tx, recordMap: ComponentsRecordMap, force = false) => {
        for (const { table, uuid, record } of iterateComponentsRecordMap(recordMap)) {
			if (record.deleted) {
				// If the record is deleted, remove it from the cache if it exists
				const existing = await tx.get([table, uuid])
				if (existing) {
					tx.remove([table, uuid])
					// Update indexes accordingly
					const change = { uuid, table, before: existing, after: undefined } as RecordChange
					await indexChildren(tx, change)
					await indexParent(tx, change)
				}

			} else {
				const existing = await tx.get([table, uuid]);
				if (force || !existing || existing.version < record.version) {
					// Write primary index.
					tx.set([table, uuid], record)
			
					// Write secondary indexes.
					const change = { uuid, table, before: existing, after: record } as RecordChange
					await indexChildren(tx, change)
					await indexParent(tx, change)
				}
			}
        }
	}
)

// TODO: consolidate all indexes with the RecordCache.
const indexChildren = transactionalReadWriteAsync<RecordStorageSchema>()(
	async (tx, change: RecordChange) => {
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
)

function getParentTypeForTable(table: possibleGetParentTypes): string {
	switch (table) {
	  case "card":
		return "page"
	  case "page":
		return "space"
	  case "space":
		return "site"
	}
}

const indexParent = transactionalReadWriteAsync<RecordStorageSchema>()(
	async (tx, change: RecordChange) => {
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
                parentTable = getParentTypeForTable(table);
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
                parentTable = getParentTypeForTable(table);
                afterKey = ["index", "getParent", { child_uuid: after.uuid }, { parent_table: parentTable }, { parent_uuid: parentUuid }]
            }
        }

        // No update to the index!
		if (isEqual(beforeKey, afterKey)) return

		if (beforeKey) tx.remove(beforeKey)
		if (afterKey) tx.set(afterKey, undefined)
	}
)

const getChildren = transactionalReadAsync<RecordStorageSchema>()(
	async (tx, args: { parentUuid: string }) => {
		const { parentUuid } = args
		const result = await tx.subspace(["index", "getChildren", { parent_uuid: parentUuid }]).scan()

		const children = result
			.map(({ key }) => namedTupleToObject(key))
			.map(({ child_table, child_uuid }) => ({
				table: child_table as ComponentsRecordTable,
				uuid: child_uuid as string,
			}))

			const allChildren = await Promise.all(
				children.map(async ({ table, uuid }) => { 
					const record = await tx.get([table, uuid])
					return { table: table, uuid: uuid, record: record }
				})
			);
		return allChildren as RecordWithTable<ComponentsRecordTable>[]
	}
)

const getParent = transactionalReadAsync<RecordStorageSchema>()(
	async (tx, args: { childUuid: string }) => {
		const { childUuid } = args;

		// Scan for the parent index
		const result = await tx.subspace(["index", "getParent", { child_uuid: childUuid }]).scan()

		// Ensure there is exactly one result
		if (result.length === 0) {
			throw new Error(`No parent found for childUuid: ${childUuid}`);
		}
		if (result.length > 1) {
			throw new Error(`Multiple parents found for childUuid: ${childUuid}`);
		}

		// Extract the singular parent
		const { parent_table, parent_uuid } = namedTupleToObject(result[0].key) as {
			parent_table: ComponentsRecordTable;
			parent_uuid: string;
		}

		// Fetch the parent record
		const finalParent = await tx.get([parent_table, parent_uuid]) as RecordValue<typeof parent_table>

		// Return the parent record
		return { table: parent_table, uuid: parent_uuid, record: finalParent } as RecordWithTable<ComponentsRecordTable>
	}
)


export class RecordStorage {
	private db = new AsyncTupleDatabaseClient<RecordStorageSchema>(
		new AsyncTupleDatabase(new IndexedDbTupleStorage("recordStorage"))
	)

	constructor() {
		this.ready = this.migrateIfNeeded()
	}

	private ready: Promise<void>
	private async migrateIfNeeded() {
		let version = await this.db.get(["version"])
		version = version || 0

		if (version === 0) {
			// Upgrade to version 1 when it's time.
		}
	}

	// Records by primary index.
	async getRecord<T extends ComponentsRecordTable>(pointer: RecordPointer<T>): Promise<RecordValue<T> | undefined> {
		await this.ready
		const result = await this.db.get([pointer.table, pointer.uuid])
		if (result) debug("hit", [pointer.table, pointer.uuid])
		else debug("miss", [pointer.table, pointer.uuid])
		return result as RecordValue<T> | undefined
	}

	async getAllConditions<T extends ComponentsRecordTable = ComponentsRecordTable>(table: T, conditions: conditionsList): Promise<RecordValue<T>[]> {
		await this.ready;
	
		if (!["block", "card", "page", "space", "site"].includes(table)) {
			throw new Error(`Invalid table: ${table}`)
		}
		
		// No need for .then as await unwraps the promise
		const results = await this.db
			.subspace([table as "block" | "card" | "page" | "space" | "site"])
			.scan()
		const records = results.map(({ value }) => value as RecordValue<T>);
		const filteredRecords = records.filter((record) =>
			conditions.every(([field, value]) => record[field] === value)
		)
	
		return filteredRecords
	}

	async writeRecordMap(recordMap: ComponentsRecordMap, force = false) {
		await this.ready
		await writeRecordMap(this.db, recordMap, force)
	}

	async getChildren(parentUuid: string ) {
		await this.ready
		return getChildren(this.db, { parentUuid: parentUuid })
	}

	async getParent(childUuid: string) {
		await this.ready
		return getParent(this.db, { childUuid: childUuid })
	}

	async reset() {
		await this.ready
		while (true) {
			const tuples = await this.db.scan({ limit: 100 })
			if (tuples.length === 0) break
			const tx = this.db.transact()
			for (const tuple of tuples) tx.remove(tuple.key)
			await tx.commit()
		}
	}
}
