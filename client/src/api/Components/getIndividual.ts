import { ComponentUrl } from "./url";
import { sleep } from "../../helpers/logicHelpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams, ApiFunction } from "../helpers"
import * as t from "../../helpers/dataHelpers/dataTypes"
import { getJwt } from "../localStorage/localStorage"
import { GetIndividualOperation } from "../../transactions/transactionDefinitions"
import { TableToRecord, RecordWithTable, ComponentsRecordTable } from "../../schemas/recordMapSchemas"


// Define endpoint input schema
type InputSchema = GetIndividualOperation


// Now define the endpoint output schema
type OutputSchema = RecordWithTable<ComponentsRecordTable>

// Type for the getIndividual function
export type GetIndividualFunction = ApiFunction<InputSchema, OutputSchema>


// Confirms a user
export async function getIndividual(args: InputSchema): Promise<ApiResponse<OutputSchema>> {
    const jwt = getJwt()
    if (!jwt) return { status: 500, body: { Error: "Endpoint not hit - no JWT found in localStorage to call endpoint with." }}

    const url = new ComponentUrl().getIndividual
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
