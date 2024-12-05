import { ComponentUrl } from "./url";
import { sleep } from "../../helpers/logicHelpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams, ApiFunction } from "../helpers"
import * as t from "../../helpers/dataHelpers/dataTypes"
import { getJwt } from "../localStorage/localStorage"
import { GetDeletedInSpaceOperation } from "../../transactions/transactionDefinitions"
import { TableToRecord } from "../../schemas/recordMapSchemas"


// Define endpoint input schema
type InputSchema = GetDeletedInSpaceOperation


// Now define the endpoint output schema
type ComponentRecordTypes = "block" | "card" | "page" | "space" | "site"
type GetDeletedInSpaceArrayItem<T extends ComponentRecordTypes = ComponentRecordTypes> = {
	parent_title: string, 
    uuid: string,
    table: T,
    record: TableToRecord[T]
} 
type OutputSchema = GetDeletedInSpaceArrayItem[]


// Type for the getDeletedInSpace function
export type GetDeletedInSpaceFunction = ApiFunction<InputSchema, OutputSchema>


// Confirms a user
export async function getDeletedInSpace(args: InputSchema): Promise<ApiResponse<OutputSchema>> {
    const jwt = getJwt()
    if (!jwt) return { status: 500, body: { Error: "Endpoint not hit - no JWT found in localStorage to call endpoint with." }}

    const url = new ComponentUrl().getDeletedInSpace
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
