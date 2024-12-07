import { differenceWith, isEqual } from "lodash"
import { useCallback, useEffect, useMemo, useRef, useSyncExternalStore } from "react"
import { RecordPointer, ComponentsRecordTable, RecordValue } from "../schemas/recordMapSchemas"
import { useClientEnvironment } from "../services/clientEnvironment"
import { useRerender } from "./useRerender"
import { loadGetAllConditions, loadGetAllConditionsDel } from "../loaders/loadGetAllConditions"

export type GetAllConditionsInput<T extends ComponentsRecordTable = ComponentsRecordTable> = {
    table: T
    conditions: [string, any][]
}

export function useGetAllConditions<T extends ComponentsRecordTable>(input: GetAllConditionsInput<T>): RecordValue<T>[] {
	const environment = useClientEnvironment()

    const delConditionsCheck = input.conditions.some(([k, v]) => k === "deleted" && v === true)
    if (delConditionsCheck) {
        const loader = loadGetAllConditionsDel(environment, input)
        if (!loader.resolved) throw loader.promise
    
        if (loader.value) {
            return loader.value
        } else {
            throw new Error('Loader resolved but no data found');
        }
    } else {
        const { recordCache } = environment

        // Load from storage / api and suspend if loading.
        const loader = loadGetAllConditions(environment, input)
        if (!loader.resolved) throw loader.promise

        const pointers = recordCache.getAllConditions(input.table, input.conditions) as RecordPointer<T>[]

        const update = useRerender()

        const stablePointers = useStableRef(pointers)

        useListEffect(stablePointers, (pointer) => {
            const unsubscribe = recordCache.subscribeRecord(pointer, update)
            return () => unsubscribe()
        })

        // Query from the in-memory cache.
        const records = useMemo(() => {
            return pointers.map((pointer) => recordCache.getRecord(pointer))
        }, [stablePointers])

        return records as RecordValue<T>[]
    }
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
