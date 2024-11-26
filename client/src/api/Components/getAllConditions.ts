import { ComponentUrl } from "./url";
import { sleep } from "../../helpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams, ApiFunction } from "../helpers"
import * as t from "../../helpers/dataTypes"
import { getJwt } from "../localStorageAuth/localStorageAuth"
import { GetAllConditions } from "../../transactions/transactionDefinitions"
import { TableToRecord } from "../../schemas/recordMapSchemas"


// Define endpoint input schema
type InputSchema = GetAllConditions


// Now define the endpoint output schema
type ComponentRecordTypes = "block" | "card" | "page" | "space" | "site"
type GetAllConditionsArrayItem<T extends ComponentRecordTypes = ComponentRecordTypes> = {
    uuid: string,
    table: T,
    record: TableToRecord[T] 
} 
type OutputSchema = GetAllConditionsArrayItem[]


// Type for the getAllConditions function
export type GetAllConditionsFunction = ApiFunction<InputSchema, OutputSchema>


// Confirms a user
export async function getAllConditions(args: InputSchema): Promise<ApiResponse<OutputSchema>> {
    const jwt = getJwt()
    if (!jwt) return { status: 500, body: { Error: "Endpoint not hit - no JWT found in localStorage to call endpoint with." }}

    const url = new ComponentUrl().getAllConditions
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
