import { ComponentUrl } from "./url";
import { sleep } from "../../helpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams, ApiFunction } from "../helpers"
import * as t from "../../helpers/dataTypes"
import { getJwt } from "../localStorageAuth/localStorageAuth"
import { GetDeletedOperation } from "../../transactions/transactionDefinitions"
import { TableToRecord } from "../../schemas/recordMapSchemas"


// Define endpoint input schema
type InputSchema = GetDeletedOperation


// Now define the endpoint output schema
type ComponentRecordTypes = "block" | "card" | "page" | "space" | "site"
type GetDeletedArrayItem<T extends ComponentRecordTypes = ComponentRecordTypes> = {
	[K in T]: {
        parent_title: string,
		[uuid: string]: TableToRecord[K] | undefined
	}
}
type OutputSchema = GetDeletedArrayItem[]


// Type for the getDeleted function
export type GetDeletedFunction = ApiFunction<InputSchema, OutputSchema>


// Confirms a user
export async function getDeleted(args: InputSchema): Promise<ApiResponse<OutputSchema>> {
    const jwt = getJwt()
    if (!jwt) return { status: 500, body: { Error: "Endpoint not hit - no JWT found in localStorage to call endpoint with." }}

    const url = new ComponentUrl().getDeleted
    const params: HttpRequestParams = {
        url: url,
        httpMethod: "get",
        args: args,
        jwt: jwt
    }
    const result = await httpRequest(params)
    // await sleep(400)

    return result as ApiResponse<OutputSchema>
}
