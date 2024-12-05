import { flatten, isEqual, uniqWith } from "lodash"
import { DeferredPromise } from "../helpers/logicHelpers/deferredPromise"
import { ReactiveMap } from "../helpers/logicHelpers/reactiveMap"
import { RecordPointer, ComponentsRecordTable } from "../schemas/recordMapSchemas"
import { sleep } from "../helpers/logicHelpers/sleep"
import { Transaction } from "../transactions/transactionDefinitions"
import { ApiFactory } from "../api/apiFactory"
import { formatResponseError } from "../api/helpers"
import { randomId } from "../helpers/dataHelpers/randomId"
import { transactionToPointer } from "../transactions/transactionPointerMapper"
import {
	AuthorisationError,
	TransactionConflictError,
	InternalServerError,
	NotFoundError
} from "../helpers/dataHelpers/errors"


type Thunk = { deferred: DeferredPromise<void>; transaction: Transaction }

function pointerToKey<T extends ComponentsRecordTable>(pointer: RecordPointer<T>) {
	return [pointer.table, pointer.uuid].join(":")
}

export class TransactionQueue {
	constructor(
		private args: {
            environment: { apiFactory: ApiFactory }
			onRollback: (transaction: Transaction) => Promise<void>
		}
	) {
		this.loadFromOffline()
	}

	private thunks: Thunk[] = []

	private pendingWrites = new ReactiveMap<string, number>()

	private incPendingWrites(pointers: RecordPointer<ComponentsRecordTable>[]) {
		const writes = pointers.map(pointerToKey).map((key) => {
			const n = this.pendingWrites.get(key) || 0
			return { key, value: n + 1 }
		})
		this.pendingWrites.write(writes)
	}

	private decPendingWrites(pointers: RecordPointer<ComponentsRecordTable>[]) {
		const writes = pointers.map(pointerToKey).map((key) => {
			const n = this.pendingWrites.get(key) || 0
			if (n === 0) console.error("This should never be zero!")

			if (n > 1) return { key, value: n - 1 }
			else return { key, value: undefined }
		})
		this.pendingWrites.write(writes)
	}

	isPendingWrite<T extends ComponentsRecordTable>(pointer: RecordPointer<T>) {
		const n = this.pendingWrites.get(pointerToKey(pointer)) || 0
		return n > 0
	}
	subscribeIsPendingWrite<T extends ComponentsRecordTable>(
		pointer: RecordPointer<T>,
		fn: (pending: boolean) => void
	): () => void {
		let prev = this.isPendingWrite(pointer)
		return this.pendingWrites.subscribe(pointerToKey(pointer), () => {
			const next = this.isPendingWrite(pointer)
			if (prev !== next) {
				prev = next
				fn(next)
			}
		})
	}

	reset() {
		localStorage.removeItem("transactions")
	}

	private saveForOffline() {
		localStorage.setItem(
			"transactions",
			JSON.stringify(this.thunks.map((thunk) => thunk.transaction))
		)
	}

	private loadFromOffline() {
		const result = localStorage.getItem("transactions")
		if (!result) return
		const transactions = JSON.parse(result) as Transaction[]
		for (const transaction of transactions) {
			this.enqueue(transaction)
		}
	}

	/** Use write(environment, transaction) instead of this function for optimistic updates. */
	enqueue(transaction: Transaction) {
		// Track which records have a pending write.
		const pointers = uniqWith(
			transactionToPointer(transaction),
			isEqual
		)
		this.incPendingWrites(pointers)

		// This promise will get resolved once it is submitted.
		const deferred = new DeferredPromise<void>()
		this.thunks.push({ deferred, transaction })
		this.saveForOffline()
		this.dequeue()

		return deferred.promise.finally(() => {
			this.decPendingWrites(pointers)
		})
	}

	private running = false

	async dequeue() {
		if (this.running) return
		this.running = true

		LOOP: while (this.thunks.length && navigator.onLine) {
			// Set retry limit
			let maxRetries = 3
			let retries = 0

			// Setup batch
			const batch = this.getBatch()
			const operations = flatten(batch.map(({ transaction }) => transaction.operations))
			const transaction: Transaction = { txId: randomId(), operations }
 
			// Define error outside the loop - messy but fine for now
			let error: WriteErrorTypes = new Error("Default Error")

			// Call the write method until the retry limit is reached
			while (retries < maxRetries) {
				const batchResult = await writeTransaction(this.args.environment, transaction)

				if (batchResult.type === "offline") break LOOP // Try again later...

				if (batchResult.type === "ok") {
					for (const thunk of batch) thunk.deferred.resolve()
					this.thunks.splice(0, batch.length)
					this.saveForOffline()
					continue LOOP
				}

				if (batchResult.type === "rollback") {
					if (retries == 2) { error =  batchResult.error }
					retries ++
				}

				if (batchResult.type === "error") {
					error = batchResult.error
					break
				}
			}

			await this.rollbackBatch(batch, error)
		}

		this.running = false
	}

	private getBatch() {
		const maxContentLength = 100_000

		const thunk = this.thunks[0]
		const thunkSize = JSON.stringify(thunk.transaction).length

		let batchSize = thunkSize
		const batch: Thunk[] = [thunk]

		for (let i = 1; i < this.thunks.length; i++) {
			const thunk = this.thunks[i]
			const thunkSize = JSON.stringify(thunk.transaction).length
			if (batchSize + thunkSize > maxContentLength) break

			batchSize += thunkSize
			batch.push(thunk)
		}

		return batch
	}

	private async rollbackBatch(batch: Thunk[], error: WriteErrorTypes) {
		for (const thunk of batch) {
			this.thunks.shift()
			this.saveForOffline()
			await this.args.onRollback(thunk.transaction)
			thunk.deferred.reject(error)
		}
	}
}

type WriteResponse =
	| { type: "ok" }
	| { type: "offline" }
	| { type: "rollback"; error: InternalServerError }
	| { type: "error"; error: Error }

type WriteErrorTypes = Error | InternalServerError 

async function writeTransaction(
	environment: { apiFactory: ApiFactory },
	transaction: Transaction
): Promise<WriteResponse> {
	let tries = 0

	// Submit and retry.
	while (true) {
		tries += 1

		const response = await environment.apiFactory.functions.transactionPost(transaction)
		if (response.status === 201) {
			return { type: "ok" }
		}

		if (response.status === AuthorisationError.statusCode as 401) {
            return { type: "rollback", error: new AuthorisationError(formatResponseError(response)) }
        }

		if (response.status === InternalServerError.statusCode as 500) {
            return { type: "rollback", error: new InternalServerError(formatResponseError(response)) }
        }

		if (response.status === NotFoundError.statusCode as 404) {
            return { type: "error", error: new NotFoundError(formatResponseError(response)) }
        }

		if (response.status === TransactionConflictError.statusCode as 409) {
			// retry immediately
			continue
		}

		if (response.status === 0) {
			// Offline
			return { type: "offline" }
		}

		// Unknown error
		return { type: "error", error: new Error(response.status + ": " + response.body) }
	}
}
