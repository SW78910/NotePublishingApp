import { ComponentUrl } from "./url";
import { sleep } from "../../helpers/logicHelpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams, ApiFunction } from "../helpers"
import * as t from "../../helpers/dataHelpers/dataTypes"
import { getJwt } from "../localStorage/localStorage"
import { GetAllConditions } from "../../transactions/transactionDefinitions"
import { RecordWithTable, ComponentsRecordTable } from "../../schemas/recordMapSchemas"


// Define endpoint input schema
type InputSchema = GetAllConditions


// Now define the endpoint output schema
type OutputSchema = RecordWithTable<ComponentsRecordTable>[]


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
