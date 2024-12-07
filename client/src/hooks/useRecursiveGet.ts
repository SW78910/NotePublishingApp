import { differenceWith, isEqual } from "lodash"
import { useCallback, useEffect, useMemo, useRef, useSyncExternalStore } from "react"
import { RecordPointer, ComponentsRecordTable, RecordValue, RecordWithTable } from "../schemas/recordMapSchemas"
import { useClientEnvironment } from "../services/clientEnvironment"
import { useRerender } from "./useRerender"
import { BreakPointOptions } from "../tree/helpers"
import { loadRecursiveGet } from "../loaders/loadRecursiveGet"
import { RecordPointerTree } from "../tree/recordPointerTree"


type GetRecursiveInput = {
    startPointer: RecordPointer<ComponentsRecordTable>
    breakPoint?: BreakPointOptions
}


export function useRecursiveGet(input: GetRecursiveInput): RecordWithTable<ComponentsRecordTable>[] {
	const environment = useClientEnvironment()

	const { recordCache } = environment
    const { startPointer, breakPoint } = input

    const loader = loadRecursiveGet(environment, input)
    if (!loader.resolved) throw loader.promise

    const recordPointerTree = new RecordPointerTree(startPointer, breakPoint)
    recordPointerTree.populateTreeDown(recordCache)
    const pointers = recordPointerTree.generatePointersFromTreeDown()

    const update = useRerender()

    const stablePointers = useStableRef(pointers)

    useListEffect(stablePointers, (pointer) => {
        const unsubscribe = recordCache.subscribeRecord(pointer, update)
        return () => unsubscribe()
    })

    const records = useMemo(() => {
        return pointers.map((pointer) => {
            const record = recordCache.getRecord(pointer)
            return { table: pointer.table, uuid: pointer.uuid, record: record } as RecordWithTable<ComponentsRecordTable>
        }
    )}, [stablePointers])

    return records as RecordWithTable<ComponentsRecordTable>[]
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
