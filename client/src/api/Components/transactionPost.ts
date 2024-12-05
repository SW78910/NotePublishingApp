import { ComponentUrl } from "./url";
import { sleep } from "../../helpers/logicHelpers/sleep"
import { ApiResponse, httpRequest, validateResponse, HttpRequestParams, ApiFunction } from "../helpers"
import * as t from "../../helpers/dataHelpers/dataTypes"
import { getJwt } from "../localStorage/localStorage"
import { Transaction } from "../../transactions/transactionDefinitions"
import { TableToRecord } from "../../schemas/recordMapSchemas"


// Define endpoint input schema
type InputSchema = Transaction


// Now define the endpoint output schema
type OutputSchema = { txId: string, success: boolean }


// Type for the transactionPost function
export type TransactionPostFunction = ApiFunction<InputSchema, OutputSchema>


// Confirms a user
export async function transactionPost(args: InputSchema): Promise<ApiResponse<OutputSchema>> {
    const jwt = getJwt()
    if (!jwt) return { status: 500, body: { Error: "Endpoint not hit - no JWT found in localStorage to call endpoint with." }}

    const url = new ComponentUrl().transactionPost
    const params: HttpRequestParams = {
        url: url,
        httpMethod: "post",
        args: args,
        jwt: jwt
    }
    const result = await httpRequest(params)
    // await sleep(400)

    return result as ApiResponse<OutputSchema>
}
