import { differenceWith, isEqual } from "lodash"
import { useCallback, useEffect, useMemo, useRef, useSyncExternalStore } from "react"
import { RecordPointer, ComponentsRecordTable, RecordValue, RecordWithTable } from "../schemas/recordMapSchemas"
import { useClientEnvironment } from "../services/clientEnvironment"
import { useRerender } from "./useRerender"
import { BreakPointOptions } from "../tree/helpers"
import { loadRecursiveGet } from "../loaders/loadRecursiveGet"
import { RecordPointerTree } from "../tree/recordPointerTree"


export function useRecursiveGet(startPointer: RecordPointer<ComponentsRecordTable>): RecordPointer<ComponentsRecordTable>[] {
	const environment = useClientEnvironment()

	const { recordCache } = environment

    const recordPointerTree = new RecordPointerTree(startPointer)
    recordPointerTree.populateTreeUp(recordCache)
    const pointers = recordPointerTree.generatePointersFromTreeUp()

    // To do - add a check to check that we reached site in the ancestry - not sure how this looks error handling wise
    // Basically check that item 1 of pointers has a site as the table
    // Let's add it now actually - but come back to it in terms of error handling
    if (pointers[0].table != "site") throw Error(`Ancestry not fully fetched - only got to ${pointers[0].table}`)

    const update = useRerender()

    const stablePointers = useStableRef(pointers)

    useListEffect(stablePointers, (pointer) => {
        const unsubscribe = recordCache.subscribeRecord(pointer, update)
        return () => unsubscribe()
    })

    const records = useMemo(() => {
        return pointers
    }, [stablePointers])

    // Returned in order from highest level down to least - components can deal with the rest of the logic
    return records as RecordPointer<ComponentsRecordTable>[]
}

function useStableRef<T>(value: T) {
	const prevValueRef = useRef(value)
	const stableValue = isEqual(prevValueRef.current, value) ? prevValueRef.current : value
	prevValueRef.current = value
	return stableValue
}

/**
 * We expect `items` to be a stable reference. Compose with `useStableRef` if necessary.
 */
function useListEffect<T>(items: T[], effect: (item: T) => () => void) {
	const prevItemsRef = useRef<T[]>([])

	const unsubscribes = useRef(new DeepMap<T, () => void>())

	useEffect(() => {
		const addedItems = differenceWith(items, prevItemsRef.current, isEqual)
		const removedItems = differenceWith(prevItemsRef.current, items, isEqual)

		for (const item of addedItems) {
			unsubscribes.current.set(item, effect(item))
		}

		for (const item of removedItems) {
			const unsubscribe = unsubscribes.current.get(item)
			if (!unsubscribe) throw new Error("This should have been subscribed to...")
			unsubscribe()
			unsubscribes.current.delete(item)
		}
	}, [items])
	useEffect(() => {
		return () => {
			for (const item of items) {
				const unsubscribe = unsubscribes.current.get(item)
				if (!unsubscribe) throw new Error("This should have been subscribed to...")
				unsubscribe()
				unsubscribes.current.delete(item)
			}
		}
	}, [])

	useEffect(() => {
		prevItemsRef.current = items
	})
}

class DeepMap<K, V> {
	private internalMap: Map<string, V>

	constructor() {
		this.internalMap = new Map<string, V>()
	}

	private getObjectKey(o: K): string {
		return JSON.stringify(o)
	}

	set(key: K, value: V): void {
		const strKey = this.getObjectKey(key)
		this.internalMap.set(strKey, value)
	}

	get(key: K): V | undefined {
		const strKey = this.getObjectKey(key)
		return this.internalMap.get(strKey)
	}

	has(key: K): boolean {
		const strKey = this.getObjectKey(key)
		return this.internalMap.has(strKey)
	}

	delete(key: K): boolean {
		const strKey = this.getObjectKey(key)
		return this.internalMap.delete(strKey)
	}

	clear(): void {
		this.internalMap.clear()
	}
}
