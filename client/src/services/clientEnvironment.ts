import React, { createContext, useContext } from "react"
import type { ClientConfig } from "./clientConfig"
import type { LoaderCache } from "./loaderCache"
import type { RecordCache } from "./recordCache"
import type { RecordStorage } from "./recordStorage"
import { Router } from "./router"
import type { TransactionQueue } from "./transactionQueue"
import { BaseApiFactory } from "src/apis/apiModules/apiFactories/baseApiFactory"


export type ClientEnvironment = {
	config: ClientConfig
	recordCache: RecordCache
	recordStorage: RecordStorage
	loaderCache: LoaderCache
	api: BaseApiFactory
	transactionQueue: TransactionQueue
	router: Router
}

const ClientEnvironmentContext = createContext<ClientEnvironment | undefined>(undefined)

export function ClientEnvironmentProvider(props: {
	value: ClientEnvironment
	children: React.ReactNode
}) {
	// return (
	// 	<ClientEnvironmentContext.Provider value={props.value}>
	// 		{props.children}
	// 	</ClientEnvironmentContext.Provider>
	// )
}

export function useClientEnvironment(): ClientEnvironment {
	const clientEnvironment = useContext(ClientEnvironmentContext)
	if (!clientEnvironment) throw new Error("Missing ClientEnvironment")
	return clientEnvironment
}
